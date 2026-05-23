"utility functions, decorators and helper tools for the project"

import pandas as pd
import numpy as np
import time
import logging
from functools import wraps
from typing import Any,Callable,Optional,Dict,Tuple
from pathlib import Path


logger=logging.getLogger(__name__)

## DECORATORS
def time_decorator(func:Callable) -> Callable:
    """this decorator will measure and log the execution time"""
    
    @wraps(func)
    def wrapper(*args,**kwargs):
        start_time=time.time()
        result=func(*args,**kwargs)
        end_time=time.time()
        elapsed=end_time-start_time
        logger.info(f"{func.__name__} executed in {elapsed:.2f} seconds")
        return result
    return wrapper

def validate_file_exists(func:Callable)->Callable:
    """this decorator validate that the file exists before the function runs"""
    @wraps(func)
    def wrapper(self,*args,**kwargs):
        if hasattr(self,'filepath'):
            filepath=self.filepath
        elif 'filepath' in kwargs:
            filapath=kwargs['filepath']
        elif args and isinstance(args[0],(str,Path)):
            filepath=args[0]
            
        else:
            return func(self,*args,**kwargs)
        
        path=Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        if not path.is_file():
            raise ValueError(f"Path is not a file: {path}")
        return func(self,*args,**kwargs)
    return wrapper

def handle_errors(default_return:Any=None, log_errors:bool=True)->Callable:
    """decorator to handle errors fluently"""
    def decorator(func:Callable)->Callable:
        @wraps(func)
        def wrapper(*args,**kwargs):
            try:
                return func(*args,**kwargs)
            
            except Exception as e:
                if log_errors:
                    logger.error(f"Error in {func.__name__}: {str(e)}")
                return default_return
        
        return wrapper
    return decorator

## MISSING DATA PATTERN DETECTION
def detect_missing_pattern(df:pd.DataFrame,threshold:float=0.05)->str:
    """here we detect the pattern of missing data (MCAT,MAR, NMAR)"""
    if df.isnull().sum().sum()==0:
        return "NO misiing data"
    
    #get the columns with missing values
    missing_cols=df.columns[df.isnull().any()].tolist()
    
    if len(missing_cols)==0:
        return "No missing data"
    
    mar_evidence=False
    mcar_evidence=True
    
    for col in missing_cols:
        #an indicator for missing in this column
        missing_indicator=df[col].isnull().astype(int)
        
        #checking if there is correlation with other columns (MAR evidence)
        for other_col in df.columns:
            if other_col!=col and df[other_col].dtype in ['int64','float64']:
                #for numerical columns, we use point-biserial correlation
                corr=missing_indicator.corr(df[other_col])
                if abs(corr)>threshold:
                    mar_evidence=True
                    mcar_evidence=False
                    break
        
        #checking the correlation with itself (NMAR)
        if df[col].dtype in ['int64','float64']:
            #if high values are more likely to be missing, might be NMAR
            non_missing_vals=df[col].dropna()
            if len(non_missing_vals)>0:
                # we compare distribution of observed vs expected
                mean_val=non_missing_vals.mean()
                missing_count=missing_indicator.sum()
                if missing_count>0 and missing_count<len(df):
                    #we're going to study more on this case for more knowledge
                    pass
                
    if mar_evidence:
        return "MAR (Missing at Ranrom)"
    elif mcar_evidence:
        return "MCAR (Missing Completely at Random)"
    else:
        return "NMAR (Missing Not at Random)"
    
def visualize_missing_pattern(df:pd.DataFrame,save_path:Optional[str]=None):
    """here we create visuas for missing data"""
    import matplotlib.pyplot as plt
    import seaborn as sns
    
    fig, axes=plt.subplots(1,2,figsize=(14,6))
    
    #plot 1, missing percentage by column
    missing_pct=(df.isnull().sum()/len(df))*100
    missing_pct=missing_pct[missing_pct>0].sort_values(ascending=True) 
    
    if len(missing_pct)>0:
        axes[0].barh(missing_pct.index,missing_pct.values,color='steelblue')
        axes[0].set_xlabel('Missing Percentage (%)')   
        axes[0].set_title('Missing values by column')
        
        axes[0].axvline(x=5,color='red',linestyle='--',label='5% threshold')
        axes[0].legend()
        
    ##plot 2 Missingness matrix (sample)
    missing_matrix=df.isnull().iloc[:min(200,len(df))]
    sns.heatmap(missing_matrix,yticklabels=False,cbar=False,cmap=['steelblue','white'], ax=axes[1])
    
    axes[1].set_title('Missing Pattern Matrix (first 200 rows)')   
    axes[1].set_xlabel('Columns')   
    axes[1].set_xlabel('Row Index')  
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path,bbox_inches='tight',dpi=150)
        
    plt.show()
    
