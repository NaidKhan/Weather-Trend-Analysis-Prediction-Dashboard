# predictor.py
import numpy as np
import pandas as pd
from datetime import timedelta


def predict_next_day_temp(df):
    """Return (prediction, model_info).

    This fits a simple linear model on date ordinal -> tavg and predicts the next day.
    model_info is a small dict containing slope/intercept and the predicted date.
    """
    if 'tavg' not in df.columns:
        raise ValueError('DataFrame must contain a tavg column')
    df2 = df.dropna(subset=['tavg']).copy()
    if df2.empty:
        raise ValueError('No temperature data to train on')

    # Convert dates to numeric (ordinal)
    x = df2['date'].map(pd.Timestamp.toordinal).values.astype(float)
    y = df2['tavg'].values.astype(float)

    if len(x) < 2:
        # not enough data for fit — return last value
        pred = float(y[-1])
        model = {'method': 'last_value'}
        return pred, model

    # fit 1-degree polynomial
    p = np.polyfit(x, y, 1)
    slope, intercept = p[0], p[1]

    next_date = df2['date'].max() + timedelta(days=1)
    xnext = float(next_date.toordinal())
    pred = float(np.polyval(p, xnext))
    model = {'method': 'polyfit', 'slope': float(slope), 'intercept': float(intercept), 'pred_date': str(next_date.date())}
    return pred, model

import numpy as np
from sklearn.linear_model import LinearRegression

def predict_next_day_temp(df):
    """
    Simple linear regression using day index -> tavg.
    Returns (predicted_temp, model_object)
    """
    df = df.dropna(subset=['tavg']).reset_index(drop=True)
    X = np.arange(len(df)).reshape(-1,1)
    y = df['tavg'].values
    if len(X) < 3:
        raise ValueError("Not enough data to train predictor (need at least 3 rows).")
    model = LinearRegression().fit(X, y)
    next_idx = np.array([[len(df)]])
    pred = model.predict(next_idx)[0]
    return float(pred), model
