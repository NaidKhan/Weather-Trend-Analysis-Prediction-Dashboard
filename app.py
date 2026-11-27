# app.py — Upgraded: multi-city, background image, many charts, city details
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.io as pio
import streamlit as st

# ---------- Visual style + Nanjing metadata ----------
import base64
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# ------------------- Custom UI Fix -------------------
st.markdown("""
<style>

/* ---------------- Global dashboard background ---------------- */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #002b45 !important;   /* deep blue */
    color: #ffffff !important;              /* white text */
}

/* ---------------- Fix top white header bar ---------------- */
[data-testid="stHeader"] {
    background-color: #001f33 !important;
    color: white !important;
    height: 3rem;
    box-shadow: none !important;
    border-bottom: 1px solid rgba(255,255,255,0.15);
}

/* Remove the transparent white overlay */
[data-testid="stHeader"] div {
    background-color: transparent !important;
}

/* ---------------- Sidebar styling ---------------- */
[data-testid="stSidebar"] {
    background-color: #003856 !important;
    color: white !important;
}

/* Sidebar text */
[data-testid="stSidebar"] * {
    color: #ffffff !important;
    font-weight: 500;
}

/* Sidebar sliders */
div.stSlider > div[data-baseweb="slider"] {
    color: white !important;
}

/* Sidebar checkbox labels */
.stCheckbox label {
    color: white !important;
}

/* Sidebar section headers */
h2, h3, h4 {
    color: white !important;
}

/* ---------------- Tabs at top (Trends / Compare / Map / Export) ---------------- */
.stTabs [data-baseweb="tab"] {
    color: #eeeeee !important;
    font-weight: 600 !important;
}

.stTabs [data-baseweb="tab"][aria-selected="true"] {
    color: #ff6f6f !important;               /* highlight red */
    border-bottom: 3px solid #ff6f6f !important;
}

/* ---------------- Cards / Panels ---------------- */
div[data-testid="stMarkdown"], .stMarkdown {
    color: white !important;
}

/* Make plot titles white */
.js-plotly-plot .gtitle {
    fill: white !important;
}

</style>
""", unsafe_allow_html=True)
# ---------------------------------------------------------


# 1) CSS to style app background and sidebar
_app_css = f"""
<style>
/* page background */
[data-testid="stAppViewContainer"] > .main {{
  background-image: url("/assets/bg.jpg");
  background-size: cover;
  background-attachment: fixed;
  background-position: center;
}}

/* overlay a subtle dark layer so content is readable */
[data-testid="stAppViewContainer"] > .main::before {{
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(3,25,33,0.6), rgba(3,25,33,0.6));
  z-index: 0;
  pointer-events: none;
}}

/* ensure main content sits above overlay */
[data-testid="stAppViewContainer"] .block-container {{
  position: relative;
  z-index: 1;
}}

/* Sidebar look */
[data-testid="stSidebar"] {{
  background: linear-gradient(180deg, rgba(2,30,36,0.98), rgba(4,45,56,0.98));
  color: #fff;
}}
[data-testid="stSidebar"] .css-1d391kg {{
  padding: 28px 18px;
}}

/* Rounded cards and headers */
.stButton > button {{
  border-radius: 10px;
}}
h1, h2, h3 {{
  color: #e6fcff;
}}
/* smaller text color */
.css-14xtw13 {{ color: #cfeff4; }}
</style>
"""
st.markdown(_app_css, unsafe_allow_html=True)

# 2) City metadata - add or extend for other cities later
city_metadata = {
    "Nanjing": {
        "country": "China",
        "lat": 32.0603,
        "lon": 118.7969,
        "population": "8.5M (approx.)",
        "timezone": "Asia/Shanghai",
        "notes": "Nanjing — historic capital, continental climate. Main focus city for this dashboard."
    },
    # add more cities if you want:
    # "Beijing": {...}
}

# 3) Helper plotting functions

def plot_rolling_mean(df, window=7, title="Rolling mean temperature"):
    df = df.sort_values("date")
    df["tavg_roll"] = df["tavg"].rolling(window=window, min_periods=1).mean()
    fig = px.line(df, x="date", y="tavg_roll", title=f"{title} ({window}d window)")
    fig.update_layout(margin=dict(t=30,l=0,r=0,b=0), template="plotly_dark")
    return fig

