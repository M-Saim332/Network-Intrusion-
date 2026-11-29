# 🛡️ Network Threat Detector
### Machine Learning-Based Network Intrusion Detection System using UNSW-NB15

A machine learning project that identifies normal and potentially malicious network traffic using the **UNSW-NB15 dataset**.

The project implements an end-to-end machine learning workflow, including exploratory data analysis, preprocessing, model comparison, cross-validation, threshold selection, anomaly detection, and a Streamlit web application for batch network traffic analysis.

**Live Demo:** https://network-threat-detector.streamlit.app/

**GitHub Repository:** https://github.com/M-Saim332/Network-Intrusion-

---

## 📌 Project Overview

Network intrusion detection plays an important role in identifying potentially malicious activity within network traffic.

This project uses supervised machine learning to classify network-flow records into two categories:

- **Normal (0):** Normal network traffic.
- **Attack (1):** Potentially malicious network traffic.

The primary objective is to develop and evaluate a machine learning-based intrusion detection system while understanding the trade-offs between precision, recall, false positives, and false negatives.

The project also includes an interactive Streamlit dashboard where users can upload compatible network traffic CSV files and receive predictions.

## 🎯 Project Objectives

- Perform exploratory data analysis on UNSW-NB15.
- Understand network traffic characteristics and attack patterns.
- Build preprocessing pipelines for numerical and categorical features.
- Compare multiple supervised machine learning algorithms.
- Evaluate models using stratified cross-validation.
- Perform hyperparameter tuning.
- Select a decision threshold using out-of-fold predictions.
- Explore unsupervised anomaly detection using Isolation Forest.
- Evaluate the final model on the official testing dataset.
- Deploy a Streamlit application for batch predictions.

## 📂 Dataset

**Dataset:** UNSW-NB15

