export const objectives = [
  "Load the supplied IoT dataset automatically from data/raw/",
  "Validate dataset structure with robust, keyword-based column detection",
  "Perform data-quality analysis (missing values, duplicates, constant columns)",
  "Handle missing values responsibly (median/mode, preserving meaningful zeros)",
  "Detect outliers with IQR & Z-score without blindly deleting real events",
  "Run exploratory data analysis with research-quality visualizations",
  "Quantify statistical relationships with Pearson & Spearman correlation",
  "Analyze hourly, daily, weekday/weekend and monthly energy patterns",
  "Detect anomalies with Isolation Forest across multiple IoT signals",
  "Engineer leakage-free time, lag and rolling features",
  "Train & compare Linear Regression, Random Forest, Gradient Boosting, XGBoost",
  "Evaluate models with MAE, RMSE, R² and MAPE and select the best objectively",
  "Explain predictions with feature importance and SHAP (graceful fallback)",
  "Auto-generate a complete Markdown research report with real computed values",
];

export const architectureTree = `smart_building_iot_analysis/
│
├── data/
│   ├── raw/                     <- place your dataset here (.csv/.xlsx/.xls)
│   └── processed/                <- cleaned dataset saved automatically
│
├── notebooks/
│   └── smart_building_analysis.ipynb
│
├── src/
│   ├── __init__.py
│   ├── utils.py                  (logging, robust column detection)
│   ├── data_loader.py            (multi-format loading + auto dataset pick)
│   ├── data_cleaning.py          (quality report, cleaning, outliers)
│   ├── eda.py                    (distribution/time-series/relationship plots)
│   ├── time_analysis.py          (hourly/daily/weekday/monthly patterns)
│   ├── statistical_analysis.py   (Pearson/Spearman + p-values)
│   ├── feature_engineering.py    (time + leakage-free lag/rolling features)
│   ├── anomaly_detection.py      (Isolation Forest)
│   ├── model_training.py         (4 regression models + chrono/random split)
│   ├── evaluation.py             (MAE/RMSE/R²/MAPE + plots)
│   ├── explainability.py         (feature importance + SHAP w/ fallback)
│   └── report_generator.py       (final_analysis_report.md builder)
│
├── outputs/
│   ├── figures/                  (all PNG charts)
│   ├── models/                   (trained .joblib models)
│   ├── tables/                   (all CSV result tables)
│   └── reports/                  (final_analysis_report.md)
│
├── config/
│   └── config.py                 (paths, seeds, thresholds, column keywords)
│
├── main.py                       (10-stage orchestration pipeline)
├── dashboard.py                  (optional Streamlit dashboard)
├── requirements.txt
├── README.md
└── .gitignore`;

export const pipelineStages = [
  { step: "1/10", title: "Loading dataset", detail: "Scans data/raw/ for .csv/.xlsx/.xls, auto-selects the best match, or generates a labeled synthetic demo dataset if none exists." },
  { step: "2/10", title: "Validating dataset", detail: "Keyword-based detection maps real column names to energy, timestamp, temperature, humidity, CO2, occupancy, light, HVAC, zone." },
  { step: "3/10", title: "Cleaning data", detail: "Data-quality report, timestamp parsing/sorting, duplicate removal, median/mode imputation, IQR & Z-score outlier reporting." },
  { step: "4/10", title: "Performing EDA", detail: "Distribution plots, time-series plots, relationship scatter plots, Pearson correlation heatmap, and time-pattern charts." },
  { step: "5/10", title: "Statistical analysis", detail: "Pearson & Spearman correlation coefficients with p-values and significance flags vs. energy consumption." },
  { step: "6/10", title: "Feature engineering", detail: "hour/day/month/day_of_week/is_weekend features, plus shift()-based lag_1, lag_24 and rolling stats with zero data leakage." },
  { step: "7/10", title: "Detecting anomalies", detail: "Isolation Forest over available IoT signals; anomaly label, score, count and percentage saved and plotted." },
  { step: "8/10", title: "Training ML models", detail: "Linear Regression, Random Forest, Gradient Boosting, XGBoost (optional) trained on a chronological or random split." },
  { step: "9/10", title: "Evaluating models", detail: "MAE, RMSE, R², MAPE computed per model; best model chosen dynamically by RMSE; feature importance + SHAP explainability." },
  { step: "10/10", title: "Generating report", detail: "final_analysis_report.md assembled from only the real, calculated values produced in steps 1-9." },
];

