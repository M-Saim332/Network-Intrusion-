from pathlib import Path
from typing import Any

import altair as alt
import joblib
import numpy as np
import pandas as pd
import streamlit as st


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Network Threat Detector",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# 2. CUSTOM STYLING
# =========================================================

st.markdown(
    """
    <style>
        .stApp {
            background-color: #0b1120;
        }

        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            padding-left: 2rem;
            padding-right: 2rem;
            max-width: 100%;
        }

        [data-testid="stSidebar"] {
            background-color: #111827;
            border-right: 1px solid #263244;
        }

        [data-testid="stMetric"] {
            background-color: #151f30;
            border: 1px solid #29374b;
            padding: 16px 18px;
            border-radius: 12px;
        }

        [data-testid="stMetricLabel"] {
            color: #94a3b8;
            font-size: 0.88rem;
        }

        [data-testid="stMetricValue"] {
            color: #f8fafc;
            font-size: 1.55rem !important;
            white-space: normal !important;
            overflow-wrap: break-word;
        }

        .hero {
            background: linear-gradient(120deg, #172554, #10243b);
            border: 1px solid #29476a;
            padding: 22px 26px;
            border-radius: 14px;
            margin-bottom: 20px;
        }

        .hero h1 {
            color: #f8fafc;
            margin: 0 0 6px 0;
            font-size: 1.75rem;
        }

        .hero p {
            color: #c1d2e5;
            margin: 0;
            font-size: 0.96rem;
        }

        .section-heading {
            color: #e2e8f0;
            font-size: 1.18rem;
            font-weight: 600;
            margin-top: 8px;
            margin-bottom: 10px;
        }

        div.stButton > button[kind="primary"] {
            background-color: #2563eb;
            border: none;
            border-radius: 8px;
            font-weight: 600;
            min-height: 44px;
        }

        div.stButton > button[kind="primary"]:hover {
            background-color: #1d4ed8;
        }

        div[data-testid="stFileUploader"] {
            background-color: #111c2e;
            border: 1px dashed #3b526f;
            border-radius: 12px;
            padding: 12px;
        }

        hr {
            border-color: #263244;
            margin: 1.25rem 0;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# 3. MODEL PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "random_forest_nids.joblib"
THRESHOLD_PATH = BASE_DIR / "models" / "decision_threshold.joblib"


# =========================================================
# 4. LOAD MODEL AND THRESHOLD
# =========================================================

@st.cache_resource(show_spinner="Loading Random Forest model...")
def load_artifacts():
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Random Forest model file was not found.")

    model = joblib.load(MODEL_PATH)

    if not hasattr(model, "predict_proba"):
        raise ValueError("The saved model does not support probability prediction.")

    if not hasattr(model, "feature_names_in_"):
        raise ValueError("Expected feature names are missing from the model.")

    expected_features = list(model.feature_names_in_)

    if len(expected_features) != 42:
        raise ValueError(
            f"Expected 42 features, but the model contains {len(expected_features)}."
        )

    threshold = 0.55

    if THRESHOLD_PATH.exists():
        loaded_threshold = joblib.load(THRESHOLD_PATH)
        if isinstance(loaded_threshold, dict):
            threshold = float(
                loaded_threshold.get("threshold", next(iter(loaded_threshold.values())))
            )
        else:
            threshold = float(loaded_threshold)

    if not 0 < threshold < 1:
        raise ValueError("The saved decision threshold is invalid.")

    return model, expected_features, round(threshold, 4)


pipeline: Any | None = None
expected_features: list[str] = []
tuned_threshold = 0.55

try:
    pipeline, expected_features, tuned_threshold = load_artifacts()
    model_loaded = True
    load_error = None
except Exception as exc:
    model_loaded = False
    load_error = str(exc)


# =========================================================
# 5. THRESHOLD STATE
# =========================================================

if "threshold" not in st.session_state:
    st.session_state["threshold"] = float(tuned_threshold)


def reset_threshold():
    st.session_state["threshold"] = float(tuned_threshold)


# =========================================================
# 6. SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown("## 🛡️ NIDS")
    st.caption("Network Threat Detection Platform")

    st.divider()

    st.markdown("### Model Status")
    if model_loaded:
        st.success("Model Online")
    else:
        st.error("Model Offline")

    st.markdown(
        """
        **Algorithm:** Random Forest  
        **Dataset:** UNSW-NB15  
        **Input Features:** 42
        """
    )

    st.divider()

    st.markdown("### Detection Settings")
    threshold = st.slider(
        "Attack Probability Threshold",
        min_value=0.05,
        max_value=0.95,
        step=0.01,
        key="threshold",
        help="A network flow is classified as malicious when its attack probability reaches this threshold.",
    )

    st.button(
        "↺ Reset to CV-Tuned Threshold",
        on_click=reset_threshold,
        use_container_width=True,
    )

    st.caption(f"Active threshold: **{threshold:.2f}** (CV-tuned: {tuned_threshold:.2f})")

    st.divider()

    st.markdown("### About")
    st.caption(
        "Analyzes uploaded network-flow records using a trained Random Forest pipeline."
    )
    st.caption("Built with Python, Scikit-learn, and Streamlit.")


# =========================================================
# 7. MAIN HEADER
# =========================================================

st.markdown(
    """
    <div class="hero">
        <h1>🛡️ Network Threat Detector</h1>
        <p>
            Machine learning-based analysis of network traffic
            to identify normal and potentially malicious activity.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# 8. MODEL STATUS CHECK
# =========================================================

if not model_loaded or pipeline is None:
    st.error("Unable to initialize the detection system.")
    with st.expander("Technical details"):
        st.code(load_error or "Model is not available.")
    st.info(
        "Verify that the model artifacts exist in the project's "
        "models folder and are available in the deployed environment."
    )
    st.stop()


# =========================================================
# 9. MODEL INFORMATION
# =========================================================

info1, info2, info3 = st.columns([1.4, 1, 1])

with info1:
    st.metric("Detection Algorithm", "Random Forest")

with info2:
    st.metric("Input Features", "42")

with info3:
    st.metric("Selected Threshold", f"{threshold:.2f}")

st.divider()


# =========================================================
# 10. CSV UPLOAD
# =========================================================

st.markdown(
    '<div class="section-heading">1. Upload Network Traffic Data</div>',
    unsafe_allow_html=True,
)

st.write(
    "Upload a CSV file containing network-flow records "
    "with the same features used during model training (max 25 MB)."
)

uploaded_file = st.file_uploader(
    "Choose a network traffic CSV file",
    type=["csv"],
    help="Expected input: UNSW-NB15-compatible network-flow features (up to 25 MB).",
)

if uploaded_file is None:
    st.info("Upload a CSV file (up to 25 MB) to start network traffic analysis.")
    st.stop()


# =========================================================
# 11. INPUT VALIDATION
# =========================================================

MAX_FILE_SIZE = 25 * 1024 * 1024  # 25 MB

if uploaded_file.size > MAX_FILE_SIZE:
    st.error("File is too large. Maximum allowed size is 25 MB.")
    st.stop()

try:
    raw_df = pd.read_csv(uploaded_file, low_memory=False)
except Exception:
    st.error("Unable to read this CSV file. Please check its format.")
    st.stop()

if raw_df.empty:
    st.error("The uploaded CSV file contains no records.")
    st.stop()

if raw_df.columns.duplicated().any():
    st.error("The CSV contains duplicate column names.")
    st.stop()

metadata_columns = ["id", "label", "attack_cat"]
removed_columns = [col for col in metadata_columns if col in raw_df.columns]
feature_df = raw_df.drop(columns=removed_columns)

missing_features = [col for col in expected_features if col not in feature_df.columns]
extra_features = [col for col in feature_df.columns if col not in expected_features]

if missing_features:
    st.error(f"Missing {len(missing_features)} required model features.")
    with st.expander("View missing features"):
        st.write(missing_features)
    st.stop()

if extra_features:
    st.error(f"Found {len(extra_features)} unexpected columns.")
    with st.expander("View unexpected columns"):
        st.write(extra_features)
    st.info(
        "Please upload a CSV containing only the expected model "
        "features and supported metadata columns."
    )
    st.stop()

feature_df = feature_df[expected_features]

numeric_df = feature_df.select_dtypes(include=np.number)
if np.isinf(numeric_df.to_numpy()).any():
    st.error(
        "The uploaded data contains infinite numerical values. "
        "Please clean the data before uploading."
    )
    st.stop()


# =========================================================
# 12. DATA PREVIEW
# =========================================================

st.success(
    f"CSV validated successfully — {len(feature_df):,} records "
    f"and {len(expected_features)} expected features."
)

if removed_columns:
    st.caption(f"Metadata columns removed: {', '.join(removed_columns)}")

missing_value_count = int(feature_df.isna().sum().sum())
if missing_value_count > 0:
    st.warning(
        f"The dataset contains {missing_value_count:,} missing values. "
        "Prediction will depend on the saved pipeline's preprocessing."
    )

with st.expander("Preview Uploaded Dataset", expanded=False):
    st.dataframe(feature_df.head(10), use_container_width=True, hide_index=True)

st.divider()


# =========================================================
# 13. RUN DETECTION
# =========================================================

st.markdown(
    '<div class="section-heading">2. Network Threat Analysis</div>',
    unsafe_allow_html=True,
)

st.write("Run the Random Forest model to classify each network flow.")

analyze_button = st.button(
    "🚀 Analyze Network Traffic",
    type="primary",
    use_container_width=True,
)

if analyze_button:
    if pipeline is None:
        st.error("The detection model is unavailable.")
        st.stop()

    with st.spinner("Analyzing network traffic..."):
        try:
            probabilities_all = pipeline.predict_proba(feature_df)
            classes = list(pipeline.classes_)

            if 1 not in classes:
                raise ValueError(
                    "The model does not contain the malicious class (1)."
                )

            attack_index = classes.index(1)
            probabilities = probabilities_all[:, attack_index]
            predictions = (probabilities >= threshold).astype(int)

        except Exception as exc:
            st.error(
                "Prediction failed. Please check your uploaded data "
                "and model configuration."
            )
            with st.expander("Technical details"):
                st.code(str(exc))
            st.stop()

    # =====================================================
    # 14. CALCULATE RESULTS
    # =====================================================

    total_flows = len(predictions)
    malicious_flows = int(np.sum(predictions == 1))
    normal_flows = total_flows - malicious_flows
    threat_rate = (malicious_flows / total_flows * 100) if total_flows > 0 else 0.0
    normal_rate = (normal_flows / total_flows * 100) if total_flows > 0 else 0.0

    # =====================================================
    # 15. KPI DASHBOARD
    # =====================================================

    st.markdown("### Detection Overview")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Flows", f"{total_flows:,}")
    col2.metric("Normal Traffic", f"{normal_flows:,}", delta=f"{normal_rate:.1f}%", delta_color="off")
    col3.metric(
        "Malicious Traffic",
        f"{malicious_flows:,}",
        delta=f"{threat_rate:.1f}%",
        delta_color="inverse",
    )
    col4.metric("Threshold Applied", f"{threshold:.2f}")

    st.divider()

    # =====================================================
    # 16. PREPARE RESULTS
    # =====================================================

    results_df = feature_df.copy()
    results_df.insert(
        0,
        "Status",
        np.where(predictions == 1, "Malicious", "Normal"),
    )
    results_df.insert(
        1,
        "Attack_Probability",
        np.round(probabilities, 4),
    )

    # =====================================================
    # 17. RESULTS TABS
    # =====================================================

    tab_summary, tab_threats, tab_all = st.tabs(
        [
            "📊 Visual Analytics",
            "🚨 Detected Threats",
            "📋 All Predictions",
        ]
    )

    with tab_summary:
        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            st.markdown("#### Traffic Classification Breakdown")
            summary_df = pd.DataFrame(
                {
                    "Traffic Type": ["Normal", "Malicious"],
                    "Flows": [normal_flows, malicious_flows],
                    "Share": [f"{normal_rate:.1f}%", f"{threat_rate:.1f}%"],
                }
            )

            # Static Altair bar chart (no scroll-wheel zoom hijack)
            bars = (
                alt.Chart(summary_df)
                .mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8, size=75)
                .encode(
                    x=alt.X(
                        "Traffic Type:N",
                        axis=alt.Axis(labelAngle=0, title=None, labelFontSize=13),
                    ),
                    y=alt.Y(
                        "Flows:Q",
                        axis=alt.Axis(title="Number of Network Flows", gridColor="#263244"),
                    ),
                    color=alt.Color(
                        "Traffic Type:N",
                        scale=alt.Scale(
                            domain=["Normal", "Malicious"],
                            range=["#10b981", "#ef4444"],
                        ),
                        legend=None,
                    ),
                    tooltip=[
                        alt.Tooltip("Traffic Type:N", title="Class"),
                        alt.Tooltip("Flows:Q", title="Flow Count", format=","),
                        alt.Tooltip("Share:N", title="Percentage"),
                    ],
                )
            )

            labels = bars.mark_text(
                align="center",
                baseline="bottom",
                dy=-6,
                color="#f1f5f9",
                fontSize=13,
                fontWeight="bold",
            ).encode(text=alt.Text("Flows:Q", format=","))

            bar_chart = (
                (bars + labels)
                .properties(height=340)
                .configure_view(strokeWidth=0)
                .configure(background="#111827")
                .configure_axis(labelColor="#cbd5e1", titleColor="#94a3b8")
            )

            st.altair_chart(bar_chart, use_container_width=True)

        with chart_col2:
            st.markdown("#### Attack Probability Distribution")
            prob_df = pd.DataFrame({"Attack Probability": probabilities})

            hist = (
                alt.Chart(prob_df)
                .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color="#3b82f6")
                .encode(
                    x=alt.X(
                        "Attack Probability:Q",
                        bin=alt.Bin(maxbins=20, extent=[0, 1]),
                        title="Predicted Attack Probability",
                    ),
                    y=alt.Y(
                        "count():Q",
                        title="Number of Flows",
                        axis=alt.Axis(gridColor="#263244"),
                    ),
                    tooltip=[
                        alt.Tooltip("Attack Probability:Q", bin=True, title="Probability Range"),
                        alt.Tooltip("count():Q", title="Flows", format=","),
                    ],
                )
            )

            rule = (
                alt.Chart(pd.DataFrame({"threshold": [threshold]}))
                .mark_rule(color="#f59e0b", strokeDash=[6, 4], size=2)
                .encode(x="threshold:Q")
            )

            prob_chart = (
                (hist + rule)
                .properties(height=340)
                .configure_view(strokeWidth=0)
                .configure(background="#111827")
                .configure_axis(labelColor="#cbd5e1", titleColor="#94a3b8")
            )

            st.altair_chart(prob_chart, use_container_width=True)

        st.caption(
            "Amber dashed line marks the active decision threshold "
            f"({threshold:.2f}). Hover over bars for exact counts."
        )

    with tab_threats:
        st.markdown("### Flagged Network Traffic")
        threats_df = results_df[results_df["Status"] == "Malicious"]

        if threats_df.empty:
            st.success(
                "No malicious traffic was detected at the selected threshold."
            )
        else:
            st.warning(
                f"{len(threats_df):,} network flows were classified as malicious."
            )
            st.dataframe(threats_df, use_container_width=True, hide_index=True)

    with tab_all:
        st.markdown("### Complete Detection Results")
        st.caption("Classification and attack probability for every uploaded flow.")
        st.dataframe(results_df, use_container_width=True, hide_index=True)

    # =====================================================
    # 18. DOWNLOAD REPORT
    # =====================================================

    st.divider()
    st.markdown("### Export Detection Report")

    csv_report = results_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Detection Report (CSV)",
        data=csv_report,
        file_name="network_threat_detection_report.csv",
        mime="text/csv",
        use_container_width=True,
    )


# =========================================================
# 19. FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#8292a8; font-size:0.85rem;">
        Network Threat Detector · Machine Learning Project · UNSW-NB15
        <br>
        Predictions are model-based classifications,
        not confirmed security incidents.
    </div>
    """,
    unsafe_allow_html=True,
)