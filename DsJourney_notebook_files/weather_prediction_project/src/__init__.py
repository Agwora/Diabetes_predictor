"""
Weather Prediction Project - Source Package

This package contains all modules for data loading, cleaning, feature engineering,
model training, and evaluation for the weather prediction project.
"""

# ============================================================================
# Version information
# ============================================================================

__version__ = "1.0.0"
__author__ = "Agwora O. Brian"
__description__ = "Production-ready weather prediction pipeline"

# ============================================================================
# Expose main classes/functions at package level for cleaner imports
# ============================================================================

# Data modules
from src.data_loader import DataLoader
from src.data_cleaner import DataCleaner

# Feature engineering
from src.feature_engineering import FeatureEngineer

# Preprocessing
from src.preprocessing import CustomPreprocessor

# Model training
from src.model_trainer import ModelTrainer

# Evaluation
from src.model_evaluator import ModelEvaluator

# Utilities
from src.utils import (
    timer_decorator,
    validate_file_exists,
    handle_errors,
    detect_missing_pattern,
    visualize_missing_pattern,
    validate_dataframe,
    print_validation_report,
    optimize_dtypes,
    load_config,
    get_default_config,
    set_random_seeds,
    setup_logging,
    ProgressTracker
)

# ============================================================================
# Define what gets imported with "from src import *"
# ============================================================================

__all__ = [
    # Main classes
    'DataLoader',
    'DataCleaner',
    'FeatureEngineer',
    'CustomPreprocessor',
    'ModelTrainer',
    'ModelEvaluator',
    
    # Utility functions
    'timer_decorator',
    'validate_file_exists',
    'handle_errors',
    'detect_missing_pattern',
    'visualize_missing_pattern',
    'validate_dataframe',
    'print_validation_report',
    'optimize_dtypes',
    'load_config',
    'get_default_config',
    'set_random_seeds',
    'setup_logging',
    'ProgressTracker',
    
    # Package metadata
    '__version__',
    '__author__',
    '__description__'
]

# ============================================================================
# Package initialization code (runs when package is first imported)
# ============================================================================

import logging

# Setup default logging (can be overridden by user)
logging.getLogger(__name__).addHandler(logging.NullHandler())

# Optional: Check dependencies on import
def _check_dependencies():
    """Check if required packages are installed."""
    required = {
        'pandas': 'pd',
        'numpy': 'np',
        'sklearn': 'sklearn',
        'xgboost': 'xgb',
        'matplotlib': 'plt',
        'seaborn': 'sns'
    }
    
    missing = []
    for package, alias in required.items():
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        warnings.warn(
            f"Missing optional dependencies: {missing}. "
            f"Install with: pip install {' '.join(missing)}"
        )

# Uncomment to enable dependency checking
# _check_dependencies()

# ============================================================================
# Convenience function for package info
# ============================================================================

def info():
    """Print package information."""
    print(f"""
    ╔══════════════════════════════════════════════════════════════╗
    ║  Weather Prediction Package                                  ║
    ╠══════════════════════════════════════════════════════════════╣
    ║  Version:     {__version__:<48}║
    ║  Author:      {__author__:<48}║
    ║  Description: {__description__:<48}║
    ╚══════════════════════════════════════════════════════════════╝
    """)