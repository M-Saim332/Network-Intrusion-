# Network Threat Detector

**Machine learning–based network intrusion detection on UNSW-NB15, with a Streamlit app for batch traffic analysis.**

**Live demo:** https://network-threat-detector.streamlit.app/
**Repository:** https://github.com/M-Saim332/Network-Intrusion-

---

## Summary

This project classifies network-flow records as **normal** or **attack** using the UNSW-NB15 dataset. It covers exploratory data analysis, scikit-learn pipelines, model comparison with stratified cross-validation, hyperparameter tuning, decision-threshold selection, final evaluation on the official test set, an exploratory anomaly-detection experiment, and a deployed Streamlit app.

| | Result |
|---|---|
| Selected model | Random Forest (scikit-learn pipeline) |
| Cross-validation F1 (5-fold, stratified, training set) | 0.9703 |
| Official test set: recall / precision / F1 | 97.96% / 83.38% / 90.08% |
| Official test set: false positive rate | 23.93% |

**Main finding:** the model catches almost all attacks, but its false positive rate rose from 7.01% (out-of-fold, training data) to 23.93% on the official test set. This gap is discussed in [Error Analysis](#error-analysis).

## Contents

1. [Problem and Goal](#problem-and-goal)
2. [Dataset](#dataset)
3. [Evaluation Protocol](#evaluation-protocol)
4. [Methodology](#methodology)
5. [Results](#results)
6. [Error Analysis](#error-analysis)
7. [Streamlit App](#streamlit-app)
8. [Project Structure](#project-structure)
9. [Run Locally](#run-locally)
10. [Limitations](#limitations)
11. [Future Work](#future-work)
12. [Technologies](#technologies)
13. [Citation](#citation)
14. [Author](#author)

---

## Problem and Goal

Given a network-flow record, predict whether it is:

- **Normal (0):** normal network traffic
- **Attack (1):** potentially malicious traffic

In intrusion detection the two errors have different costs. A **missed attack** (false negative) leaves malicious traffic undetected. A **false alarm** (false positive) costs analyst time and, at high rates, leads to alert fatigue. Models are therefore evaluated with precision, recall, F1, ROC-AUC and the false positive rate, not accuracy alone.

## Dataset

**UNSW-NB15**, created by the Cyber Range Lab of UNSW Canberra. Official page: https://research.unsw.edu.au/projects/unsw-nb15-dataset

Only the official partitioned files are used:

- `UNSW_NB15_training-set.csv`
- `UNSW_NB15_testing-set.csv`
- `NUSW-NB15_features.csv` (feature descriptions)

| Property | Value |
|---|---|
| Training records | 175,341 |
| Testing records | 82,332 |
| Original columns | 45 |
| Model input features | 42 |
| Numerical features | 39 |
| Categorical features (`proto`, `service`, `state`) | 3 |
| Target | `label` (0 = normal, 1 = attack) |

**Columns excluded from the model inputs:**

- `id`: an identifier
- `label`: the target
- `attack_cat`: the attack type. It would leak the target in a binary task, so it is **never used as a model feature**.

**Class balance:**

| Dataset | Attack share | Normal share |
|---|---:|---:|
| Training set | 68.06% | 31.94% |
| Test set | 55.06% (45,332 flows) | 44.94% (37,000 flows) |

The training and test partitions have different attack proportions, so results should be read with that in mind. The test-set counts are derived from the final confusion matrix.

The dataset files are **not** included in this repository. UNSW-NB15 is provided for academic, non-commercial use and must be cited (see [Citation](#citation)).

## Evaluation Protocol

The protocol was fixed before the final evaluation:

| Step | Data used |
|---|---|
| Model comparison and selection | Training set only, stratified 5-fold cross-validation |
| Hyperparameter tuning | Training set only |
| Decision-threshold selection | Out-of-fold predictions on the training set |
| Final evaluation | Official test set, evaluated once at the end |

The test set was not used to choose the model, the hyperparameters, or the threshold.

## Methodology

### 1. Exploratory Data Analysis

Dataset structure and feature types, target distribution, categorical and numerical feature distributions, skewness and outliers, feature correlations, and relationships between features and attack labels.

### 2. Preprocessing

Preprocessing and the classifier are combined in a single scikit-learn `Pipeline`, so preprocessing is fit only on the training folds during cross-validation.

- Numerical and categorical features are handled separately (`ColumnTransformer`).
- Categorical features are one-hot encoded.
- Numerical features are preprocessed as appropriate for each model.

### 3. Model Comparison

Logistic Regression, Decision Tree, Random Forest and XGBoost were compared with stratified 5-fold cross-validation on the training set.

| Model | F1 | ROC-AUC | Recall |
|---|---:|---:|---:|
| Logistic Regression | 0.9540 | 0.9842 | 0.9878 |
| Decision Tree | 0.9618 | 0.9425 | 0.9606 |
| Random Forest | **0.9703** | 0.9936 | 0.9783 |
| XGBoost | 0.9693 | 0.9936 | 0.9765 |

**Selected model: Random Forest.** It had the highest cross-validation F1. Logistic Regression had the highest recall (0.9878) but a lower F1 (0.9540), reflecting more false positives. F1 was used to balance both errors.

The Random Forest and XGBoost F1 scores differ by only 0.0010, which is small relative to the fold-to-fold variation. The two models are practically tied, and Random Forest was selected on its marginally higher mean F1.

| Model | Mean F1 ± standard deviation (across folds) |
|---|---:|
| Random Forest | 0.9703 ± 0.0008 |
| XGBoost | 0.9693 ± 0.0014 |

### 4. Hyperparameter Tuning

Random Forest and XGBoost were tuned. The tuned configurations did not improve on the baseline cross-validation F1, so the baseline Random Forest was kept.

### 5. Decision Threshold

The default threshold of 0.50 was compared with alternatives using out-of-fold predictions on the training set. The selected threshold is **0.55**.

| Metric (out-of-fold) | Threshold 0.50 | Threshold 0.55 |
|---|---:|---:|
| F1 | 0.9703 | 0.9701 |
| Recall | 0.9795 | 0.9729 |
| False positive rate | 8.41% | 7.01% |

The 0.55 threshold trades a small drop in recall for fewer false alarms. It is a practical compromise, not a universal optimum.

### 6. Exploratory Experiment: Isolation Forest

Isolation Forest was tried as an unsupervised alternative. This experiment is **exploratory and is not part of the model comparison above.**

- It was fit on all training data, and the results below were measured on that same training data (not on the official test set).
- At contamination 0.1 it detected 8% of attacks; at contamination 0.5 it detected 38%.
- These numbers are not comparable with the supervised results. Attacks make up 68% of the training data, which breaks the assumption that anomalies are rare, and at contamination 0.1 attack recall cannot exceed about 14.7%.

A more appropriate design would fit the model on normal traffic only and evaluate it on the official test set using anomaly scores and ROC-AUC. This is listed under [Future Work](#future-work).

## Results

The final Random Forest pipeline was evaluated once on the official test set with a threshold of 0.55.

| Metric | Test result |
|---|---:|
| Accuracy | 88.12% |
| Precision | 83.38% |
| Recall | 97.96% |
| F1 | 90.08% |
| ROC-AUC | 97.83% |
| False positive rate | 23.93% |

**Confusion matrix (test set):**

| | Predicted normal | Predicted attack |
|---|---:|---:|
| Actual normal | 28,147 | 8,853 |
| Actual attack | 927 | 44,405 |

**What this means:**

- The model detected 44,405 of 45,332 attacks and missed 927.
- It flagged 8,853 of 37,000 normal flows (23.93%) as attacks.
- About one in six alerts (1 − precision) would be a false alarm. At this false positive rate, alert fatigue would be a practical concern in a real deployment.

## Error Analysis

### CV vs test performance

| Metric | Cross-validation / out-of-fold (training) | Official test set |
|---|---:|---:|
| F1 | ~0.970 | 0.9008 |
| Recall | 0.9729 | 0.9796 |
| ROC-AUC | 0.9936 | 0.9783 |
| False positive rate | 7.01% | 23.93% |

Recall stayed similar, so the performance drop comes mainly from the **normal-traffic side**.

**Hypotheses (not yet confirmed):**

1. **Different attack proportions.** Prevalence affects accuracy, precision and F1. It does not by itself change the false positive rate, which is computed only from normal flows. This can explain part of the precision and F1 difference, but not the rise in false positive rate.
2. **Distribution shift in normal traffic.** The false positive rate rose sharply while recall did not, which suggests that normal flows in the test set differ from normal flows in the training set.
3. **Threshold transfer.** A threshold chosen on out-of-fold probabilities may not transfer if the probability distribution shifts.

**Planned checks:**

- [ ] Compare `proto`, `service` and `state` distributions of normal flows in the training and test sets.
- [ ] Inspect which normal flows trigger false alarms.
- [ ] Run adversarial validation (a classifier that separates training normals from test normals).
- [ ] Report test-set performance across a range of thresholds (for reporting only, not for selection).
- [ ] Report per-attack-category recall at the final threshold of 0.55, using `attack_cat` for analysis only.

## Streamlit App

A deployed Streamlit app for batch analysis: https://network-threat-detector.streamlit.app/

**Features:**

- CSV upload with input-column validation
- Automatic removal of supported metadata columns
- Saved Random Forest pipeline and threshold loaded from `models/`
- Adjustable attack-probability threshold (default 0.55)
- Per-record attack probability and normal/attack label
- Summary metrics, flagged-threat filtering and a traffic-distribution chart
- Downloadable CSV detection report

**How it works:** upload a compatible CSV → the app validates the expected columns → the saved pipeline generates probabilities → probabilities are compared with the threshold → results are shown and can be downloaded.

**Input compatibility:** the app expects the 42-feature UNSW-NB15 schema. It is built for batch analysis of compatible records, not for arbitrary CSV files or live packet capture.

## Project Structure

```text
Network-Intrusion-/
├── data/                  # local only, not included in the repository
│   ├── NUSW-NB15_features.csv
│   ├── UNSW_NB15_training-set.csv
│   └── UNSW_NB15_testing-set.csv
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_baseline_model.ipynb
│   ├── 03_model_comparison.ipynb
│   ├── 04_hyperparameter_tuning.ipynb
│   ├── 05_anomaly_detection.ipynb
│   └── 06_final_model_evaluation.ipynb
├── models/                # tracked with Git LFS
│   ├── random_forest_nids.joblib
│   └── decision_threshold.joblib
├── apps/
│   └── app.py
├── .gitattributes
├── .gitignore
├── Citation.md
├── requirements.txt
└── README.md
```

## Run Locally

```bash
git clone https://github.com/M-Saim332/Network-Intrusion-.git
cd Network-Intrusion-
py -3.13 -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python -m streamlit run apps/app.py
```

- The model files are stored with **Git LFS**. Install Git LFS (`git lfs install`) before cloning so the artifacts download correctly.
- To rerun the notebooks, download UNSW-NB15 from the official page into `data/` and run the notebooks in numeric order.

## Limitations

- Trained and evaluated only on UNSW-NB15. Other datasets use different features, definitions and distributions, so the model should not be assumed to transfer.
- The app expects the exact 42-feature schema used in training and does not map features from other datasets.
- Batch inference only. The app does not capture or monitor live traffic.
- The false positive rate on the official test set (23.93%) is high for operational use.
- The CV-to-test gap is not yet fully explained (see [Error Analysis](#error-analysis)).
- Predictions are classifications, not confirmed security incidents.
- Educational project. It is not a production security system.

## Future Work

- Complete the planned error-analysis checks and reduce the false positive rate.
- Report per-attack-category recall at the final threshold.
- Repeat the anomaly-detection experiment with a model fit on normal traffic only and evaluated on the official test set.
- Feature engineering and robustness testing under distribution shift.
- Model interpretability (for example, feature importance).
- Support for other intrusion-detection datasets through feature mapping.
- Live traffic integration as a separate phase.

## Technologies

| Category | Tools |
|---|---|
| Language | Python |
| Data | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn |
| Machine learning | scikit-learn, XGBoost |
| Persistence | Joblib |
| App | Streamlit |
| Tooling | Jupyter Notebook, VS Code, Git, GitHub, Git LFS |

## Citation

If you use UNSW-NB15, please cite the dataset papers listed on the official page: https://research.unsw.edu.au/projects/unsw-nb15-dataset. The full list is in [`Citation.md`](Citation.md).

Primary reference: Moustafa, N., & Slay, J. "UNSW-NB15: a comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set)." Military Communications and Information Systems Conference (MilCIS), IEEE, 2015.

The dataset is used here for educational, non-commercial purposes.

## Author

**Muhammad Saim**, BS Data Science, University of Engineering and Technology (UET), Lahore, Pakistan

[GitHub](https://github.com/M-Saim332) · [LinkedIn](https://linkedin.com/in/muhammad-saim-25ab12389)

*Developed as a hands-on project in machine learning, model evaluation and deployment.*
