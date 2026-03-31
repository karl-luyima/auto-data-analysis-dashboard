import pandas as pd

def load_data(file):
    return pd.read_csv(file)

def summary_stats(df):
    return df.describe()

def missing_values(df):
    return df.isnull().sum()

def correlations(df):
    return df.corr(numeric_only=True)