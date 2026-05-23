"""
Generate automated EDA report using ydata-profiling and sweetviz.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def generate_profiling_report(df: pd.DataFrame, title: str = "Weather Data Report", 
                             output_file: str = "reports/weather_profiling_report.html"):
    """
    Generate comprehensive EDA report using ydata-profiling.
    """
    try:
        from ydata_profiling import ProfileReport
        
        logger.info(f"Generating profiling report: {title}")
        
        profile = ProfileReport(
            df,
            title=title,
            explorative=True,
            minimal=False,
            correlations={
                "pearson": {"calculate": True},
                "spearman": {"calculate": True},
                "kendall": {"calculate": False},
                "cramers": {"calculate": True},
                "phi_k": {"calculate": False},
            },
            missing_diagrams={
                "bar": True,
                "matrix": True,
                "heatmap": True
            }
        )
        
        # Save report
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)
        profile.to_file(output_file)
        logger.info(f"Profiling report saved to {output_file}")
        
        return profile
        
    except ImportError:
        logger.warning("ydata-profiling not installed. Run: pip install ydata-profiling")
        return None


def generate_sweetviz_report(df: pd.DataFrame, target_col: str = "RainTomorrow",
                            output_file: str = "reports/sweetviz_report.html"):
    """
    Generate Sweetviz report with target comparison.
    """
    try:
        import sweetviz as sv
        
        logger.info(f"Generating Sweetviz report with target: {target_col}")
        
        # Create report
        if target_col in df.columns:
            report = sv.analyze(df, target_feat=target_col)
        else:
            report = sv.analyze(df)
        
        # Save report
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)
        report.show_html(output_file, open_browser=False)
        logger.info(f"Sweetviz report saved to {output_file}")
        
        return report
        
    except ImportError:
        logger.warning("sweetviz not installed. Run: pip install sweetviz")
        return None


def generate_quick_eda(df: pd.DataFrame, output_dir: str = "reports"):
    """
    Generate quick EDA statistics and plots.
    """
    import matplotlib.pyplot as plt
    import seaborn as sns
    
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    logger.info("Generating quick EDA visualizations...")
    
    # 1. Missing values heatmap
    plt.figure(figsize=(12, 6))
    sns.heatmap(df.isnull(), yticklabels=False, cbar=True, cmap='viridis')
    plt.title('Missing Values Heatmap')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/missing_values_heatmap.png', dpi=150)
    plt.close()
    
    # 2. Distribution of numeric columns
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns[:6]  # Limit to 6
    if len(numeric_cols) > 0:
        fig, axes = plt.subplots(2, 3, figsize=(15, 10))
        axes = axes.flatten()
        
        for i, col in enumerate(numeric_cols):
            if i < len(axes):
                df[col].hist(ax=axes[i], bins=50, edgecolor='black', alpha=0.7)
                axes[i].set_title(f'Distribution of {col}')
                axes[i].set_xlabel(col)
                axes[i].set_ylabel('Frequency')
        
        plt.tight_layout()
        plt.savefig(f'{output_dir}/numeric_distributions.png', dpi=150)
        plt.close()
    
    # 3. Correlation matrix
    if len(numeric_cols) > 1:
        plt.figure(figsize=(10, 8))
        corr = df[numeric_cols].corr()
        sns.heatmap(corr, annot=True, cmap='coolwarm', center=0, fmt='.2f')
        plt.title('Correlation Matrix')
        plt.tight_layout()
        plt.savefig(f'{output_dir}/correlation_matrix.png', dpi=150)
        plt.close()
    
    logger.info(f"Quick EDA saved to {output_dir}")
    
    # 4. Summary statistics
    summary = {
        'shape': df.shape,
        'missing_pct': (df.isnull().sum() / len(df) * 100).to_dict(),
        'numeric_stats': df.describe().to_dict() if len(numeric_cols) > 0 else {},
        'categorical_counts': {col: df[col].value_counts().head(5).to_dict() 
                              for col in df.select_dtypes(include=['object']).columns[:3]}
    }
    
    import json
    with open(f'{output_dir}/summary_stats.json', 'w') as f:
        json.dump(summary, f, indent=2, default=str)
    
    return summary


def main():
    """Generate all reports."""
    # Load data
    data_path = "data/raw/weatherAUS.csv"
    
    if not Path(data_path).exists():
        logger.error(f"Data file not found: {data_path}")
        logger.info("Please place weatherAUS.csv in data/raw/")
        return
    
    logger.info(f"Loading data from {data_path}")
    df = pd.read_csv(data_path)
    logger.info(f"Loaded {len(df):,} rows, {len(df.columns)} columns")
    
    # Generate reports
    generate_profiling_report(df, title="Weather Australia - Raw Data")
    generate_sweetviz_report(df, target_col="RainTomorrow")
    generate_quick_eda(df)
    
    logger.info("\n✅ All reports generated successfully!")
    logger.info("Reports saved to 'reports/' directory")


if __name__ == "__main__":
    main()