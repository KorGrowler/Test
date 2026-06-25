import pandas as pd
import joblib
import sys
import os

def calculate_ev(prob, decimal_odds):
    """
    Calculate Expected Value (EV) for a $100 bet.
    EV = (Probability of Winning * Profit if Win) - (Probability of Losing * Stake)
    For decimal odds, Profit = Stake * (Odds - 1)
    """
    stake = 100
    profit = stake * (decimal_odds - 1)
    ev = (prob * profit) - ((1 - prob) * stake)
    return ev

def get_latest_stats(team, stat_type, df, prefix):
    # Find team column (dynamically checking prefix)
    team_cols = [c for c in df.columns if 'Team' in c]
    season_cols = [c for c in df.columns if 'Season' in c]
    
    if not team_cols or not season_cols:
        # Fallback if names are exact
        return df.iloc[0]
        
    team_col = team_cols[0]
    season_col = season_cols[0]
    
    team_data = df[df[team_col] == team].sort_values(season_col, ascending=False)
    if team_data.empty:
        print(f"Warning: No {stat_type} stats found for {team}. Ensure abbreviation is correct (e.g. NYY).")
        # Return average stats as fallback
        return df.mean(numeric_only=True)
    return team_data.iloc[0]

def main():
    if not os.path.exists('model.pkl') or not os.path.exists('model_features.pkl'):
        print("Model not found. Please run train_model.py first.")
        return
        
    model = joblib.load('model.pkl')
    feature_cols = joblib.load('model_features.pkl')
    
    try:
        fg_batting = pd.read_csv('data/fg_batting.csv')
        fg_pitching = pd.read_csv('data/fg_pitching.csv')
    except:
        print("Data files not found. Run data_collection.py first.")
        return

    print("=== MLB Win Rate Predictor & Betting Analyzer ===")
    print("Example Teams: NYY, LAD, BAL, SDP, HOU, ATL, CHC, BOS...")
    
    while True:
        print("\n-------------------------")
        home_team = input("Enter Home Team (or 'q' to quit): ").strip().upper()
        if home_team == 'Q':
            break
            
        away_team = input("Enter Away Team: ").strip().upper()
        
        try:
            home_odds = float(input("Enter Home Team Decimal Odds (e.g. 1.85): "))
            away_odds = float(input("Enter Away Team Decimal Odds (e.g. 2.10): "))
        except ValueError:
            print("Invalid odds input. Must be a number.")
            continue
            
        # Get latest stats
        home_bat = get_latest_stats(home_team, "batting", fg_batting, "Home_Bat_")
        home_pit = get_latest_stats(home_team, "pitching", fg_pitching, "Home_Pit_")
        away_bat = get_latest_stats(away_team, "batting", fg_batting, "Away_Bat_")
        away_pit = get_latest_stats(away_team, "pitching", fg_pitching, "Away_Pit_")
        
        # Construct feature vector
        # Prefix the raw data keys to match what the model expects
        feature_dict = {}
        for col in feature_cols:
            if col.startswith('Home_Bat_'):
                raw_col = col.replace('Home_Bat_', '')
                feature_dict[col] = home_bat.get(raw_col, 0)
            elif col.startswith('Home_Pit_'):
                raw_col = col.replace('Home_Pit_', '')
                feature_dict[col] = home_pit.get(raw_col, 0)
            elif col.startswith('Away_Bat_'):
                raw_col = col.replace('Away_Bat_', '')
                feature_dict[col] = away_bat.get(raw_col, 0)
            elif col.startswith('Away_Pit_'):
                raw_col = col.replace('Away_Pit_', '')
                feature_dict[col] = away_pit.get(raw_col, 0)
            else:
                feature_dict[col] = 0
                
        # Make DataFrame for prediction
        X_pred = pd.DataFrame([feature_dict])
        
        # Predict
        home_prob = model.predict_proba(X_pred)[0][1] # Probability of Home Win (class 1)
        away_prob = 1.0 - home_prob
        
        # Implied probabilities from odds
        home_implied = 1 / home_odds
        away_implied = 1 / away_odds
        
        # Calculate Expected Value
        home_ev = calculate_ev(home_prob, home_odds)
        away_ev = calculate_ev(away_prob, away_odds)
        
        print("\n=== PREDICTION RESULTS ===")
        print(f"Matchup: {away_team} @ {home_team}")
        print(f"Model Probability: {home_team} {home_prob*100:.1f}% | {away_team} {away_prob*100:.1f}%")
        print(f"Implied Odds Prob: {home_team} {home_implied*100:.1f}% | {away_team} {away_implied*100:.1f}%")
        
        print("\n=== BETTING ANALYSIS ($100 Stake) ===")
        if home_ev > 0:
            print(f"🔥 VALUE BET FOUND: Bet on {home_team} (Home)")
            print(f"   Expected Value (EV): +${home_ev:.2f}")
        else:
            print(f"❌ {home_team} (Home) is a negative EV bet (${home_ev:.2f})")
            
        if away_ev > 0:
            print(f"🔥 VALUE BET FOUND: Bet on {away_team} (Away)")
            print(f"   Expected Value (EV): +${away_ev:.2f}")
        else:
            print(f"❌ {away_team} (Away) is a negative EV bet (${away_ev:.2f})")

if __name__ == "__main__":
    main()
