import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, roc_auc_score
import joblib

def train_and_evaluate():
    print("Loading processed data...")
    try:
        df = pd.read_csv('data/processed_data.csv')
    except FileNotFoundError:
        print("Processed data not found. Run preprocessing.py first.")
        return

    # Sort by date to ensure we don't leak future info if we use time-based splits
    df = df.sort_values(by=['Season', 'Date'])
    
    # Define features
    feature_cols = [c for c in df.columns if c.startswith('Home_') or c.startswith('Away_')]
    feature_cols.remove('Home_Team')
    feature_cols.remove('Away_Team')
    feature_cols.remove('Home_Win')
    
    X = df[feature_cols]
    y = df['Home_Win']
    
    # Simple 80/20 split based on time
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)
    
    print(f"Training on {len(X_train)} games, testing on {len(X_test)} games...")
    
    # Train XGBoost Model
    model = xgb.XGBClassifier(
        n_estimators=100,
        learning_rate=0.05,
        max_depth=4,
        eval_metric='logloss',
        random_state=42
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    
    acc = accuracy_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_prob)
    
    print("=== Evaluation Metrics ===")
    print(f"Accuracy: {acc:.4f} (Baseline: 50%)")
    print(f"ROC-AUC:  {auc:.4f}")
    
    # Save the model and feature columns list
    joblib.dump(model, 'model.pkl')
    joblib.dump(feature_cols, 'model_features.pkl')
    print("Saved model to model.pkl")

if __name__ == "__main__":
    train_and_evaluate()