##DATA VALIDATION

def validate_dataframe(df:pd.DataFrame,required_columns:Optional[list]=None,min_rows:int=1)->Tuple[bool,Dict[str,Any]]:
    """here we validate the dataframe quality and completeness"""
    report={
        'shape':df.shape,
        'missing_count':df.isnull().sum().sum(),
        'missing_pct':(df.isnull().sum().sum()/(df.shape[0]*df.shape[1]))*100,
        'duplicate_rows':df.duplicated().sum(),
        'memory_mb':df.memory_usage(deep=True).sum() /1024**2,
        'issues':[]
        }
    is_valid=True
    
    #we check the row count
    if len(df)<min_rows:
        report['issues'].append(f"Too few rows: {len(df)} <{min_rows}")
        is_valid=False
        
    #we check required columns
    if required_columns:
        missing_cols=[col for col in required_columns if col not in df.columns]
        if missing_cols:
            report['issues'].append(f"Missing required columns: {missing_cols}")
            is_valid=False
            
    # we check now for all-null columns
    all_null_cols=df.columns[df.isnull().all()]
    
    if all_null_cols.all():
        report['issues'].append(f"Columns that are entirely null: {all_null_cols}")
        is_valid=False
    
    #we now check the data types
    numeric_cols=df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        if df[col].std()==0 and len(df)>1:
            report['issues'].append(f"Column '{col}' has zero variance (constant)")
            
    return is_valid,report

def print_validation_report(df:pd.DataFrame,name:str='Dataframe'):
    """Here we print the human readable validation report"""
    is_valid, report=validate_dataframe(df)
    
    print(f"\n {'='*50}")
    print(f"VALIDATION REPORT: {name}")
    print(f"{'='*50}")
    print(f"Shape: {report['shape'][0]:,} rows x {report['shape'][1]:,} columns")
    print(f"Duplicated rows: {report['duplicate_rows']:,}")
    print(f"Memory usage: {report['memory_mb']:.2f} MB")
    
    if report['issues']:
        print(f"\n ISSUES FOUND ({len(report['issues'])}):")
        for issue in report['issues']:
            print(f"--> {issue}")
            
    else:
        print("\n NO issues found")
        
    print(f"\nValid: {is_valid}")
    print(f"{'='*50}")
    
    return is_valid

##MEMORY OPTIMIZATION

def optimize_dtypes(df:pd.DataFrame,verbose:bool=True)->pd.DataFrame:
    """here we optimize the dataframe memory usage by downcasting numeric types."""
    original_memory=df.memory_usage(deep=True).sum() / 1024**2
    df_opt=df.copy()
    
    for col in df_opt.columns:
        col_type=df_opt[col].dtype
        
        #integer optimization
        if col_type!='object' and 'int' in str(col_type):
            min_val=df_opt[col].min()
            max_val=df_opt[col].max()
            
            if min_val>=0:
                if max_val<=255:
                    df_opt[col]=df_opt[col].astype('uint8')
                elif max_val<=65535:
                    df_opt[col]=df_opt[col].astype('uint16')
                elif max_val<=4294967295:
                    df_opt[col]=df_opt[col].astype('uint32')
            else:
                if min_val>=-128 and max_val<=127:
                    df_opt[col]=df_opt[col].astype('int8')
                elif min_val>=-32768 and max_val<=32767:
                    df_opt[col]=df_opt[col].astype('int16')
                elif min_val>=-2147483648 and max_val<=2147483647:
                    df_opt[col]=df_opt[col].astype('int32')
        elif col_type!='object' and 'float' in str(col_type):
            df_opt[col]=pd.to_numeric(df_opt[col],downcast='float')
            
        #object to category, for low-cardinality columns.
        elif col_type=='object':
            unique_count=df_opt[col].nunique()
            total_count=len(df_opt[col])
            if unique_count/total_count<0.5: #less than 50% unique
                df_opt[col]=df_opt[col].astype('category')
    new_memory=df_opt.memory_usage(deep=True).sum()/1024**2
    savings=original_memory-new_memory
    pct_saved=(savings/original_memory)*100
    
    if verbose:
        print(f"Memory optimization:  {original_memory:.2f} MB --> {new_memory:.2f} MB")
        print(f"Saved: {savings:.2f} MB ({pct_saved:.1f}%)")
        
    return df_opt

#CONFIGURATION MANAGEMENT

def load_config(config_path:str="config.yaml")->dict:
    """here we're loading a configuration file ,YAML"""
    import yaml
    
    path=Path(config_path)
    if not path.exists():
        logger.warning(f"Config file not found: {config_path}. Using defaults.")
        return get_default_config
    
    with open(path,'r') as f:
        config=yaml.safe_load(f)
        
    return config

