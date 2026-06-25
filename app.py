from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
import joblib
import os
import requests
from datetime import datetime

from team_map import TEAM_MAP

ODDS_API_KEY = "6a58bbe5e6a31fbfff2bc12199d2a3b6"

app = Flask(__name__, static_url_path='', static_folder='static')
CORS(app)

# Reverse map for matching Odds API team names (full name) to our abbrevs
NAME_TO_ABBR = TEAM_MAP  # {"New York Yankees": "NYY", ...}

def calculate_ev(prob, decimal_odds):
    """Calculate expected value per $100 stake."""
    if decimal_odds <= 1:
        return 0
    profit = 100 * (decimal_odds - 1)
    ev = (prob * profit) - ((1 - prob) * 100)
    return ev

def get_latest_stats(team_abbr, stat_type, df, prefix):
    team_cols = [c for c in df.columns if 'Team' in c]
    season_cols = [c for c in df.columns if 'Season' in c]
    if not team_cols or not season_cols:
        return df.mean(numeric_only=True)
    team_col = team_cols[0]
    season_col = season_cols[0]
    team_data = df[df[team_col] == team_abbr].sort_values(season_col, ascending=False)
    if team_data.empty:
        return df.mean(numeric_only=True)
    return team_data.iloc[0]

def fetch_odds_api():
    """Fetch today's MLB h2h odds from The Odds API (FanDuel preferred)."""
    try:
        res = requests.get(
            "https://api.the-odds-api.com/v4/sports/baseball_mlb/odds",
            params={
                "apiKey": ODDS_API_KEY,
                "regions": "us",
                "markets": "h2h",
                "oddsFormat": "decimal",
                "bookmakers": "fanduel,draftkings,betonlineag"
            },
            timeout=10
        )
        if res.status_code == 200:
            return res.json()
    except Exception:
        pass
    return []

def get_best_odds(game_data, team_name):
    """Get the best (highest) decimal odds for a team across all bookmakers."""
    best = 0
    bookmaker_used = ""
    for bm in game_data.get('bookmakers', []):
        for mkt in bm.get('markets', []):
            if mkt['key'] == 'h2h':
                for outcome in mkt['outcomes']:
                    if outcome['name'].lower() == team_name.lower():
                        if outcome['price'] > best:
                            best = outcome['price']
                            bookmaker_used = bm['key']
    return best, bookmaker_used

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/today', methods=['GET'])
def get_today_games():
    if not os.path.exists('model.pkl') or not os.path.exists('model_features.pkl'):
        return jsonify({'error': 'Model files not found. Run train_model.py first.'}), 500

    try:
        fg_batting = pd.read_csv('data/fg_batting.csv')
        fg_pitching = pd.read_csv('data/fg_pitching.csv')
    except Exception:
        return jsonify({'error': 'Data files not found. Run data_collection.py first.'}), 500

    model = joblib.load('model.pkl')
    feature_cols = joblib.load('model_features.pkl')

    today = datetime.now().strftime('%Y-%m-%d')

    # 1. Fetch MLB schedule from official API
    games_raw = []
    try:
        res = requests.get(f"https://statsapi.mlb.com/api/v1/schedule?sportId=1&date={today}", timeout=10)
        data = res.json()
        if data['totalGames'] > 0:
            games_raw = data['dates'][0]['games']
    except Exception as e:
        return jsonify({'error': f"Failed to fetch MLB schedule: {str(e)}"}), 500

    # 2. Fetch odds from The Odds API
    odds_data = fetch_odds_api()

    # Build a lookup from (home_name, away_name) -> odds game object
    odds_lookup = {}
    for og in odds_data:
        h = og['home_team']
        a = og['away_team']
        odds_lookup[(h, a)] = og
        odds_lookup[(a, h)] = og  # also index by away key for flexible matching

    results = []
    for g in games_raw:
        home_name = g['teams']['home']['team']['name']
        away_name = g['teams']['away']['team']['name']
        home_id = g['teams']['home']['team']['id']
        away_id = g['teams']['away']['team']['id']
        commence_time = g.get('gameDate', '')

        home_abbr = NAME_TO_ABBR.get(home_name, home_name[:3].upper())
        away_abbr = NAME_TO_ABBR.get(away_name, away_name[:3].upper())

        # 3. Model prediction
        home_bat = get_latest_stats(home_abbr, "batting", fg_batting, "Home_Bat_")
        home_pit = get_latest_stats(home_abbr, "pitching", fg_pitching, "Home_Pit_")
        away_bat = get_latest_stats(away_abbr, "batting", fg_batting, "Away_Bat_")
        away_pit = get_latest_stats(away_abbr, "pitching", fg_pitching, "Away_Pit_")

        feature_dict = {}
        for col in feature_cols:
            if col.startswith('Home_Bat_'):
                feature_dict[col] = home_bat.get(col.replace('Home_Bat_', ''), 0)
            elif col.startswith('Home_Pit_'):
                feature_dict[col] = home_pit.get(col.replace('Home_Pit_', ''), 0)
            elif col.startswith('Away_Bat_'):
                feature_dict[col] = away_bat.get(col.replace('Away_Bat_', ''), 0)
            elif col.startswith('Away_Pit_'):
                feature_dict[col] = away_pit.get(col.replace('Away_Pit_', ''), 0)
            else:
                feature_dict[col] = 0

        X_pred = pd.DataFrame([feature_dict])
        home_prob = float(model.predict_proba(X_pred)[0][1])
        away_prob = 1.0 - home_prob

        # 4. Odds API matching
        odds_game = odds_lookup.get((home_name, away_name))
        if not odds_game:
            # Fuzzy match by checking partial name
            for (h, a), og in odds_lookup.items():
                if home_name in h or h in home_name:
                    if away_name in a or a in away_name:
                        odds_game = og
                        break

        home_odds, home_bm = (get_best_odds(odds_game, home_name) if odds_game else (0, ""))
        away_odds, away_bm = (get_best_odds(odds_game, away_name) if odds_game else (0, ""))

        home_ev = calculate_ev(home_prob, home_odds) if home_odds > 1 else 0
        away_ev = calculate_ev(away_prob, away_odds) if away_odds > 1 else 0

        # Convert decimal odds to implied probability
        home_implied = (1 / home_odds) if home_odds > 1 else 0
        away_implied = (1 / away_odds) if away_odds > 1 else 0

        results.append({
            'commence_time': commence_time,
            'home': {
                'name': home_name,
                'abbr': home_abbr,
                'id': home_id,
                'model_prob': home_prob,
                'odds': home_odds,
                'implied_prob': home_implied,
                'bookmaker': home_bm,
                'ev': home_ev,
                'is_value': home_ev > 0
            },
            'away': {
                'name': away_name,
                'abbr': away_abbr,
                'id': away_id,
                'model_prob': away_prob,
                'odds': away_odds,
                'implied_prob': away_implied,
                'bookmaker': away_bm,
                'ev': away_ev,
                'is_value': away_ev > 0
            }
        })

    return jsonify({'date': today, 'games': results})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
