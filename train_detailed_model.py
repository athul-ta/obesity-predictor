import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import LabelEncoder
import joblib

def train_detailed_model():
    print("Loading dataset...")
    df = pd.read_csv('Obesity prediction.csv')
    
    # Feature columns based on user request and dataset availability
    # Categorical: Gender, family_history_with_overweight, FAVC, CAEC, SMOKE, SCC, CALC, MTRANS
    # Numerical: Age, Height, Weight, FCVC, NCP, CH2O, FAF, TUE
    
    # We need to map the user-friendly inputs to these columns.
    
    # 1. Encoders
    encoders = {}
    categorical_cols = ['Gender', 'family_history', 'FAVC', 'CAEC', 'SMOKE', 'SCC', 'CALC', 'MTRANS']
    
    for col in categorical_cols:
        le = LabelEncoder()
        df[col] = le.fit_transform(df[col])
        encoders[col] = le
        print(f"Encoded {col}: {le.classes_}")

    # 2. Target Encoder
    target_le = LabelEncoder()
    df['Obesity'] = target_le.fit_transform(df['Obesity'])
    encoders['Obesity'] = target_le
    print(f"Encoded Target: {target_le.classes_}")

    # 3. Define Features (X) and Target (y)
    X = df.drop(columns=['Obesity'])
    y = df['Obesity']
    
    print(f"Training shapes: X={X.shape}, y={y.shape}")

    # 4. Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # 5. Model Training
    print("Training Random Forest Model...")
    rf = RandomForestClassifier(n_estimators=100, random_state=42)
    rf.fit(X_train, y_train)

    # 6. Evaluation
    y_pred = rf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"\nModel Accuracy: {acc:.4f}")
    print(classification_report(y_test, y_pred, target_names=target_le.classes_))

    # 7. Save Assets
    assets = {
        'model': rf,
        'encoders': encoders,
        'feature_names': list(X.columns)
    }
    joblib.dump(assets, 'model_assets.pkl')
    print("Model and encoders saved to 'model_assets.pkl'")

if __name__ == "__main__":
    train_detailed_model()
