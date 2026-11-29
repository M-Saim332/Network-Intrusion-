
import streamlit as st

st.set_page_config(
    page_title="Network Intrusion Detection System",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ Network Intrusion Detection System")

st.write(
    "A Machine Learning-based system for detecting "
    "normal and malicious network traffic."
)

st.info("Streamlit application setup is in progress.")

st.subheader("Model Information")
st.write("Selected Model: Random Forest")
st.write("Decision Threshold: 0.55")
