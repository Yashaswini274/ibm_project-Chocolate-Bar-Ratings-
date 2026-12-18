"""
Build the HTML results page from Python analysis outputs.
Embeds all charts as base64 data URIs.
"""
import base64, json, os, csv

OUTPUT_DIR = "output"

# Load stats
with open(f"{OUTPUT_DIR}/results.json", "r") as f:
    R = json.load(f)

# Load first 50 rows of raw CSV for the About Data table
_csv_rows = []
with open("data/flavors_of_cacao.csv", encoding="latin-1") as _fh:
    _reader = csv.reader(_fh)
    _raw_header = next(_reader)
    for _row in _reader:
        _csv_rows.append(_row)

# Friendly column names matching analysis.py rename
COLUMNS = [
    "Company", "Bean_Origin_Bar", "REF",
    "Review_Date", "Cocoa_Percent", "Company_Location",
    "Rating", "Bean_Type", "Broad_Bean_Origin"
]

# Column metadata: (display_name, type, description)
COL_META = [
    ("Company",             "cat", "Name of the chocolate manufacturer or producer."),
    ("Bean Origin / Bar",   "cat", "Specific bean origin or bar name used by the company."),
    ("REF",                 "num", "Internal reference number assigned to each review entry."),
    ("Review Date",         "num", "Year the chocolate bar was reviewed (2006–2017)."),
    ("Cocoa %",             "num", "Percentage of cocoa content in the bar (e.g. 70.0 = 70%)."),
    ("Company Location",    "cat", "Country where the chocolate company is headquartered."),
    ("Rating",              "num", "Expert rating on a scale of 1.0 to 5.0 (higher = better)."),
    ("Bean Type",           "cat", "Variety of cacao bean used (e.g. Criollo, Forastero)."),
    ("Broad Bean Origin",   "cat", "Broad geographic region where the cacao beans were grown."),
]

# Load charts as base64
def img64(filename):
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "rb") as fh:
        return "data:image/png;base64," + base64.b64encode(fh.read()).decode()

c1 = img64("chart1_rating_distribution.png")
c2 = img64("chart2_top_countries.png")
c3 = img64("chart3_avg_rating_by_country.png")
c4 = img64("chart4_rating_trend.png")
c5 = img64("chart5_cocoa_vs_rating.png")
c6 = img64("chart6_bean_type.png")

# Distribution charts
d_rating  = img64("dist_rating.png")
d_cocoa   = img64("dist_cocoa.png")
d_ref     = img64("dist_ref.png")
d_revdate = img64("dist_review_date.png")
d_loc     = img64("dist_company_location.png")
d_bean    = img64("dist_bean_type.png")
d_bbo     = img64("dist_broad_bean_origin.png")

# Correlation charts
corr_heatmap  = img64("corr_heatmap.png")
corr_scatter1 = img64("corr_cocoa_rating.png")
corr_scatter2 = img64("corr_date_rating.png")
corr_boxplot  = img64("corr_cocoa_boxplot.png")
corr_loc      = img64("corr_location_rating.png")
corr_bean     = img64("corr_beantype_rating.png")
corr_bbo      = img64("corr_bbo_rating.png")

# Build About Data table rows (up to 50 rows; first 7 visible, rest scrollable via CSS)
def about_data_rows():
    rows = ""
    for row in _csv_rows[:50]:
        # Pad/trim to 9 columns in case CSV has stray commas
        cells = (row + [""] * 9)[:9]
        # Clean Cocoa_Percent (strip % sign for display)
        cells[4] = cells[4].replace("%", "").strip() + "%" if cells[4].strip() else ""
        # col types: cat cat num num num cat num cat cat  (indices 0-8)
        col_classes = ["col-cat","col-cat","col-num","col-num","col-num","col-cat","col-num","col-cat","col-cat"]
        td_html = "".join(f'<td class="{col_classes[i]}">{_esc(c)}</td>' for i, c in enumerate(cells))
        rows += f"<tr>{td_html}</tr>\n"
    return rows

def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

# Column description list items
def col_desc_items():
    items = ""
    for col_name, col_type, desc in COL_META:
        badge_class = "badge-num" if col_type == "num" else "badge-cat"
        badge_label = "NUM" if col_type == "num" else "CAT"
        items += (
            f'<div class="col-desc-item">'
            f'<span class="col-badge {badge_class}">{badge_label}</span>'
            f'<strong>{col_name}</strong>'
            f'<span class="col-desc-text">{desc}</span>'
            f'</div>\n'
        )
    return items

# ── Data Cleaning section builder ────────────────────────────────────────────
_STEP_ICONS = {
    "type_conversion": "🔢",
    "encoding_fix":    "🔡",
    "missing_value":   "❓",
    "type_validation": "✅",
    "duplicate_check": "🔍",
}

def cleaning_section():
    CL = R["cleaning_log"]
    steps = CL["steps"]
    total_rows_changed = sum(s["rows_changed"] for s in steps)
    issues_found = sum(1 for s in steps if s["rows_changed"] > 0)
    # summary KPIs
    summary = f"""
<div class="clean-summary">
  <div class="clean-kpi">
    <div class="ck-val">{CL["raw_rows"]:,}</div>
    <div class="ck-lbl">Raw Rows</div>
  </div>
  <div class="clean-kpi">
    <div class="ck-val">{CL["clean_rows"]:,}</div>
    <div class="ck-lbl">Clean Rows</div>
  </div>
  <div class="clean-kpi">
    <div class="ck-val">{len(steps)}</div>
    <div class="ck-lbl">Checks Run</div>
  </div>
  <div class="clean-kpi">
    <div class="ck-val">{issues_found}</div>
    <div class="ck-lbl">Issues Found</div>
  </div>
  <div class="clean-kpi">
    <div class="ck-val">{total_rows_changed:,}</div>
    <div class="ck-lbl">Rows Fixed / Flagged</div>
  </div>
</div>"""
    # step cards
    cards = '<div class="step-list">\n'
    for s in steps:
        icon  = _STEP_ICONS.get(s["category"], "🔧")
        cat   = s["category"]
        zero_cls = " zero" if s["rows_changed"] == 0 else ""
        rows_badge = (
            f'<span class="step-rows{zero_cls}">'
            f'{"No change" if s["rows_changed"] == 0 else str(s["rows_changed"]) + " rows"}'
            f'</span>'
        )
        cards += f"""  <div class="step-card">
    <div class="step-icon {cat}">{icon}</div>
    <div class="step-title">{s["title"]}{rows_badge}</div>
    <div class="step-col">Column: <strong>{s["affected_col"]}</strong></div>
    <div class="step-ba">
      <div class="step-ba-box before"><div class="ba-label">Before</div>{_esc(s["before"])}</div>
      <div class="step-ba-box after"><div class="ba-label">After</div>{_esc(s["after"])}</div>
    </div>
    <div class="step-action">{_esc(s["action"])}</div>
  </div>\n"""
    cards += "</div>"
    return f"""<div class="section">
  <div class="section-title">Data Cleaning</div>
  <p class="about-desc">
    The dataset was audited across all 9 columns before analysis. The table below shows each
    quality check performed, what was found, and the corrective action taken.
    No rows were dropped — the dataset remains <strong>{CL["clean_rows"]:,} rows</strong> after cleaning.
  </p>
{summary}
{cards}
</div>"""

# Build table rows
def country_rows():
    rows = ""
    for i, d in enumerate(R["top_countries"], 1):
        rows += f'<tr><td>{i}</td><td>{d["country"]}</td><td>{d["count"]}</td></tr>\n'
    return rows

def company_rows():
    rows = ""
    for i, d in enumerate(R["top_companies"], 1):
        rows += f'<tr><td>{i}</td><td>{d["Company"]}</td><td>{d["avg_rating"]:.2f}</td><td>{int(d["num_bars"])}</td></tr>\n'
    return rows

def cocoa_rows():
    items = [
        ("\u226465%", R["cocoa_bucket_avg"]["\u226465%"]),
        ("66-70%",   R["cocoa_bucket_avg"]["66-70%"]),
        ("71-75%",   R["cocoa_bucket_avg"]["71-75%"]),
        ("76-80%",   R["cocoa_bucket_avg"]["76-80%"]),
        (">80%",     R["cocoa_bucket_avg"][">80%"]),
    ]
    rows = ""
    for label, avg in items:
        rows += f"<tr><td>{label}</td><td>{avg:.3f}</td></tr>\n"
    return rows