def plot_histogram(df, col="tavg", title="Temperature distribution"):
    if col not in df.columns:
        return None
    fig = px.histogram(df, x=col, nbins=20, title=title)
    fig.update_layout(margin=dict(t=30,l=0,r=0,b=0), template="plotly_dark")
    return fig

def plot_corr_heatmap(df, cols=None, title="Correlation"):
    if cols is None:
        cols = [c for c in ["tavg","tmin","tmax","prcp"] if c in df.columns]
    if len(cols) < 2:
        return None
    corr = df[cols].corr()
    fig = px.imshow(corr, text_auto=True, title=title)
    fig.update_layout(margin=dict(t=30,l=0,r=0,b=0), template="plotly_dark")
    return fig


# -------------------- CONFIG --------------------
st.set_page_config(page_title="Weather Trends — Multi-city Dashboard",
                   layout="wide", initial_sidebar_state="expanded")

# -------------------- CSS + background image (uses assets/bg.jpg if exists) --------------------
BG_PATH = os.path.join("assets", "bg.jpg")
bg_css = ""
if os.path.exists(BG_PATH):
    # use the local image as background
    bg_css = f"background-image: url('/assets/bg.jpg'); background-size: cover; background-position: center;"
else:
    # fallback gradient
    bg_css = "background: linear-gradient(135deg,#092033 0%, #093a53 45%, #082b45 100%);"

st.markdown(f"""
<style>
/* App background */
.stApp {{
    {bg_css}
    background-attachment: fixed;
    color: #e6eef6;
    font-family: "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
}}

/* Panels */
.panel {{
    background: rgba(255,255,255,0.06);
    padding: 16px;
    border-radius: 12px;
    box-shadow: 0 6px 24px rgba(0,0,0,0.55);
    margin-bottom: 16px;
}}

/* Sidebar */
section[data-testid="stSidebar"] {{
  background: linear-gradient(180deg,#052535,#063b52);
  color: #e6eef6;
  border-right: 1px solid rgba(255,255,255,0.03);
}}
section[data-testid="stSidebar"] .stButton > button {{ color: #092033; }}

/* Title */
.title {{ font-size: 34px; font-weight: 800; color: #fff; margin: 0 0 6px 0; }}
.subtitle {{ color: #d0e6ef; margin-bottom: 10px; }}

/* KPI styling */
[data-testid="stMetricValue"] {{ font-size: 26px; color: #4fd1c5; font-weight:700; }}
[data-testid="stMetricLabel"] {{ color:#bcd3d9; }}
</style>
""", unsafe_allow_html=True)

# -------------------- Helpers --------------------
def compute_tavg_if_needed(df):
    if "tavg" not in df.columns:
        if {"tmin","tmax"}.issubset(df.columns):
            df["tavg"] = (df["tmin"] + df["tmax"])/2.0
        else:
            raise ValueError("CSV must contain 'tavg' or both 'tmin' and 'tmax'.")
    return df

def df_to_csv_bytes(df):
    return df.to_csv(index=False).encode('utf-8')

def fig_to_png_bytes(fig):
    try:
        return pio.to_image(fig, format="png")
    except Exception as e:
        raise RuntimeError("kaleido required for PNG export: " + str(e))

# -------------------- Sidebar --------------------
with st.sidebar:
    st.title("Controls")
    st.markdown("Upload CSV(s) for city data. Filenames are used as city names.")
    uploaded = st.file_uploader("Upload CSV files (multiple)", accept_multiple_files=True, type="csv")
    use_sample = st.checkbox("Use built-in sample (Nanjing weather) (if no uploads)", value=True)
    st.markdown("---")
    st.subheader("Chart & analysis options")
    rolling_window = st.slider("Rolling average window (days)", 1, 30, value=7)
    anomaly_z = st.slider("Anomaly z-score threshold", 2.0, 4.0, value=3.0)
    st.markdown("Show charts")
    show_line = st.checkbox("Line + rolling", value=True)
    show_cumpr = st.checkbox("Cumulative precipitation", value=True)
    show_scatter = st.checkbox("Temp vs Precip (scatter)", value=True)
    show_box = st.checkbox("Monthly boxplot", value=True)
    show_heatmap = st.checkbox("Calendar heatmap", value=False)
    show_corr = st.checkbox("Correlation matrix (multi-city)", value=True)
    st.markdown("---")
    st.subheader("City comparison")
    multi_select_mode = st.checkbox("Allow multi-city comparison", value=True)
    st.markdown("---")
    st.subheader("Exports / Model")
    enable_png = st.checkbox("Enable PNG export (kaleido)", value=False)
    enable_model = st.checkbox("Enable simple prediction", value=False)
    st.markdown("---")
    st.caption("CSV columns expected: date, tavg (or tmin,tmax), prcp optional. lat/lon optional for map.")

