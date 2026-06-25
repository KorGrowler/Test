import requests

res = requests.get("https://gamma-api.polymarket.com/events?tag_slug=mlb")
events = res.json()
print(f"Found {len(events)} events with tag mlb")
for e in events[:10]:
    print(e.get('title'))
