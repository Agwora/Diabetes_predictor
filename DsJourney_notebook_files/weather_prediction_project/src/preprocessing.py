## Preprocessing pipeline with scaling , encoding, and no leakage!
import pandas as pd 
import numpy as np 
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import StandardScaler, MinMaxScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from typing import List, Tuple, Optional
import logging
import joblib

logger=logging.getLogger(__name__)


class CustomPreprocessor(BaseEstimator, TransformerMixin):
    """custom preprocessor that prevents data leakage by fitting only on training data
    """
    
    def __init__(self,numeric_strategy:str='standard',handle_unknown:str='ignore',categorical_cols:Optional[List[str]]=None,numeric_cols:Optional[List[str]]=None):
        
        self.numeric_strategy=numeric_strategy
        self.handle_unknown=handle_unknown
        self.categorical_cols=categorical_cols
        self.numeric_cols=numeric_cols
        self.preprocessor=None
        self.fitted=False
        
    def fit(self,X:pd.DataFrame,y:Optional[pd.Series]=None):
        """we fit the preprocessor on training data only. This is where now my statistics meets practice- and we learn parameters ONLY from
        training data to prevent leakage"""
        
        #we first identify column types if not provided
        if self.categorical_cols is None:
            self.categorical_cols=X.select_dtypes(include=['object','category']).columns.tolist()
            
        if self.numeric_cols is None:
            self.numeric_cols=X.select_dtypes(include=[np.number]).columns.tolist()
            
        #create transformers 
        numeric_transformer=Pipeline([
            ('imputer',SimpleImputer(strategy='median')),
            ('scaler',StandardScaler() if self.numeric_strategy=='standard' else MinMaxScaler())
        ])
        
        categorical_transformer=Pipeline([
            ('imputer',SimpleImputer(strategy='constant',fill_value='missing')),
            ('onehot',OneHotEncoder(handle_unknown=self.handle_unknown,sparse_output=False))
        ])
        
        ##now we combine the transformers
        self.preprocessor=ColumnTransformer([
            ('numeric',numeric_transformer,self.numeric_cols),
            ('categorical',categorical_transformer,self.categorical_cols)
        ])
        
        # fit on training data
        self.preprocessor.fit(X)
        self.fitted=True
        
        logger.info(f"Preprocessor fitted on {len(self.numeric_cols)} numeric and {len(self.categorical_cols)} categorical columns")
        
        return self
    
    def transform(self, X:pd.DataFrame)->np.ndarray:
        """here we transform data using fitted preprocessor"""
        if not self.fitted:
            raise RuntimeError("Must fit preprocessor before transform")
        
        return self.preprocessor.transform(X)
    
    def fit_transform(self,X:pd.DataFrame,y:Optional[pd.Series]=None)->np.ndarray:
        #fitting and transforming in one step
        self.fit(X,y)
        return self.transform(X)
    
    def get_feature_names(self)-> List[str]:
        #getting feature names after transformation
        if not self.fitted:
            return []
        
        #getting feature names from one-hot encoder
        cat_feature_names=[]
        for i, col in enumerate(self.categorical_cols):
            encoder=self.preprocessor.named_transformers_['categorical'].named_steps['onehot']
            cats=encoder.categories_[i]
            cat_feature_names.extend([f'{col}_{cats}' for cat in cats])
            
        return self.numeric_cols+cat_feature_names
    
    def save(self,filepath: str):
        """we nnow save the preprocessor to the disk"""
        joblib.dump(self,filepath)
        logger.info(f"Preprocessor saved to {filepath}")
        
    @classmethod
    def load(cls,filepath:str):
        #we load the preprocessor from the disk
        return joblib.load(filepath)
    
def prevent_data_leakage(X_train:pd.DataFrame,X_test:pd.DataFrame)->Tuple[np.ndarray,np.ndarray]:
    # Demonstrating why we must split before preprocessing
    #creating the preprocessor
    preprocessor=CustomPreprocessor(numeric_strategy='standard')
    
    #fit ONLY on training data
    x_train_processed=preprocessor.fit_transform(X_train)
    
    #Transform test data using training parameters
    x_test_processed=preprocessor.transform(X_test)
    
    logger.info(f"Training shape: {x_train_processed.shape}")
    logger.info(f"TEST shape: {x_test_processed.shape}")
    
    return x_train_processed,x_test_processed


if __name__=="__main__":
      #lets test feature engineering
    from data_loader import DataLoader
    from data_cleaner import DataCleaner
    from feature_engineering import FeatureEngineer
    
    loader=DataLoader(r"/home/agwora-o-brian/Data-science-projects/DsJourney_notebook_files/weather_prediction_project/data/raw/weatherAUS.csv")
    df=loader.load_data()
    
    cleaner=DataCleaner(missing_threshold=0.4)
    df_clean=cleaner.clean_data(df)
    
    engineer=FeatureEngineer()
    df_feat=engineer.engineer_all_features(df_clean)
    
    #split target
    X=df_feat.drop('RainTomorrow',axis=1)
    y=df_feat['RainTomorrow']
    
    #split BEFORE preprocessing (critical)
    from sklearn.model_selection import train_test_split
    x_train,x_test,y_train,y_test=train_test_split(X,y,test_size=0.2,random_state=42)
    
    #preprocess
    x_train_proc,x_test_proc=prevent_data_leakage(x_train,x_test)
    preprocessor=CustomPreprocessor(numeric_strategy='standard')
    
    print(f"Training features: {x_train_proc.shape[1]}")
    print(f"Preprocessor feature names: {preprocessor.get_feature_names()[:5]}...")