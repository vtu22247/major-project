import streamlit as st
import pandas as pd
import numpy as np
import joblib
from src.features import URLFeatureExtractor
from src.brand_detector import BrandDetector
from src.explainer import URLExplainer
from src.maintenance import is_maintenance_mode, get_maintenance_status
import warnings
import json
from pathlib import Path
warnings.filterwarnings('ignore')

# Page config
st.set_page_config(
    page_title="PhishGuard AI - Phishing Detection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for beautiful UI
st.markdown("""
<style>
    /* Main background gradient */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Card styling */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Custom container */
    .custom-container {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        margin: 1rem 0;
    }
    
    /* Header styling */
    h1 {
        color: white !important;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        font-weight: 700 !important;
    }
    
    h2, h3 {
        color: #667eea !important;
    }
    
    /* Button styling */
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        transition: all 0.3s;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
    }
    
    /* Input box styling */
    .stTextInput>div>div>input {
        border-radius: 25px;
        border: 2px solid #667eea;
        padding: 0.75rem 1.5rem;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
    
    [data-testid="stSidebar"] * {
        color: white !important;
    }
    
    /* Metric styling */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #667eea;
    }
    
    /* Alert boxes */
    .stAlert {
        border-radius: 15px;
    }
    
    /* Maintenance banner */
    .maintenance-banner {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        margin: 2rem 0;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
    }
</style>
""", unsafe_allow_html=True)

def show_maintenance_page():
    """Display maintenance mode page"""
    status = get_maintenance_status()
    
    st.markdown("""
    <div class="maintenance-banner">
        <h1 style="color: white !important;">🔧 System Maintenance in Progress</h1>
        <p style="font-size: 1.2rem; margin-top: 1rem;">We're updating our AI model with fresh data to keep you protected</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info(f"**Started:** {status.get('started_at', 'N/A')}")
    
    with col2:
        st.info(f"**Estimated Time:** {status.get('estimated_completion', 'Soon')}")
    
    with col3:
        st.info(f"**Reason:** {status.get('reason', 'Maintenance')}")
    
    st.markdown("""
    <div style="text-align: center; margin-top: 3rem; color: white;">
        <h2 style="color: white !important;">What's Happening?</h2>
        <div style="display: flex; justify-content: space-around; margin-top: 2rem;">
            <div>
                <h3 style="color: white !important;">📥 Downloading</h3>
                <p>Fresh phishing URLs from<br>multiple threat feeds</p>
            </div>
            <div>
                <h3 style="color: white !important;">🤖 Training</h3>
                <p>Updating AI model with<br>latest patterns</p>
            </div>
            <div>
                <h3 style="color: white !important;">✅ Testing</h3>
                <p>Validating model<br>accuracy</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.info("💡 **Tip:** Our system automatically retrains every Monday at 2:00 AM to stay ahead of new threats!")
    
    if st.button("🔄 Refresh Status"):
        st.rerun()

def show_main_app():
    """Display main application"""
    
    # Load model and components
    @st.cache_resource
    def load_components():
        try:
            model = joblib.load('models/xgboost_model.pkl')
            feature_names = joblib.load('models/feature_names.pkl')
            brand_detector = BrandDetector()
            explainer = URLExplainer(model, feature_names)
            return model, feature_names, brand_detector, explainer
        except FileNotFoundError:
            st.error("⚠️ Model not found. Please run `python scripts/train_model.py` first.")
            st.stop()
    
    model, feature_names, brand_detector, explainer = load_components()
    
    # Load training stats if available
    training_history = Path('data/training_history.json')
    metadata_file = Path('data/raw/metadata.json')
    
    # Header
    st.markdown("""
    <div style="text-align: center; padding: 2rem 0;">
        <h1 style="font-size: 3.5rem; margin-bottom: 0;">🛡️ PhishGuard AI</h1>
        <p style="color: white; font-size: 1.3rem; margin-top: 0.5rem;">
            Advanced Phishing Detection with Explainable AI
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 📊 System Stats")
        
        if metadata_file.exists():
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
                st.metric("Training Dataset", f"{metadata.get('total_urls', 0):,} URLs")
                st.metric("Last Updated", metadata.get('download_date', 'N/A')[:10])
        
        if training_history.exists():
            with open(training_history, 'r') as f:
                history = json.load(f)
                st.metric("Retraining Sessions", len(history))
        
        st.markdown("---")
        st.markdown("### ℹ️ About")
        st.markdown("""
        **PhishGuard AI** uses machine learning to detect phishing URLs and brand impersonation.
        
        **Features:**
        - 🎯 ML-based risk scoring
        - 🏢 Brand lookalike detection
        - 🧠 Explainable predictions
        - 📚 Educational insights
        - 🔄 Weekly auto-retraining
        """)
        
        st.markdown("---")
        st.markdown("### 🎓 How to Use")
        st.markdown("""
        1. Enter a URL in the input box
        2. Click '🔍 Analyze URL'
        3. Review the risk score
        4. Check for brand warnings
        5. Learn from AI explanations
        """)
        
        st.markdown("---")
        st.markdown("### 🔒 Privacy")
        st.info("URLs are analyzed locally and not stored on our servers.")
    
    # Main content
    st.markdown("<div class='custom-container'>", unsafe_allow_html=True)
    
    # URL input
    url_input = st.text_input(
        "",
        placeholder="🔗 Enter a URL to analyze (e.g., https://example.com)",
        help="Paste any URL you want to check for phishing or malware",
        label_visibility="collapsed"
    )
    
    col1, col2, col3 = st.columns([1, 1, 3])
    with col1:
        analyze_button = st.button("🔍 Analyze URL", type="primary", use_container_width=True)
    with col2:
        if st.button("🧪 Try Example", use_container_width=True):
            url_input = "http://paypal-secure-login.suspicious-domain.tk"
            st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Analysis section
    if analyze_button and url_input:
        with st.spinner("🔍 Analyzing URL..."):
            # Extract features
            extractor = URLFeatureExtractor()
            features = extractor.extract_single(url_input)
            
            # Predict
            X = pd.DataFrame([features])[feature_names]
            risk_prob = model.predict_proba(X)[0][1]
            risk_label = "MALICIOUS" if risk_prob > 0.5 else "SAFE"
            
            # Brand check
            brand_result = brand_detector.check_url(url_input)
            
            # Get explanation
            explanation = explainer.explain(url_input, features, risk_prob)
            
            st.markdown("<div class='custom-container'>", unsafe_allow_html=True)
            
            # Display results
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Risk score with gradient
                if risk_prob > 0.7:
                    st.error(f"### ⚠️ HIGH RISK - {risk_label}")
                    st.markdown(f"<h1 style='color: #e74c3c; font-size: 4rem;'>{risk_prob*100:.1f}%</h1>", unsafe_allow_html=True)
                elif risk_prob > 0.3:
                    st.warning(f"### ⚡ MEDIUM RISK - Suspicious")
                    st.markdown(f"<h1 style='color: #f39c12; font-size: 4rem;'>{risk_prob*100:.1f}%</h1>", unsafe_allow_html=True)
                else:
                    st.success(f"### ✅ LOW RISK - {risk_label}")
                    st.markdown(f"<h1 style='color: #27ae60; font-size: 4rem;'>{risk_prob*100:.1f}%</h1>", unsafe_allow_html=True)
                
                # Brand warning
                if brand_result['is_suspicious']:
                    st.error("🚨 **Brand Impersonation Detected!**")
                    st.markdown(f"**Suspected Brand:** `{brand_result['matched_brand']}`")
                    st.markdown(f"**Reason:** {brand_result['reason']}")
                    st.markdown(f"**Similarity:** {brand_result['similarity']*100:.0f}%")
                
                # Top risk factors
                st.markdown("### 🔍 Key Risk Factors")
                for i, factor in enumerate(explanation['top_factors'][:5], 1):
                    impact_color = "🔴" if factor['impact'] > 0 else "🟢"
                    st.markdown(f"{impact_color} **{i}. {factor['feature']}**: {factor['description']}")
            
            with col2:
                st.markdown("### 📊 URL Analysis")
                st.metric("URL Length", features['url_length'], delta=f"{features['url_length']-50}" if features['url_length'] > 50 else None)
                st.metric("Subdomains", features['subdomain_count'])
                st.metric("Path Depth", features['path_depth'])
                st.metric("Entropy", f"{features['entropy']:.2f}")
                st.metric("Suspicious Keywords", int(features['suspicious_keywords']))
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Educational section
            with st.expander("📚 Learn More - Phishing Indicators"):
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("""
                    #### 🎯 Suspicious Domain Names
                    - Misspellings of brands
                    - Extra characters/hyphens
                    - Unusual TLDs (.tk, .ml, .ga)
                    - IP addresses instead of domains
                    
                    #### 🔗 URL Structure Issues
                    - Very long URLs
                    - Many subdomains
                    - Random character sequences
                    - Excessive special characters
                    """)
                with col2:
                    st.markdown("""
                    #### 🏢 Brand Impersonation
                    - Lookalike domains (paypa1.com)
                    - Brand in subdomain
                    - Homoglyphs (gοοgle.com)
                    
                    #### 🔐 Technical Red Flags
                    - No HTTPS/SSL certificate
                    - Shortened URLs
                    - Redirects to unknown domains
                    """)
            
            # Technical details
            with st.expander("🔬 Technical Details (SHAP Explanation)"):
                st.markdown("### AI Model Explanation")
                st.markdown(explanation['summary'])
                
                st.markdown("### All Extracted Features")
                feature_df = pd.DataFrame([
                    {"Feature": k, "Value": v} 
                    for k, v in features.items()
                ])
                st.dataframe(feature_df, use_container_width=True, height=400)
    
    elif not url_input and analyze_button:
        st.warning("⚠️ Please enter a URL to analyze")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: white;'>
        <p><strong>⚠️ Disclaimer:</strong> This is an educational tool. Do not rely solely on automated detection for security decisions.</p>
        <p>Datasets: OpenPhish, PhishTank, URLhaus | Model: XGBoost with SHAP Explainability</p>
        <p>🔄 Auto-retrains every Monday at 2:00 AM with fresh threat data</p>
    </div>
    """, unsafe_allow_html=True)

def main():
    """Main application entry point"""
    # Check maintenance mode
    if is_maintenance_mode():
        show_maintenance_page()
    else:
        show_main_app()

if __name__ == "__main__":
    main()