# ── Distribution section builder ─────────────────────────────────────────────
_NUM_COLS = [
    ("Rating",        "num", "Expert quality score from 1.0 to 5.0.",               "d_rating"),
    ("Cocoa_Percent", "num", "Cocoa content percentage of each bar.",                "d_cocoa"),
    ("REF",           "num", "Internal review reference number.",                    "d_ref"),
    ("Review_Date",   "num", "Year the bar was reviewed (2006–2017).",               "d_revdate"),
]
_CAT_COLS = [
    ("Company_Location",  "cat", "Country where the company is headquartered.",          "d_loc"),
    ("Bean_Type",         "cat", "Cacao bean variety used in the bar.",                  "d_bean"),
    ("Broad_Bean_Origin", "cat", "Geographic region where the beans were sourced from.", "d_bbo"),
]

def _stat_pills(ds):
    sk_cls = ds["shape"].replace(" ", "-")
    return f"""
<div class="dist-stat-row">
  <div class="dist-stat-pill"><span>Mean</span> {ds["mean"]}</div>
  <div class="dist-stat-pill"><span>Median</span> {ds["median"]}</div>
  <div class="dist-stat-pill"><span>Std Dev</span> {ds["std"]}</div>
  <div class="dist-stat-pill"><span>Min</span> {ds["min"]}</div>
  <div class="dist-stat-pill"><span>Max</span> {ds["max"]}</div>
  <div class="dist-stat-pill"><span>Q1</span> {ds["q1"]}</div>
  <div class="dist-stat-pill"><span>Q3</span> {ds["q3"]}</div>
  <div class="dist-stat-pill"><span>IQR</span> {ds["iqr"]}</div>
  <div class="dist-stat-pill"><span>Skewness</span> {ds["skewness"]}</div>
  <div class="dist-stat-pill"><span>Kurtosis</span> {ds["kurtosis"]}</div>
  <div class="dist-stat-pill"><span>Outliers</span> {ds["outliers"]}</div>
  <span class="dist-shape-tag {sk_cls}">{ds["shape"].replace("-", " ").title()}</span>
</div>"""

def distribution_section(images):
    DS = R["dist_stats"]
    CD = R["cat_dist"]
    blocks = ""
    # Numerical columns
    for col_key, col_type, col_desc, img_var in _NUM_COLS:
        ds = DS[col_key]
        display = col_key.replace("_", " ")
        img_src = images[img_var]
        blocks += f"""<div class="dist-col-block">
  <div class="dist-col-header">
    <span class="dist-col-name">{display}</span>
    <span class="dist-type-badge num">NUMERICAL</span>
  </div>
  <p class="dist-intro" style="margin-bottom:8px">{col_desc}</p>
  <div class="dist-chart-wrap"><img src="{img_src}" alt="{display} distribution"></div>
  {_stat_pills(ds)}
</div>
<hr class="dist-divider">
"""
    # Categorical columns
    for col_key, col_type, col_desc, img_var in _CAT_COLS:
        cd = CD[col_key]
        display = col_key.replace("_", " ")
        img_src = images[img_var]
        top_label = cd[0]["label"]
        top_pct   = round(cd[0]["count"] / sum(x["count"] for x in cd) * 100, 1)
        blocks += f"""<div class="dist-col-block">
  <div class="dist-col-header">
    <span class="dist-col-name">{display}</span>
    <span class="dist-type-badge cat">CATEGORICAL</span>
  </div>
  <p class="dist-intro" style="margin-bottom:8px">{col_desc} Top value: <strong>{top_label}</strong> ({top_pct}% of shown entries).</p>
  <div class="dist-chart-wrap"><img src="{img_src}" alt="{display} distribution"></div>
</div>
<hr class="dist-divider">
"""
    return f"""<div class="section">
  <div class="section-title">Data Distribution</div>
  <p class="dist-intro">
    Each column is profiled below with its distribution shape.
    <strong>Numerical columns</strong> show a histogram (with mean and median lines) paired with a box plot showing quartiles and outliers.
    <strong>Categorical columns</strong> show frequency bar charts for the top values.
    Key statistics — skewness, kurtosis, IQR, and outlier count — are displayed under each numerical chart.
  </p>
  <div class="dist-tabs">
    <span class="dist-tab num">📊 Rating</span>
    <span class="dist-tab num">📊 Cocoa %</span>
    <span class="dist-tab num">📊 REF</span>
    <span class="dist-tab num">📊 Review Date</span>
    <span class="dist-tab cat">📋 Company Location</span>
    <span class="dist-tab cat">📋 Bean Type</span>
    <span class="dist-tab cat">📋 Broad Bean Origin</span>
  </div>
  {blocks}
</div>"""

# Pre-compute dynamic sections (must be outside f-string to avoid escaping issues)
_cleaning_section_html   = cleaning_section()
_dist_imgs = {"d_rating":d_rating,"d_cocoa":d_cocoa,"d_ref":d_ref,
              "d_revdate":d_revdate,"d_loc":d_loc,"d_bean":d_bean,"d_bbo":d_bbo}
_distribution_section_html = distribution_section(_dist_imgs)

# ── Correlation section builder ───────────────────────────────────────────────
_STRENGTH_COLOR = {
    "very strong": ("#1a3f6e", "#dce8f7"),
    "strong":      ("#1a5c3a", "#d8f0e3"),
    "moderate":    ("#7a3010", "#fce8d4"),
    "weak":        ("#57606a", "#f7f8fa"),
    "negligible":  ("#57606a", "#f0f2f5"),
}

def _corr_pair_cards():
    cards = ""
    for p in R["corr_data"]["corr_pairs"]:
        fg, bg = _STRENGTH_COLOR.get(p["strength"], ("#57606a","#f7f8fa"))
        bar_w  = abs(p["r"]) * 100
        bar_color = "#c0504d" if p["direction"] == "negative" else "#3b6ea5"
        cards += f"""  <div class="corr-pair-card">
    <div class="corr-pair-cols">{p["label_a"]} &nbsp;↔&nbsp; {p["label_b"]}</div>
    <div class="corr-r-row">
      <span class="corr-r-val" style="color:{fg};background:{bg}">r = {p["r"]}</span>
      <span class="corr-strength-tag" style="color:{fg};background:{bg}">{p["strength"].title()}</span>
      <span class="corr-dir-tag">{("↗ Positive" if p["direction"]=="positive" else "↘ Negative")}</span>
    </div>
    <div class="corr-bar-track">
      <div class="corr-bar-fill" style="width:{bar_w:.1f}%;background:{bar_color}"></div>
    </div>
  </div>\n"""
    return cards

def _insight_table():
    rows = ""
    insights = [
        ("Cocoa % → Rating",        "r = −0.165", "Weak negative",  "Higher cocoa % mildly lowers rating; sweet spot is 66–70%."),
        ("Review Date → Rating",    "r = +0.100", "Weak positive",  "Ratings have slowly improved over the years — industry skill growth."),
        ("REF ↔ Review Date",       "r = +0.985", "Very strong positive", "REF is an auto-incremented ID assigned at review time, so this is by design — not a real causal link."),
        ("REF → Rating",            "r = +0.101", "Weak positive",  "Slight indirect effect inherited from the year trend, not meaningful."),
        ("Company Location → Rating","—",          "Categorical",    "Australia, Switzerland and Italy score above the global mean (3.19); U.K. and Ecuador score below."),
        ("Bean Type → Rating",      "—",          "Categorical",    "Blend beans score highest (3.35); Forastero Arriba scores lowest (2.83). Criollo outperforms Forastero."),
        ("Bean Origin → Rating",    "—",          "Categorical",    "Brazilian and Madagascar beans consistently score higher; Ecuadorian and Peruvian beans slightly lower."),
    ]
    for col, r_val, strength, insight in insights:
        rows += f"<tr><td><strong>{col}</strong></td><td>{r_val}</td><td>{strength}</td><td>{insight}</td></tr>\n"
    return rows

