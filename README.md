# Network Intrusion Detection System (NIDS)

**Machine Learning | Cybersecurity | Network Traffic Classification**

A machine learning-based Network Intrusion Detection System built using the **UNSW-NB15 dataset** to classify network traffic as normal or malicious. The project explores supervised classification and unsupervised anomaly detection, with particular attention to model evaluation, generalization, and false-positive reduction.

## Project Overview

The objective is to develop and evaluate machine learning models that identify potentially malicious network traffic from network-flow features.

The project follows a structured workflow covering exploratory data analysis, preprocessing, model development, cross-validation, hyperparameter tuning, anomaly detection, and final evaluation on the official testing dataset.

**Selected supervised model:** Random Forest
**Selected decision threshold:** 0.55

## Key Results

Final Random Forest evaluation on the official UNSW-NB15 testing dataset:

| Metric              | Result |
| ------------------- | -----: |
| Accuracy            | 88.12% |
| Precision           | 83.38% |
| Recall              | 97.96% |
| F1-score            | 90.08% |
| ROC-AUC             | 97.83% |
| False Positive Rate | 23.93% |

The 0.55 threshold was selected using out-of-fold predictions generated through 5-fold cross-validation on the training dataset.

Compared with the default 0.50 threshold, it reduced false positives by **1,029**, while maintaining approximately **97.96% attack recall** on the official testing dataset.

## Technical Approach

- **Exploratory Data Analysis:** Investigated feature distributions, class imbalance, categorical variables, and dataset characteristics.
- **Preprocessing:** Used numerical imputation, feature scaling where appropriate, and categorical encoding through Scikit-learn pipelines.
- **Supervised Learning:** Evaluated Logistic Regression, Decision Tree, Random Forest, and XGBoost.
- **Cross-Validation:** Used Stratified 5-Fold Cross-Validation to compare model performance and assess generalization.
- **Hyperparameter Tuning:** Applied RandomizedSearchCV to Random Forest and XGBoost.
- **Anomaly Detection:** Implemented Isolation Forest to explore unsupervised intrusion detection.
- **Threshold Analysis:** Used out-of-fold probabilities to select an operating threshold that balances false alarms and attack detection.
- **Final Evaluation:** Evaluated shortlisted models on the official testing dataset.

## Notebook Workflow

| Notebook | Description                                           |
| -------- | ----------------------------------------------------- |
| `01`     | Exploratory Data Analysis                             |
| `02`     | Logistic Regression Baseline                          |
| `03`     | Supervised Model Comparison and Cross-Validation      |
| `04`     | Hyperparameter Tuning                                 |
| `05`     | Unsupervised Anomaly Detection using Isolation Forest |
| `06`     | Final Model Evaluation and Threshold Analysis         |

Each notebook documents a distinct stage of the project, from understanding the dataset to evaluating the final model.

## Dataset

**UNSW-NB15 — Network Intrusion Detection Dataset**

The project uses the official training and testing CSV files.

| Dataset  | Records | Features |
| -------- | ------: | -------: |
| Training | 175,341 |       45 |
| Testing  |  82,332 |       45 |

The target variable is `label`:

- `0` — Normal traffic
- `1` — Attack traffic

The `id` and `attack_cat` columns are excluded from model input to prevent identifier and target-related information from entering the feature set.

Dataset source: [UNSW Canberra Cyber — UNSW-NB15 Dataset](https://research.unsw.edu.au/projects/unsw-nb15-dataset)

## Tech Stack

- **Language:** Python
- **Data Analysis:** Pandas, NumPy
- **Visualization:** Matplotlib, Seaborn
- **Machine Learning:** Scikit-learn, XGBoost
- **Development:** Jupyter Notebook

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/M-Saim332/Machine-Learning.git
cd Machine-Learning
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install numpy pandas matplotlib seaborn scikit-learn xgboost jupyter
```

### 4. Prepare the dataset

Download the UNSW-NB15 training and testing CSV files from the official dataset source and place them in the data directory expected by the notebooks.

### 5. Run the notebooks

Start Jupyter:

```bash
jupyter notebook
```

Run notebooks sequentially, beginning with Notebook 01.

## Limitations

- The system operates on prepared network-flow records rather than capturing live network traffic.
- The false-positive rate on the official testing dataset remains an area for improvement.
- Evaluation results are specific to the UNSW-NB15 dataset and may not directly generalize to other network environments.
- Isolation Forest is explored as an unsupervised alternative and is not presented as a replacement for the selected supervised model.

## Future Improvements

- Develop a Streamlit interface for interactive traffic classification.
- Package the preprocessing and prediction pipeline for reusable inference.
- Deploy the application using Streamlit Community Cloud.
- Explore additional strategies for reducing false positives.
- Investigate real-time network-flow collection and inference.

## Author

**Muhammad Saim**
Data Science Student | Machine Learning & AI

GitHub: [M-Saim332](https://github.com/M-Saim332)

---

*This project was developed as an applied machine learning project to explore network intrusion detection, model evaluation, and practical Cybersecurity applications.*