export const outputFiles = [
  { path: "outputs/tables/data_quality_report.csv", desc: "Per-column data-quality summary" },
  { path: "outputs/tables/outlier_report.csv", desc: "IQR & Z-score outlier counts per column" },
  { path: "outputs/tables/correlation_analysis.csv", desc: "Pearson/Spearman correlation + p-values vs. energy" },
  { path: "outputs/tables/anomaly_results.csv", desc: "Isolation Forest anomaly labels & scores" },
  { path: "outputs/tables/model_comparison.csv", desc: "MAE / RMSE / R² / MAPE for every trained model" },
  { path: "outputs/tables/feature_importance.csv", desc: "Ranked feature importance across models" },
  { path: "outputs/tables/shap_feature_importance.csv", desc: "SHAP-based importance (if SHAP succeeded)" },
  { path: "outputs/figures/*.png", desc: "All distribution, time-series, relationship, heatmap & model charts" },
  { path: "outputs/models/*.joblib", desc: "Trained model files (loadable with joblib)" },
  { path: "outputs/reports/final_analysis_report.md", desc: "Full auto-generated research report" },
  { path: "data/processed/cleaned_dataset.csv", desc: "Cleaned dataset reused by the dashboard & notebook" },
];

export const researchQuestions = [
  { id: "RQ1", q: "What are the major relationships between IoT environmental parameters and building energy consumption?", a: "Answered via the Pearson correlation heatmap and the correlation_analysis.csv table generated in Section 8 of the report." },
  { id: "RQ2", q: "Which environmental and operational parameters have the strongest association with energy consumption?", a: "Determined dynamically by ranking absolute Pearson/Spearman coefficients — top result quoted directly from your dataset's computed table." },
  { id: "RQ3", q: "Can machine-learning models predict building energy consumption using IoT parameters?", a: "Evaluated with held-out test-set MAE/RMSE/R²/MAPE across 3-4 regression models in model_comparison.csv." },
  { id: "RQ4", q: "Can anomaly detection identify unusual energy-consumption patterns?", a: "Isolation Forest flags statistically unusual multivariate readings; count & percentage reported in anomaly_results.csv." },
  { id: "RQ5", q: "Which ML model provides the most accurate predictions for this dataset?", a: "Selected dynamically by lowest RMSE on the test set — never hardcoded — reported in Section 13 of the report." },
];

export const installSteps = [
  { title: "1. Open the project folder in VS Code", code: "cd smart_building_iot_analysis\ncode ." },
  { title: "2. Create & activate a virtual environment (Windows)", code: "python -m venv venv\nvenv\\Scripts\\activate" },
  { title: "3. Install dependencies", code: "pip install -r requirements.txt" },
  { title: "4. Place your dataset", code: "copy \"C:\\path\\to\\your_dataset.csv\" data\\raw\\" },
  { title: "5. Run the full pipeline", code: "python main.py" },
  { title: "6. (Optional) Launch the interactive dashboard", code: "streamlit run dashboard.py" },
];

