# app.py — Professional Weather Dashboard (ALL features)
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

import io
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.io as pio
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from reportlab.lib.pagesizes import A4
from sklearn.metrics import root_mean_squared_error, mean_absolute_error, r2_score
from PIL import Image
import streamlit as st

# ---------------------------
# PAGE CONFIG
# ---------------------------
st.set_page_config(page_title="Weather Trends — Pro Dashboard",
                   layout="wide", initial_sidebar_state="expanded")

# local background path (preferred)
LOCAL_BG = os.path.join("assets", "bg.jpg")
REMOTE_BG = "https://images.unsplash.com/photo-1501973801540-537f08ccae7f?auto=format&fit=crop&w=1600&q=80"

# ---------------------------
# STYLES (dark-glass theme)
# ---------------------------
st.markdown(
    f"""
    <style>
    :root {{
      --muted:#98a0a7;
      --accent:#0b6ef6;
      --glass: rgba(20,20,25,0.66);
    }}
    .stApp {{
        background-image: url("{LOCAL_BG if os.path.exists(LOCAL_BG) else REMOTE_BG}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        color: #e8eef6;
    }}
    .panel {{
        background: linear-gradient(180deg, rgba(255,255,255,0.06), rgba(255,255,255,0.03));
        border-radius: 12px;
        padding: 18px;
        box-shadow: 0 6px 24px rgba(0,0,0,0.45);
        color: #e8eef6;
    }}
    .title {{font-size:36px; font-weight:800; margin:0;}}
    .subtitle {{color:var(--muted); margin-top:6px; margin-bottom:6px; font-size:14px;}}
    .kpi {{padding:10px; border-radius:8px; background: rgba(255,255,255,0.04);}}
    .small {{color:var(--muted); font-size:13px;}}
    .btn-hidden {{display:none;}}
    </style>
    """, unsafe_allow_html=True
)

# ---------------------------
# HELPERS
# ---------------------------
def compute_tavg_if_needed(df):
    if "tavg" not in df.columns:
        if {"tmin", "tmax"}.issubset(df.columns):
            df["tavg"] = (df["tmin"] + df["tmax"]) / 2.0
        else:
            raise ValueError("CSV must contain tavg or both tmin and tmax.")
    return df

def fig_to_png_bytes(fig, scale=2):
    # use kaleido to export
    img_bytes = pio.to_image(fig, format="png", scale=scale)
    return img_bytes

def save_pdf_with_images(filename, title, kp_text, images_bytes_list):
    # Create a PDF (A4) and embed images
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4
    # title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(36, height-36, title)
    c.setFont("Helvetica", 10)
    c.drawString(36, height-56, kp_text)
    y = height - 100
    for b in images_bytes_list:
        # write image bytes to temp
        img = Image.open(io.BytesIO(b)).convert("RGB")
        # resize to fit width margin
        max_w = width - 72
        ratio = max_w / img.width
        new_w, new_h = int(img.width * ratio), int(img.height * ratio)
        img = img.resize((new_w, new_h))
        tmp_path = "tmp_pdf_image.jpg"
        img.save(tmp_path, format="JPEG", quality=85)
        c.drawImage(tmp_path, 36, y-new_h, width=new_w, height=new_h)
        y = y - new_h - 20
        if y < 120:
            c.showPage()
            y = height - 80
    c.save()
    # cleanup
    if os.path.exists("tmp_pdf_image.jpg"):
        os.remove("tmp_pdf_image.jpg")

