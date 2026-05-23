"""
Unit tests for data cleaning module.
"""

import pytest
import pandas as pd
import numpy as np
from src.data_cleaner import DataCleaner


class TestDataCleaner:
    """Test suite for DataCleaner class."""
    
    @pytest.fixture
    def sample_dataframe(self):
        """Create sample dataframe for testing."""
        return pd.DataFrame({
            'complete_col': [1, 2, 3, 4, 5],
            'partial_missing': [1, np.nan, 3, np.nan, 5],
            'high_missing': [np.nan, np.nan, np.nan, np.nan, 5],
            'all_missing': [np.nan, np.nan, np.nan, np.nan, np.nan]
        })
    
    def test_assess_missingness(self, sample_dataframe):
        """Test missing value assessment."""
        cleaner = DataCleaner(missing_threshold=0.4)
        summary = cleaner.assess_missingness(sample_dataframe)
        
        assert 'column' in summary.columns
        assert 'missing_percent' in summary.columns
        assert len(summary) == len(sample_dataframe.columns)
    
    def test_drop_high_missing_columns(self, sample_dataframe):
        """Test dropping columns with high missing percentage."""
        cleaner = DataCleaner(missing_threshold=0.4)
        df_clean = cleaner.drop_high_missing_columns(sample_dataframe)
        
        # Columns with >40% missing should be dropped
        assert 'all_missing' not in df_clean.columns
        assert 'complete_col' in df_clean.columns
    
    def test_handle_outliers_iqr(self):
        """Test outlier handling with IQR method."""
        df = pd.DataFrame({
            'normal': [1, 2, 3, 4, 5, 100],  # 100 is outlier
            'values': [10, 11, 12, 13, 14, 15]
        })
        
        cleaner = DataCleaner()
        df_clean = cleaner.handle_outliers(df, method='iqr')
        
        # Outlier should be capped
        assert df_clean['normal'].max() < 100
        assert df_clean['normal'].max() <= df['normal'].quantile(0.99)
    
    def test_impute_missing_values(self, sample_dataframe):
        """Test missing value imputation."""
        cleaner = DataCleaner()
        df_imputed = cleaner.impute_missing_values(sample_dataframe, strategy='median')
        
        # No missing values should remain
        assert df_imputed.isnull().sum().sum() == 0
        
        # Imputation should use median
        expected_median = sample_dataframe['partial_missing'].median()
        imputed_value = df_imputed.loc[1, 'partial_missing']
        assert imputed_value == expected_median
    
    def test_clean_data_pipeline(self, sample_dataframe):
        """Test complete cleaning pipeline."""
        cleaner = DataCleaner(missing_threshold=0.3)
        df_clean = cleaner.clean_data(sample_dataframe, impute_strategy='median')
        
        # Should drop all_missing and high_missing
        assert 'all_missing' not in df_clean.columns
        assert 'complete_col' in df_clean.columns
        
        # Should have no missing values
        assert df_clean.isnull().sum().sum() == 0


if __name__ == "__main__":
    pytest.main([__file__, '-v', '--cov=src'])