# plotter.py
import matplotlib.pyplot as plt
import pandas as pd
import os


def plot_temp_line(df, city='City', outpath='temp_line.png'):
    """Save a simple line plot of daily average temperature to `outpath`."""
    if 'tavg' not in df.columns:
        raise ValueError('DataFrame must contain a tavg column')
    plt.figure(figsize=(10, 4))
    plt.plot(df['date'], df['tavg'], '-o', markersize=3)
    plt.title(f'Daily average temperature — {city}')
    plt.xlabel('Date')
    plt.ylabel('Avg temp (°C)')
    plt.tight_layout()
    # ensure directory exists
    os.makedirs(os.path.dirname(outpath) or '.', exist_ok=True)
    plt.savefig(outpath)
    plt.close()


def interactive_monthly(df, out_html='monthly_temp_plot.html'):
    """Create a simple interactive monthly mean temperature plot using Plotly and save as HTML."""
    try:
        import plotly.express as px
    except Exception:
        raise RuntimeError('plotly is required for interactive plots (pip install plotly)')

    if 'tavg' not in df.columns:
        raise ValueError('DataFrame must contain a tavg column')

    df2 = df.copy()
    df2['month'] = df2['date'].dt.to_period('M').astype(str)
    grouped = df2.groupby('month').agg({'tavg': 'mean'}).reset_index()

    fig = px.line(grouped, x='month', y='tavg', markers=True, title='Monthly mean temperature')
    os.makedirs(os.path.dirname(out_html) or '.', exist_ok=True)
    fig.write_html(out_html, include_plotlyjs='cdn')

