import joblib  # or pickle, depending on how you saved your model
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Network Intrusion Detection System",
    page_icon="🛡️",
    layout="wide",
)

st.title("🛡️ Network Intrusion Detection System")
st.write(
    "A Machine Learning-based system for detecting "
    "normal and malicious network traffic."
)

# Sidebar for Model Configuration
with st.sidebar:
    st.header("Model Configuration")
    st.write("**Selected Model:** Random Forest")
    threshold = st.slider("Decision Threshold", 0.0, 1.0, 0.55, 0.05)


# Load your trained model (cached so it doesn't reload on every click)
@st.cache_resource
def load_model():
    # Update 'model.pkl' to match the exact filename in your GitHub repo
    return joblib.load("model.pkl")


try:
    model = load_model()
    st.success("Random Forest model loaded and ready.")
except Exception as e:
    st.warning(
        f"Model file not found yet ({e}). Upload your `.pkl` or `.joblib` file to GitHub."
    )
    model = None

st.divider()

# Main Interface: Upload Network Traffic Data
st.subheader("Analyze Network Traffic")
uploaded_file = st.file_uploader("Upload network logs (CSV)", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.write("**Data Preview:**", df.head())

    if st.button("Run Intrusion Detection", type="primary") and model is not None:
        # Ensure df columns match the exact features your model was trained on
        probabilities = model.predict_proba(df)[:, 1]
        predictions = (probabilities >= threshold).astype(int)

        df["Threat_Probability"] = probabilities
        df["Prediction"] = [
            "🚨 Malicious" if p == 1 else "✅ Normal" for p in predictions
        ]

        # Display summary metrics
        malicious_count = int(predictions.sum())
        col1, col2 = st.columns(2)
        col1.metric("Total Packets Analyzed", len(df))
        col2.metric("Threats Detected", malicious_count)

        st.dataframe(df)