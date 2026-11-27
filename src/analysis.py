# analysis.py
import pandas as pd

def daily_summary(df):
    s = {}
    s['start'] = df['date'].min()
    s['end'] = df['date'].max()
    s['days'] = int((s['end'] - s['start']).days) + 1
    s['mean_temp'] = float(df['tavg'].mean()) if 'tavg' in df.columns else None
    s['total_precip'] = float(df['prcp'].sum()) if 'prcp' in df.columns else None
    return s

def monthly_means(df):
    df2 = df.copy()
    df2['month'] = df2['date'].dt.to_period('M')
    grouped = df2.groupby('month').agg({'tavg': 'mean', 'prcp': 'sum'}).reset_index()
    grouped['month'] = grouped['month'].astype(str)
    return grouped

# analysis.py
import pandas as pd

def daily_summary(df):
    s = {}
    s['start'] = df['date'].min()
    s['end'] = df['date'].max()
    s['days'] = int((s['end'] - s['start']).days) + 1
    s['mean_temp'] = float(df['tavg'].mean()) if 'tavg' in df.columns else None
    s['total_precip'] = float(df['prcp'].sum()) if 'prcp' in df.columns else None
    return s

def monthly_means(df):
    df2 = df.copy()
    df2['month'] = df2['date'].dt.to_period('M')
    grouped = df2.groupby('month').agg({'tavg':'mean','prcp':'sum'}).reset_index()
    grouped['month'] = grouped['month'].astype(str)
    return grouped
