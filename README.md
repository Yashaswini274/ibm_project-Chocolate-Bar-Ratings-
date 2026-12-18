# 🍫 Chocolate Bar Ratings — Data Analysis Report

> **MCA · 1st Year &nbsp;|&nbsp; Roll: 26250217 &nbsp;|&nbsp; Yashaswini &nbsp;|&nbsp; 19 December 2026**

A fully self-contained, single-file HTML data analysis report on the **Manhattan Chocolate Society** chocolate bar ratings dataset. The project cleans raw data, computes statistics, generates 20+ charts, and renders an interactive browser-based report with an **AI chat assistant** powered by the Groq API.

---

## 📋 Table of Contents

- [Project Overview](#project-overview)
- [Dataset](#dataset)
- [Project Structure](#project-structure)
- [Report Sections](#report-sections)
- [How to Run](#how-to-run)
- [Requirements](#requirements)
- [AI Assistant](#ai-assistant)
- [Output](#output)
- [Screenshots](#screenshots)

---

## Project Overview

This project performs end-to-end exploratory data analysis on 1,795 expert chocolate bar reviews collected between 2006 and 2017. The analysis covers:

- Raw data inspection and quality audit
- Data cleaning with documented before/after steps
- Distribution analysis for all numerical and categorical columns
- Correlation analysis between all column pairs
- Key performance indicators summarising the dataset
- A fully rendered, shareable HTML report (no server needed — open in any browser)
- An in-page AI chat assistant that can answer questions about the data

---

## Dataset

| Property | Value |
|---|---|
| **Name** | Flavors of Cacao |
| **Source** | [Kaggle — rtatman/chocolate-bar-ratings](https://www.kaggle.com/datasets/rtatman/chocolate-bar-ratings) |
| **File** | `data/flavors_of_cacao.csv` |
| **Rows** | 1,795 |
| **Columns** | 9 |
| **Time span** | 2006 – 2017 |

### Columns

| Column | Type | Description |
|---|---|---|
| `Company` | Categorical | Chocolate manufacturer name |
| `Bean_Origin_Bar` | Categorical | Specific bean origin or bar name |
| `REF` | Numerical | Internal review reference number |
| `Review_Date` | Numerical | Year the bar was reviewed |
| `Cocoa_Percent` | Numerical | Cocoa content percentage |
| `Company_Location` | Categorical | Country where the company is based |
| `Rating` | Numerical | Expert rating (1.0 – 5.0) |
| `Bean_Type` | Categorical | Cacao bean variety |
| `Broad_Bean_Origin` | Categorical | Geographic region of bean origin |

---

## Project Structure

```
ibm project/
│
├── data/
│   └── flavors_of_cacao.csv      # Raw dataset
│
├── output/
│   ├── report.html               # Final self-contained HTML report
│   ├── results.json              # Computed stats exported by analysis.py
│   ├── chart1_rating_distribution.png
│   ├── chart2_top_countries.png
│   ├── chart3_avg_rating_by_country.png
│   ├── chart4_rating_trend.png
│   ├── chart5_cocoa_vs_rating.png
│   ├── chart6_bean_type.png
│   ├── dist_*.png                # Distribution charts (7 files)
│   └── corr_*.png                # Correlation charts (7 files)
│
├── analysis.py                   # Data cleaning, statistics, chart generation
├── build_html.py                 # HTML report builder (reads results.json + charts)
└── README.md                     # This file
```

---

## Report Sections

The generated `output/report.html` contains the following sections, in order:

| # | Section | Contents |
|---|---|---|
| — | **Right Panel** | Student details, project title, description, Kaggle data source link |
| — | **Summary KPI Strip** | 5 top-line numbers at a glance |
| 1 | **About the Data** | Dataset description, meta pills, data preview table (7 rows fixed + scrollable), column colour coding, per-column descriptions |
| 2 | **Key Performance Indicators** | 18 KPI cards across 3 themed rows: Dataset Overview, Rating Quality, Cocoa & Correlation |
| 3 | **Data Cleaning** | 6 quality checks with before/after boxes, action descriptions, and a summary strip |
| 4 | **Data Distribution** | Histogram + box plot for each of 4 numerical columns; top-N bar charts for 3 categorical columns; stat pills (mean, median, std, IQR, skewness, kurtosis, outliers) |
| 5 | **Data Correlation** | Pearson r heatmap, scatter plots with regression lines, grouped box plots, mean-rating bar charts per categorical column, key insights table |
| 6 | **Rating Statistics** | Descriptive stats cards |
| 7 | **Charts** | Rating trend over time, top countries, cocoa vs rating scatter, bean type distribution |
| — | **AI Chat Assistant** | Floating chat widget — enter a Groq API key to ask questions about the data |

---

## How to Run

### 1. Install dependencies

```bash
pip install pandas numpy matplotlib
```

### 2. Run the analysis

This cleans the data, computes all statistics, and generates 20 chart PNGs into `output/`:

```bash
python analysis.py
```

### 3. Build the HTML report

This reads `output/results.json` and all chart PNGs, embeds them as base64 data URIs, and writes a single self-contained `output/report.html`:

```bash
python build_html.py
```

### 4. Open the report

```bash
# Windows
start output/report.html

# macOS
open output/report.html

# Linux
xdg-open output/report.html
```

Or simply double-click `output/report.html` in your file explorer. No web server needed.

---

## Requirements

| Package | Purpose |
|---|---|
| `pandas` | Data loading, cleaning, groupby statistics |
| `numpy` | Polynomial regression for scatter trend lines |
| `matplotlib` | All chart generation (20+ PNG files) |

Python 3.9+ recommended. No `scipy` or other extra packages required.

```bash
pip install pandas numpy matplotlib
```

---

## AI Assistant

The report includes a floating **🤖 AI Data Assistant** button (bottom-right corner). It uses the [Groq API](https://console.groq.com) to answer questions about the dataset using the `llama-3.1-8b-instant` model.

### Setup

1. Get a **free** Groq API key at [console.groq.com/keys](https://console.groq.com/keys) (no credit card required)
2. Open the report in a browser
3. Click the 🤖 button
4. Paste your API key and click **Save**
5. Ask any question about the data

### Privacy

- The API key is stored **only in `sessionStorage`** — it is never written to disk, never sent anywhere except directly to Groq's API, and is automatically cleared when the browser tab is closed.
- All API calls go directly from your browser to `api.groq.com` — no backend server is involved.

### Example questions

- *"Which country produces the highest-rated chocolate?"*
- *"What is the correlation between cocoa percentage and rating?"*
- *"Which bean type scores best on average?"*
- *"What data cleaning was done on Bean_Type?"*
- *"What does the rating distribution look like?"*

---

## Output

After running both scripts, the `output/` directory contains:

| File | Description |
|---|---|
| `report.html` | ✅ Main deliverable — fully self-contained, ~1.3 MB |
| `results.json` | All computed statistics in machine-readable JSON |
| `chart1_rating_distribution.png` | Rating histogram |
| `chart2_top_countries.png` | Top 10 countries by bar count |
| `chart3_avg_rating_by_country.png` | Average rating by country |
| `chart4_rating_trend.png` | Rating trend over years |
| `chart5_cocoa_vs_rating.png` | Cocoa % vs rating scatter |
| `chart6_bean_type.png` | Bean type distribution |
| `dist_rating.png` | Rating histogram + box plot |
| `dist_cocoa.png` | Cocoa % histogram + box plot |
| `dist_ref.png` | REF histogram + box plot |
| `dist_review_date.png` | Review year histogram + box plot |
| `dist_company_location.png` | Top 15 company locations |
| `dist_bean_type.png` | Top 10 bean types |
| `dist_broad_bean_origin.png` | Top 15 bean origins |
| `corr_heatmap.png` | 4×4 Pearson correlation heatmap |
| `corr_cocoa_rating.png` | Cocoa % vs rating scatter + regression |
| `corr_date_rating.png` | Review year vs rating scatter + regression |
| `corr_cocoa_boxplot.png` | Rating by cocoa % bucket box plots |
| `corr_location_rating.png` | Average rating by company location |
| `corr_beantype_rating.png` | Average rating by bean type |
| `corr_bbo_rating.png` | Average rating by broad bean origin |

---

## Key Findings

- **Mean rating** is **3.19 / 5.0** — most bars cluster between 2.5 and 4.0
- **66–70% cocoa** bars score highest on average (3.285); **>80% cocoa** scores lowest (2.836)
- **Ratings improved slightly over time** (r = +0.10 with review year)
- **Cocoa % has a weak negative correlation with rating** (r = −0.165)
- **Australia, Switzerland and Italy** produce the highest-rated bars on average
- **Amedei** (Italy) is the best-rated company with ≥ 5 bars reviewed (avg 3.85)
- **Venezuelan and Ecuadorian** beans are the most commonly used origins
- **Brazilian and Madagascan** beans produce the highest-rated bars

---

*Built with Python · pandas · matplotlib · IBM Bob*
