"""model training with XGBoost, cross-validation, and hyperparameter tuning"""
import pandas as pd
import numpy as np
from sklearn.model_selection import StratifiedKFold,RandomizedSearchCV, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import make_scorer,f1_score,roc_auc_score
import xgboost as xgb
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
import optuna
from typing import Dict, Any, Tuple,Optional
import logging
import joblib

logger=logging.getLogger(__name__)

class ModelTrainer:
    """Now its time for model training, classification models ofcourse"""
    
    def __init__(self,model_type:str='xgboost',random_state:int=42):
        
        self.model_type=model_type
        self.random_state=random_state
        self.model=None
        self.best_params=None
        self.optimal_threshold=0.5
        
        
    def _create_model(self,params:Dict[str,Any]=None):
        """creating the base model instance"""
        if params is None:
            params={}
            
        if self.model_type=='xgboost':
            default_params={
                'n_estimators':300,
                'learning_rate':0.05,
                'max_depth':6,
                'subsample':0.8,
                'random_state':self.random_state,
                'eval_metric':'logloss',
                'use_label_encoder':False
            }
            
            default_params.update(params)
            return xgb.XGBClassifier(**default_params)
        elif self.model_type=='random_forest':
            default_params={
                'n_estimators':200,
                'max_depth':15,
                'min_samples_split':5,
                'min_samples_leaf':2,
                'class_weight':'balanced',
                'random_state':self.random_state,
                'n_jobs':-1
            }
            
            default_params.update(params)
            return RandomForestClassifier(**default_params)
        
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
        
    def handle_class_imbalance(self,x_train:np.ndarray,y_train:np.ndarray,method:str='smote')->Tuple[np.ndarray,np.ndarray]:
        """here we handle the class imbalance using SMOTE or class weights"""
        if method=='smote':
            smote=SMOTE(random_state=self.random_state,sampling_strategy=0.3)
            x_resampled,y_resampled=smote.fit_resample(x_train,y_train)
            logger.info(f"SMOTE applied: {x_train.shape} -> {x_resampled.shape}")
            return x_resampled,y_resampled
        elif method=='weighted':
            #we use the class weights in model instead of resampling
            self.model.set_params(class_weight='balanced')
            return x_train,y_train
        else:
            return x_train,y_train
        
    def cross_validate(self,X:np.ndarray,y:np.ndarray,cv_folds:int=5)->Dict[str,float]:
        """we perform the cross_validation to detect overfitting"""
        cv_strategy=StratifiedKFold(n_splits=cv_folds,shuffle=True,random_state=self.random_state)
        
        #multiple metrics
        scoring={
            'f1':make_scorer(f1_score),
            'roc_auc':make_scorer(roc_auc_score,needs_proba=True)
        }
        
        scores=cross_val_score(self.model,X,y,cv=cv_strategy,scoring='f1',n_jobs=-1)
        logger.info(f"Cross-validation F1 scores: {scores}")
        logger.info(f"Mean F1: {scores.mean():.4f} (+/- {scores.std()*2:.4f})")
        
        #now we detect overfitting, if any ofcourse
        if scores.std() >0.05:
            logger.warning("High variance across folds =possible overfitting!")
            
        return {
            'mean_f1':scores.mean(),
            'std_f1':scores.std(),
            'min_f1':scores.min(),
            'max_f1':scores.max()
        }
        
    def tune_hyperparameters(self,x_train:np.ndarray,y_train:np.ndarray,n_trials:int=30)->Dict[str,Any]:
        ##we now tune hyperparameters using optuna
        def objective(trial):
            if self.model_type=='xgboost':
                params={
                    'n_estimators':trial.suggest_int('n_estimators',100,500),
                    'max_depth':trial.suggest_int('max_depth',3,12),
                    'learning_rate':trial.suggest_floaf('learning_rate',0.01,0.3,log=True),
                    'subsample':trial.suggest_float('subsample',0.6,1.0),
                    'colsample_bytree':trial.suggest_float('colsample_bytree',0.6,1.0),
                    'min_child_weight':trial.suggest_int('min_child_weight',1,10),
                    'gamma':trial.suggest_float('gamma',0,5),
                    'reg_alpha':trial.suggest_float('reg_alpha',0,2),
                    'reg_lambda':trial.suggest_float('reg_lambda',0,2)
                
                    
                }
                
                model=xgb.XGBClassifier(**params,random_state=self.random_state,eval_metric='logloss',use_label_encoder=False)
                
            elif self.model_type=='rondom_forest':
                params={
                'n_estimators':trial.suggest_int('n_estimators',100,500),
                'max_depth':trial.suggest_int('max_depth',5,30),
                'min_samples_split':trial.suggest_int('min_samples_split',2,20),
                'min_samples_leaf':trial.suggest_int('min_samples_leaf',1,10),
                'max_features':trial.suggest_categorical('max_features',['sqrt','log2',None])
                
                }
                
                model=RandomForestClassifier(**params,random_state=self.random_state,n_jobs=-1)
                
            #cross-validation score
            cv_scores=cross_val_score(model,x_train,y_train,cv=3,scoring='f1')
            return cv_scores.mean()
        #run optimization
        study=optuna.create_study(direction='maximize',study_name=f'{self.model_type}_tuning')
        study.optimize(objective,n_trials=n_trials,show_progress_bar=True)
        self.best_params=study.best_params
        logger.ifno(f"Best Parameters: {self.best_params}")
        logger.info(f"Best F1 score: {study.best_value:.4f}")
        
        return self.best_params
    
    def find_optimal_threshold(self,x_valid:np.ndarray,y_valid:np.ndarray)->float:
        """we find the optimal decision threshold to maximize F1 score"""
        ##getting predicted probabilities
        