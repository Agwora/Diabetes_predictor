"""here now we design a module for enginnering the featires, my statistics Degree shines here"""
"""the module is specific for  raw weather data but not limited to"""
import pandas as pd
import numpy as np
from typing import List,Tuple
import logging
from sklearn.preprocessing import PolynomialFeatures

logger=logging.getLogger(__name__)
class FeatureEngineer:
    """we now create a meaningful features from the raw weather data"""
    
    def __init__(self):
        """initiating the feature engineer"""
        self.created_features=[]
        
    def craete_temporal_features():
        pass
    
    def create_interaction_features(self,df:pd.DataFrame)-> pd.DataFrame:
        """we create interaction features based on meteorological domain knowledge"""
        df_feat=df.copy()
        
        #Temperature related interactions
        if all(col in df.columns for col in ["Temp9am","Temp3pm"]):
            #temperatude difference(rate of change)
            df_feat['temp_diff_9_3']=df_feat['Temp3pm']- df_feat['Temp9am']
            df_feat['temp_mean']=(df_feat['Temp3pm']+ df_feat['Temp9am'])/2
            df_feat['temp_range']=np.abs(df_feat['Temp3pm']- df_feat['Temp9am'])
            
            self.created_features.extend(['temp_diff_9_3','temp_mean','temp_range'])
            
        #Humidity and temperatureinteraction (heat index approximation)
        if all(col in df.columns for col in ['Temp3pm','Humidity3pm']):
            #simple heat index proxy
            df_feat['temp_humidity_interaction']=df_feat['Temp3pm']*(df_feat['Humidity3pm']/100)
            
            self.created_features.append('temp_humidity_interaction')
            
        #wind interaction
        if all(col in df.columns for col in ['WindGustSpeed','WindSpeed3pm']):
            df_feat['wind_gust_ratio']=df_feat['WindGustSpeed']/(df_feat['WindSpeed3pm']+0.01)
            df_feat['wind_pressure_interaction']=df_feat['WindGustSpeed']*df_feat['Pressure3pm'].fillna(df_feat['Pressure3pm'].median())
            
            self.created_features.extend(['wind_gust_ratio','wind_pressure_interaction'])
                
        #pressure change (leading indicator of weather change)
        if all(col in df.columns for col in ['Pressure9am','Pressure3pm']):
            df_feat['pressure_change']=df_feat['Pressure9am']-df_feat['Pressure3pm']
            df_feat['pressure_trend']=np.sign(df_feat['pressure_change'])
            
            self.created_features.extend(['pressure_change','pressure_trend'])
            
        return df_feat
    
    def create_polynomial_features(self,df:pd.DataFrame,columns:List[str],degree:int=2)->pd.DataFrame:
        """we create polynomial features"""
        df_feat=df.copy()
        
        for col in columns:
            if col in df.columns:
                #square the terms
                df_feat[f"{col}_squared"]=df[col]**2
                
                self.created_features.append(f"{col}_squared")
                
                if degree>=3:
                    df_feat[f"{col}_cubed"]=df[col]**3
                    
                    self.created_features.append(f"{col}_cubed")
                    
        return df_feat
    
    def create_log_transforms(self,df:pd.DataFrame,columns:List[str])->pd.DataFrame:
        """here we apply log transform for the specified columns"""
        df_feat=df.copy()
        
        for col in columns:
            if col in df.columns and (df[col]>=0).all():
                #Log1 for handling zeros
                df_feat[f'log_{col}']=np.log1p(df[col])
                
                self.created_features.append(f'log_{col}')
                
                logger.info(f"Created log transform for {col} (skewness reduced)")
        return df_feat
    
    def create_rolling_features(self,df:pd.DataFrame,group_col:str,value_cols:List[str],windows:List[int])->pd.DataFrame:
        """here we create the rolling statistics features for time series data"""
        df_feat=df.copy()
        
        if group_col in df.columns and 'Date' in df.columns:
            df_feat=df_feat.sort_values(['Date'])
            
            for col in value_cols:
                if col in df.columns:
                    for window in windows:
                        #rolling mean,trend
                        df_feat[f'{col}_rolling_mean_{window}']=(df_feat.groupby(group_col)[col].transform(lambda x:x.rolling(window,min_periods=1).mean()))
                        
                        #rolling standard deviation,volatility
                        df_feat[f'{col}_rolling_std_{window}']=(df_feat.groupby(group_col)[col].transform(lambda x:x.rolling(window,min_periods=1).std()))
                        
                        self.created_features.extend([f'{col}_rolling_mean_{window}',f'{col}_rolling_std_{window}'])
        return df_feat
    def engineer_all_features(self,df:pd.DataFrame)->pd.DataFrame:
        """creating a comprehensive feature set"""
        logger.info("Starting feature engineering pipeline...")
        
        df_feat=self.create_interaction_features(df)
        df_feat=self.create_polynomial_features(df_feat,columns=['Temp3pm','Humidity3pm','Pressure3pm'],degree=2)
        df_feat=self.create_log_transforms(df_feat,columns=['Rainfall','WindGustSpeed'])
        
        #rolling features,requires proper temporal ordering
        if 'Location' in df_feat.columns and 'Date' in df_feat.columns:
            df_feat=self.create_rolling_features(df_feat,group_col='Location',value_cols=['Temp3pm','Rainfall','Pressure3pm'],windows=[3,7,14])
            
        logger.info(f"Created {len(self.created_features)} new features")
        return df_feat
    
if __name__=="__main__":
    #lets test feature engineering
    from data_loader import DataLoader
    from data_cleaner import DataCleaner
    
    loader=DataLoader(r"/home/agwora-o-brian/Data-science-projects/DsJourney_notebook_files/weather_prediction_project/data/raw/weatherAUS.csv")
    df=loader.load_data()
    
    cleaner=DataCleaner(missing_threshold=0.4)
    df_clean=cleaner.clean_data(df)
    
    engineer=FeatureEngineer()
    df_feat=engineer.engineer_all_features(df_clean)
    
    print(f"Original columns: {df.shape[1]}")
    print(f"After engineering columns: {df_feat.shape[1]}")
    print(f"New features (columns): {engineer.created_features}")