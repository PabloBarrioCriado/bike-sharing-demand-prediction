# 🚲 Bike-Sharing Demand Predictor

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://bike-sharing-demand-prediction-apvsarfkic44otxlxtwth5.streamlit.app/)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.9.1-orange.svg)](https://scikit-learn.org/)
[![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED.svg?logo=docker&logoColor=white)](https://www.docker.com/)

---

## 📌 Overview
This project is an end-to-end Machine Learning application designed to forecast hourly urban bike-sharing demand based on **temporal dynamics** and **meteorological conditions**. Built with strict time-series validation and zero data leakage, it benchmarks classical ML ensembles against custom Deep Learning architectures before deploying the champion model in an interactive web app and Docker container.

## 🚀 Live Demo
You can try the fully deployed application here: **https://bike-sharing-demand-prediction-apvsarfkic44otxlxtwth5.streamlit.app/**

## 💡 Business Value (Urban Mobility & Fleet Operations)
Accurate hourly demand forecasting translates directly into better fleet availability and lower operational costs:
- **Proactive Fleet Rebalancing:** Anticipates bimodal commuter peaks (`Morning Rush` and `Evening Rush`) to redistribute bicycles across high-traffic hubs before station stockouts occur.
- **Dynamic Maintenance Scheduling:** Identifies low-demand windows (`Night` and adverse weather conditions) to schedule repairs and fleet servicing without revenue loss.
- **Calendar & Weather Elasticity:** Captures structural demand shifts between working days, weekends, holidays, and meteorological changes (temperature, humidity, and wind speed).

## 🧠 Technical Architecture & Machine Learning
This project was built with a strong emphasis on temporal rigor, statistical validation, and deployment reproducibility:

- **Domain-Driven Feature Engineering & Statistical Validation:** Engineered `time_of_day` (`Morning Rush`, `Evening Rush`, `Off-Peak`, `Night`) and consolidated calendar indicators into `day_type` (`Working Day`, `Weekend`, `Holiday`), dropping redundant columns. Both features were visually inspected and statistically validated using the non-parametric **Kruskal-Wallis test** ($p < 0.05$).
- **Leak-Free Nested Time-Series Cross-Validation:** Evaluated 6 model families using `TimeSeriesSplit` (5 outer folds, 3 inner folds) with a `ColumnTransformer` (`StandardScaler` + `OneHotEncoder`) encapsulated inside Scikit-Learn pipelines to prevent temporal and preprocessing leakage.
- **Classical ML vs. Custom PyTorch Deep Learning:** Built a custom Scikit-Learn-compatible PyTorch wrapper (`SklearnPyTorchRegressor`) around a 4-layer MLP (`128 → 64 → 32 → 16 → 1` with `BatchNorm1d`, `ELU`, `Dropout`, and Kaiming initialization) and tuned it inside Nested CV using **Optuna**.
- **Champion Model & Lockbox Generalization:** Selected **Random Forest Regressor** based on 95% confidence intervals across CV folds, retrained it on the full 19-month training window via `GridSearchCV`, and evaluated it on an untouched chronological **5-month lockbox test set** (3,632 hourly records).
- **Production Serialization & Reproducibility:** Losslessly compressed the champion pipeline (`rf_campeon_bike_sharing.pkl`) to **19.6 MB** for fast cloud cold starts, with strict dependency pinning (`scikit-learn==1.9.1`) and Docker support.

## 📊 Model Comparison & Final Results

### 1. Nested Time-Series CV Benchmark (95% Confidence Intervals)
| Model | RMSE Mean | 95% CI (RMSE) | $R^2$ Mean | 95% CI ($R^2$) |
| :--- | :---: | :---: | :---: | :---: |
| **🏆 Random Forest** | **79.31** | **[51.06, 107.56]** | **0.7335** | **[0.5618, 0.9052]** |
| LightGBM | 82.72 | [54.37, 111.07] | 0.7071 | [0.4969, 0.9173] |
| XGBoost | 84.68 | [55.21, 114.14] | 0.6899 | [0.4555, 0.9243] |
| PyTorch MLP (Optuna Tuned) | 90.27 | [69.58, 110.96] | 0.6525 | [0.4714, 0.8337] |
| PyTorch MLP (DL Baseline) | 93.66 | [69.43, 117.89] | 0.6152 | [0.3769, 0.8536] |
| Ridge (Baseline) | 116.97 | [90.72, 143.21] | 0.4652 | [0.3111, 0.6194] |

### 2. Final Evaluation on Untouched Lockbox Test Set (5 Future Months)
When retrained on the full 19-month historical cycle, the champion **Random Forest** captures full annual seasonality and year-over-year growth, achieving strong generalization on future data:
- **$R^2$ (Coefficient of Determination):** `0.8771`
- **RMSE (Root Mean Squared Error):** `77.33 bikes`
- **MAE (Mean Absolute Error):** `51.68 bikes`

### 3. Feature Importance & Real-World Forecast Fit
Three of the top four most influential predictors (`time_of_day_Night`, `time_of_day_Off-Peak`, and `day_type_Working Day`) come directly from the engineered features:

![Top 15 Feature Importances](./assets/feature_importance.png)

Over the first week of the unseen test set (168 hours), the model accurately tracks both the **bimodal commuter surges** on weekdays and the **unimodal leisure curve** over the weekend:

![Actual vs Predicted Demand](./assets/actual_vs_predicted.png)

## 🛠️ Technology Stack
- **Machine Learning & Optimization:** `scikit-learn`, `xgboost`, `lightgbm`, `optuna`, `scipy`
- **Deep Learning:** `pytorch`
- **Data Manipulation:** `pandas`, `numpy`
- **Data Visualization:** `matplotlib`, `seaborn`
- **Deployment & UI:** `streamlit`, `joblib`
- **Containerization:** `Docker`

## 📁 Project Structure
```text
bike-sharing-demand-prediction/
│
├── assets/
│   ├── actual_vs_predicted.png                    # Lockbox test forecast plot (first 168 hours)
│   └── feature_importance.png                     # Champion model top 15 feature importances
├── data/
│   ├── processed/
│   │   ├── bike_sharing_fe_test.csv               # Feature-engineered lockbox test set (5 months)
│   │   ├── bike_sharing_fe_train.csv              # Feature-engineered training set (19 months)
│   │   ├── bike_sharing_test.csv                  # Clean chronological test split
│   │   └── bike_sharing_train.csv                 # Clean chronological train split
│   └── raw/
│       ├── day.csv                                # Original daily bike-sharing dataset
│       └── hour.csv                               # Original hourly bike-sharing dataset
├── docs/
│   ├── DATA-DICTIONARY.docx                       # Detailed variable descriptions and metadata
│   └── Readme.txt                                 # Original UCI dataset documentation
├── models/
│   └── rf_campeon_bike_sharing.pkl                # Compressed Random Forest pipeline (~19.6 MB)
├── notebooks/
│   ├── 01_eda.ipynb                               # Exploratory Data Analysis & temporal patterns
│   ├── 02_feature_engineering_preprocessing.ipynb # Feature engineering & Kruskal-Wallis validation
│   └── 03_modeling.ipynb                          # Nested Time-Series CV, PyTorch/Optuna & final test
├── src/
│   └── app.py                                     # Streamlit web application for real-time inference
├── .dockerignore                                  # Excludes datasets, notebooks & .venv from Docker build
├── .gitignore                                     # Git ignore rules (excludes .venv/)
├── Dockerfile                                     # Container recipe for reproducible deployment
├── README.md                                      # Project documentation
└── requirements.txt                               # Strict pinned dependencies for Cloud & Docker
```

## 💻 How to Run Locally

### Option 1: Python Virtual Environment

1. **Clone the repository:**
   ```bash
   git clone https://github.com/PabloBarrioCriado/bike-sharing-demand-prediction.git
   cd bike-sharing-demand-prediction
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```

3. **Install the required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch the Streamlit app:**
   ```bash
   streamlit run src/app.py
   ```

### Option 2: Docker 🐳

1. **Build the Docker image:**
   ```bash
   docker build -t bike-sharing-predictor .
   ```

2. **Run the container:**
   ```bash
   docker run -p 8501:8501 bike-sharing-predictor
   ```

3. Open your browser at `http://localhost:8501`.
