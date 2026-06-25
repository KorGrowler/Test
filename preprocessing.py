import pandas as pd
import numpy as np

def prepare_games(games_df):
    # Filter to only Home games so we don't have duplicate games
    # 'Home_Away' is usually 'Home' or 'Away', or '@' for away, empty for home in Baseball Reference
    if 'Home_Away' in games_df.columns:
        # Depending on pybaseball format, '@' means away, empty or 'Home' means home
        home_games = games_df[games_df['Home_Away'] != '@'].copy()
    else:
        # Fallback if column names are different
        home_games = games_df.copy()
        
    # Standardize win/loss target
    # 'W/L' contains 'W' or 'L'
    # Handle possible walk-offs like 'W-wo'
    if 'W/L' in home_games.columns:
        home_games['Home_Win'] = home_games['W/L'].apply(lambda x: 1 if str(x).startswith('W') else 0)
    
    # Identify Away team (the 'Opp' column)
    home_games['Away_Team'] = home_games['Opp']
    home_games['Home_Team'] = home_games['Tm']
    
    # We only need a subset of columns for modeling
    cols = ['Date', 'Season', 'Home_Team', 'Away_Team', 'Home_Win']
    available_cols = [c for c in cols if c in home_games.columns]
    
    return home_games[available_cols]

def merge_fangraphs_stats(games_df, fg_batting, fg_pitching):
    # Merge FanGraphs stats using Season - 1 to predict current season games
    games_df['Prev_Season'] = games_df['Season'] - 1
    
    # Standardize team names if needed (FanGraphs vs Baseball Reference)
    # FanGraphs team abbreviations in the downloaded CSV are usually under 'Team'
    
    # Merge Home Team Batting
    merged = pd.merge(
        games_df, fg_batting.add_prefix('Home_Bat_'), 
        left_on=['Home_Team', 'Prev_Season'], 
        right_on=['Home_Bat_Team', 'Home_Bat_Season'],
        how='left'
    )
    
    # Merge Home Team Pitching
    merged = pd.merge(
        merged, fg_pitching.add_prefix('Home_Pit_'), 
        left_on=['Home_Team', 'Prev_Season'], 
        right_on=['Home_Pit_Team', 'Home_Pit_Season'],
        how='left'
    )
    
    # Merge Away Team Batting
    merged = pd.merge(
        merged, fg_batting.add_prefix('Away_Bat_'), 
        left_on=['Away_Team', 'Prev_Season'], 
        right_on=['Away_Bat_Team', 'Away_Bat_Season'],
        how='left'
    )
    
    # Merge Away Team Pitching
    merged = pd.merge(
        merged, fg_pitching.add_prefix('Away_Pit_'), 
        left_on=['Away_Team', 'Prev_Season'], 
        right_on=['Away_Pit_Team', 'Away_Pit_Season'],
        how='left'
    )
    
    return merged

def main():
    print("Loading raw data...")
    try:
        games = pd.read_csv('data/games.csv')
        fg_batting = pd.read_csv('data/fg_batting.csv')
        fg_pitching = pd.read_csv('data/fg_pitching.csv')
    except FileNotFoundError:
        print("Raw data not found. Please run data_collection.py first.")
        return

    print("Processing games...")
    games_clean = prepare_games(games)
    
    print("Merging FanGraphs features...")
    final_df = merge_fangraphs_stats(games_clean, fg_batting, fg_pitching)
    
    # Drop rows with NaN (which happens for the first season if Prev_Season stats aren't available)
    final_df = final_df.dropna(subset=['Home_Bat_WAR', 'Away_Bat_WAR'])
    
    # Keep essential numeric features for ML model
    # We'll use WAR, wRC+, ERA, FIP as core features
    core_features = [
        'Home_Bat_wRC+', 'Home_Bat_WAR', 'Home_Pit_ERA', 'Home_Pit_FIP', 'Home_Pit_WAR',
        'Away_Bat_wRC+', 'Away_Bat_WAR', 'Away_Pit_ERA', 'Away_Pit_FIP', 'Away_Pit_WAR'
    ]
    
    # Make sure features exist in columns
    available_features = [c for c in core_features if c in final_df.columns]
    
    # Save the processed dataset
    out_cols = ['Date', 'Season', 'Home_Team', 'Away_Team', 'Home_Win'] + available_features
    final_df[out_cols].to_csv('data/processed_data.csv', index=False)
    print("Saved processed data to data/processed_data.csv")
    print(f"Total valid games for training: {len(final_df)}")

if __name__ == "__main__":
    main()
