"""
Chocolate Bar Ratings — Full Data Analysis
Dataset: flavors_of_cacao.csv
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os, json, warnings
warnings.filterwarnings('ignore')

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── 1. LOAD ──────────────────────────────────────────────────────────────────
df = pd.read_csv(
    "data/flavors_of_cacao.csv",
    header=0,
    encoding="latin-1"
)

# Flatten multi-line column names
df.columns = [c.replace("\n", " ").strip() for c in df.columns]

# Rename for convenience
df.columns = [
    "Company", "Bean_Origin_Bar", "REF",
    "Review_Date", "Cocoa_Percent", "Company_Location",
    "Rating", "Bean_Type", "Broad_Bean_Origin"
]

print("=== RAW SHAPE ===")
print(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}")

# ── 2. CLEAN ─────────────────────────────────────────────────────────────────
raw_rows = int(df.shape[0])

# STEP 1 — Cocoa_Percent: strip % suffix and cast to float
cocoa_pct_affected = int(df["Cocoa_Percent"].str.contains("%").sum())
df["Cocoa_Percent"] = df["Cocoa_Percent"].str.replace("%", "").str.strip().astype(float)

# STEP 2 — Bean_Type: garbled latin-1 artefact "Â\xa0" → "Unknown"; also fill NaN
garbled_bean_before = int((df["Bean_Type"].str.strip() == "Â").sum())
null_bean_before    = int(df["Bean_Type"].isna().sum())
df["Bean_Type"] = df["Bean_Type"].str.strip().replace("Â", "Unknown")
df["Bean_Type"] = df["Bean_Type"].fillna("Unknown")
garbled_bean_after = int((df["Bean_Type"] == "Â").sum())   # should be 0
null_bean_after    = int(df["Bean_Type"].isna().sum())       # should be 0

# STEP 3 — Broad_Bean_Origin: fill NaN with "Unknown"
null_bbo_before = int(df["Broad_Bean_Origin"].isna().sum())
df["Broad_Bean_Origin"] = df["Broad_Bean_Origin"].str.strip().replace("", "Unknown")
df["Broad_Bean_Origin"] = df["Broad_Bean_Origin"].fillna("Unknown")
null_bbo_after  = int(df["Broad_Bean_Origin"].isna().sum())   # should be 0

# STEP 4 — Rating: ensure numeric (no coercions expected)
rating_nan_before = int(df["Rating"].isna().sum())
df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")
rating_nan_after  = int(df["Rating"].isna().sum())

# STEP 5 — Drop rows where Rating is unrecoverable NaN
rows_before_drop = len(df)
df = df.dropna(subset=["Rating"])
rows_dropped = rows_before_drop - len(df)
clean_rows   = int(df.shape[0])

print(f"\n=== CLEANING ===")
print(f"Rows dropped (missing Rating): {rows_dropped}")
print(f"Remaining rows: {clean_rows}")

# Near-duplicate check (informational — rows kept, different cocoa batches are valid)
near_dup_count = int(df.duplicated(subset=["Company","Bean_Origin_Bar","REF"], keep=False).sum())

cleaning_log = {
    "raw_rows":              raw_rows,
    "clean_rows":            clean_rows,
    "steps": [
        {
            "id":       "cocoa_percent_format",
            "title":    "Cocoa % — string to numeric",
            "category": "type_conversion",
            "affected_col": "Cocoa_Percent",
            "before":   f'{cocoa_pct_affected:,} rows stored as string with % suffix (e.g. "70%")',
            "after":    f"All {cocoa_pct_affected:,} values converted to float (e.g. 70.0)",
            "rows_changed": cocoa_pct_affected,
            "action":   "Stripped % suffix, cast to float64",
        },
        {
            "id":       "bean_type_garbled",
            "title":    "Bean Type — garbled latin-1 encoding",
            "category": "encoding_fix",
            "affected_col": "Bean_Type",
            "before":   f'{garbled_bean_before:,} rows contain "Â\\xa0" — a latin-1 artefact for missing/unknown bean type',
            "after":    f'All {garbled_bean_before:,} replaced with "Unknown"',
            "rows_changed": garbled_bean_before,
            "action":   'Replaced "Â" token with "Unknown"',
        },
        {
            "id":       "bean_type_null",
            "title":    "Bean Type — 1 true NaN",
            "category": "missing_value",
            "affected_col": "Bean_Type",
            "before":   f"{null_bean_before} row(s) with NaN Bean_Type",
            "after":    f'Filled with "Unknown"',
            "rows_changed": null_bean_before,
            "action":   'fillna("Unknown")',
        },
        {
            "id":       "broad_bean_null",
            "title":    "Broad Bean Origin — 1 NaN",
            "category": "missing_value",
            "affected_col": "Broad_Bean_Origin",
            "before":   f"{null_bbo_before} row(s) with NaN Broad_Bean_Origin",
            "after":    f'Filled with "Unknown"',
            "rows_changed": null_bbo_before,
            "action":   'fillna("Unknown")',
        },
        {
            "id":       "rating_numeric",
            "title":    "Rating — numeric type check",
            "category": "type_validation",
            "affected_col": "Rating",
            "before":   f"{rating_nan_before} NaN in Rating before coercion",
            "after":    f"{rating_nan_after} NaN after coercion — {rows_dropped} rows dropped",
            "rows_changed": rows_dropped,
            "action":   "pd.to_numeric coerce; drop remaining NaN",
        },
        {
            "id":       "near_duplicates",
            "title":    "Near-duplicates — same REF, different Cocoa %",
            "category": "duplicate_check",
            "affected_col": "REF / Cocoa_Percent",
            "before":   f"{near_dup_count} rows share Company + Bar + REF but differ in Cocoa% and Rating",
            "after":    "Retained — each row is a distinct cocoa-percentage batch, not a data error",
            "rows_changed": 0,
            "action":   "Flagged as valid multi-batch reviews; no rows removed",
        },
    ],
}

# ── 3. DESCRIPTIVE STATISTICS ────────────────────────────────────────────────
print("\n=== DESCRIPTIVE STATISTICS ===")
stats = df[["Rating", "Cocoa_Percent", "Review_Date"]].describe().round(2)
print(stats)

rating_stats = {
    "count": int(df["Rating"].count()),
    "mean":  round(float(df["Rating"].mean()), 3),
    "median": round(float(df["Rating"].median()), 3),
    "std":   round(float(df["Rating"].std()), 3),
    "min":   float(df["Rating"].min()),
    "max":   float(df["Rating"].max()),
    "q25":   float(df["Rating"].quantile(0.25)),
    "q75":   float(df["Rating"].quantile(0.75)),
}

cocoa_stats = {
    "mean":  round(float(df["Cocoa_Percent"].mean()), 2),
    "median": round(float(df["Cocoa_Percent"].median()), 2),
    "min":   float(df["Cocoa_Percent"].min()),
    "max":   float(df["Cocoa_Percent"].max()),
}

print("\nTop 5 Countries by number of chocolates reviewed:")
top_countries = df["Company_Location"].value_counts().head(5)
print(top_countries)

print("\nTop 10 Companies by average rating (min 5 bars):")
company_avg = (
    df.groupby("Company")["Rating"]
    .agg(["mean", "count"])
    .query("count >= 5")
    .sort_values("mean", ascending=False)
    .head(10)
    .round(2)
)
print(company_avg)

print("\nBean Type distribution (top 8):")
bean_counts = df["Bean_Type"].value_counts().head(8)
print(bean_counts)

print("\nRating by Cocoa Percent bucket:")
df["Cocoa_Bucket"] = pd.cut(
    df["Cocoa_Percent"],
    bins=[0, 65, 70, 75, 80, 100],
    labels=["≤65%", "66-70%", "71-75%", "76-80%", ">80%"]
)
cocoa_rating = df.groupby("Cocoa_Bucket", observed=True)["Rating"].mean().round(3)
print(cocoa_rating)

# ── 4. CHARTS ────────────────────────────────────────────────────────────────
PALETTE = ["#3b6ea5", "#e07b39", "#4aad7e", "#c0504d", "#9b59b6",
           "#f39c12", "#1abc9c", "#e74c3c", "#2ecc71", "#3498db"]

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "#f7f8fa",
    "axes.grid": True,
    "grid.color": "#e5e7eb",
    "grid.linewidth": 0.8,
    "font.family": "DejaVu Sans",
    "font.size": 10,
})

# Chart 1 — Rating Distribution (Histogram)
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(df["Rating"], bins=20, color=PALETTE[0], edgecolor="white", linewidth=0.6)
ax.set_title("Distribution of Chocolate Bar Ratings", fontsize=13, fontweight="bold", pad=10)
ax.set_xlabel("Rating (out of 5)")
ax.set_ylabel("Number of Bars")
ax.axvline(df["Rating"].mean(), color="#c0504d", linewidth=1.5, linestyle="--",
           label=f"Mean = {df['Rating'].mean():.2f}")
ax.legend()
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/chart1_rating_distribution.png", dpi=130)
plt.close(fig)

# Chart 2 — Top 10 Countries by Number of Bars
fig, ax = plt.subplots(figsize=(8, 4.5))
top10_countries = df["Company_Location"].value_counts().head(10)
bars = ax.barh(top10_countries.index[::-1], top10_countries.values[::-1],
               color=PALETTE[:10])
ax.set_title("Top 10 Countries by Number of Bars Reviewed", fontsize=13, fontweight="bold", pad=10)
ax.set_xlabel("Number of Bars")
for bar in bars:
    ax.text(bar.get_width() + 5, bar.get_y() + bar.get_height() / 2,
            str(int(bar.get_width())), va="center", fontsize=9)
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/chart2_top_countries.png", dpi=130)
plt.close(fig)

# Chart 3 — Average Rating by Country (top 10, min 5 bars)
country_avg = (
    df.groupby("Company_Location")["Rating"]
    .agg(["mean", "count"])
    .query("count >= 5")
    .sort_values("mean", ascending=False)
    .head(10)
)
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.barh(country_avg.index[::-1], country_avg["mean"][::-1], color=PALETTE[2])
ax.set_title("Top 10 Countries by Average Chocolate Rating\n(min 5 bars each)", fontsize=13, fontweight="bold", pad=10)
ax.set_xlabel("Average Rating")
ax.set_xlim(2.5, 4.5)
for i, (idx, row) in enumerate(country_avg.iloc[::-1].iterrows()):
    ax.text(row["mean"] + 0.02, i, f"{row['mean']:.2f}", va="center", fontsize=9)
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/chart3_avg_rating_by_country.png", dpi=130)
plt.close(fig)

# Chart 4 — Ratings Over Years (trend line)
yearly = df.groupby("Review_Date")["Rating"].mean().reset_index()
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(yearly["Review_Date"], yearly["Rating"], marker="o", color=PALETTE[0],
        linewidth=2, markersize=5)
ax.set_title("Average Chocolate Rating by Review Year", fontsize=13, fontweight="bold", pad=10)
ax.set_xlabel("Year")
ax.set_ylabel("Average Rating")
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.2f"))
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/chart4_rating_trend.png", dpi=130)
plt.close(fig)

# Chart 5 — Cocoa % vs Rating (scatter)
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.scatter(df["Cocoa_Percent"], df["Rating"], alpha=0.25, color=PALETTE[1],
           edgecolors="none", s=18)
# trend line
z = np.polyfit(df["Cocoa_Percent"].dropna(), df["Rating"].dropna(), 1)
p = np.poly1d(z)
x_line = np.linspace(df["Cocoa_Percent"].min(), df["Cocoa_Percent"].max(), 200)
ax.plot(x_line, p(x_line), color="#c0504d", linewidth=1.8, label="Trend")
ax.set_title("Cocoa % vs Rating", fontsize=13, fontweight="bold", pad=10)
ax.set_xlabel("Cocoa Percent (%)")
ax.set_ylabel("Rating")
ax.legend()
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/chart5_cocoa_vs_rating.png", dpi=130)
plt.close(fig)

# Chart 6 — Bean Type distribution (pie)
bean_top = df["Bean_Type"].value_counts().head(6)
other_count = df["Bean_Type"].value_counts().iloc[6:].sum()
if other_count > 0:
    bean_top["Other"] = other_count
fig, ax = plt.subplots(figsize=(7, 5))
wedges, texts, autotexts = ax.pie(
    bean_top.values,
    labels=bean_top.index,
    autopct="%1.1f%%",
    colors=PALETTE[:len(bean_top)],
    startangle=140,
    wedgeprops={"edgecolor": "white", "linewidth": 1}
)
for t in autotexts:
    t.set_fontsize(9)
ax.set_title("Bean Type Distribution", fontsize=13, fontweight="bold", pad=10)
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/chart6_bean_type.png", dpi=130)
plt.close(fig)

# ── 5. DISTRIBUTION CHARTS ───────────────────────────────────────────────────

# Helper — shared style for hist+box pairs
def _dist_pair(col, label, xlabel, color, bins=20, xticks=None):
    """Save histogram + boxplot for one numerical column."""
    fig, (ax_h, ax_b) = plt.subplots(
        1, 2, figsize=(11, 4.2),
        gridspec_kw={"width_ratios": [2, 1]}
    )
    # Histogram
    ax_h.hist(col, bins=bins, color=color, edgecolor="white", linewidth=0.5)
    ax_h.axvline(col.mean(),   color="#c0504d", linewidth=1.5, linestyle="--",
                 label=f"Mean {col.mean():.2f}")
    ax_h.axvline(col.median(), color="#4aad7e", linewidth=1.5, linestyle=":",
                 label=f"Median {col.median():.2f}")
    ax_h.set_xlabel(xlabel); ax_h.set_ylabel("Count")
    ax_h.set_title(f"{label} — Histogram", fontsize=11, fontweight="bold")
    ax_h.legend(fontsize=8)
    if xticks:
        ax_h.set_xticks(xticks)
    # Boxplot
    bp = ax_b.boxplot(col.dropna(), vert=True, patch_artist=True,
                      widths=0.5, showfliers=True,
                      flierprops=dict(marker="o", markersize=3,
                                      markerfacecolor=color, alpha=0.4,
                                      markeredgewidth=0),
                      medianprops=dict(color="#c0504d", linewidth=2),
                      boxprops=dict(facecolor=color, alpha=0.55),
                      whiskerprops=dict(linewidth=1.2),
                      capprops=dict(linewidth=1.5))
    ax_b.set_title(f"{label} — Box Plot", fontsize=11, fontweight="bold")
    ax_b.set_ylabel(xlabel); ax_b.set_xticks([])
    # Annotate Q1, median, Q3
    q1, med, q3 = col.quantile([0.25, 0.5, 0.75])
    for val, lbl in [(q1, "Q1"), (med, "Med"), (q3, "Q3")]:
        ax_b.text(1.32, val, f"{lbl}={val:.2f}", va="center", fontsize=7.5,
                  color="#444")
    plt.tight_layout()
    return fig

# Chart 7 — Rating distribution
fig = _dist_pair(df["Rating"], "Rating", "Rating (out of 5)", PALETTE[0],
                 bins=13, xticks=[1,1.5,2,2.5,3,3.5,4,4.5,5])
fig.savefig(f"{OUTPUT_DIR}/dist_rating.png", dpi=130); plt.close(fig)

# Chart 8 — Cocoa Percent distribution
fig = _dist_pair(df["Cocoa_Percent"], "Cocoa %", "Cocoa Percent (%)", PALETTE[1],
                 bins=25)
fig.savefig(f"{OUTPUT_DIR}/dist_cocoa.png", dpi=130); plt.close(fig)

# Chart 9 — REF distribution
fig = _dist_pair(df["REF"], "REF", "Reference Number", PALETTE[4], bins=30)
fig.savefig(f"{OUTPUT_DIR}/dist_ref.png", dpi=130); plt.close(fig)

# Chart 10 — Review Date distribution
fig = _dist_pair(df["Review_Date"], "Review Date", "Year", PALETTE[2],
                 bins=12, xticks=sorted(df["Review_Date"].unique()))
fig.savefig(f"{OUTPUT_DIR}/dist_review_date.png", dpi=130); plt.close(fig)

# Chart 11 — Company Location (top 15 bar chart)
fig, ax = plt.subplots(figsize=(8, 5))
cl_top = df["Company_Location"].value_counts().head(15)
bars = ax.barh(cl_top.index[::-1], cl_top.values[::-1], color=PALETTE[0])
ax.set_title("Company Location — Top 15 Countries", fontsize=11, fontweight="bold", pad=8)
ax.set_xlabel("Number of Bars")
for bar in bars:
    ax.text(bar.get_width() + 4, bar.get_y() + bar.get_height()/2,
            str(int(bar.get_width())), va="center", fontsize=8)
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/dist_company_location.png", dpi=130); plt.close(fig)

# Chart 12 — Bean Type (top 10 bar chart, after cleaning)
fig, ax = plt.subplots(figsize=(8, 4.5))
bt_top = df["Bean_Type"].value_counts().head(10)
colors_bt = PALETTE[:len(bt_top)]
bars = ax.barh(bt_top.index[::-1], bt_top.values[::-1], color=colors_bt[::-1])
ax.set_title("Bean Type — Top 10 (after cleaning)", fontsize=11, fontweight="bold", pad=8)
ax.set_xlabel("Number of Bars")
for bar in bars:
    ax.text(bar.get_width() + 3, bar.get_y() + bar.get_height()/2,
            str(int(bar.get_width())), va="center", fontsize=8)
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/dist_bean_type.png", dpi=130); plt.close(fig)

# Chart 13 — Broad Bean Origin (top 15 bar chart)
fig, ax = plt.subplots(figsize=(8, 5))
bbo_top = df["Broad_Bean_Origin"].value_counts().head(15)
bars = ax.barh(bbo_top.index[::-1], bbo_top.values[::-1], color=PALETTE[2])
ax.set_title("Broad Bean Origin — Top 15 Regions", fontsize=11, fontweight="bold", pad=8)
ax.set_xlabel("Number of Bars")
for bar in bars:
    ax.text(bar.get_width() + 2, bar.get_y() + bar.get_height()/2,
            str(int(bar.get_width())), va="center", fontsize=8)
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/dist_broad_bean_origin.png", dpi=130); plt.close(fig)

# ── Distribution stats (skewness, kurtosis, IQR, outliers) ───────────────────
def _dist_stats(col):
    q1, q3 = col.quantile(0.25), col.quantile(0.75)
    iqr = q3 - q1
    outliers = int(((col < q1 - 1.5*iqr) | (col > q3 + 1.5*iqr)).sum())
    # skewness and kurtosis via pandas (Fisher excess kurtosis)
    sk   = round(float(col.skew()), 3)
    kurt = round(float(col.kurtosis()), 3)
    shape = ("symmetric" if abs(sk) < 0.5
             else ("right-skewed" if sk > 0 else "left-skewed"))
    return {
        "mean":     round(float(col.mean()), 3),
        "median":   round(float(col.median()), 3),
        "std":      round(float(col.std()), 3),
        "min":      round(float(col.min()), 3),
        "max":      round(float(col.max()), 3),
        "q1":       round(float(q1), 3),
        "q3":       round(float(q3), 3),
        "iqr":      round(float(iqr), 3),
        "skewness": sk,
        "kurtosis": kurt,
        "outliers": outliers,
        "shape":    shape,
    }

dist_stats = {
    "Rating":       _dist_stats(df["Rating"]),
    "Cocoa_Percent":_dist_stats(df["Cocoa_Percent"]),
    "REF":          _dist_stats(df["REF"]),
    "Review_Date":  _dist_stats(df["Review_Date"]),
}

# Categorical value counts (top 15)
cat_dist = {
    "Company_Location": [
        {"label": k, "count": int(v)}
        for k, v in df["Company_Location"].value_counts().head(15).items()
    ],
    "Bean_Type": [
        {"label": k, "count": int(v)}
        for k, v in df["Bean_Type"].value_counts().head(10).items()
    ],
    "Broad_Bean_Origin": [
        {"label": k, "count": int(v)}
        for k, v in df["Broad_Bean_Origin"].value_counts().head(15).items()
    ],
}

# ── 6. SAVE STATS JSON (for HTML page) ───────────────────────────────────────
top10_companies = (
    df.groupby("Company")["Rating"]
    .agg(["mean", "count"])
    .query("count >= 5")
    .sort_values("mean", ascending=False)
    .head(10)
    .reset_index()
    .round(2)
)

# ── 6. CORRELATION CHARTS ────────────────────────────────────────────────────

NUM_COLS = ["Rating", "Cocoa_Percent", "REF", "Review_Date"]
NUM_LABELS = ["Rating", "Cocoa %", "REF", "Review Date"]

# ── Chart C1: Numerical correlation heatmap ──────────────────────────────────
corr_matrix = df[NUM_COLS].corr().round(3)

fig, ax = plt.subplots(figsize=(6, 5))
im = ax.imshow(corr_matrix.values, cmap="coolwarm", vmin=-1, vmax=1, aspect="auto")
plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
ax.set_xticks(range(len(NUM_LABELS))); ax.set_xticklabels(NUM_LABELS, fontsize=10)
ax.set_yticks(range(len(NUM_LABELS))); ax.set_yticklabels(NUM_LABELS, fontsize=10)
ax.set_title("Numerical Column Correlation Heatmap", fontsize=12, fontweight="bold", pad=10)
for i in range(len(NUM_COLS)):
    for j in range(len(NUM_COLS)):
        val = corr_matrix.values[i, j]
        txt_col = "white" if abs(val) > 0.6 else "#1f2328"
        ax.text(j, i, f"{val:.2f}", ha="center", va="center",
                fontsize=11, fontweight="bold", color=txt_col)
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/corr_heatmap.png", dpi=130); plt.close(fig)

# ── Chart C2: Cocoa % vs Rating scatter + regression ─────────────────────────
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.scatter(df["Cocoa_Percent"], df["Rating"],
           alpha=0.22, color=PALETTE[1], edgecolors="none", s=16)
z = np.polyfit(df["Cocoa_Percent"], df["Rating"], 1)
p = np.poly1d(z)
x_line = np.linspace(df["Cocoa_Percent"].min(), df["Cocoa_Percent"].max(), 200)
ax.plot(x_line, p(x_line), color="#c0504d", linewidth=2,
        label=f"Trend  y = {z[0]:.4f}x + {z[1]:.2f}")
ax.set_title("Cocoa % vs Rating  (r = -0.165)", fontsize=12, fontweight="bold", pad=8)
ax.set_xlabel("Cocoa Percent (%)"); ax.set_ylabel("Rating")
ax.legend(fontsize=9)
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/corr_cocoa_rating.png", dpi=130); plt.close(fig)

# ── Chart C3: Review Date vs Rating (scatter + regression) ───────────────────
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.scatter(df["Review_Date"], df["Rating"],
           alpha=0.18, color=PALETTE[2], edgecolors="none", s=16)
z2 = np.polyfit(df["Review_Date"], df["Rating"], 1)
p2 = np.poly1d(z2)
x2 = np.linspace(df["Review_Date"].min(), df["Review_Date"].max(), 100)
ax.plot(x2, p2(x2), color="#c0504d", linewidth=2,
        label=f"Trend  y = {z2[0]:.4f}x + {z2[1]:.2f}")
ax.set_title("Review Year vs Rating  (r = 0.100)", fontsize=12, fontweight="bold", pad=8)
ax.set_xlabel("Review Year"); ax.set_ylabel("Rating")
ax.set_xticks(sorted(df["Review_Date"].unique()))
ax.legend(fontsize=9)
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/corr_date_rating.png", dpi=130); plt.close(fig)

# ── Chart C4: Grouped boxplot — Rating by Cocoa % bucket ─────────────────────
fig, ax = plt.subplots(figsize=(8, 4.5))
bucket_labels = ["≤65%", "66-70%", "71-75%", "76-80%", ">80%"]
bucket_data   = [df[df["Cocoa_Bucket"] == b]["Rating"].dropna().values
                 for b in bucket_labels]
bp = ax.boxplot(bucket_data, tick_labels=bucket_labels, patch_artist=True,
                medianprops=dict(color="#c0504d", linewidth=2),
                flierprops=dict(marker="o", markersize=3, alpha=0.4,
                                markeredgewidth=0, markerfacecolor=PALETTE[1]),
                whiskerprops=dict(linewidth=1.2), capprops=dict(linewidth=1.5))
for patch, color in zip(bp["boxes"], PALETTE[:5]):
    patch.set_facecolor(color); patch.set_alpha(0.55)
ax.set_title("Rating Distribution by Cocoa % Bucket", fontsize=12, fontweight="bold", pad=8)
ax.set_xlabel("Cocoa % Range"); ax.set_ylabel("Rating")
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/corr_cocoa_boxplot.png", dpi=130); plt.close(fig)

# ── Chart C5: Rating mean ± std by Company Location (top 10 by count) ─────────
top10_locs = df["Company_Location"].value_counts().head(10).index.tolist()
loc_stats  = (df[df["Company_Location"].isin(top10_locs)]
              .groupby("Company_Location")["Rating"]
              .agg(["mean", "std", "count"])
              .sort_values("mean", ascending=True))
fig, ax = plt.subplots(figsize=(8, 5))
y_pos = range(len(loc_stats))
ax.barh(y_pos, loc_stats["mean"], xerr=loc_stats["std"],
        color=PALETTE[0], alpha=0.7, capsize=4,
        error_kw=dict(elinewidth=1.2, ecolor="#444"))
ax.set_yticks(list(y_pos)); ax.set_yticklabels(loc_stats.index)
ax.set_title("Avg Rating by Company Location (top 10, ±1 SD)",
             fontsize=12, fontweight="bold", pad=8)
ax.set_xlabel("Average Rating")
ax.axvline(df["Rating"].mean(), color="#c0504d", linewidth=1.4, linestyle="--",
           label=f"Overall mean {df['Rating'].mean():.2f}")
ax.legend(fontsize=9)
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/corr_location_rating.png", dpi=130); plt.close(fig)

# ── Chart C6: Rating mean ± std by Bean Type (top 8) ─────────────────────────
top8_bt   = df["Bean_Type"].value_counts().head(8).index.tolist()
bt_stats  = (df[df["Bean_Type"].isin(top8_bt)]
             .groupby("Bean_Type")["Rating"]
             .agg(["mean", "std", "count"])
             .sort_values("mean", ascending=True))
fig, ax = plt.subplots(figsize=(8, 4.5))
y_pos2 = range(len(bt_stats))
ax.barh(y_pos2, bt_stats["mean"], xerr=bt_stats["std"],
        color=PALETTE[2], alpha=0.7, capsize=4,
        error_kw=dict(elinewidth=1.2, ecolor="#444"))
ax.set_yticks(list(y_pos2)); ax.set_yticklabels(bt_stats.index)
ax.set_title("Avg Rating by Bean Type (top 8, ±1 SD)",
             fontsize=12, fontweight="bold", pad=8)
ax.set_xlabel("Average Rating")
ax.axvline(df["Rating"].mean(), color="#c0504d", linewidth=1.4, linestyle="--",
           label=f"Overall mean {df['Rating'].mean():.2f}")
ax.legend(fontsize=9)
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/corr_beantype_rating.png", dpi=130); plt.close(fig)

# ── Chart C7: Rating mean ± std by Broad Bean Origin (top 10 by count) ───────
top10_bbo = df["Broad_Bean_Origin"].value_counts().head(11).index.tolist()
# drop garbled 'Â' entry if it snuck in
top10_bbo = [x for x in top10_bbo if x not in ("Â", "\xc2")][:10]
bbo_stats = (df[df["Broad_Bean_Origin"].isin(top10_bbo)]
             .groupby("Broad_Bean_Origin")["Rating"]
             .agg(["mean", "std", "count"])
             .sort_values("mean", ascending=True))
fig, ax = plt.subplots(figsize=(8, 5))
y_pos3 = range(len(bbo_stats))
ax.barh(y_pos3, bbo_stats["mean"], xerr=bbo_stats["std"],
        color=PALETTE[4], alpha=0.7, capsize=4,
        error_kw=dict(elinewidth=1.2, ecolor="#444"))
ax.set_yticks(list(y_pos3)); ax.set_yticklabels(bbo_stats.index)
ax.set_title("Avg Rating by Broad Bean Origin (top 10, ±1 SD)",
             fontsize=12, fontweight="bold", pad=8)
ax.set_xlabel("Average Rating")
ax.axvline(df["Rating"].mean(), color="#c0504d", linewidth=1.4, linestyle="--",
           label=f"Overall mean {df['Rating'].mean():.2f}")
ax.legend(fontsize=9)
plt.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/corr_bbo_rating.png", dpi=130); plt.close(fig)

# ── Correlation stats for JSON ────────────────────────────────────────────────
# Pearson r pairs (all numerical vs each other)
corr_pairs = []
for i, c1 in enumerate(NUM_COLS):
    for j, c2 in enumerate(NUM_COLS):
        if j > i:
            r = round(float(corr_matrix.loc[c1, c2]), 3)
            strength = ("very strong" if abs(r) >= 0.8
                        else "strong"   if abs(r) >= 0.6
                        else "moderate" if abs(r) >= 0.4
                        else "weak"     if abs(r) >= 0.2
                        else "negligible")
            direction = "positive" if r > 0 else "negative"
            corr_pairs.append({
                "col_a": c1, "col_b": c2,
                "r": r, "strength": strength, "direction": direction,
                "label_a": NUM_LABELS[i], "label_b": NUM_LABELS[j],
            })

# Categorical → Rating mean stats
def _cat_rating_stats(col_name, top_n=10):
    top_vals = df[col_name].value_counts().head(top_n + 2).index.tolist()
    top_vals = [v for v in top_vals if v not in ("Â", "\xc2", "Unknown")][:top_n]
    grp = (df[df[col_name].isin(top_vals)]
           .groupby(col_name)["Rating"]
           .agg(["mean", "std", "count"])
           .sort_values("mean", ascending=False)
           .round(3))
    return [{"label": k, "mean": float(v["mean"]), "std": float(v["std"]),
             "count": int(v["count"])} for k, v in grp.iterrows()]

corr_data = {
    "pearson_matrix": {
        c: {c2: round(float(corr_matrix.loc[c, c2]), 3) for c2 in NUM_COLS}
        for c in NUM_COLS
    },
    "corr_pairs": corr_pairs,
    "cocoa_bucket_rating": [
        {"bucket": b,
         "mean":  round(float(df[df["Cocoa_Bucket"]==b]["Rating"].mean()), 3),
         "std":   round(float(df[df["Cocoa_Bucket"]==b]["Rating"].std()),  3),
         "count": int((df["Cocoa_Bucket"]==b).sum())}
        for b in bucket_labels
    ],
    "location_rating":   _cat_rating_stats("Company_Location", 10),
    "beantype_rating":   _cat_rating_stats("Bean_Type",         8),
    "bbo_rating":        _cat_rating_stats("Broad_Bean_Origin", 10),
}

# ── 7. SAVE STATS JSON (for HTML page) ───────────────────────────────────────
results = {
    "cleaning_log": cleaning_log,
    "total_bars": int(df.shape[0]),
    "total_companies": int(df["Company"].nunique()),
    "total_countries": int(df["Company_Location"].nunique()),
    "rating_stats": rating_stats,
    "cocoa_stats": cocoa_stats,
    "top_countries": [
        {"country": country, "count": int(cnt)}
        for country, cnt in top10_countries.items()
    ],
    "top_companies": top10_companies.rename(
        columns={"mean": "avg_rating", "count": "num_bars"}).to_dict(orient="records"),
    "yearly_avg": yearly.rename(
        columns={"Review_Date": "year", "Rating": "avg_rating"}).to_dict(orient="records"),
    "cocoa_bucket_avg": {str(k): v for k, v in cocoa_rating.items()},
    "bean_type_counts": [
        {"bean_type": bt if bt != "\u00c2" else "Unknown", "count": int(cnt)}
        for bt, cnt in bean_top.items()
    ],
    "dist_stats": dist_stats,
    "cat_dist":   cat_dist,
    "corr_data":  corr_data,
    # ── KPI extras ──────────────────────────────────────────────────────────
    "kpi": {
        "pct_high_rated":   round(float((df["Rating"] >= 3.5).mean() * 100), 1),
        "pct_low_rated":    round(float((df["Rating"] <  2.5).mean() * 100), 1),
        "pct_excellent":    round(float((df["Rating"] >= 4.0).mean() * 100), 1),
        "most_common_cocoa": float(df["Cocoa_Percent"].mode()[0]),
        "top_bean_origin":   str(df["Broad_Bean_Origin"].value_counts().index[0]),
        "top_company_reviewed": str(df["Company"].value_counts().index[0]),
        "top_company_reviewed_count": int(df["Company"].value_counts().iloc[0]),
        "best_avg_company":  str(top10_companies.iloc[0]["Company"]),
        "best_avg_rating":   float(top10_companies.iloc[0]["mean"]),
        "rating_iqr":        round(float(df["Rating"].quantile(0.75) - df["Rating"].quantile(0.25)), 3),
        "cocoa_rating_r":    round(float(corr_matrix.loc["Rating", "Cocoa_Percent"]), 3),
        "review_years":      int(df["Review_Date"].max() - df["Review_Date"].min() + 1),
        "total_bean_origins": int(df["Broad_Bean_Origin"].nunique()),
        "total_bean_types":   int(df["Bean_Type"].nunique()),
        "rating_outliers":    int(dist_stats["Rating"]["outliers"]),
    },
}

with open(f"{OUTPUT_DIR}/results.json", "w") as f:
    json.dump(results, f, indent=2)

print("\n✅ Analysis complete. Charts and results saved to /output/")