# -------------------- Load data for cities --------------------
cities = {}  # name -> df
if uploaded:
    for f in uploaded:
        try:
            df = pd.read_csv(f)
            df['date'] = pd.to_datetime(df['date'])



            df = compute_tavg_if_needed(df)
            name = os.path.splitext(f.name)[0]
            cities[name] = df.sort_values('date').reset_index(drop=True)
        except Exception as e:
            st.sidebar.error(f"Failed to load {f.name}: {e}")

# If no uploaded files and sample requested, create sample multiple cities
if not cities and use_sample:
    # create sample city (Nanjing) for demo
    rng = pd.date_range("2025-01-01", periods=365)
    def gen_city(seed, base_temp, seasonal_amp, precip_chance=0.15):
        np.random.seed(seed)
        x = np.arange(len(rng))
        temps = base_temp + seasonal_amp*np.sin(2*np.pi*x/365) + np.random.normal(0,1.2,len(x))
        prcp = np.where(np.random.rand(len(x)) < precip_chance, np.random.choice([0.2,0.5,1.0], size=len(x)), 0.0)
        lat = 30 + seed*5
        lon = 50 + seed*3
        df = pd.DataFrame({"date": rng, "tavg": temps, "prcp": prcp})
        # small chance to add tmin/tmax instead: create both
        df["tmin"] = df["tavg"] - np.random.uniform(1.5,3.5,size=len(df))
        df["tmax"] = df["tavg"] + np.random.uniform(1.5,3.5,size=len(df))
        df["lat"] = lat
        df["lon"] = lon
        return df
    # single example city labelled as Nanjing (used for demos/sample)
    cities["Nanjing"] = gen_city(1, base_temp=15, seasonal_amp=8, precip_chance=0.2)

if not cities:
    st.warning("No data loaded. Upload CSV(s) or enable the Nanjing sample in the sidebar.")
    st.stop()
    st.stop()

# city selection UI
city_names = list(cities.keys())
if multi_select_mode:
    selected = st.sidebar.multiselect("Select city(ies) to view", city_names, default=city_names[:1])
    if not selected:
        selected = [city_names[0]]
else:
    selected = [st.sidebar.selectbox("Select city", city_names, index=0)]

# merge selected small meta
def city_meta(df):
    return {
        "start": df['date'].min().date(),
        "end": df['date'].max().date(),
        "records": len(df),
        "mean_temp": float(df['tavg'].mean()),
        "total_prcp": float(df['prcp'].sum()) if 'prcp' in df.columns else None,
        "has_coords": ('lat' in df.columns and 'lon' in df.columns)
    }

# -------------------- Layout header --------------------
col_head, col_blank = st.columns([4,1])
with col_head:
    st.markdown('<div class="title">🌤️ Multi-City Weather Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Compare cities, visualize trends, export charts, and run simple predictions.</div>', unsafe_allow_html=True)

# -------------------- Overview cards: one per selected city --------------------
st.markdown('<div class="panel">', unsafe_allow_html=True)
st.subheader("City details")
cols = st.columns(len(selected))
for i,name in enumerate(selected):
    df = cities[name]

# ensure date column is datetime
if "date" in df.columns:
    df["date"] = pd.to_datetime(df["date"])

# ---------- Rolling mean (7-day) ----------
st.subheader("Temperature (7-day rolling mean)")
fig_roll = plot_rolling_mean(df, window=7)   # uses helper function
if fig_roll:
    st.plotly_chart(fig_roll, use_container_width=True, height=360)

# ---------- Histogram ----------
st.subheader("Temperature distribution")
fig_hist = plot_histogram(df, col="tavg")
if fig_hist:
    st.plotly_chart(fig_hist, use_container_width=True, height=320)

