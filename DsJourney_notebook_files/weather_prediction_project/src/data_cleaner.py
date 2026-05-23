"""This module can be used with any structured or tabular data"""
import pandas as pd
import numpy as np
from typing import List,Tuple,Optional
import logging
from utils import detect_missing_pattern

logger=logging.getLogger(__name__)


class DataCleaner:
    """cleaning and preprocessing"""
    def __init__(self,missing_threshold: float=0.4):
        self.missing_threshold=missing_threshold
        self.dropped_columns=[]
        self.imputation_stats={}
        
    def assess_missingness(self,df:pd.DataFrame) ->pd.DataFrame:
        """analyze missing value patterns"""
        missing_counts=df.isnull().sum()
        missing_pct=(missing_counts/len(df))*100
        
        summary=pd.DataFrame({
            "column":df.columns,
            "missing_count":missing_counts.values,
            "missing_percent":missing_pct.values,
            "dtype":df.dtypes.values
        }).sort_values('missing_percent',ascending=False)
        
        #detect missing pattern type (MCAR,MAR,NMAR)
        pattern=detect_missing_pattern(df)
        logger.info(f"missing pattern detected {pattern}")
        
        return summary
    
    def drop_high_missing_columns(self,df:pd.DataFrame) -> pd.DataFrame:
        """here we will drop the columns with missing values above threshold, 40%"""
        missing_pct=(df.isnull().sum() /len(df))*100
        cols_to_drop=missing_pct[missing_pct>self.missing_threshold*100].index.tolist()
        
        if cols_to_drop:
            df_clean=df.drop(columns=cols_to_drop)
            self.dropped_columns=cols_to_drop
            logger.info(f"Dropped {len(cols_to_drop)} columns : {cols_to_drop}")
        else:
            df_clean=df.copy()
            logger.info("No columns dropped")
            
        return df_clean
    
    def handling_outliers(self,df:pd.DataFrame,method:str='iqr',threshold:float=3.0) -> pd.DataFrame:
        """here we detect the outliers and handle them"""
        df_clean=df.copy()
        numeric_cols=df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            if method=='iqr':
                Q1=df[col].quantile(0.25)
                Q3=df[col].quantile(0.75)
                
                IQR=Q3-Q1
                lower_bound=Q1-threshold*IQR
                upper_bound=Q3+threshold*IQR
                
            elif method=='zscore':
                z_score=np.abs((df[col]-df[col].mean())/ df[col].std())
                outliers=z_score>threshold
                lower_bound=df[col].quantile(0.01)
                upper_bound=df[col].quantile(0.99)
                
            #cap outliers instead of removing them
            df_clean[col]=df_clean[col].clip(lower_bound,upper_bound)
            n_outliers=((df[col]<lower_bound) | (df[col]>upper_bound)).sum()
            
            if n_outliers:
                logger.info(f"capped {n_outliers} outliers in {col}")
                
        return df_clean
            
    def impute_missing_values(self,df:pd.DataFrame,strategy:str='median') ->pd.DataFrame:
        """here we will input the missing the missing values"""
        df_imputed=df.copy()
        numeric_cols=df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df[col].isnull().any():
                if strategy=='mean':
                    impute_value=df[col].mean()
                elif strategy=='median':
                    impute_value=df[col].median()
                elif strategy=='mode':
                    impute_value=df[col].mode() if not df[col].mode()[0].empty else 0
                elif strategy=="ffill":
                    df_imputed[col]=df[col].fillna(method='ffill').fillna(method='bfill')
                    continue
                else:
                    raise ValueError(f'Unknown strategy: {strategy}')
                
                df_imputed[col]=df[col].fillna(impute_value)
                self.imputation_stats[col]=impute_value
                logger.info(f"Imputed {col} with {strategy}: {impute_value:.2f}")
                
        return df_imputed
    
    def clean_data(self,df:pd.DataFrame,impute_strategy:str='median') ->pd.DataFrame:
        """now we run the complete pipeline"""
        logger.info("Starting data cleaning pipeline...")
        
        #step 1 Assess missingness
        missing_summary=self.assess_missingness(df)
        
        #step 2 drop columns with too many missing values
        df=self.drop_high_missing_columns(df)
        
        #step 3 handle outliers
        df=self.handling_outliers(df,method='iqr')
        
        #step 4 impute remaining missing values
        df=self.impute_missing_values(df,strategy=impute_strategy)
        
        logger.info(f"Cleaning complete. Final shape: {df.shape}")
        
        return df
    
if __name__=="__main__":
    #we test the cleaning pipeline
    from data_loader import DataLoader
    
    loader=DataLoader(r"/home/agwora-o-brian/Data-science-projects/DsJourney_notebook_files/weather_prediction_project/data/raw/weatherAUS.csv")
    #loader=src.DataLoader("data/raw/weatherAUS.csv")
    df=loader.load_data()
    
    cleaner=DataCleaner(missing_threshold=0.4)
    df_clean=cleaner.clean_data(df)
    
    print(f"Original: {df.shape}")
    print(f"Cleaned: {df_clean.shape}")
    print(f"Dropped: {cleaner.dropped_columns}")