def correlation_section(imgs):
    return f"""<div class="section">
  <div class="section-title">Data Correlation</div>
  <p class="about-desc">
    This section examines how each column relates to the others — particularly what drives chocolate bar
    <strong>Rating</strong>. Numerical relationships are measured with <strong>Pearson r</strong>
    (ranging from −1 to +1). Categorical effects are shown as average Rating ± standard deviation per group.
  </p>

  <!-- Correlation pair summary cards + heatmap side by side -->
  <div class="corr-top-row">
    <div>
      <div class="corr-pairs-label">Numerical Correlations (Pearson r)</div>
      <div class="corr-pairs-grid">
        {_corr_pair_cards()}
      </div>
    </div>
    <div class="dist-chart-wrap" style="align-self:start">
      <img src="{imgs["heatmap"]}" alt="Correlation heatmap">
    </div>
  </div>

  <!-- Scatter plots row -->
  <div class="corr-chart-row">
    <div class="dist-chart-wrap"><img src="{imgs["scatter1"]}" alt="Cocoa vs Rating scatter"></div>
    <div class="dist-chart-wrap"><img src="{imgs["scatter2"]}" alt="Year vs Rating scatter"></div>
  </div>

  <!-- Cocoa bucket box plot -->
  <div class="dist-chart-wrap" style="margin-bottom:18px">
    <img src="{imgs["boxplot"]}" alt="Rating by Cocoa bucket boxplot">
  </div>

  <!-- Categorical mean-rating charts -->
  <div class="corr-chart-row">
    <div class="dist-chart-wrap"><img src="{imgs["loc"]}"  alt="Avg rating by location"></div>
    <div class="dist-chart-wrap"><img src="{imgs["bean"]}" alt="Avg rating by bean type"></div>
  </div>
  <div class="dist-chart-wrap" style="margin-bottom:18px">
    <img src="{imgs["bbo"]}" alt="Avg rating by broad bean origin">
  </div>

  <!-- Key insight table -->
  <div class="corr-insight-wrap">
    <div class="corr-insight-title">Key Correlation Insights</div>
    <table class="corr-insight-table">
      <thead><tr><th>Relationship</th><th>r / stat</th><th>Strength</th><th>Interpretation</th></tr></thead>
      <tbody>{_insight_table()}</tbody>
    </table>
  </div>
</div>"""

# ── KPI section builder ───────────────────────────────────────────────────────
def _kpi_card(icon, value, label, sub=None, accent="#3b6ea5", bg="#eef3fb", border="#aac2e8"):
    sub_html = f'<div class="kpi2-sub">{sub}</div>' if sub else ""
    return (
        f'<div class="kpi2-card" style="border-top:3px solid {accent}">'
        f'<div class="kpi2-icon" style="background:{bg};border:1px solid {border}">{icon}</div>'
        f'<div class="kpi2-value" style="color:{accent}">{value}</div>'
        f'<div class="kpi2-label">{label}</div>'
        f'{sub_html}'
        f'</div>'
    )

def kpi_section():
    K  = R["kpi"]
    RS = R["rating_stats"]
    CS = R["cocoa_stats"]
    DS = R["dist_stats"]

    # Row 1 — Dataset Overview  (blue)
    row1 = "".join([
        _kpi_card("📄", f'{R["total_bars"]:,}',       "Total Bars Reviewed",       "Expert-reviewed chocolate bars"),
        _kpi_card("🏭", f'{R["total_companies"]}',      "Unique Manufacturers",      "Distinct chocolate companies"),
        _kpi_card("🌍", f'{R["total_countries"]}',      "Countries Represented",     "Company HQ locations"),
        _kpi_card("📅", f'{K["review_years"]} yrs',     "Years of Reviews",          "2006 – 2017"),
        _kpi_card("🫘", f'{K["total_bean_origins"]}',   "Bean Origin Regions",       "Unique cacao-growing areas"),
        _kpi_card("🌱", f'{K["total_bean_types"]}',     "Bean Varieties",            "Distinct cacao bean types"),
    ])

    # Row 2 — Rating Quality  (green / amber / red)
    row2 = "".join([
        _kpi_card("⭐", f'{RS["mean"]}',   "Mean Rating",          "Scale: 1.0 – 5.0",
                  accent="#276645", bg="#d8f0e3", border="#96d4b4"),
        _kpi_card("📊", f'{RS["median"]}', "Median Rating",        "50th percentile",
                  accent="#276645", bg="#d8f0e3", border="#96d4b4"),
        _kpi_card("📈", f'{K["pct_high_rated"]}%', "Rated ≥ 3.5",  "High-quality bars",
                  accent="#276645", bg="#d8f0e3", border="#96d4b4"),
        _kpi_card("🏆", f'{K["pct_excellent"]}%',  "Rated ≥ 4.0",  "Excellent bars",
                  accent="#276645", bg="#d8f0e3", border="#96d4b4"),
        _kpi_card("📉", f'{K["pct_low_rated"]}%',  "Rated < 2.5",  "Poor-quality bars",
                  accent="#c0504d", bg="#fff0f0", border="#f5a0a0"),
        _kpi_card("📦", f'{K["rating_outliers"]}', "Rating Outliers", "Outside 1.5 × IQR",
                  accent="#c0504d", bg="#fff0f0", border="#f5a0a0"),
    ])

    # Row 3 — Cocoa & Correlation  (purple / amber)
    row3 = "".join([
        _kpi_card("🍫", f'{CS["mean"]}%',              "Mean Cocoa %",          "Average cocoa content",
                  accent="#6b3fa0", bg="#ede9fe", border="#c4b5fd"),
        _kpi_card("🎯", f'{K["most_common_cocoa"]}%',  "Most Common Cocoa %",   "Modal cocoa percentage",
                  accent="#6b3fa0", bg="#ede9fe", border="#c4b5fd"),
        _kpi_card("📐", f'{RS["std"]}',                "Rating Std Dev",        "Spread around mean",
                  accent="#6b3fa0", bg="#ede9fe", border="#c4b5fd"),
        _kpi_card("↔",  f'{K["rating_iqr"]}',          "Rating IQR",            "Q3 − Q1 interquartile range",
                  accent="#6b3fa0", bg="#ede9fe", border="#c4b5fd"),
        _kpi_card("🔗", f'{K["cocoa_rating_r"]}',      "Cocoa–Rating r",        "Pearson correlation",
                  accent="#7a3010", bg="#fce8d4", border="#f5b88a"),
        _kpi_card("🥇", K["best_avg_company"][:14],    "Best-Rated Company",    f'Avg {K["best_avg_rating"]} / 5.0',
                  accent="#7a3010", bg="#fce8d4", border="#f5b88a"),
    ])

    return f"""<div class="section">
  <div class="section-title">Key Performance Indicators</div>
  <p class="about-desc">
    A snapshot of the most important metrics derived from the dataset —
    covering dataset scale, rating quality, cocoa characteristics, and correlation strength.
  </p>

  <div class="kpi2-row-label">Dataset Overview</div>
  <div class="kpi2-grid">
    {row1}
  </div>

  <div class="kpi2-row-label">Rating Quality</div>
  <div class="kpi2-grid">
    {row2}
  </div>

  <div class="kpi2-row-label">Cocoa &amp; Correlation</div>
  <div class="kpi2-grid">
    {row3}
  </div>
</div>"""

