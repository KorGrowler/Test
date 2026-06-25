"""
무료 MLB 2024 배당률 데이터를 retrosheet.org / sports-reference에서 수집
또는 직접 알려진 무료 소스를 사용

대안: sports-reference에 Vegas Line(배당) 데이터가 있음
또는 baseball-reference의 Team Standings 데이터를 활용한
Elo 기반 implied odds 추정

현실적인 대안: 
- 과거 배당 데이터로 OddsPortal에서 수동 다운로드 가능한 포맷 확인
- 또는 모델 정확도 + 가상 배당률로 전략별 ROI 시뮬레이션
"""
import requests
import sys
sys.stdout.reconfigure(encoding='utf-8')

# Try a free oddsportal data source or known free MLB odds dataset
# Let's check if Retrospective data from sports-reference has vegas lines
# baseball-reference doesn't directly provide betting odds but 
# The action network and historical sports books data sometimes available as CSV

# Check the Princeton Historical Odds DB
print("Checking sports-reference for 2024 Vegas lines...")
res = requests.get(
    "https://www.sports-reference.com/cbb/seasons/men/",
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=5
)
print(f"Status: {res.status_code}")

# Alternative: use Stattleship or the free retrosheet.org
# Let's check what oddsportal actually has in their public interface
print("\nChecking public OddsPortal pages...")
res2 = requests.get(
    "https://www.oddsportal.com/baseball/usa/mlb-2024/results/",
    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    timeout=10
)
print(f"OddsPortal Status: {res2.status_code}, Content-Length: {len(res2.text)}")
if res2.status_code == 200:
    # Look for any game data
    content = res2.text
    if 'Tigers' in content or 'Astros' in content or 'Dodgers' in content:
        print("Game data found in OddsPortal page!")
    else:
        print("No game data visible (likely JavaScript rendered)")
