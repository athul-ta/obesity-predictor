import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import LabelEncoder

def load_and_process_data():
    # Load datasets
    df1 = pd.read_csv('Obesity prediction.csv')
    df2 = pd.read_csv('obesity_data.csv')

    print(f"Dataset 1 shape: {df1.shape}")
    print(f"Dataset 2 shape: {df2.shape}")

    # Standardize Dataset 1 (Detailed)
    # Features of interest: Age, Gender, Height, Weight, BMI (to be calculated)
    # Target: Obesity -> Need to map to broad categories
    
    # Calculate BMI for df1: Weight (kg) / Height (m)^2
    df1['BMI'] = df1['Weight'] / (df1['Height'] ** 2)
    
    # Map df1 target labels to standard categories
    # Unique values in df1['Obesity']: 
    # ['Normal_Weight', 'Overweight_Level_I', 'Overweight_Level_II', 'Obesity_Type_I', 'Insufficient_Weight', 'Obesity_Type_II', 'Obesity_Type_III']
    
    mapping_d1 = {
        'Insufficient_Weight': 'Underweight',
        'Normal_Weight': 'Normal',
        'Overweight_Level_I': 'Overweight',
        'Overweight_Level_II': 'Overweight',
        'Obesity_Type_I': 'Obesity',
        'Obesity_Type_II': 'Obesity',
        'Obesity_Type_III': 'Obesity'
    }
    df1['Target'] = df1['Obesity'].map(mapping_d1)
    
    # Select common columns
    data1 = df1[['Age', 'Gender', 'Height', 'Weight', 'BMI', 'Target']].copy()
    data1['Source'] = 'Dataset1'

    # Standardize Dataset 2 (Simple)
    # Features: Age, Gender, Height, Weight, BMI
    # Target: ObesityCategory -> Need to map
    
    # Convert Height from cm to m
    df2['Height'] = df2['Height'] / 100.0
    
    # Map df2 target labels
    # Unique values seen in preview: ['Normal weight', 'Obese', 'Overweight', 'Underweight']
    # Note: Check for any case sensitivity or slight variations
    
    mapping_d2 = {
        'Normal weight': 'Normal',
        'Obese': 'Obesity',
        'Overweight': 'Overweight',
        'Underweight': 'Underweight'
    }
    # Use .strip() just in case of whitespace
    df2['Target'] = df2['ObesityCategory'].str.strip().map(mapping_d2)
    
    # Select common columns
    data2 = df2[['Age', 'Gender', 'Height', 'Weight', 'BMI', 'Target']].copy()
    data2['Source'] = 'Dataset2'

    # Merge Datasets
    merged_df = pd.concat([data1, data2], ignore_index=True)
    
    # Drop rows where Target mapping might have failed (if any unhandled labels exist)
    merged_df.dropna(subset=['Target'], inplace=True)
    
    print(f"Merged dataset shape: {merged_df.shape}")
    print("Target distribution:\n", merged_df['Target'].value_counts())
    
    return merged_df

def train_model(df):
    # Encode Categorical Variables
    le_gender = LabelEncoder()
    df['Gender'] = le_gender.fit_transform(df['Gender'])
    
    # Encode Target
    le_target = LabelEncoder()
    df['Target_Encoded'] = le_target.fit_transform(df['Target'])
    
    # Features and Target
    X = df[['Age', 'Gender', 'Height', 'Weight', 'BMI']]
    y = df['Target_Encoded']
    
    # Split Data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train Model
    rf = RandomForestClassifier(n_estimators=100, random_state=42)
    rf.fit(X_train, y_train)
    
    # Predictions
    y_pred = rf.predict(X_test)
    
    # Evaluation
    acc = accuracy_score(y_test, y_pred)
    print(f"\nModel Accuracy: {acc:.4f}")
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=le_target.classes_))
    
    return rf, acc

if __name__ == "__main__":
    try:
        data = load_and_process_data()
        train_model(data)
    except Exception as e:
        print(f"An error occurred: {e}")
