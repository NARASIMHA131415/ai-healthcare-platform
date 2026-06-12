import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
import pickle
import os

def create_synthetic_data(n_samples=1000):
    np.random.seed(42)
    # Features: Age, BloodPressure, Sugar, Cholesterol, BMI
    X = np.random.randint(20, 80, size=(n_samples, 5))
    X[:, 1] = np.random.randint(80, 160, size=n_samples) # BP
    X[:, 2] = np.random.randint(70, 200, size=n_samples) # Sugar
    X[:, 3] = np.random.randint(150, 300, size=n_samples) # Chol
    X[:, 4] = np.random.randint(18, 40, size=n_samples) # BMI
    
    # Target for Disease: 0: Healthy, 1: Diabetes, 2: Heart Disease, 3: Kidney Disease
    y_disease = []
    for row in X:
        age, bp, sugar, chol, bmi = row
        if sugar > 150 and bmi > 30: y_disease.append(1)
        elif bp > 140 and chol > 240: y_disease.append(2)
        elif bp > 150 and sugar > 140: y_disease.append(3)
        else: y_disease.append(0)
            
    # Target for Outcome: Days of Stay
    # Factors: Age, Disease Severity, BMI
    y_stay = []
    for i in range(n_samples):
        age = X[i, 0]
        disease = y_disease[i]
        bmi = X[i, 4]
        
        base_stay = 2 if disease == 0 else (5 if disease == 1 else 10)
        age_factor = age // 20
        bmi_factor = 1 if bmi > 30 else 0
        y_stay.append(base_stay + age_factor + bmi_factor + np.random.randint(0, 3))

    return X, np.array(y_disease), np.array(y_stay)

def train_models():
    X, y_disease, y_stay = create_synthetic_data()
    os.makedirs('models', exist_ok=True)
    
    # 1. Disease Model
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X, y_disease)
    with open('models/disease_model.pkl', 'wb') as f:
        pickle.dump(clf, f)
    
    # 2. Outcome Model (Regressor)
    reg = RandomForestRegressor(n_estimators=100, random_state=42)
    reg.fit(X, y_stay)
    with open('models/outcome_model.pkl', 'wb') as f:
        pickle.dump(reg, f)
    
    print("All AI models trained and saved successfully.")

if __name__ == "__main__":
    train_models()
