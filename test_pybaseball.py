from pybaseball import schedule_and_record, team_game_logs

# Try to get schedule and record for Yankees 2023
try:
    df_nyy = schedule_and_record(2023, 'NYY')
    print("Schedule and Record columns:", df_nyy.columns)
    print(df_nyy.head())
except Exception as e:
    print("Error with schedule:", e)

# Try to get FanGraphs team game logs
# Wait, team_game_logs requires a team ID. Let's see if there's an easier way or if it's not present.
# pybaseball might not have team_game_logs, I will just print the module dir
import pybaseball
print("Pybaseball functions:", [f for f in dir(pybaseball) if 'team' in f])