# ── AI Chat system prompt builder ─────────────────────────────────────────────
def _build_system_prompt():
    K  = R["kpi"]
    RS = R["rating_stats"]
    CS = R["cocoa_stats"]
    DS = R["dist_stats"]
    CD = R["corr_data"]

    top_countries = ", ".join(f'{x["country"]} ({x["count"]})' for x in R["top_countries"][:8])
    top_companies = ", ".join(
        f'{x["Company"]} (avg {x["avg_rating"]}, {int(x["num_bars"])} bars)'
        for x in R["top_companies"][:5]
    )
    cocoa_buckets = "; ".join(
        f'{x["bucket"]}: avg rating {x["mean"]} (n={x["count"]})'
        for x in CD["cocoa_bucket_rating"]
    )
    yearly = "; ".join(
        f'{x["year"]}: {round(x["avg_rating"],2)}'
        for x in R["yearly_avg"]
    )
    loc_rating = "; ".join(
        f'{x["label"]}: {x["mean"]} (n={x["count"]})'
        for x in CD["location_rating"][:8]
    )
    bean_rating = "; ".join(
        f'{x["label"]}: {x["mean"]} (n={x["count"]})'
        for x in CD["beantype_rating"]
    )
    bbo_rating = "; ".join(
        f'{x["label"]}: {x["mean"]} (n={x["count"]})'
        for x in CD["bbo_rating"][:8]
    )
    bean_type_counts = ", ".join(
        f'{x["label"]} ({x["count"]})'
        for x in R["cat_dist"]["Bean_Type"][:8]
    )
    bbo_counts = ", ".join(
        f'{x["label"]} ({x["count"]})'
        for x in R["cat_dist"]["Broad_Bean_Origin"][:8]
    )
    corr_pairs = "; ".join(
        f'{x["label_a"]} vs {x["label_b"]}: r={x["r"]} ({x["strength"]} {x["direction"]})'
        for x in CD["corr_pairs"]
    )

    return f"""You are a data analysis assistant for the **Chocolate Bar Ratings** dataset analysis report built by Yashaswini (MCA, 1st year, Roll 26250217).

DATASET OVERVIEW
- Source: Kaggle — Manhattan Chocolate Society reviews
- Rows: {R["total_bars"]:,} chocolate bars reviewed
- Columns: 9 (Company, Bean_Origin_Bar, REF, Review_Date, Cocoa_Percent, Company_Location, Rating, Bean_Type, Broad_Bean_Origin)
- Time span: 2006–2017 ({K["review_years"]} years)
- Manufacturers: {R["total_companies"]}
- Countries: {R["total_countries"]}
- Bean origin regions: {K["total_bean_origins"]}
- Bean varieties: {K["total_bean_types"]}

RATING STATISTICS
- Scale: 1.0 (worst) to 5.0 (best)
- Mean: {RS["mean"]}, Median: {RS["median"]}, Std Dev: {RS["std"]}
- Min: {RS["min"]}, Max: {RS["max"]}, Q1: {RS["q25"]}, Q3: {RS["q75"]}
- IQR: {K["rating_iqr"]}, Outliers (1.5xIQR): {K["rating_outliers"]}
- Distribution shape: left-skewed (skewness {DS["Rating"]["skewness"]})
- % rated >= 3.5 (high quality): {K["pct_high_rated"]}%
- % rated >= 4.0 (excellent): {K["pct_excellent"]}%
- % rated < 2.5 (poor): {K["pct_low_rated"]}%

COCOA PERCENTAGE STATISTICS
- Mean: {CS["mean"]}%, Median: {CS["median"]}%, Min: {CS["min"]}%, Max: {CS["max"]}%
- Most common value: {K["most_common_cocoa"]}%
- Distribution: right-skewed (skewness {DS["Cocoa_Percent"]["skewness"]}), 186 outliers
- Average rating by cocoa bucket: {cocoa_buckets}
- Key insight: 66-70% cocoa bars score highest (3.285); >80% cocoa bars score lowest (2.836)

CORRELATIONS (Pearson r)
- {corr_pairs}
- REF vs Review_Date: r=0.985 (by design — REF is auto-incremented on review date, NOT a real causal link)
- Cocoa % has a weak negative effect on rating (r=-0.165): more cocoa slightly lowers scores

TOP COUNTRIES BY BAR COUNT
- {top_countries}

AVERAGE RATING BY COUNTRY (top 8 by count)
- {loc_rating}
- Australia, Switzerland and Italy score ABOVE the global mean; U.K. and Ecuador score BELOW

TOP COMPANIES BY AVERAGE RATING (min 5 bars)
- {top_companies}
- Best overall: Amedei (Italy), avg 3.85/5.0

BEAN TYPE DISTRIBUTION & RATING
- Counts: {bean_type_counts}
- Rating by type: {bean_rating}
- Criollo (Porcelana) scores highest (3.375); Forastero Arriba scores lowest (2.831)

BROAD BEAN ORIGIN
- Top origins by count: {bbo_counts}
- Rating by origin: {bbo_rating}
- Brazil and Madagascar beans score highest; Ecuador and Peru slightly lower

YEARLY RATING TREND
- {yearly}
- Slight upward trend over time (r=+0.100 with year) — industry improving craft chocolate quality

DATA CLEANING PERFORMED
- Cocoa_Percent: stripped % suffix, cast to float (all 1,795 rows)
- Bean_Type: 887 rows had latin-1 encoding artefact "Â\\xa0" replaced with "Unknown"; 1 NaN filled
- Broad_Bean_Origin: 1 NaN filled with "Unknown"
- No rows dropped. Final dataset: 1,795 rows.

INSTRUCTIONS
- Answer questions about this dataset, its statistics, cleaning steps, distributions, correlations, and insights.
- Be concise, precise, and use the actual numbers above.
- If asked about something not in the dataset, say so clearly.
- Do NOT make up data not listed here."""

