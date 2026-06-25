import requests
import json

try:
    res = requests.get("https://gamma-api.polymarket.com/events?active=true&closed=false&limit=100")
    events = res.json()
    # Check if any event has "Astros" or "Reds" or "Tigers"
    target_words = ['Astros', 'Reds', 'Tigers', 'Pirates', 'Yankees', 'Dodgers', 'MLB', 'Baseball']
    found = []
    for e in events:
        title = e.get('title', '')
        if any(w in title for w in target_words):
            found.append(title)
            
    print(f"Found {len(found)} events matching keywords:")
    for f in found:
        print(f)
        
    if len(found) == 0:
        print("Maybe we need pagination or different endpoint?")
        
except Exception as e:
    print("Error:", e)
