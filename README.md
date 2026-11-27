# 🌦️ Weather Trend Analysis & Prediction Dashboard

An interactive, multi-city weather analytics dashboard built with **Python, Streamlit, Pandas, and Plotly**. The project explores historical weather patterns, visualizes temperature and precipitation trends, compares cities, and provides a foundation for weather prediction.

## 📌 Project Overview

The Weather Trend Analysis & Prediction Dashboard is designed to analyze historical weather data and present meaningful insights through interactive visualizations.

The application allows users to explore temperature distributions, understand relationships between weather variables, examine seasonal patterns, compare cities, view geographical information, and export weather datasets.

## ✨ Key Features

### 1. Weather Trend Analysis
- Daily temperature trend visualization.
- 7-day rolling average temperature.
- Monthly temperature distribution.
- Cumulative precipitation analysis.

### 2. Statistical Analysis
- Temperature distribution analysis.
- Weather variable correlation matrix.
- Temperature and precipitation relationship analysis.
- Monthly temperature comparisons.

### 3. Multi-City Comparison
- Compare weather patterns across available cities.
- Visualize differences in temperature trends.
- Explore comparative weather statistics.

### 4. Geographical Weather Visualization
- Interactive weather map.
- Display city locations using geographical coordinates.
- View location-related weather information.

### 5. Data Management & Export
- View historical weather records.
- Explore temperature and precipitation variables.
- Export combined weather datasets in CSV format.

### 6. Prediction Module
- Includes a dedicated prediction module within the project source code.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive dashboard |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical operations |
| Plotly | Interactive visualizations |
| Matplotlib | Data visualization |
| Scikit-learn | Machine learning support |
| Git & GitHub | Version control |

## 📂 Project Structure

```text
Weather-Trend-Analysis-Prediction-Dashboard/
│
├── .streamlit/
│   └── config.toml
│
├── assets/
│
├── data/
│   └── Beijing_weather.csv
│
├── notebooks/
│
├── scripts/
│   ├── exec_diag.py
│   └── import_diag.py
│
├── src/
│   ├── analysis.py
│   ├── data_loader.py
│   ├── plotter.py
│   └── predictor.py
│
├── app.py
├── run_demo.py
├── requirements.txt
├── monthly_temp_plot.html
├── temp_line.png
└── README.md
```

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.9 or later
- Git
- Visual Studio Code (recommended)

### Step 1: Clone the Repository

```bash
git clone https://github.com/NaidKhan/Weather-Trend-Analysis-Prediction-Dashboard.git
```

### Step 2: Navigate to the Project

```bash
cd Weather-Trend-Analysis-Prediction-Dashboard
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Environment

**Windows:**

```powershell
venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Dashboard

```bash
python -m streamlit run app.py
```

The dashboard will open in your browser, usually at:

```text
http://localhost:8501
```

## 📊 Dashboard Sections

The application includes four main navigation sections:

1. **Trends:** Explore historical weather patterns and visualizations.
2. **Compare Cities:** Compare weather trends across available cities.
3. **Map:** Explore geographical weather information where coordinates are available.
4. **Data / Export:** Inspect weather records and download combined datasets.
## 📸 Dashboard Screenshots

### Dashboard Overview
![Dashboard Overview](screenshots/dashboard-overview.png)

### Temperature Trends
![Temperature Trends](screenshots/temperature-trends.png)

### City Comparison
![City Comparison](screenshots/city-comparison.png)

### Weather Map
![Weather Map](screenshots/weather-map.png)

### Data Export
![Data Export](screenshots/data-export.png)

## 📤 Exported Data

The application supports CSV export, allowing users to download combined weather records for further analysis.

Example exported file:

```text
combined_cities.csv
```

## 🎯 Project Objectives

- Analyze historical weather patterns.
- Identify temperature and precipitation trends.
- Explore relationships between weather variables.
- Compare weather conditions across cities.
- Present weather information through interactive visualizations.
- Provide a foundation for data-driven weather prediction.

## 👨‍💻 Author

**Naid Khan**

GitHub: [@NaidKhan](https://github.com/NaidKhan)

## 📜 License

This project is intended for educational and academic purposes.