**Source:** [UNSW Canberra Cyber Dataset](https://research.unsw.edu.au/projects/unsw-nb15-dataset)

The dataset contains network traffic records representing normal activities and different types of attacks.

### Dataset Files

- `UNSW_NB15_training-set.csv`
- `UNSW_NB15_testing-set.csv`
- `NUSW-NB15_features.csv`

### Dataset Information

| Property | Value |
|---|---|
| Training records | 175,341 |
| Testing records | 82,332 |
| Original columns | 45 |
| Model input features | 42 |
| Numerical features | 39 |
| Categorical features | 3 |
| Target | Binary classification |

The model uses 42 input features after excluding:

- `id`
- `attack_cat`
- `label`

The `label` column is used as the binary target during training and evaluation. The `attack_cat` column is excluded from the binary classification task.

**Important:** The official training and testing files are kept separate. Cross-validation and model selection are performed using the training dataset, while the official testing dataset is reserved for final evaluation.

Dataset CSV files are not included in this repository.

## 🧠 Machine Learning Workflow

### 1. Exploratory Data Analysis

Performed EDA to understand:

- Dataset structure and feature types.
- Target class distribution.
- Categorical feature distributions.
- Numerical feature distributions.
- Outliers and skewness.
- Feature correlations.
- Relationships between network features and attack labels.

### 2. Data Preprocessing

Implemented preprocessing using Scikit-learn pipelines.

Main preprocessing steps include:

- Separating numerical and categorical features.
- Handling numerical and categorical data.
- Encoding categorical variables using One-Hot Encoding.
- Applying appropriate numerical preprocessing.
- Combining preprocessing and classification into pipelines.

### 3. Model Comparison

The following supervised algorithms were evaluated:

- Logistic Regression
- Decision Tree
- Random Forest
- XGBoost

Models were compared using stratified 5-fold cross-validation.

### Cross-Validation Results

| Model | F1 Score | ROC-AUC | Recall |
|---|---:|---:|---:|
| Logistic Regression | 0.9540 | 0.9842 | 0.9878 |
| Decision Tree | 0.9618 | 0.9425 | 0.9606 |
| Random Forest | **0.9703** | 0.9936 | **0.9783** |
| XGBoost | 0.9693 | **0.9936** | 0.9765 |

**Selected Model: Random Forest**

Random Forest achieved the highest cross-validation F1 score among the evaluated models, with strong recall and ROC-AUC performance.

XGBoost performed competitively, but Random Forest was selected for the final implementation.

### 4. Hyperparameter Tuning

Hyperparameter tuning was performed for Random Forest and XGBoost.

The tuned configurations did not improve the baseline cross-validation F1 scores.

Therefore, the baseline Random Forest model was retained rather than selecting a tuned configuration simply because it had undergone optimization.

### 5. Anomaly Detection

Isolation Forest was explored as an unsupervised anomaly detection approach.

This provided a comparison between:

- Supervised classification using labeled network traffic.
- Unsupervised anomaly detection without using attack labels during training.

Isolation Forest was not selected as the final classification model.

### 6. Decision Threshold Selection

The default classification threshold of 0.50 was evaluated against alternative thresholds using out-of-fold training predictions.

The selected threshold was:

**0.55**

| Metric | Threshold 0.50 | Threshold 0.55 |
|---|---:|---:|
| F1 Score | 0.9703 | 0.9701 |
| Recall | 0.9795 | 0.9729 |
| False Positive Rate | 8.41% | 7.01% |

The 0.55 threshold was selected as a practical compromise to reduce false alarms while retaining high attack detection recall.

It is not a universal optimum; changing the threshold changes the balance between false positives and false negatives.

## 📊 Final Model Evaluation

The selected Random Forest pipeline was evaluated on the official UNSW-NB15 testing dataset using the selected threshold of 0.55.

### Final Test Results

| Metric | Score |
|---|---:|
| Accuracy | **88.12%** |
| Precision | **83.38%** |
| Recall | **97.96%** |
| F1 Score | **90.08%** |
| ROC-AUC | **97.83%** |
| False Positive Rate | **23.93%** |

### Confusion Matrix

| | Predicted Normal | Predicted Attack |
|---|---:|---:|
| Actual Normal | 28,147 | 8,853 |
| Actual Attack | 927 | 44,405 |

### Interpretation

- The model correctly identified 44,405 attack records.
- It missed 927 actual attack records.
- It incorrectly classified 8,853 normal records as attacks.
- The high recall indicates that the model detected most attack records.
- The false positive rate indicates that reducing false alarms remains an important area for improvement.

The training and testing datasets also have different attack proportions, so the test results should be interpreted in the context of this distribution difference.

## 🌐 Streamlit Web Application

The project includes a deployed Streamlit application for batch network traffic analysis.

**Live Application:** https://network-threat-detector.streamlit.app/

### Application Features

- CSV file upload.
- Input feature validation.
- Automatic removal of supported metadata columns.
- Saved Random Forest pipeline loading.
- Adjustable attack probability threshold.
- Normal and malicious traffic classification.
- Attack probability for individual records.
- Detection summary metrics.
- Flagged threat filtering.
- Traffic distribution visualization.
- Downloadable CSV detection report.

### How It Works

1. Upload a compatible network traffic CSV.
2. The application validates the expected feature columns.
3. The saved preprocessing and Random Forest pipeline processes the data.
4. Attack probabilities are generated.
5. Probabilities are compared against the selected threshold.
6. Results are displayed in the dashboard.
7. Download the generated detection report.

**Input Compatibility:** The current application expects the 42-feature UNSW-NB15 model schema. It is designed for batch analysis of compatible network-flow records, not arbitrary CSV datasets or live packet capture.

## 🗂️ Project Structure

```text
Network-Intrusion-/
│
├── DATA/
│   ├── NUSW-NB15_features.csv
│   ├── UNSW_NB15_training-set.csv
│   └── UNSW_NB15_testing-set.csv
│
├── Notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_baseline_model.ipynb
│   ├── 03_model_comparison.ipynb
│   ├── 04_Hyperparameter_Tuning.ipynb
│   ├── 05_Anomaly_Detection.ipynb
│   └── 06_Final_Model_Evaluation.ipynb
│
├── models/
│   ├── random_forest_nids.joblib
│   └── decision_threshold.joblib
│
├── apps/
│   └── app.py
│
├── .gitattributes
├── .gitignore
├── Citation.md
├── requirements.txt
└── README.md
```

The trained model artifacts are tracked using Git LFS.

## ⚙️ Technologies Used

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Analysis | Pandas, NumPy |
| Data Visualization | Matplotlib, Seaborn |
| Machine Learning | Scikit-learn, XGBoost |
| Model Persistence | Joblib |
| Web Application | Streamlit |
| Development | Jupyter Notebook, VS Code |
| Version Control | Git, GitHub, Git LFS |

## 🚀 Run Locally

### 1. Clone the Repository

```bash
git clone https://github.com/M-Saim332/Network-Intrusion-.git
```

### 2. Navigate to the Project

```bash
cd Network-Intrusion-
```

### 3. Create a Virtual Environment

```bash
py -3.13 -m venv venv
```

### 4. Activate the Environment

Windows:

```powershell
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Streamlit Application

```bash
python -m streamlit run apps/app.py
```

The application will open in your browser.

**Note:** The trained model files are stored using Git LFS. Make sure Git LFS is installed and the model artifacts are successfully downloaded before running the application.

The dataset CSV files are not included. Download UNSW-NB15 from the official source for notebook execution and model experimentation.

## ⚠️ Limitations

- The model is trained specifically on the UNSW-NB15 dataset.
- The application expects the same 42-feature input schema used during training.
- Other intrusion detection datasets may use different feature names, definitions, and distributions.
- The current application does not support automatic feature mapping across unrelated datasets.
- The application performs batch inference on uploaded network-flow records; it does not capture or monitor live network packets.
- The false positive rate on the official testing dataset remains relatively high.
- Model predictions are classifications, not confirmed security incidents.

## 🔮 Future Improvements

Potential improvements include:

- Reducing false positive rates.
- Exploring additional feature engineering techniques.
- Evaluating model robustness under distribution shifts.
- Improving model interpretability.
- Adding support for other network intrusion datasets through feature mapping.
- Exploring live network traffic integration as a separate development phase.

## 📚 Dataset Citation

The UNSW-NB15 dataset was developed by the Australian Centre for Cyber Security (ACCS).

Official dataset and documentation:

https://research.unsw.edu.au/projects/unsw-nb15-dataset

Additional citation information is provided in `Citation.md`.

## 👨‍💻 Author

**Muhammad Saim**

BS Data Science Student  
University of Engineering and Technology (UET), Lahore, Pakistan

GitHub: [M-Saim332](https://github.com/M-Saim332)

---

*This project was developed as a hands-on exploration of machine learning, network intrusion detection, model evaluation, and deployment.*