import requests
import pybaseball
from pybaseball import team_batting

# Monkey-patch requests to add User-Agent
original_get = requests.get
def patched_get(url, *args, **kwargs):
    headers = kwargs.get('headers', {})
    headers['User-Agent'] = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    kwargs['headers'] = headers
    return original_get(url, *args, **kwargs)

original_post = requests.post
def patched_post(url, *args, **kwargs):
    headers = kwargs.get('headers', {})
    headers['User-Agent'] = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    kwargs['headers'] = headers
    return original_post(url, *args, **kwargs)

requests.get = patched_get
requests.post = patched_post

original_session_request = requests.Session.request
def patched_session_request(self, method, url, **kwargs):
    headers = kwargs.get('headers', {})
    headers['User-Agent'] = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    kwargs['headers'] = headers
    return original_session_request(self, method, url, **kwargs)

requests.Session.request = patched_session_request

print("Trying to fetch FanGraphs stats with mocked User-Agent...")
try:
    df = team_batting(2023, 2023)
    print("Success! Columns:", df.columns[:5])
except Exception as e:
    print("Failed:", e)
