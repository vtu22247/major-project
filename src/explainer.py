import shap
import pandas as pd
import numpy as np

class URLExplainer:
    """Generate explanations for URL predictions using SHAP"""
    
    def __init__(self, model, feature_names):
        self.model = model
        self.feature_names = feature_names
        self.explainer = None
        
        # Feature descriptions for plain language
        self.feature_descriptions = {
            'url_length': 'URL length',
            'hostname_length': 'Domain name length',
            'path_length': 'Path length',
            'subdomain_count': 'Number of subdomains',
            'path_depth': 'Path depth',
            'digit_ratio': 'Proportion of digits',
            'special_char_count': 'Special characters',
            'dot_count': 'Number of dots',
            'dash_count': 'Number of dashes',
            'entropy': 'URL randomness (entropy)',
            'domain_entropy': 'Domain randomness',
            'has_ip': 'IP address instead of domain',
            'suspicious_tld': 'Suspicious top-level domain',
            'suspicious_keywords': 'Suspicious keywords',
            'is_https': 'HTTPS protocol',
            'at_count': '@ symbol count',
            'max_consecutive_digits': 'Consecutive digits',
        }
    
    def explain(self, url, features, risk_prob):
        """Generate explanation for a single URL prediction"""
        try:
            # Prepare data
            X = pd.DataFrame([features])[self.feature_names]
            
            # Create explainer if not exists
            if self.explainer is None:
                self.explainer = shap.TreeExplainer(self.model)
            
            # Get SHAP values
            shap_values = self.explainer.shap_values(X)
            
            # Get feature impacts
            if isinstance(shap_values, list):
                shap_values = shap_values[1]  # For binary classification, take positive class
            
            feature_impacts = []
            for i, feature_name in enumerate(self.feature_names):
                impact = shap_values[0][i]
                value = X.iloc[0][i]
                
                feature_impacts.append({
                    'feature': feature_name,
                    'value': value,
                    'impact': impact,
                    'description': self._get_description(feature_name, value, impact)
                })
            
            # Sort by absolute impact
            feature_impacts.sort(key=lambda x: abs(x['impact']), reverse=True)
            
            # Generate summary
            summary = self._generate_summary(feature_impacts, risk_prob)
            
            return {
                'top_factors': feature_impacts,
                'summary': summary
            }
            
        except Exception as e:
            print(f"Error generating explanation: {e}")
            return {
                'top_factors': [],
                'summary': 'Unable to generate explanation'
            }
    
    def _get_description(self, feature_name, value, impact):
        """Generate plain language description"""
        desc = self.feature_descriptions.get(feature_name, feature_name)
        
        if impact > 0:
            direction = "increases risk"
        else:
            direction = "decreases risk"
        
        # Special cases
        if feature_name == 'has_ip' and value == 1:
            return "URL uses IP address instead of domain name (suspicious)"
        elif feature_name == 'is_https' and value == 0:
            return "URL does not use HTTPS (less secure)"
        elif feature_name == 'suspicious_tld' and value == 1:
            return "URL uses a suspicious top-level domain"
        elif feature_name == 'suspicious_keywords' and value > 0:
            return f"URL contains {int(value)} suspicious keywords"
        elif 'entropy' in feature_name and value > 4:
            return f"High randomness in URL ({direction})"
        elif 'length' in feature_name and value > 100:
            return f"Unusually long {desc} ({direction})"
        else:
            return f"{desc}: {value:.2f} ({direction})"
    
    def _generate_summary(self, feature_impacts, risk_prob):
        """Generate overall summary"""
        top_3 = feature_impacts[:3]
        
        if risk_prob > 0.7:
            summary = "**High Risk Detected**\n\nTop contributing factors:\n"
        elif risk_prob > 0.3:
            summary = "**Medium Risk - Exercise Caution**\n\nKey factors:\n"
        else:
            summary = "**Low Risk - Appears Safe**\n\nProtective factors:\n"
        
        for i, factor in enumerate(top_3, 1):
            summary += f"\n{i}. {factor['description']}"
        
        return summary