# ---------------------------
# SIDEBAR CONTROLS
# ---------------------------
with st.sidebar:
    st.header("Controls")
    st.markdown("Upload CSV files (multiple allowed) or use the sample dataset.")
    uploaded_files = st.file_uploader("Upload CSV(s)", accept_multiple_files=True, type=["csv"])
    use_sample = st.checkbox("Use sample dataset (Nanjing weather)", value=True)
    rolling_days = st.slider("Rolling average days", 1, 30, 7)
    model_choice = st.selectbox("Model", ["RandomForest", "LinearRegression"])
    run_cv = st.checkbox("Run time-series CV (slow for long data)", value=True)
    cv_splits = st.number_input("CV splits (TimeSeriesSplit)", min_value=2, max_value=10, value=5)
    enable_pdf = st.checkbox("Enable PDF report export", value=True)
    anomaly_z = st.slider("Anomaly z-score threshold", 2.0, 4.0, 3.0)
    st.markdown("---")
    st.caption("CSV must contain 'date' and 'tavg' or 'tmin'/'tmax'.")

# ---------------------------
# LOAD DATA (multi-file)
# ---------------------------
data_dict = {}
if use_sample and not uploaded_files:
    sample_path = os.path.join("data", "sample_city_weather.csv")
    if os.path.exists(sample_path):
        df = pd.read_csv(sample_path)
        df['date'] = pd.to_datetime(df['date'])
        df = compute_tavg_if_needed(df)
        data_dict["Nanjing"] = df
else:
    for f in uploaded_files or []:
        try:
            df = pd.read_csv(f)
            df['date'] = pd.to_datetime(df['date'])
            df = compute_tavg_if_needed(df)
            key = os.path.splitext(f.name)[0]
            data_dict[key] = df
        except Exception as e:
            st.sidebar.error(f"Failed to read {f.name}: {e}")

if not data_dict:
    st.info("Upload at least one CSV or enable the Nanjing sample dataset.")
    st.stop()

city = st.selectbox("Select dataset", list(data_dict.keys()))
df_full = data_dict[city].sort_values("date").reset_index(drop=True)

# ---------------------------
# HEADER + KPIs
# ---------------------------
col_h1, col_h2 = st.columns([3,1])
with col_h1:
    st.markdown(f'<div class="panel"><h1 class="title">🌦️ Professional Weather Dashboard — {city}</h1><div class="subtitle">Dark-theme, multi-city, forecasting, anomalies, and PDF reporting</div></div>', unsafe_allow_html=True)
