import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score, precision_recall_curve, auc
from xgboost import XGBClassifier
import joblib

class PhishingModel:
    """Train and evaluate phishing detection model"""
    
    def __init__(self):
        self.model = None
        self.feature_names = None
    
    def train(self, X, y, test_size=0.2, random_state=42):
        """Train XGBoost model"""
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        self.feature_names = X.columns.tolist()
        
        # Train model
        print("Training XGBoost model...")
        self.model = XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=random_state,
            eval_metric='logloss'
        )
        
        self.model.fit(
            X_train, y_train,
            eval_set=[(X_test, y_test)],
            verbose=False
        )
        
        # Evaluate
        print("\nEvaluating model...")
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, target_names=['Benign', 'Phishing']))
        
        roc_auc = roc_auc_score(y_test, y_pred_proba)
        print(f"\nROC-AUC Score: {roc_auc:.4f}")
        
        precision, recall, _ = precision_recall_curve(y_test, y_pred_proba)
        pr_auc = auc(recall, precision)
        print(f"PR-AUC Score: {pr_auc:.4f}")
        
        return {
            'roc_auc': roc_auc,
            'pr_auc': pr_auc,
            'X_test': X_test,
            'y_test': y_test,
            'y_pred_proba': y_pred_proba
        }
    
    def save(self, model_path='models/xgboost_model.pkl', feature_path='models/feature_names.pkl'):
        """Save trained model"""
        joblib.dump(self.model, model_path)
        joblib.dump(self.feature_names, feature_path)
        print(f"\nModel saved to {model_path}")
        print(f"Features saved to {feature_path}")
    
    def load(self, model_path='models/xgboost_model.pkl', feature_path='models/feature_names.pkl'):
        """Load trained model"""
        self.model = joblib.load(model_path)
        self.feature_names = joblib.load(feature_path)
        print(f"Model loaded from {model_path}")