export const vivaQuestions = [
  { q: "What is the objective of this project?", a: "To analyze IoT-based smart-building sensor data (energy, temperature, humidity, CO2, occupancy, lighting) and build predictive ML models for energy consumption, supported by statistical analysis, anomaly detection and explainable AI." },
  { q: "Why is column detection 'robust' in this project?", a: "Because real datasets use inconsistent names (e.g. 'kWh', 'Power_Consumption', 'electricity'). The project matches keywords against column names instead of hardcoding exact names, so it keeps working across differently-named datasets." },
  { q: "Why did you not delete every outlier you found?", a: "Because unusually high or low energy readings in a smart building can be genuine events (equipment surges, special occupancy) rather than errors. Outliers are reported and visualized, and decided upon rather than force-deleted." },
  { q: "What imputation strategy did you use and why?", a: "Median imputation for numeric columns (robust to skew/outliers) and mode imputation for categorical columns. Zero values in energy/occupancy/light columns are preserved because zero can be a real, meaningful reading." },
  { q: "Why use a chronological train/test split instead of a random split?", a: "Energy data is time-dependent. A random split can leak information from timestamps near the test set into training, inflating performance unrealistically. A chronological split (first 80% train, last 20% test) mimics real deployment: predicting the future from the past." },
  { q: "What is data leakage, and how did you avoid it here?", a: "Data leakage happens when information that wouldn't be available at prediction time is used during training. Lag and rolling features here are built using .shift() so only strictly past values are used, and the rolling window itself is shifted before being used as a feature." },
  { q: "Which regression models did you use and why these?", a: "Linear Regression (interpretable baseline), Random Forest and Gradient Boosting (robust non-linear ensemble methods), and XGBoost (high-performance boosting, optional with a safe fallback if the package cannot be installed)." },
  { q: "How did you evaluate and compare the models?", a: "Using MAE, RMSE, R² on the held-out test set, and MAPE where actual values aren't near zero. The model with the lowest RMSE (primary metric) is selected as best — dynamically computed, never hardcoded." },
  { q: "Why is RMSE chosen as the primary metric?", a: "RMSE penalizes large errors more heavily than MAE, which is important for energy prediction where large deviations (e.g. missed demand spikes) are operationally costly." },
  { q: "What is Isolation Forest and why did you use it for anomaly detection?", a: "It is an unsupervised ensemble algorithm that isolates anomalies by randomly partitioning the feature space — anomalies require fewer splits to isolate. It doesn't need labeled anomaly data, which fits this unlabeled IoT dataset." },
  { q: "Does an anomaly always mean equipment failure?", a: "No. An anomaly is only a statistically unusual combination of readings. It could reflect unusual occupancy, a special event, a sensor fault, extreme weather, or an operational change — it must be investigated, not assumed." },
  { q: "What is the difference between Pearson and Spearman correlation?", a: "Pearson measures linear relationships and assumes roughly normal, continuous data. Spearman measures monotonic relationships using ranked values, so it's more robust to non-linearity and outliers." },
  { q: "Does correlation imply causation in this project?", a: "No. The dataset is observational IoT sensor data, not from a controlled experiment, so correlation only shows statistical association — the report explicitly avoids causal claims." },
  { q: "What is SHAP and why is it used?", a: "SHAP (SHapley Additive exPlanations) is a game-theory-based method to explain individual and global feature contributions to a model's predictions, improving trust and interpretability of the ML models." },
  { q: "What happens if SHAP fails to install or run?", a: "The failure is caught with a try/except block, a clear message is logged, and the pipeline automatically falls back to native model feature importance instead of crashing." },
  { q: "How do you handle a dataset with a different column naming convention?", a: "The detect_columns() function performs normalized keyword matching (case/punctuation-insensitive) against a configurable keyword dictionary in config.py, so many naming variants map to the same semantic concept automatically." },
  { q: "What if the dataset has no timestamp column at all?", a: "Time-series plots, time-based pattern analysis, and lag/rolling features are automatically skipped with a clear message, and a random (fixed-seed) train/test split is used instead of a chronological one." },
  { q: "How did you make the report trustworthy?", a: "The report_generator.py module never invents numbers — it only formats values that were actually computed earlier in the same pipeline run and passed in through a context dictionary." },
  { q: "What are the main limitations of this project?", a: "Dependent on dataset size and sensor quality, sensitive to missing/short temporal coverage, correlation-only findings (no causation), and optional dependency (SHAP/XGBoost) availability in the runtime environment." },
  { q: "What future improvements would you propose?", a: "Real-time MQTT-based IoT streaming, edge-based anomaly detection, reinforcement learning for adaptive HVAC control, digital twin simulation, cloud deployment, and federated learning across multiple buildings." },
  { q: "Why use both IQR and Z-score for outlier detection?", a: "They use different assumptions — IQR is distribution-free and robust to skew, while Z-score assumes approximate normality. Comparing both gives a more reliable, cross-validated view of which points are unusual." },
  { q: "How is feature importance different between Linear Regression and Random Forest?", a: "Linear Regression importance is derived from absolute coefficient magnitude (assumes linear effect), while Random Forest/Gradient Boosting use impurity-based feature_importances_ that can capture non-linear effects and interactions." },
];