with col_h2:
    s = df_full['date'].min().date()
    e = df_full['date'].max().date()
    days = (e - s).days + 1
    mean_temp = df_full['tavg'].mean()
    total_prcp = df_full['prcp'].sum() if 'prcp' in df_full.columns else np.nan
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown(f'<div class="kpi"><strong>Range</strong><div class="small">{s} → {e} • {days} days</div></div>', unsafe_allow_html=True)
    st.markdown(f'<div style="height:8px"></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="kpi"><strong>Mean Temp</strong><div class="small">{mean_temp:.2f} °C</div></div>', unsafe_allow_html=True)
    st.markdown(f'<div style="height:8px"></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="kpi"><strong>Total Prcp</strong><div class="small">{(total_prcp if not np.isnan(total_prcp) else "--")}</div></div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------
# Date range selection
# ---------------------------
min_d = df_full['date'].min().date()
max_d = df_full['date'].max().date()
start = st.date_input("Start date", min_d)
end = st.date_input("End date", max_d)
if start > end:
    st.error("Start must be before end")
    st.stop()
df_sel = df_full[(df_full['date'] >= pd.to_datetime(start)) & (df_full['date'] <= pd.to_datetime(end))].copy()
if df_sel.empty:
    st.warning("No data in this range.")
    st.stop()

# ---------------------------
# Anomaly detection (z-score)
# ---------------------------
df_sel['tavg_z'] = (df_sel['tavg'] - df_sel['tavg'].mean()) / df_sel['tavg'].std(ddof=0)
df_sel['anomaly'] = df_sel['tavg_z'].abs() > anomaly_z
anomaly_count = df_sel['anomaly'].sum()

# ---------------------------
# Charts
# ---------------------------
st.markdown("---")
left, right = st.columns([2,1])
with left:
    st.subheader("Temperature (interactive) — with rolling average & anomalies")
    df_sel['tavg_roll'] = df_sel['tavg'].rolling(rolling_days, min_periods=1).mean()
    fig = px.line(df_sel, x='date', y='tavg', labels={'tavg':'Avg Temp (°C)'}, title="Daily Average Temperature")
    fig.add_scatter(x=df_sel['date'], y=df_sel['tavg_roll'], mode='lines', name=f'{rolling_days}d rolling', line=dict(dash='dash'))
    # anomalies overlay
    if anomaly_count > 0:
        fig.add_scatter(x=df_sel.loc[df_sel['anomaly'],'date'],
                        y=df_sel.loc[df_sel['anomaly'],'tavg'],
                        mode='markers', name='Anomalies', marker=dict(color='red', size=10, symbol='x'))
    st.plotly_chart(fig, use_container_width=True, height=520)

    # precipitation if available
    if 'prcp' in df_sel.columns:
        st.subheader("Precipitation")
        fig2 = px.bar(df_sel, x='date', y='prcp', title="Daily Precipitation (mm)")
        st.plotly_chart(fig2, use_container_width=True, height=220)

with right:
    st.subheader("Monthly Averages & Distribution")
    monthly = df_sel.copy()
    monthly['month'] = monthly['date'].dt.to_period('M').astype(str)
    mon = monthly.groupby('month')['tavg'].mean().reset_index()
    fig_m = px.bar(mon, x='month', y='tavg', title="Monthly avg temp")
    st.plotly_chart(fig_m, use_container_width=True, height=250)

    st.subheader("Distribution")
    fig_h = px.histogram(df_sel, x='tavg', nbins=30, title="Temperature distribution")
    st.plotly_chart(fig_h, use_container_width=True, height=250)

# ---------------------------
# Multi-city correlation (if multiple datasets)
# ---------------------------
if len(data_dict) > 1:
    st.markdown("---")
    st.subheader("Multi-city comparison & correlation")
    # compute monthly mean per city and correlation matrix
    month_frames = {}
    for name, d in data_dict.items():
        tmp = d.copy()
        tmp['month'] = tmp['date'].dt.to_period('M').astype(str)
        mon_avg = tmp.groupby('month')['tavg'].mean().rename(name)
        month_frames[name] = mon_avg
    mon_df = pd.concat(month_frames, axis=1)
    mon_df = mon_df.dropna(axis=0, how='any')
    if not mon_df.empty:
        corr = mon_df.corr()
        st.write("Monthly mean temperature correlation between datasets:")
        st.dataframe(corr.round(3))
        fig_corr = px.imshow(corr, text_auto=True, color_continuous_scale='RdBu', title="Correlation matrix")
        st.plotly_chart(fig_corr, use_container_width=True, height=400)
    else:
        st.info("Not enough overlapping months across datasets to compute correlation.")

# ---------------------------
# MODELING & CV (RandomForest or Linear)
# ---------------------------
st.markdown("---")
st.subheader("Modeling & Time-series CV")

# prepare lag features to predict next-day tavg
df_model = df_full[['date','tavg']].copy().sort_values('date').reset_index(drop=True)
df_model['lag1'] = df_model['tavg'].shift(1)
df_model['lag2'] = df_model['tavg'].shift(2)
df_model = df_model.dropna().reset_index(drop=True)

if len(df_model) < 20:
    st.info("Not enough data for modeling (need at least 20 rows after lag).")
else:
    X = df_model[['lag1','lag2']].values
    y = df_model['tavg'].values

    if model_choice == "RandomForest":
        model = RandomForestRegressor(n_estimators=200, random_state=42)
    else:
        model = LinearRegression()

    # time-series CV
    if run_cv:
        tscv = TimeSeriesSplit(n_splits=min(cv_splits, 5))
        rmses, maes, r2s = [], [], []
        fold = 0
        preds_all = np.zeros_like(y)
        for train_idx, test_idx in tscv.split(X):
            fold += 1
            Xtr, Xte = X[train_idx], X[test_idx]
            ytr, yte = y[train_idx], y[test_idx]
            model.fit(Xtr, ytr)
            yhat = model.predict(Xte)
            preds_all[test_idx] = yhat
            rmses.append(mean_squared_error(yte, yhat, squared=False))
            maes.append(mean_absolute_error(yte, yhat))
            rmses.append(root_mean_squared_error(yte, yhat))
        st.write("CV Results (TimeSeriesSplit)")
        cv_df = pd.DataFrame({
            "fold": list(range(1, len(rmses)+1)),
            "rmse": [round(x,3) for x in rmses],
            "mae": [round(x,3) for x in maes],
            "r2": [round(x,3) for x in r2s],
        })
        st.dataframe(cv_df)
        st.write("CV mean RMSE:", round(np.mean(rmses),3))
        # plot actual vs CV-pred
        df_cv_plot = df_model.copy()
        df_cv_plot['pred_cv'] = preds_all
        fig_cv = px.line(df_cv_plot, x='date', y=['tavg','pred_cv'], labels={'value':'Temp °C','variable':'Series'}, title="Actual vs CV-predicted (folds)")
        st.plotly_chart(fig_cv, use_container_width=True, height=360)
    else:
        # train on full
        model.fit(X,y)
        st.success("Model trained on full dataset.")

    # feature importance (if RF)
    if model_choice == "RandomForest":
        if hasattr(model, "feature_importances_"):
            fi = model.feature_importances_
            fi_df = pd.DataFrame({"feature": ['lag1','lag2'], "importance": fi})
            st.subheader("Feature importances")
            st.bar_chart(fi_df.set_index('feature')['importance'])

    # predict next-day using last two days
    last_two = df_full[['tavg']].iloc[-2:].tavg.values
    if len(last_two) >= 2:
        Xnext = np.array([last_two[-1], last_two[-2]]).reshape(1,-1)
        pred_next = model.predict(Xnext)[0]
        st.success(f"Predicted next-day avg temp: {pred_next:.2f} °C")
    else:
        st.info("Not enough history for next-day prediction.")

# ---------------------------
# DOWNLOADS & PDF
# ---------------------------
st.markdown("---")
st.subheader("Export & Report")

# prepare images for report
images_bytes = []
try:
    images_bytes.append(fig_to_png_bytes(fig))
    if 'fig2' in locals():
        images_bytes.append(fig_to_png_bytes(fig2))
    images_bytes.append(fig_to_png_bytes(fig_h))
except Exception as e:
    # if kaleido not available or image export fails, ignore
    st.info("PNG export may be limited (kaleido required): " + str(e))

# CSV download
csv_bytes = df_sel.to_csv(index=False).encode('utf-8')
st.download_button("Download filtered CSV", csv_bytes, file_name=f"{city}_filtered.csv")

# chart PNG download
try:
    if images_bytes:
        st.download_button("Download dashboard images as PNG (first)", images_bytes[0], file_name=f"{city}_main_chart.png", mime="image/png")
except Exception:
    pass

# PDF generation
if enable_pdf and images_bytes:
    pdf_path = f"{city}_report.pdf"
    kp_text = f"Dataset: {city} | Range: {start} → {end} | Mean temp: {mean_temp:.2f} °C | Anomalies: {anomaly_count}"
    save_pdf_with_images(pdf_path, f"Weather Report — {city}", kp_text, images_bytes)
    with open(pdf_path, "rb") as f:
        pdf_bytes = f.read()
        st.download_button("Download PDF report", pdf_bytes, file_name=pdf_path, mime="application/pdf")
    # cleanup temp pdf (keeps it in case user wants)
else:
    if not enable_pdf:
        st.info("PDF export disabled in sidebar.")
    else:
        st.info("PDF export is not available (no chart images captured).")

st.markdown("<div style='color:var(--muted); font-size:12px'>Built-for-demo: ask me to further customize (LSTM, cross-site deploy, dashboard auth, or a prettier designed theme).</div>", unsafe_allow_html=True)
