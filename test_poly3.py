import requests
import sys
sys.stdout.reconfigure(encoding='utf-8')

API_KEY = "6a58bbe5e6a31fbfff2bc12199d2a3b6"

print("Fetching MLB odds from The Odds API...")
res = requests.get(
    "https://api.the-odds-api.com/v4/sports/baseball_mlb/odds",
    params={
        "apiKey": API_KEY,
        "regions": "us",
        "markets": "h2h",
        "oddsFormat": "decimal"
    }
)

print(f"Status: {res.status_code}")
if res.status_code == 200:
    games = res.json()
    print(f"Found {len(games)} games with odds!")
    for g in games[:3]:
        home = g['home_team']
        away = g['away_team']
        commence = g['commence_time']
        print(f"\n  {away} @ {home} ({commence})")
        for bm in g.get('bookmakers', [])[:2]:
            bname = bm['key']
            for mkt in bm['markets']:
                if mkt['key'] == 'h2h':
                    for o in mkt['outcomes']:
                        print(f"    [{bname}] {o['name']}: {o['price']}")
else:
    print(f"Error: {res.text}")

# Check remaining requests
print(f"\nRequests remaining: {res.headers.get('x-requests-remaining')}")
