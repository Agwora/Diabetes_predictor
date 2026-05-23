"""
Test suite for weather prediction project.
"""

# This file makes the tests directory a proper package
# Allows running tests with: pytest tests/

# Can also define test helpers here
import pytest
import pandas as pd
import numpy as np

# Test fixtures that can be shared across test files
@pytest.fixture
def sample_weather_data():
    """Create a small sample dataframe for testing."""
    return pd.DataFrame({
        'Location': ['Sydney', 'Melbourne', 'Brisbane', 'Perth', 'Adelaide'],
        'Date': pd.date_range('2020-01-01', periods=5),
        'MinTemp': [12.0, 14.0, 18.0, 15.0, 13.0],
        'MaxTemp': [24.0, 26.0, 29.0, 28.0, 25.0],
        'Rainfall': [0.0, 5.0, 0.0, 10.0, 2.0],
        'RainTomorrow': ['No', 'Yes', 'No', 'Yes', 'No']
    })

@pytest.fixture
def sample_with_missing():
    """Create sample with missing values."""
    return pd.DataFrame({
        'A': [1, 2, np.nan, 4, 5],
        'B': [np.nan, np.nan, 3, 4, 5],
        'C': [1, 2, 3, 4, 5],
        'D': [np.nan, np.nan, np.nan, np.nan, np.nan]
    })

# This makes fixtures available to all test files automatically
pytest_plugins = []

# Optional: Configure pytest when running tests directly
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )