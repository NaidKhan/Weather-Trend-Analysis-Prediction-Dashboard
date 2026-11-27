# data_loader.py
import pandas as pd
from datetime import datetime

def load_csv(path):
    """
    Load CSV with a 'date' column and temperature columns.
    Expected columns (case-insensitive): date, tavg, tmin, tmax, prcp
    """
    df = pd.read_csv(path, parse_dates=['date'])
    df.columns = [c.strip().lower() for c in df.columns]
    if 'tavg' not in df.columns and {'tmin','tmax'}.issubset(df.columns):
        df['tavg'] = (df['tmin'] + df['tmax']) / 2.0
    df = df.sort_values('date').reset_index(drop=True)
    return df

