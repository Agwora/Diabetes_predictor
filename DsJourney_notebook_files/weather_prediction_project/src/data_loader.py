"""This module can be used with any structured or tabular data"""
# Data loading module with error handling 
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, Tuple
import logging
from utils import time_decorator, validate_file_exists


logging.basicConfig(level=logging.INFO)
logger=logging.getLogger(__name__)

class DataLoader:
    """loading of weather dataset"""
    def __init__(self,filepath:str):
        
        self.filepath=Path(filepath)
        self._validate_path()
        
    def _validate_path(self) -> None:
    
        """lets validate that the file exists and is readable"""
        if not self.filepath.exists():
            raise FileNotFoundError(f"File not found: {self.filepath}")
        if not self.filepath.suffix=='.csv':
            raise ValueError(f"File must be CSV, got {self.filepath.suffix}")
    @time_decorator
    @validate_file_exists 
    def load_data(self,sample_size: Optional[int]=None) -> pd.DataFrame:
        
        try:
            df=pd.read_csv(self.filepath)
            logger.info(f"Loaded {len(df):,} rows, {len(df.columns)} columns")
            
            if sample_size and sample_size < len(df):
                df=df.sample(n=sample_size,random_state=42)
                logger.info(f"sampled {sample_size:,} rows")
                
            return df
        except Exception as e:
            logger.error(f"Failed to load data: {e}")
            raise
        
    def get_data_info(self,df:pd.DataFrame) -> dict:
        
        return {
            "shape":df.shape,
            "missing_pct":(df.isnull().sum() / len(df) *100).to_dict(),
            "dtypes":df.dtypes.astype(str).to_dict(),
            "memory_usage":df.memory_usage(deep=True).sum() / 1024**2,
            "duplicates":df.duplicated().sum()
        }
        

"""print("checking file path...")
loader=DataLoader(r"/home/agwora-o-brian/Data-science-projects/DsJourney_notebook_files/weather_prediction_project/data/raw/weatherAUS.csv")

print("loading data...")
df=loader.load_data(sample_size=1000)
print(loader.get_data_info(df))
print('done??????')"""
if __name__=="__main__":
    print("checking file path...")
    loader=DataLoader(r"/home/agwora-o-brian/Data-science-projects/DsJourney_notebook_files/weather_prediction_project/data/raw/weatherAUS.csv")
    
    print("loading data...")
    df=loader.load_data(sample_size=1000)
    print(loader.get_data_info(df))
        
    