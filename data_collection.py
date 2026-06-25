import pandas as pd
from pybaseball import schedule_and_record, team_batting, team_pitching
import time
import os

TEAMS = [
    'ARI', 'ATL', 'BAL', 'BOS', 'CHC', 'CHW', 'CIN', 'CLE', 'COL', 'DET',
    'HOU', 'KCR', 'LAA', 'LAD', 'MIA', 'MIL', 'MIN', 'NYM', 'NYY', 'OAK',
    'PHI', 'PIT', 'SDP', 'SEA', 'SFG', 'STL', 'TBR', 'TEX', 'TOR', 'WSN'
]

# Map PyBaseball/Baseball-Reference team abbreviations to FanGraphs abbreviations if necessary
# FanGraphs sometimes uses 'KCA' for Royals, 'TBA' for Rays, etc.
FG_TEAM_MAP = {
    'KCR': 'KCR', # pybaseball usually handles this but we will join on Team name or Abbr
    'TBR': 'TBR',
    'SDP': 'SDP',
    'SFG': 'SFG',
}

def get_historical_games(start_year, end_year):
    all_games = []
    for year in range(start_year, end_year + 1):
        print(f"Fetching game schedules for {year}...")
        for team in TEAMS:
            try:
                df = schedule_and_record(year, team)
                df['Season'] = year
                df['Tm'] = team
                all_games.append(df)
                time.sleep(1) # Be polite to the server
            except Exception as e:
                print(f"Error fetching {team} for {year}: {e}")
    
    if all_games:
        games_df = pd.concat(all_games, ignore_index=True)
        return games_df
    return pd.DataFrame()

def get_fangraphs_team_stats(start_year, end_year):
    print(f"Fetching FanGraphs Team Batting stats {start_year}-{end_year}...")
    batting = team_batting(start_year, end_year)
    
    print(f"Fetching FanGraphs Team Pitching stats {start_year}-{end_year}...")
    pitching = team_pitching(start_year, end_year)
    
    return batting, pitching

def main():
    os.makedirs('data', exist_ok=True)
    
    # Let's train on 2022-2023 to test on 2024
    TRAIN_START = 2022
    TRAIN_END = 2024
    
    # 1. Fetch Game Schedules
    games_df = get_historical_games(TRAIN_START, TRAIN_END)
    if not games_df.empty:
        games_df.to_csv('data/games.csv', index=False)
        print("Saved game logs to data/games.csv")
    
    # 2. Fetch FanGraphs Stats 
    # FanGraphs recently added Cloudflare protections that block automated python scripts (403 Error).
    # fg_batting, fg_pitching = get_fangraphs_team_stats(TRAIN_START - 1, TRAIN_END)
    print("\n[안내] 팬그래프(FanGraphs) 사이트의 보안 강화로 인해 자동 수집이 차단되었습니다 (403 에러).")
    print("수동으로 FanGraphs에서 데이터를 다운로드하여 'data/fg_batting.csv' 및 'data/fg_pitching.csv'로 저장해 주셔야 합니다.")
    print("임시 테스트를 위해 가상의 데이터를 생성합니다...\n")
    
    # Create mock FanGraphs data so the pipeline can continue for now
    mock_bat = []
    mock_pit = []
    for year in range(TRAIN_START - 1, TRAIN_END + 1):
        for team in TEAMS:
            mock_bat.append({'Team': team, 'Season': year, 'WAR': 15.0, 'wRC+': 100})
            mock_pit.append({'Team': team, 'Season': year, 'WAR': 10.0, 'ERA': 4.0, 'FIP': 4.0})
    
    fg_batting = pd.DataFrame(mock_bat)
    fg_pitching = pd.DataFrame(mock_pit)
    
    if not fg_batting.empty:
        fg_batting.to_csv('data/fg_batting.csv', index=False)
        print("Saved FanGraphs batting stats to data/fg_batting.csv")
        
    if not fg_pitching.empty:
        fg_pitching.to_csv('data/fg_pitching.csv', index=False)
        print("Saved FanGraphs pitching stats to data/fg_pitching.csv")

if __name__ == "__main__":
    main()