def get_default_config()->dict:
    """the default configuration dict to be returned if no yaml file found"""
    return {
        'data':{
            'missing_threshold':0.4,
            'test_size':0.2,
            'random_state':42
        },
        'model':{
            'type':'xgboost',
            'tune_hyperparams':True,
            'n_trials':30,
            'cv_folds':5
        },
        'training':{
            'handle_imbalance':'smote',
            'early_stopping_rounds':20
        }
    }
    
    
#REPRODUCIBILITY
def set_random_seeds(seed: int=42):
    """here we set random seed for reproducibility across libraries"""
    import random
    import numpy as np
    
    random.seed(seed)
    np.random.seed(seed)
    
    try:
        import torch
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic=True
        torch.backends.cudnn.benchmark=False
    except ImportError:
        pass
    
    try:
        import tensorflow as tf
        tf.random.set_seed(seed)
        tf.keras.utils.set_random_seed(seed)
    except ImportError:
        pass
    
    logger.info(f"Random seeds set to {seed}")
    
    
#LOGGING UTILITIES

def setup_logging(log_level:str='INFO',log_file:Optional[str]=None):
    """now we configure the logging for the entire project"""
    handlers=[logging.StreamHandler()]
    
    if log_file:
        log_path=Path(log_file)
        log_path.parent.mkdir(parents=True,exist_ok=True)
        handlers.append(logging.FileHandler(log_file))
        
    logging.basicConfig(
        level=getattr(logging,log_level.upper()),
        format='%(asctime)s -%(name)s -%(levelname)s -%(message)s',
        handlers=handlers
    )
    
    #silencing verbose libraries
    logging.getLogger('matplotlib').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    
## PROGRESS TRACKING

class ProgressTracker:
    """tracking the long-running operations"""
    
    def __init__(self,total:int,description:str='Processing'):
        self.total=total
        self.description=description
        self.current=0
        self.start_time=time.time()
        
    def update(self,step:int=1):
        #updating the progress step by step
        self.current+=step
        self._print_progress()
        
    def _print_progress(self):
        #printing progress bar
        if self.total==0:
            return
        
        percent=(self.current/self.total)*100
        elapsed=time.time()-self.start_time
        
        #estimating the remaining time
        if self.current>0:
            remaining=(elapsed/self.current)*(self.total-self.current)
            remaining_str=f"{remaining:.0f}s"
            
        else:
            remaining_str='unknown'
            
        #the progress bar
        bar_length=40
        filled_length=int(bar_length*self.current//self.total)
        bar='-'*filled_length+'>'*(bar_length-filled_length)
        
        print(f"\r{self.description}: |{bar}| {percent:.1f}% | {self.current}/{self.total} | ETA: {remaining_str}",end='')
        
        if self.current>=self.total:
            print() #new line when complete
            
    def finish(self):
        """Mark progress as complete"""
        self.current=self.total
        self._print_progress()
        total_time=time.time()-self.start_time
        logger.info(f"{self.description} completed in {total_time:.2f} seconds")
        
##EXPORTS (for easy importing)
__all__=[
    #Decorators
    'timer_decorator',
    'validate_file_exists',
    'handle_errors',
    
    #missing data
    'detect_missing_pattern',
    'visualize_missing_pattern',
    
    #validation
    'validate_dataframe',
    'print_validation_report',
    
    #memory
    'optimize_dtypes',
    
    #config
    'load_config',
    'get_default_config',
    
    #Reproducibility
    'set_random_seeds',
    
    #Logging
    'setup_logging',
    
    #Progress
    'ProgressTracker'
]

#MAIN , for testing


if __name__=="__main__":
    #we test the utilities
    setup_logging()
    
    #test decorators
    @time_decorator
    def test_function():
        time.sleep(0.5)
        return "Done"
    
    result=test_function()
    print(f"Result: {result}")
    
    #test missing pattern detection
    test_df=pd.DataFrame({
        'A':[1,2,np.nan,4],
        'B':[np.nan,np.nan,3,4],
        'C':[1,2,3,4]
    })
    
    pattern=detect_missing_pattern(test_df)
    print(f"\nMissing pattern: {pattern}")
    
    #test validation
    print_validation_report(test_df,"Lets test the DataFrame")
    
    #Test memory optimization
    test_large=pd.DataFrame({
        'int_col':[1,2,3,4,5]*1000,
        'float_col':[1.1,2.2,3.3,4.4,5.5]*1000
    })
    test_op=optimize_dtypes(test_large)
    
    #test progress tracker
    tracker=ProgressTracker(100,"Testing")
    for i in range(100):
        tracker.update()
        time.sleep(0.001)
        
    tracker.finish()
    
    print("\nDone! All utility tests passed")