# ---------- Correlation heatmap ----------
st.subheader("Correlation matrix")
fig_corr = plot_corr_heatmap(df)
if fig_corr:
    st.plotly_chart(fig_corr, use_container_width=True, height=360)


    meta = city_meta(df)
    with cols[i]:
        st.markdown(f"**{name}**")
        st.metric("Date range", f"{meta['start']} → {meta['end']}")
        st.metric("Records", meta['records'])
        st.markdown(f"<div class='small'>Mean temp: <strong>{meta['mean_temp']:.2f} °C</strong></div>", unsafe_allow_html=True)
        if meta['total_prcp'] is not None:
            st.markdown(f"<div class='small'>Total precip: <strong>{meta['total_prcp']:.2f} mm</strong></div>", unsafe_allow_html=True)
        if meta['has_coords']:
            st.markdown("<div class='small'>Contains coordinates (map available)</div>", unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# -------------------- Tabs: Trends + Compare + Map + Data --------------------
tab1, tab2, tab3, tab4 = st.tabs(["Trends", "Compare Cities", "Map (if coords)", "Data / Export"])

# -------------------- Trends tab --------------------
with tab1:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.header("Trends & charts")
    # date window selector (global)
    all_dates = pd.concat([cities[n]['date'] for n in selected])
    min_date = all_dates.min().date()
    max_date = all_dates.max().date()
    d1, d2 = st.date_input("Date range", [min_date, max_date])
    if d1 > d2:
        st.error("Start must be <= End")
    else:
        # pick which single city to render detailed charts for (if more than 1 selected)
        main_city = selected[0]  # default
        if len(selected) > 1:
            main_city = st.selectbox("Pick main city for detailed charts", selected, index=0)
        df_main = cities[main_city]
        df_win = df_main[(df_main['date'] >= pd.to_datetime(d1)) & (df_main['date'] <= pd.to_datetime(d2))].copy()
        if df_win.empty:
            st.info("No rows in selected range for the chosen city.")
        else:
            df_win['roll'] = df_win['tavg'].rolling(rolling_window, min_periods=1).mean()
            df_win['z'] = (df_win['tavg'] - df_win['tavg'].mean()) / (df_win['tavg'].std(ddof=0) or 1)
            df_win['anomaly'] = df_win['z'].abs() > anomaly_z
            # Main line
            if show_line:
                fig = px.line(df_win, x='date', y='tavg', title=f"{main_city} — Daily avg temp", labels={'tavg':'Avg Temp °C'})
                fig.add_scatter(x=df_win['date'], y=df_win['roll'], mode='lines', name=f'{rolling_window}d rolling', line=dict(dash='dash'))
                if df_win['anomaly'].any():
                    fig.add_scatter(x=df_win.loc[df_win['anomaly'],'date'], y=df_win.loc[df_win['anomaly'],'tavg'],
                                    mode='markers', name='Anomalies', marker=dict(color='red', size=8, symbol='x'))
                st.plotly_chart(fig, use_container_width=True, height=450)
                if enable_png:
                    try:
                        png = fig_to_png_bytes(fig)
                        st.download_button("Download main chart PNG", png, file_name=f"{main_city}_main.png", mime="image/png")
                    except Exception as e:
                        st.info("PNG export needs kaleido: " + str(e))
            # Cumulative precipitation
            if show_cumpr and 'prcp' in df_win.columns:
                df_win['cum_prcp'] = df_win['prcp'].cumsum()
                figp = px.line(df_win, x='date', y='cum_prcp', title=f"{main_city} — Cumulative precipitation")
                st.plotly_chart(figp, use_container_width=True, height=300)
            # scatter temp vs precip (safe fallback if statsmodels missing)
            if show_scatter and 'prcp' in df_win.columns:
                try:
                    # try with OLS trendline (requires statsmodels)
                    fig_s = px.scatter(df_win, x='prcp', y='tavg', trendline='ols',
                                       title='Temp vs Precipitation (scatter)')
                except Exception:
                    # fallback without trendline if statsmodels missing
                    fig_s = px.scatter(df_win, x='prcp', y='tavg',
                                       title='Temp vs Precipitation (scatter)')
                    st.info("Trendline not shown (missing statsmodels). Install with: pip install statsmodels")
                st.plotly_chart(fig_s, use_container_width=True, height=300)

            # monthly boxplot + calendar heatmap
            cols = st.columns(2)
            with cols[0]:
                if show_box:
                    df_win['month'] = df_win['date'].dt.to_period('M').astype(str)
                    fig_box = px.box(df_win, x='month', y='tavg', title='Monthly distribution (boxplot)')
                    st.plotly_chart(fig_box, use_container_width=True, height=320)
            with cols[1]:
                if show_heatmap:
                    # create calendar-like heat map: pivot by month and day
                    df_win['day'] = df_win['date'].dt.day
                    df_win['month'] = df_win['date'].dt.to_period('M').astype(str)
                    heat = df_win.pivot_table(index='month', columns='day', values='tavg', aggfunc='mean')
                    fig_heat = px.imshow(heat, title='Month-day heatmap (avg tavg)', aspect='auto')
                    st.plotly_chart(fig_heat, use_container_width=True, height=320)
    st.markdown('</div>', unsafe_allow_html=True)

# -------------------- Compare Cities tab --------------------
with tab2:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.header("Multi-city comparison")
    # overlay selected cities on same date range
    d1c, d2c = st.date_input("Compare range", [min_date, max_date], key="compare_range")
    compare_df = []
    for name in selected:
        df = cities[name]
        df2 = df[(df['date'] >= pd.to_datetime(d1c)) & (df['date'] <= pd.to_datetime(d2c))].copy()
        if df2.empty: continue
        df2 = df2[['date','tavg']].copy()
        df2['city'] = name
        compare_df.append(df2)
    if compare_df:
        allcomp = pd.concat(compare_df)
        figc = px.line(allcomp, x='date', y='tavg', color='city', title="Comparison: daily avg temp")
        st.plotly_chart(figc, use_container_width=True, height=450)
        # correlation of monthly means across cities
        if show_corr and len(selected) > 1:
            mon_means = {}
            for name in selected:
                df = cities[name]
                tmp = df.copy()
                tmp['month'] = tmp['date'].dt.to_period('M').astype(str)
                mon_means[name] = tmp.groupby('month')['tavg'].mean()
            mon_df = pd.concat(mon_means, axis=1).dropna(how='all')
            if mon_df.shape[1] > 1:
                corr = mon_df.corr()
                fig_corr = px.imshow(corr, text_auto=True, title="Monthly mean temp correlation")
                st.plotly_chart(fig_corr, use_container_width=True, height=360)
    else:
        st.info("No overlapping data in selected range to compare.")
    st.markdown('</div>', unsafe_allow_html=True)

# -------------------- Map tab --------------------
with tab3:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.header("Map (if coordinates present)")
    # show city points if lat/lon present
    map_df = []
    for name in selected:
        df = cities[name]
        if 'lat' in df.columns and 'lon' in df.columns:
            last = df.iloc[-1]
            map_df.append({'city': name, 'lat': float(last['lat']), 'lon': float(last['lon']), 'tavg': float(last['tavg'])})
    if map_df:
        mdf = pd.DataFrame(map_df)
        st.map(mdf.rename(columns={'lat':'lat','lon':'lon'})[['lat','lon']])
        st.dataframe(mdf)
    else:
        st.info("No coordinates found in selected city data (need 'lat' and 'lon' columns).")
    st.markdown('</div>', unsafe_allow_html=True)

# -------------------- Data / Export tab --------------------
with tab4:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.header("Data & Export")
    # show full combined dataset for selected cities
    comb = []
    for name in selected:
        df = cities[name].copy()
        df['city'] = name
        comb.append(df)
    if comb:
        comb_df = pd.concat(comb).reset_index(drop=True)
        st.dataframe(comb_df.head(400))
        st.download_button("Download combined CSV", df_to_csv_bytes(comb_df), file_name="combined_cities.csv", mime="text/csv")
    st.markdown('</div>', unsafe_allow_html=True)

# -------------------- Footer --------------------
footer_html = """
<div style='color:rgba(255,255,255,0.8); font-size:12px; padding:8px'>
Built with ❤️ — upload CSVs for multiple cities to compare, or keep the sample data enabled.
</div>
"""
st.markdown(footer_html, unsafe_allow_html=True)
