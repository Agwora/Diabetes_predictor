# Weather Prediction Project

## 🌧️ Predicting Rain in Australia (Next Day)

A production-ready data science project demonstrating professional workflows including data cleaning, feature engineering, model training, SHAP explanations, and deployment.

## 📋 Project Checklist (All ✓)

### Python & Data Engineering
- ✓ Modular code with functions and docstrings
- ✓ pandas for data cleaning, merging, grouping
- ✓ numpy for vectorized operations
- ✓ Virtual environment (conda/venv)
- ✓ Git version control
- ✓ Unit tests with pytest
- ✓ Automated EDA with ydata-profiling

### Machine Learning
- ✓ Cross-validation
- ✓ Classification with XGBoost & Random Forest
- ✓ Feature engineering (interactions, log transforms, polynomials)
- ✓ Gradient boosting (XGBoost)
- ✓ SHAP for model explanation
- ✓ Class imbalance handling (SMOTE, threshold tuning)
- ✓ Hyperparameter tuning (Optuna)
- ✓ Data leakage detection

## 🚀 Quick Start

```bash
# Clone repository
git clone https://github.com/agwora/weather-prediction.git
cd weather-prediction

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac

# Install dependencies
make install

# Run full pipeline
make run

# Run tests
make test