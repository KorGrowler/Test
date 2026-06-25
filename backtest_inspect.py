"""
백테스팅 계획:
1. 과거 Historical odds는 sports-reference.com 또는 별도 CSV 필요
2. 우선 우리가 가진 games.csv (2022-2024 결과)를 사용하여
   - 학습 데이터: 2022-2023 시즌
   - 테스트 데이터: 2024 시즌
   모델 정확도를 측정
3. 배당률은 The Odds API historical (유료) 또는 외부 CSV 이용

아래 스크립트는 먼저 1-2를 실행합니다.
"""
import pandas as pd
import numpy as np
import joblib
import os

# Load processed data
try:
    df = pd.read_csv('data/processed_data.csv')
    print(f"Loaded processed_data.csv: {df.shape}")
    print(df.columns.tolist())
    print(df.head(3))
except Exception as e:
    print(f"Error loading data: {e}")

try:
    model = joblib.load('model.pkl')
    feature_cols = joblib.load('model_features.pkl')
    print(f"\nModel loaded OK. Features: {len(feature_cols)}")
except Exception as e:
    print(f"Error loading model: {e}")