_SYSTEM_PROMPT = _build_system_prompt()

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Chocolate Bar Ratings — Data Analysis Report</title>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, "Segoe UI", system-ui, sans-serif;
    font-size: 14px; line-height: 1.6;
    background: #f7f8fa; color: #1f2328;
  }}
  header {{
    background: #3b6ea5; color: white;
    padding: 28px 32px 20px;
  }}
  header h1 {{ font-size: 22px; font-weight: 700; margin-bottom: 4px; }}
  header p  {{ font-size: 13px; opacity: 0.85; }}
  /* ── Page shell: main + right sidebar ── */
  .page-shell {{
    display: grid;
    grid-template-columns: 1fr 260px;
    grid-template-areas: "main sidebar";
    max-width: 1240px;
    margin: 0 auto;
    gap: 0;
    align-items: start;
  }}
  .container {{
    grid-area: main;
    min-width: 0;          /* prevents grid blowout */
    padding: 28px 24px 60px;
  }}
  /* Right panel */
  .right-panel {{
    grid-area: sidebar;
    position: sticky; top: 0;
    height: 100vh; overflow-y: auto;
    background: #ffffff;
    border-left: 1px solid #e5e7eb;
    padding: 24px 18px 32px;
    display: flex; flex-direction: column; gap: 0;
  }}
  .right-panel::-webkit-scrollbar {{ width: 4px; }}
  .right-panel::-webkit-scrollbar-thumb {{ background: #c8d0da; border-radius: 2px; }}

  /* Panel section card */
  .panel-card {{
    background: #f7f8fa; border: 1px solid #e5e7eb;
    border-radius: 8px; padding: 14px 14px 12px; margin-bottom: 16px;
  }}
  .panel-card:last-child {{ margin-bottom: 0; }}
  .panel-card-title {{
    font-size: 10px; font-weight: 700; text-transform: uppercase;
    letter-spacing: .6px; color: #57606a;
    margin-bottom: 10px; padding-bottom: 7px;
    border-bottom: 1px solid #e5e7eb;
  }}
  .panel-row {{
    display: flex; justify-content: space-between; align-items: baseline;
    gap: 6px; margin-bottom: 6px;
  }}
  .panel-row:last-child {{ margin-bottom: 0; }}
  .panel-key {{
    font-size: 11px; color: #57606a; flex-shrink: 0;
  }}
  .panel-val {{
    font-size: 12px; font-weight: 600; color: #1f2328;
    text-align: right; word-break: break-word;
  }}
  .panel-desc {{
    font-size: 11px; color: #57606a; line-height: 1.6; margin-top: 2px;
  }}
  .panel-link {{
    display: inline-block; margin-top: 8px; font-size: 11px;
    color: #3b6ea5; word-break: break-all; line-height: 1.5;
  }}
  .panel-avatar {{
    width: 46px; height: 46px; border-radius: 50%;
    background: #3b6ea5; color: white;
    display: flex; align-items: center; justify-content: center;
    font-size: 18px; font-weight: 700; margin: 0 auto 12px;
  }}
  .panel-name {{
    text-align: center; font-size: 14px; font-weight: 700;
    color: #1f2328; margin-bottom: 10px;
  }}

  @media (max-width: 860px) {{
    .page-shell {{ grid-template-columns: 1fr; grid-template-areas: "main" "sidebar"; }}
    .right-panel {{ position: static; height: auto; border-left: none;
                    border-top: 1px solid #e5e7eb; }}
  }}

  /* KPI strip */
  .kpi-strip {{
    display: flex; gap: 14px; flex-wrap: wrap; margin-bottom: 28px;
  }}
  .kpi {{
    flex: 1 1 160px; background: white; border: 1px solid #e5e7eb;
    border-radius: 8px; padding: 16px 18px;
  }}
  .kpi .label {{ font-size: 11px; color: #57606a; text-transform: uppercase; letter-spacing: .5px; }}
  .kpi .value {{ font-size: 26px; font-weight: 700; color: #3b6ea5; margin-top: 4px; }}
  .kpi .sub   {{ font-size: 11px; color: #57606a; margin-top: 2px; }}

  /* Section */
  .section {{ margin-bottom: 32px; }}
  .section-title {{
    font-size: 15px; font-weight: 700;
    border-left: 4px solid #3b6ea5;
    padding-left: 10px; margin-bottom: 14px; color: #1f2328;
  }}

  /* Stats grid */
  .stats-grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 10px; margin-bottom: 20px;
  }}
  .stat-card {{
    background: white; border: 1px solid #e5e7eb; border-radius: 7px;
    padding: 12px 16px;
  }}
  .stat-card .s-label {{ font-size: 11px; color: #57606a; }}
  .stat-card .s-val   {{ font-size: 20px; font-weight: 600; color: #1f2328; }}

  /* Tables */
  table {{ width: 100%; border-collapse: collapse; background: white;
           border: 1px solid #e5e7eb; border-radius: 7px; overflow: hidden; }}
  th {{ background: #f0f4f9; font-size: 12px; text-align: left;
        padding: 9px 12px; color: #57606a; border-bottom: 1px solid #e5e7eb; }}
  td {{ padding: 8px 12px; border-bottom: 1px solid #f0f2f5; font-size: 13px; }}
  tr:last-child td {{ border-bottom: none; }}
  tr:hover td {{ background: #f7f8fa; }}

  /* Charts */
  .chart-grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr));
    gap: 18px;
  }}
  .chart-card {{
    background: white; border: 1px solid #e5e7eb; border-radius: 8px;
    padding: 14px; overflow: hidden;
  }}
  .chart-card img {{ width: 100%; height: auto; display: block; border-radius: 4px; }}

  /* Two-col layout */
  .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }}
  @media (max-width: 680px) {{ .two-col {{ grid-template-columns: 1fr; }} }}

  /* About Data section */
  .about-desc {{
    font-size: 13px; color: #57606a; margin-bottom: 16px; line-height: 1.65;
  }}
  .data-meta-strip {{
    display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 16px;
  }}
  .data-meta-pill {{
    background: #f0f4f9; border: 1px solid #d0daea; border-radius: 20px;
    padding: 4px 12px; font-size: 12px; color: #3b6ea5; font-weight: 600;
  }}

  /* Scrollable data table */
  .data-table-wrap {{
    border: 1px solid #e5e7eb; border-radius: 8px; overflow: hidden;
    margin-bottom: 20px;
  }}
  .data-table-scroll {{
    max-height: calc(7 * 37px + 40px); /* 7 data rows + header */
    overflow-y: auto;
  }}
  .data-table-scroll::-webkit-scrollbar {{ width: 6px; }}
  .data-table-scroll::-webkit-scrollbar-track {{ background: #f7f8fa; }}
  .data-table-scroll::-webkit-scrollbar-thumb {{ background: #c8d0da; border-radius: 3px; }}
  .data-table-wrap table {{
    border: none; border-radius: 0; min-width: 860px;
  }}
  .data-table-outer {{
    overflow-x: auto;
  }}
  /* Sticky header inside scrollable table */
  .data-table-scroll thead th {{
    position: sticky; top: 0; z-index: 1;
    background: #f0f4f9;
  }}

  /* Numerical column highlight */
  .data-table-wrap th.col-num,
  .data-table-wrap td.col-num {{
    background-color: #eef3fb;
    color: #2a5591;
  }}
  .data-table-wrap tr:hover td.col-num {{ background-color: #dce8f7; }}

  /* Categorical column highlight */
  .data-table-wrap th.col-cat,
  .data-table-wrap td.col-cat {{
    background-color: #f0faf4;
    color: #276645;
  }}
  .data-table-wrap tr:hover td.col-cat {{ background-color: #d8f0e3; }}

  /* Column legend */
  .col-legend {{
    display: flex; gap: 16px; margin-bottom: 14px; flex-wrap: wrap;
  }}
  .col-legend-item {{
    display: flex; align-items: center; gap: 6px; font-size: 12px; color: #57606a;
  }}
  .legend-swatch {{
    width: 14px; height: 14px; border-radius: 3px; flex-shrink: 0;
  }}
  .swatch-num {{ background: #eef3fb; border: 1px solid #aac2e8; }}
  .swatch-cat {{ background: #f0faf4; border: 1px solid #96d4b4; }}

  /* Column description list */
  .col-desc-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 8px;
    margin-top: 4px;
  }}
  .col-desc-item {{
    display: flex; align-items: flex-start; gap: 8px;
    background: white; border: 1px solid #e5e7eb; border-radius: 6px;
    padding: 8px 10px;
  }}
  .col-badge {{
    font-size: 10px; font-weight: 700; padding: 2px 6px; border-radius: 4px;
    flex-shrink: 0; margin-top: 2px; letter-spacing: .4px;
  }}
  .badge-num {{
    background: #dce8f7; color: #2a5591;
  }}
  .badge-cat {{
    background: #d8f0e3; color: #276645;
  }}
  .col-desc-item strong {{
    font-size: 12px; color: #1f2328; white-space: nowrap;
  }}
  .col-desc-text {{
    font-size: 12px; color: #57606a; margin-left: 4px;
  }}

  /* ── Data Cleaning section ── */
  .clean-summary {{
    display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 18px;
  }}
  .clean-kpi {{
    flex: 1 1 150px; background: white; border: 1px solid #e5e7eb;
    border-radius: 8px; padding: 14px 16px; text-align: center;
  }}
  .clean-kpi .ck-val {{ font-size: 24px; font-weight: 700; color: #3b6ea5; }}
  .clean-kpi .ck-lbl {{ font-size: 11px; color: #57606a; text-transform: uppercase; letter-spacing: .4px; margin-top: 2px; }}

  .step-list {{ display: flex; flex-direction: column; gap: 10px; }}
  .step-card {{
    background: white; border: 1px solid #e5e7eb; border-radius: 8px;
    padding: 14px 16px; display: grid;
    grid-template-columns: auto 1fr;
    gap: 0 14px;
  }}
  .step-icon {{
    grid-row: 1 / 4; align-self: start;
    width: 32px; height: 32px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 15px; flex-shrink: 0; margin-top: 2px;
  }}
  .step-icon.type_conversion {{ background: #dce8f7; }}
  .step-icon.encoding_fix    {{ background: #fce8d4; }}
  .step-icon.missing_value   {{ background: #fef3c7; }}
  .step-icon.type_validation {{ background: #d8f0e3; }}
  .step-icon.duplicate_check {{ background: #ede9fe; }}

  .step-title {{ font-size: 13px; font-weight: 700; color: #1f2328; }}
  .step-col   {{ font-size: 11px; color: #57606a; margin-top: 1px; }}
  .step-rows  {{
    display: inline-block; font-size: 11px; font-weight: 600;
    padding: 1px 7px; border-radius: 10px; margin-left: 6px;
    background: #f0f4f9; color: #3b6ea5;
  }}
  .step-rows.zero {{ background: #d8f0e3; color: #276645; }}
  .step-ba {{
    grid-column: 2; display: grid; grid-template-columns: 1fr 1fr;
    gap: 6px; margin-top: 8px;
  }}
  .step-ba-box {{
    border-radius: 6px; padding: 7px 10px; font-size: 12px; line-height: 1.5;
  }}
  .step-ba-box.before {{ background: #fff5f5; border: 1px solid #fcc; color: #7a1515; }}
  .step-ba-box.after  {{ background: #f0faf4; border: 1px solid #96d4b4; color: #174d30; }}
  .step-ba-box .ba-label {{ font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: .4px; margin-bottom: 3px; opacity: .7; }}
  .step-action {{
    grid-column: 2; font-size: 11px; color: #57606a; margin-top: 6px;
    font-family: "Cascadia Code", "Consolas", monospace;
    background: #f7f8fa; border: 1px solid #e5e7eb; border-radius: 4px; padding: 3px 8px;
    display: inline-block;
  }}
  @media (max-width: 600px) {{
    .step-ba {{ grid-template-columns: 1fr; }}
    .step-card {{ grid-template-columns: 1fr; }}
    .step-icon {{ grid-row: auto; margin-bottom: 6px; }}
  }}

  /* ── Distribution section ── */
  .dist-intro {{
    font-size: 13px; color: #57606a; margin-bottom: 20px; line-height: 1.65;
  }}
  .dist-tabs {{
    display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 18px;
  }}
  .dist-tab {{
    padding: 5px 14px; border-radius: 20px; font-size: 12px; font-weight: 600;
    border: 1px solid #d0daea; background: #f7f8fa; color: #57606a; cursor: default;
  }}
  .dist-tab.num {{ background: #eef3fb; border-color: #aac2e8; color: #2a5591; }}
  .dist-tab.cat {{ background: #f0faf4; border-color: #96d4b4; color: #276645; }}

  .dist-col-block {{ margin-bottom: 26px; }}
  .dist-col-header {{
    display: flex; align-items: center; gap: 10px; margin-bottom: 10px;
  }}
  .dist-col-name {{
    font-size: 13px; font-weight: 700; color: #1f2328;
  }}
  .dist-type-badge {{
    font-size: 10px; font-weight: 700; padding: 2px 7px; border-radius: 4px;
    letter-spacing: .4px;
  }}
  .dist-type-badge.num {{ background: #dce8f7; color: #2a5591; }}
  .dist-type-badge.cat {{ background: #d8f0e3; color: #276645; }}

  .dist-chart-wrap {{
    background: white; border: 1px solid #e5e7eb; border-radius: 8px;
    overflow: hidden; margin-bottom: 10px;
  }}
  .dist-chart-wrap img {{ width: 100%; height: auto; display: block; }}

  .dist-stat-row {{
    display: flex; flex-wrap: wrap; gap: 7px; margin-bottom: 6px;
  }}
  .dist-stat-pill {{
    background: #f7f8fa; border: 1px solid #e5e7eb; border-radius: 6px;
    padding: 4px 10px; font-size: 11px; color: #1f2328;
  }}
  .dist-stat-pill span {{ color: #57606a; }}
  .dist-shape-tag {{
    display: inline-block; padding: 3px 10px; border-radius: 12px;
    font-size: 11px; font-weight: 600;
  }}
  .dist-shape-tag.symmetric    {{ background: #d8f0e3; color: #174d30; }}
  .dist-shape-tag.right-skewed {{ background: #fce8d4; color: #7a3010; }}
  .dist-shape-tag.left-skewed  {{ background: #fef3c7; color: #7a5a00; }}

  .dist-divider {{
    border: none; border-top: 1px solid #e5e7eb; margin: 22px 0;
  }}

  /* ── Correlation section ── */
  .corr-top-row {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 18px;
    margin-bottom: 18px; align-items: start;
  }}
  @media (max-width: 700px) {{ .corr-top-row {{ grid-template-columns: 1fr; }} }}

  .corr-pairs-label {{
    font-size: 12px; font-weight: 700; color: #57606a;
    text-transform: uppercase; letter-spacing: .4px; margin-bottom: 10px;
  }}
  .corr-pairs-grid {{ display: flex; flex-direction: column; gap: 8px; }}
  .corr-pair-card {{
    background: white; border: 1px solid #e5e7eb; border-radius: 7px;
    padding: 10px 12px;
  }}
  .corr-pair-cols {{
    font-size: 12px; font-weight: 700; color: #1f2328; margin-bottom: 5px;
  }}
  .corr-r-row {{ display: flex; align-items: center; gap: 7px; flex-wrap: wrap; margin-bottom: 6px; }}
  .corr-r-val {{
    font-size: 13px; font-weight: 700; padding: 2px 8px;
    border-radius: 5px; font-family: "Cascadia Code","Consolas",monospace;
  }}
  .corr-strength-tag {{
    font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 10px;
  }}
  .corr-dir-tag {{ font-size: 11px; color: #57606a; }}
  .corr-bar-track {{
    height: 5px; background: #e5e7eb; border-radius: 3px; overflow: hidden;
  }}
  .corr-bar-fill {{ height: 100%; border-radius: 3px; }}

  .corr-chart-row {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 18px;
  }}
  @media (max-width: 700px) {{ .corr-chart-row {{ grid-template-columns: 1fr; }} }}

  .corr-insight-wrap {{
    background: white; border: 1px solid #e5e7eb; border-radius: 8px;
    padding: 16px; margin-top: 6px;
  }}
  .corr-insight-title {{
    font-size: 13px; font-weight: 700; color: #1f2328; margin-bottom: 12px;
    padding-bottom: 8px; border-bottom: 1px solid #e5e7eb;
  }}
  .corr-insight-table {{ width: 100%; border-collapse: collapse; }}
  .corr-insight-table th {{
    background: #f0f4f9; font-size: 11px; color: #57606a;
    text-align: left; padding: 7px 10px; border-bottom: 1px solid #e5e7eb;
    text-transform: uppercase; letter-spacing: .4px;
  }}
  .corr-insight-table td {{
    padding: 7px 10px; font-size: 12px; border-bottom: 1px solid #f0f2f5;
    vertical-align: top; line-height: 1.5;
  }}
  .corr-insight-table tr:last-child td {{ border-bottom: none; }}
  .corr-insight-table tr:hover td {{ background: #f7f8fa; }}

  /* ── KPI section ── */
  .kpi2-row-label {{
    font-size: 11px; font-weight: 700; text-transform: uppercase;
    letter-spacing: .5px; color: #57606a;
    margin-bottom: 10px; margin-top: 20px;
  }}
  .kpi2-row-label:first-of-type {{ margin-top: 0; }}
  .kpi2-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(148px, 1fr));
    gap: 12px;
    margin-bottom: 4px;
  }}
  .kpi2-card {{
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    padding: 14px 14px 12px;
    display: flex; flex-direction: column; align-items: flex-start;
    gap: 4px;
    transition: box-shadow .15s;
  }}
  .kpi2-card:hover {{ box-shadow: 0 2px 10px rgba(0,0,0,.08); }}
  .kpi2-icon {{
    width: 32px; height: 32px; border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-size: 15px; margin-bottom: 4px; flex-shrink: 0;
  }}
  .kpi2-value {{
    font-size: 22px; font-weight: 700; line-height: 1.1;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%;
  }}
  .kpi2-label {{
    font-size: 11px; font-weight: 600; color: #1f2328;
    line-height: 1.3;
  }}
  .kpi2-sub {{
    font-size: 10px; color: #57606a; line-height: 1.3; margin-top: 1px;
  }}

  footer {{
    text-align: center; font-size: 12px; color: #57606a;
    border-top: 1px solid #e5e7eb; padding: 18px; margin-top: 40px;
  }}

  /* ── AI Chat widget ── */
  #ai-chat-fab {{
    position: fixed; bottom: 24px; right: 24px; z-index: 1000;
    width: 52px; height: 52px; border-radius: 50%;
    background: #3b6ea5; color: white; border: none; cursor: pointer;
    font-size: 22px; box-shadow: 0 4px 16px rgba(59,110,165,.45);
    display: flex; align-items: center; justify-content: center;
    transition: background .2s, transform .15s;
  }}
  #ai-chat-fab:hover {{ background: #2a5591; transform: scale(1.07); }}

  #ai-chat-panel {{
    position: fixed; bottom: 86px; right: 24px; z-index: 999;
    width: 380px; max-width: calc(100vw - 32px);
    background: white; border: 1px solid #d0daea; border-radius: 14px;
    box-shadow: 0 8px 32px rgba(0,0,0,.14);
    display: none; flex-direction: column; overflow: hidden;
  }}
  #ai-chat-panel.open {{ display: flex; }}

  .chat-header {{
    background: #3b6ea5; color: white;
    padding: 12px 16px; display: flex; align-items: center; gap: 10px;
  }}
  .chat-header-icon {{ font-size: 18px; }}
  .chat-header-title {{ font-size: 14px; font-weight: 700; flex: 1; }}
  .chat-header-close {{
    background: none; border: none; color: rgba(255,255,255,.8);
    font-size: 18px; cursor: pointer; line-height: 1; padding: 0;
  }}
  .chat-header-close:hover {{ color: white; }}

  .chat-key-bar {{
    padding: 10px 14px; background: #f7f8fa; border-bottom: 1px solid #e5e7eb;
    display: flex; gap: 8px; align-items: center;
  }}
  .chat-key-bar input {{
    flex: 1; font-size: 12px; padding: 5px 9px; border: 1px solid #d0daea;
    border-radius: 6px; font-family: "Cascadia Code","Consolas",monospace;
    color: #1f2328; background: white; outline: none;
  }}
  .chat-key-bar input:focus {{ border-color: #3b6ea5; }}
  .chat-key-save {{
    font-size: 11px; font-weight: 600; padding: 5px 10px;
    background: #3b6ea5; color: white; border: none; border-radius: 6px;
    cursor: pointer; white-space: nowrap;
  }}
  .chat-key-save:hover {{ background: #2a5591; }}
  .chat-key-status {{
    font-size: 10px; padding-left: 2px;
  }}

  #chat-messages {{
    flex: 1; overflow-y: auto; padding: 14px 14px 8px;
    display: flex; flex-direction: column; gap: 10px;
    max-height: 320px; min-height: 180px;
    background: #fafbfc;
  }}
  #chat-messages::-webkit-scrollbar {{ width: 4px; }}
  #chat-messages::-webkit-scrollbar-thumb {{ background: #c8d0da; border-radius: 2px; }}

  .chat-msg {{ display: flex; gap: 8px; align-items: flex-start; }}
  .chat-msg.user {{ flex-direction: row-reverse; }}
  .chat-msg-avatar {{
    width: 28px; height: 28px; border-radius: 50%; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    font-size: 13px; font-weight: 700;
  }}
  .chat-msg.ai   .chat-msg-avatar {{ background: #eef3fb; color: #2a5591; }}
  .chat-msg.user .chat-msg-avatar {{ background: #3b6ea5; color: white; }}
  .chat-msg-bubble {{
    max-width: 80%; padding: 8px 12px; border-radius: 10px;
    font-size: 12.5px; line-height: 1.55;
  }}
  .chat-msg.ai   .chat-msg-bubble {{ background: white; border: 1px solid #e5e7eb; color: #1f2328; border-radius: 2px 10px 10px 10px; }}
  .chat-msg.user .chat-msg-bubble {{ background: #3b6ea5; color: white; border-radius: 10px 2px 10px 10px; }}
  .chat-msg.ai.thinking .chat-msg-bubble {{ color: #57606a; font-style: italic; }}

  .chat-input-row {{
    display: flex; gap: 8px; padding: 10px 12px;
    border-top: 1px solid #e5e7eb; background: white;
  }}
  #chat-input {{
    flex: 1; font-size: 13px; padding: 7px 10px;
    border: 1px solid #d0daea; border-radius: 8px;
    outline: none; resize: none; font-family: inherit;
    max-height: 80px; min-height: 36px;
  }}
  #chat-input:focus {{ border-color: #3b6ea5; }}
  #chat-send {{
    padding: 7px 14px; background: #3b6ea5; color: white;
    border: none; border-radius: 8px; font-size: 13px; font-weight: 600;
    cursor: pointer; flex-shrink: 0; align-self: flex-end;
  }}
  #chat-send:hover {{ background: #2a5591; }}
  #chat-send:disabled {{ background: #aac2e8; cursor: not-allowed; }}
</style>
</head>
<body>

<header>
  <h1>🍫 Chocolate Bar Ratings — Data Analysis Report</h1>
  <p>Dataset: flavors_of_cacao.csv &nbsp;|&nbsp; 1,795 chocolate bars reviewed across 60 countries &nbsp;|&nbsp; 2006–2017</p>
</header>

<div class="page-shell">

<!-- ══════════════ RIGHT PANEL ══════════════ -->
<aside class="right-panel">

  <!-- Student Details -->
  <div class="panel-card">
    <div class="panel-avatar">Y</div>
    <div class="panel-name">Yashaswini</div>
    <div class="panel-card-title">Student Details</div>
    <div class="panel-row">
      <span class="panel-key">Roll</span>
      <span class="panel-val">26250217</span>
    </div>
    <div class="panel-row">
      <span class="panel-key">Branch</span>
      <span class="panel-val">MCA</span>
    </div>
    <div class="panel-row">
      <span class="panel-key">Year</span>
      <span class="panel-val">1st Year</span>
    </div>
    <div class="panel-row">
      <span class="panel-key">Date</span>
      <span class="panel-val">19 / 12 / 2026</span>
    </div>
  </div>

  <!-- Project Details -->
  <div class="panel-card">
    <div class="panel-card-title">Project Details</div>
    <div class="panel-row">
      <span class="panel-key">Title</span>
      <span class="panel-val">Chocolate Bar Ratings — Data Analysis</span>
    </div>
    <p class="panel-desc">
      This project explores chocolate bar ratings to identify patterns in expert evaluations
      and cocoa content. Using 1,795 reviews from 416 companies across 60 countries, it
      examines ratings, cocoa percentages, review dates, bean types, and bean origins.
      The analysis includes data cleaning, descriptive statistics, and visualizations to
      summarize the dataset and highlight trends in chocolate reviews from 2006 to 2017.
    </p>
  </div>

  <!-- Data Source -->
  <div class="panel-card">
    <div class="panel-card-title">Data Source</div>
    <div class="panel-row">
      <span class="panel-key">Platform</span>
      <span class="panel-val">Kaggle</span>
    </div>
    <a class="panel-link"
       href="https://www.kaggle.com/datasets/rtatman/chocolate-bar-ratings"
       target="_blank" rel="noopener">
      kaggle.com/datasets/rtatman/<br>chocolate-bar-ratings
    </a>
  </div>

</aside>

<!-- ══════════════ MAIN CONTENT ══════════════ -->
<div class="container">

  <!-- KPIs -->
  <div class="kpi-strip">
    <div class="kpi">
      <div class="label">Total Bars Reviewed</div>
      <div class="value">{R["total_bars"]:,}</div>
    </div>
    <div class="kpi">
      <div class="label">Unique Companies</div>
      <div class="value">{R["total_companies"]}</div>
    </div>
    <div class="kpi">
      <div class="label">Countries Represented</div>
      <div class="value">{R["total_countries"]}</div>
    </div>
    <div class="kpi">
      <div class="label">Average Rating</div>
      <div class="value">{R["rating_stats"]["mean"]}</div>
      <div class="sub">out of 5.0</div>
    </div>
    <div class="kpi">
      <div class="label">Avg Cocoa %</div>
      <div class="value">{R["cocoa_stats"]["mean"]}%</div>
    </div>
  </div>

  <!-- ═══════════════════════════════════════════════
       SECTION 1 — ABOUT DATA
  ═══════════════════════════════════════════════ -->
  <div class="section">
    <div class="section-title">About the Data</div>

    <p class="about-desc">
      This dataset is a curated collection of expert chocolate bar reviews compiled by the
      <strong>Manhattan Chocolate Society</strong>. Each row represents one reviewed chocolate bar,
      capturing the manufacturer, cocoa content, bean origin, and an expert quality rating.
      The data spans <strong>12 years</strong> (2006–2017), covering <strong>{R["total_bars"]:,} bars</strong>
      from <strong>{R["total_companies"]}</strong> companies across <strong>{R["total_countries"]}</strong> countries —
      making it one of the most comprehensive open chocolate-tasting databases available.
    </p>

    <div class="data-meta-strip">
      <span class="data-meta-pill">📄 1,795 rows</span>
      <span class="data-meta-pill">📊 9 columns</span>
      <span class="data-meta-pill">🗓 2006 – 2017</span>
      <span class="data-meta-pill">🌍 60 countries</span>
      <span class="data-meta-pill">🏭 416 companies</span>
      <span class="data-meta-pill">⭐ Ratings: 1.0 – 5.0</span>
    </div>

    <!-- colour legend -->
    <div class="col-legend">
      <div class="col-legend-item">
        <span class="legend-swatch swatch-num"></span> Numerical column
      </div>
      <div class="col-legend-item">
        <span class="legend-swatch swatch-cat"></span> Categorical column
      </div>
    </div>

    <!-- Data table: 7 rows fixed, rest scrollable -->
    <div class="data-table-wrap">
      <div class="data-table-outer">
        <div class="data-table-scroll">
          <table>
            <thead>
              <tr>
                <th class="col-cat">Company</th>
                <th class="col-cat">Bean Origin / Bar</th>
                <th class="col-num">REF</th>
                <th class="col-num">Review Date</th>
                <th class="col-num">Cocoa %</th>
                <th class="col-cat">Company Location</th>
                <th class="col-num">Rating</th>
                <th class="col-cat">Bean Type</th>
                <th class="col-cat">Broad Bean Origin</th>
              </tr>
            </thead>
            <tbody>
              {about_data_rows()}
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Per-column descriptions -->
    <div class="col-desc-grid">
      {col_desc_items()}
    </div>
  </div>

  <!-- ═══════════════════════════════════════════════
       SECTION 2 — KEY PERFORMANCE INDICATORS
  ═══════════════════════════════════════════════ -->
  {kpi_section()}

  <!-- ═══════════════════════════════════════════════
       SECTION 3 — DATA CLEANING
  ═══════════════════════════════════════════════ -->
  {_cleaning_section_html}

  <!-- ═══════════════════════════════════════════════
       SECTION 3 — DATA DISTRIBUTION
  ═══════════════════════════════════════════════ -->
  {_distribution_section_html}

  <!-- ═══════════════════════════════════════════════
       SECTION 4 — DATA CORRELATION
  ═══════════════════════════════════════════════ -->
  {correlation_section({"heatmap":corr_heatmap,"scatter1":corr_scatter1,"scatter2":corr_scatter2,"boxplot":corr_boxplot,"loc":corr_loc,"bean":corr_bean,"bbo":corr_bbo})}

  <!-- Rating Statistics -->
  <div class="section">
    <div class="section-title">Rating Statistics</div>
    <div class="stats-grid">
      <div class="stat-card"><div class="s-label">Mean</div><div class="s-val">{R["rating_stats"]["mean"]}</div></div>
      <div class="stat-card"><div class="s-label">Median</div><div class="s-val">{R["rating_stats"]["median"]}</div></div>
      <div class="stat-card"><div class="s-label">Std Dev</div><div class="s-val">{R["rating_stats"]["std"]}</div></div>
      <div class="stat-card"><div class="s-label">Min</div><div class="s-val">{R["rating_stats"]["min"]}</div></div>
      <div class="stat-card"><div class="s-label">Max</div><div class="s-val">{R["rating_stats"]["max"]}</div></div>
      <div class="stat-card"><div class="s-label">25th Percentile</div><div class="s-val">{R["rating_stats"]["q25"]}</div></div>
      <div class="stat-card"><div class="s-label">75th Percentile</div><div class="s-val">{R["rating_stats"]["q75"]}</div></div>
      <div class="stat-card"><div class="s-label">Cocoa % Median</div><div class="s-val">{R["cocoa_stats"]["median"]}%</div></div>
    </div>
  </div>

  <!-- Charts row 1 -->
  <div class="section">
    <div class="section-title">Charts</div>
    <div class="chart-grid">
      <div class="chart-card"><img src="{c1}" alt="Rating Distribution"></div>
      <div class="chart-card"><img src="{c4}" alt="Rating Trend Over Years"></div>
      <div class="chart-card"><img src="{c5}" alt="Cocoa % vs Rating"></div>
      <div class="chart-card"><img src="{c6}" alt="Bean Type Distribution"></div>
    </div>
  </div>

  <!-- Tables + Charts side by side -->
  <div class="section">
    <div class="section-title">Top 10 Countries by Number of Bars Reviewed</div>
    <div class="two-col">
      <table>
        <thead><tr><th>#</th><th>Country</th><th>Bars Reviewed</th></tr></thead>
        <tbody>{country_rows()}</tbody>
      </table>
      <div class="chart-card"><img src="{c2}" alt="Top Countries Chart"></div>
    </div>
  </div>

  <div class="section">
    <div class="section-title">Top 10 Countries by Average Rating</div>
    <div class="chart-card"><img src="{c3}" alt="Avg Rating by Country"></div>
  </div>

  <div class="section">
    <div class="section-title">Top 10 Companies by Average Rating (min 5 bars)</div>
    <table>
      <thead><tr><th>#</th><th>Company</th><th>Avg Rating</th><th>Bars Reviewed</th></tr></thead>
      <tbody>{company_rows()}</tbody>
    </table>
  </div>

  <div class="section">
    <div class="section-title">Average Rating by Cocoa Percentage Bucket</div>
    <table>
      <thead><tr><th>Cocoa % Range</th><th>Average Rating</th></tr></thead>
      <tbody>{cocoa_rows()}</tbody>
    </table>
    <p style="margin-top:10px; font-size:13px; color:#57606a;">
      🔑 Key insight: Bars with 66–70% cocoa score highest on average (3.285), while very high cocoa content (&gt;80%) tends to score lower (2.836).
    </p>
  </div>

</div><!-- /.container -->

</div><!-- /.page-shell -->

<footer>Made with IBM Bob</footer>

<!-- ══════════════ AI CHAT WIDGET ══════════════ -->
<button id="ai-chat-fab" title="Ask AI about this data" aria-label="Open AI chat">🤖</button>

<div id="ai-chat-panel" role="dialog" aria-label="AI Data Assistant">
  <div class="chat-header">
    <span class="chat-header-icon">🤖</span>
    <span class="chat-header-title">AI Data Assistant</span>
    <button class="chat-header-close" id="chat-close" aria-label="Close chat">✕</button>
  </div>

  <div class="chat-key-bar">
    <input type="password" id="groq-key-input" placeholder="Paste your Groq API key…" autocomplete="off" spellcheck="false">
    <button class="chat-key-save" id="groq-key-save">Save</button>
  </div>
  <div style="padding:0 14px 6px;background:#f7f8fa;border-bottom:1px solid #e5e7eb">
    <span class="chat-key-status" id="key-status" style="color:#57606a">
      No key saved — get a free key at <a href="https://console.groq.com/keys" target="_blank" style="color:#3b6ea5">console.groq.com</a>
    </span>
  </div>

  <div id="chat-messages">
    <div class="chat-msg ai">
      <div class="chat-msg-avatar">🤖</div>
      <div class="chat-msg-bubble">
        Hi! I know everything about this chocolate bar dataset. Enter your Groq API key above and ask me anything — ratings, cocoa content, correlations, cleaning steps, top companies, and more.
      </div>
    </div>
  </div>

  <div class="chat-input-row">
    <textarea id="chat-input" rows="1" placeholder="Ask about the data…" aria-label="Chat input"></textarea>
    <button id="chat-send" disabled>Send</button>
  </div>
</div>

<script>
(function () {{
  var SYSTEM = {json.dumps(_SYSTEM_PROMPT)};

  var fab      = document.getElementById('ai-chat-fab');
  var panel    = document.getElementById('ai-chat-panel');
  var closeBtn = document.getElementById('chat-close');
  var keyInput = document.getElementById('groq-key-input');
  var keySave  = document.getElementById('groq-key-save');
  var keyStatus= document.getElementById('key-status');
  var messages = document.getElementById('chat-messages');
  var input    = document.getElementById('chat-input');
  var sendBtn  = document.getElementById('chat-send');

  // history for multi-turn
  var history = [];

  /* ── open / close ── */
  fab.addEventListener('click', function () {{
    panel.classList.toggle('open');
    if (panel.classList.contains('open')) {{ input.focus(); loadKey(); }}
  }});
  closeBtn.addEventListener('click', function () {{ panel.classList.remove('open'); }});

  /* ── API key management (sessionStorage only) ── */
  function loadKey() {{
    var k = sessionStorage.getItem('groq_api_key') || '';
    if (k) {{
      keyInput.value = k;
      setKeyStatus(true);
      sendBtn.disabled = false;
    }}
  }}
  function setKeyStatus(ok) {{
    if (ok) {{
      keyStatus.innerHTML = '<span style="color:#276645">✓ Key saved for this session</span>';
    }} else {{
      keyStatus.innerHTML = 'No key saved — get a free key at <a href="https://console.groq.com/keys" target="_blank" style="color:#3b6ea5">console.groq.com</a>';
    }}
  }}
  keySave.addEventListener('click', function () {{
    var val = keyInput.value.trim();
    if (!val) {{ alert('Please paste your Groq API key first.'); return; }}
    sessionStorage.setItem('groq_api_key', val);
    setKeyStatus(true);
    sendBtn.disabled = false;
    input.focus();
  }});

  /* ── textarea auto-grow ── */
  input.addEventListener('input', function () {{
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 80) + 'px';
  }});
  input.addEventListener('keydown', function (e) {{
    if (e.key === 'Enter' && !e.shiftKey) {{ e.preventDefault(); sendBtn.click(); }}
  }});

  /* ── render a message bubble ── */
  function appendMsg(role, text, thinking) {{
    var wrap = document.createElement('div');
    wrap.className = 'chat-msg ' + role + (thinking ? ' thinking' : '');
    var avatar = document.createElement('div');
    avatar.className = 'chat-msg-avatar';
    avatar.textContent = role === 'user' ? 'Y' : '🤖';
    var bubble = document.createElement('div');
    bubble.className = 'chat-msg-bubble';
    bubble.textContent = text;
    wrap.appendChild(avatar);
    wrap.appendChild(bubble);
    messages.appendChild(wrap);
    messages.scrollTop = messages.scrollHeight;
    return bubble;
  }}

  /* ── send ── */
  sendBtn.addEventListener('click', function () {{
    var text = input.value.trim();
    if (!text) return;
    var key = sessionStorage.getItem('groq_api_key');
    if (!key) {{ alert('Please save your Groq API key first.'); return; }}

    appendMsg('user', text, false);
    history.push({{ role: 'user', content: text }});
    input.value = '';
    input.style.height = 'auto';
    sendBtn.disabled = true;

    var thinkBubble = appendMsg('ai', '…thinking…', true);

    var body = {{
      model: 'llama-3.1-8b-instant',
      messages: [{{ role: 'system', content: SYSTEM }}].concat(history),
      max_tokens: 512,
      temperature: 0.3
    }};

    fetch('https://api.groq.com/openai/v1/chat/completions', {{
      method: 'POST',
      headers: {{
        'Content-Type': 'application/json',
        'Authorization': 'Bearer ' + key
      }},
      body: JSON.stringify(body)
    }})
    .then(function (r) {{
      if (!r.ok) return r.json().then(function(e){{ throw new Error(e.error && e.error.message || r.status); }});
      return r.json();
    }})
    .then(function (data) {{
      var reply = data.choices[0].message.content;
      thinkBubble.parentElement.classList.remove('thinking');
      thinkBubble.textContent = reply;
      messages.scrollTop = messages.scrollHeight;
      history.push({{ role: 'assistant', content: reply }});
    }})
    .catch(function (err) {{
      thinkBubble.parentElement.classList.remove('thinking');
      thinkBubble.textContent = '⚠ Error: ' + err.message + '. Check your API key or try again.';
      thinkBubble.style.color = '#c0504d';
      history.pop(); // remove the failed user turn
    }})
    .finally(function () {{
      sendBtn.disabled = false;
      input.focus();
    }});
  }});

  loadKey();
}})();
</script>
</body>
</html>"""

out_path = os.path.join(OUTPUT_DIR, "report.html")
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"✅ HTML report saved to {out_path}")
print(f"   File size: {os.path.getsize(out_path) / 1024 / 1024:.1f} MB")
