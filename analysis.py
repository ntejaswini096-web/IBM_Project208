"""
Unemployment in India - Full Data Analysis
==========================================
Reads, cleans, computes statistics, and generates charts.
All chart images are saved to the 'charts/' folder.
A summary JSON is saved as 'results/summary.json' for the HTML report.
"""

import os
import json
import warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")          # Non-interactive backend (no pop-ups)
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

warnings.filterwarnings("ignore")

# ── Directories ──────────────────────────────────────────────────────────────
os.makedirs("charts",  exist_ok=True)
os.makedirs("results", exist_ok=True)

CHART_DIR   = "charts"
RESULT_FILE = os.path.join("results", "summary.json")

# ── 1. READ ───────────────────────────────────────────────────────────────────
print("=" * 60)
print("STEP 1 — Reading dataset")
print("=" * 60)

df = pd.read_csv("Unemployment in India.csv", encoding="utf-8-sig")
raw_rows = df.shape[0]  # capture before any cleaning

# Strip whitespace from column names
col_names_had_whitespace = [c for c in df.columns if c != c.strip()]
df.columns = df.columns.str.strip()

print(f"Shape  : {df.shape[0]} rows × {df.shape[1]} columns")
print("Columns:", df.columns.tolist())

# ── 2. CLEAN ──────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 2 — Cleaning")
print("=" * 60)

# Rename columns for convenience
df.rename(columns={
    "Estimated Unemployment Rate (%)":      "Unemployment_Rate",
    "Estimated Employed":                   "Employed",
    "Estimated Labour Participation Rate (%)": "Labour_Participation_Rate",
}, inplace=True)

# Count whitespace in text columns BEFORE stripping
ws_counts = {}
for col in ["Region", "Frequency", "Area"]:
    ws_counts[col] = int((df[col] != df[col].str.strip()).sum())

# Parse dates
df["Date"] = pd.to_datetime(df["Date"].str.strip(), dayfirst=True)

# Strip whitespace from text columns
for col in ["Region", "Frequency", "Area"]:
    df[col] = df[col].str.strip()

# Count missing BEFORE dropping (after col-name strip, before dedup/dropna)
missing_before = df.isnull().sum()
rows_with_any_null = int(df.isnull().any(axis=1).sum())

# Check & drop duplicates
dupes = int(df.duplicated().sum())
print(f"Duplicate rows   : {dupes}")
df.drop_duplicates(inplace=True)

# Check missing values
missing = df.isnull().sum()
print("Missing values per column:")
print(missing)
df.dropna(inplace=True)

rows_dropped = raw_rows - df.shape[0]
zero_ur = int((df["Unemployment_Rate"] == 0).sum())

print(f"Clean shape      : {df.shape[0]} rows × {df.shape[1]} columns")
print(f"Date range       : {df['Date'].min().date()}  to  {df['Date'].max().date()}")
print(f"Regions          : {df['Region'].nunique()} unique")
print(f"Area types       : {df['Area'].unique().tolist()}")

# ── 3. STATISTICS ─────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 3 — Descriptive Statistics")
print("=" * 60)

desc = df[["Unemployment_Rate", "Employed", "Labour_Participation_Rate"]].describe()
print(desc.to_string())

# Region-wise average unemployment
region_avg = (df.groupby("Region")["Unemployment_Rate"]
                .mean()
                .sort_values(ascending=False)
                .round(2))
print("\nTop 10 Regions by Avg Unemployment Rate:")
print(region_avg.head(10).to_string())

# Monthly average (all India)
monthly_avg = (df.groupby("Date")["Unemployment_Rate"]
                 .mean()
                 .sort_index()
                 .round(2))

# Area-wise average
area_avg = df.groupby("Area")["Unemployment_Rate"].mean().round(2)
print("\nAvg Unemployment by Area:")
print(area_avg.to_string())

# COVID impact (pre vs post April 2020)
pre_covid  = df[df["Date"] <  "2020-04-01"]["Unemployment_Rate"].mean()
post_covid = df[df["Date"] >= "2020-04-01"]["Unemployment_Rate"].mean()
print(f"\nPre-COVID  avg unemployment  : {pre_covid:.2f}%")
print(f"Post-COVID avg unemployment  : {post_covid:.2f}%")
print(f"Change                       : +{post_covid - pre_covid:.2f}%")

# ── 4. CHARTS ─────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 4 — Generating Charts")
print("=" * 60)

PALETTE = "#3b82d4"
sns.set_theme(style="whitegrid", font_scale=1.1)

# Helper
def save(name):
    path = os.path.join(CHART_DIR, name)
    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved -> {path}")

# ── Chart 1: Monthly Average Unemployment Rate (India trend) ──────────────
fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(monthly_avg.index, monthly_avg.values, color=PALETTE, linewidth=2, marker="o", markersize=4)
ax.axvline(pd.Timestamp("2020-04-01"), color="red", linestyle="--", linewidth=1.5, label="COVID Lockdown (Apr 2020)")
ax.set_title("Monthly Average Unemployment Rate — India (2019–2020)", fontsize=14, fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("Unemployment Rate (%)")
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.1f%%"))
ax.legend()
save("01_monthly_trend.png")

# ── Chart 2: Top 10 States by Avg Unemployment Rate ──────────────────────
top10 = region_avg.head(10)
fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(top10.index[::-1], top10.values[::-1], color=PALETTE)
ax.bar_label(bars, fmt="%.2f%%", padding=4, fontsize=10)
ax.set_title("Top 10 States — Average Unemployment Rate", fontsize=14, fontweight="bold")
ax.set_xlabel("Avg Unemployment Rate (%)")
save("02_top10_states.png")

# ── Chart 3: Rural vs Urban Unemployment ─────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 5))
colors = ["#3b82d4", "#7c5cd8"]
bars = ax.bar(area_avg.index, area_avg.values, color=colors, width=0.4)
ax.bar_label(bars, fmt="%.2f%%", padding=4, fontsize=11)
ax.set_title("Rural vs Urban — Average Unemployment Rate", fontsize=14, fontweight="bold")
ax.set_ylabel("Unemployment Rate (%)")
ax.set_ylim(0, area_avg.max() * 1.3)
save("03_rural_vs_urban.png")

# ── Chart 4: Distribution of Unemployment Rate (Histogram) ───────────────
fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(df["Unemployment_Rate"], bins=40, color=PALETTE, edgecolor="white", alpha=0.85)
ax.axvline(df["Unemployment_Rate"].mean(), color="red", linestyle="--", linewidth=1.5,
           label=f"Mean = {df['Unemployment_Rate'].mean():.2f}%")
ax.set_title("Distribution of Unemployment Rate", fontsize=14, fontweight="bold")
ax.set_xlabel("Unemployment Rate (%)")
ax.set_ylabel("Frequency")
ax.legend()
save("04_distribution.png")

# ── Chart 5: Box Plot — State-wise Unemployment ───────────────────────────
state_order = (df.groupby("Region")["Unemployment_Rate"]
                 .median()
                 .sort_values(ascending=False)
                 .index)
fig, ax = plt.subplots(figsize=(16, 7))
df_sorted = df.copy()
df_sorted["Region"] = pd.Categorical(df_sorted["Region"], categories=state_order, ordered=True)
df_sorted.sort_values("Region", inplace=True)
sns.boxplot(data=df_sorted, x="Region", y="Unemployment_Rate", palette="Blues_r", ax=ax)
ax.set_title("State-wise Unemployment Rate Distribution (Box Plot)", fontsize=14, fontweight="bold")
ax.set_xlabel("State / Region")
ax.set_ylabel("Unemployment Rate (%)")
plt.xticks(rotation=90, fontsize=8)
save("05_boxplot_states.png")

# ── Chart 6: Heatmap — Avg Unemployment by Region & Month ────────────────
df["Month"] = df["Date"].dt.to_period("M").astype(str)
pivot = df.pivot_table(index="Region", columns="Month",
                       values="Unemployment_Rate", aggfunc="mean")
fig, ax = plt.subplots(figsize=(18, 12))
sns.heatmap(pivot, cmap="YlOrRd", linewidths=0.3, linecolor="white",
            cbar_kws={"label": "Unemployment Rate (%)"}, ax=ax)
ax.set_title("Heatmap — Unemployment Rate by Region & Month", fontsize=14, fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("Region")
plt.xticks(rotation=45, ha="right", fontsize=8)
save("06_heatmap.png")

# ── Chart 7: Pre vs Post COVID comparison (bar) ───────────────────────────
fig, ax = plt.subplots(figsize=(6, 5))
labels = ["Pre-COVID\n(before Apr 2020)", "Post-COVID\n(Apr 2020 onwards)"]
vals   = [pre_covid, post_covid]
colors = ["#3b82d4", "#ef4444"]
bars   = ax.bar(labels, vals, color=colors, width=0.45)
ax.bar_label(bars, fmt="%.2f%%", padding=4, fontsize=12, fontweight="bold")
ax.set_title("COVID-19 Impact on Unemployment", fontsize=14, fontweight="bold")
ax.set_ylabel("Avg Unemployment Rate (%)")
ax.set_ylim(0, max(vals) * 1.3)
save("07_covid_impact.png")

print("\nAll charts saved!")

# ── Chart 8–10: Histogram + Box Plot (side-by-side) for each numerical column
NUM_COLS = [
    ("Unemployment_Rate",        "Unemployment Rate (%)",         "#3b82d4"),
    ("Employed",                 "Estimated Employed",             "#7c5cd8"),
    ("Labour_Participation_Rate","Labour Participation Rate (%)", "#10b981"),
]

for col, label, colour in NUM_COLS:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    fig.suptitle(f"Distribution — {label}", fontsize=14, fontweight="bold")

    # Histogram with KDE
    ax1.hist(df[col], bins=35, color=colour, edgecolor="white", alpha=0.80)
    ax1.axvline(df[col].mean(),   color="#c0392b", linestyle="--", linewidth=1.4, label=f"Mean = {df[col].mean():.2f}")
    ax1.axvline(df[col].median(), color="#c9a84c", linestyle=":",  linewidth=1.4, label=f"Median = {df[col].median():.2f}")
    ax1.set_title("Histogram", fontsize=12)
    ax1.set_xlabel(label)
    ax1.set_ylabel("Frequency")
    ax1.legend(fontsize=9)

    # Box plot
    bp = ax2.boxplot(df[col].dropna(), vert=True, patch_artist=True,
                     boxprops=dict(facecolor=colour, alpha=0.6),
                     medianprops=dict(color="#c0392b", linewidth=2),
                     whiskerprops=dict(color="#444"),
                     capprops=dict(color="#444"),
                     flierprops=dict(marker="o", color=colour, alpha=0.4, markersize=4))
    ax2.set_title("Box Plot", fontsize=12)
    ax2.set_ylabel(label)
    ax2.set_xticks([])

    # Annotate Q1/Q3/median
    q1  = df[col].quantile(0.25)
    med = df[col].median()
    q3  = df[col].quantile(0.75)
    for val, lbl in [(q1, "Q1"), (med, "Mdn"), (q3, "Q3")]:
        ax2.axhline(val, color="#888", linestyle=":", linewidth=0.8)
        ax2.text(1.08, val, f"{lbl}={val:.1f}", va="center", fontsize=8, color="#444",
                 transform=ax2.get_yaxis_transform())

    slug = col.lower().replace("_", "")
    save(f"dist_{slug}.png")

# ── Chart 11–13: Value-count bar charts for categorical columns ───────────────
CAT_COLS = [
    ("Region",    "Region",    "#1a3a8f"),
    ("Frequency", "Frequency", "#c9a84c"),
    ("Area",      "Area",      "#0f6648"),
]

for col, label, colour in CAT_COLS:
    vc = df[col].value_counts().sort_values(ascending=True)
    fig_h = max(4, len(vc) * 0.35)
    fig, ax = plt.subplots(figsize=(10, fig_h))
    bars = ax.barh(vc.index, vc.values, color=colour, alpha=0.82)
    ax.bar_label(bars, padding=4, fontsize=8)
    ax.set_title(f"Value Counts — {label}", fontsize=13, fontweight="bold")
    ax.set_xlabel("Count")
    slug = col.lower()
    save(f"dist_{slug}.png")

print("\nAnalysis complete!")

# ── Chart 14: Correlation Heatmap ────────────────────────────────────────────
NUM_DF = df[["Unemployment_Rate", "Employed", "Labour_Participation_Rate"]]
corr_matrix = NUM_DF.corr()

NICE_NAMES = {
    "Unemployment_Rate":        "Unemployment\nRate (%)",
    "Employed":                 "Employed",
    "Labour_Participation_Rate":"Labour\nParticipation\nRate (%)",
}

fig, ax = plt.subplots(figsize=(7, 6))
im = ax.imshow(corr_matrix.values, cmap="RdYlGn", vmin=-1, vmax=1, aspect="auto")
plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="Pearson r")

labels = [NICE_NAMES[c] for c in corr_matrix.columns]
ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, fontsize=10)
ax.set_yticks(range(len(labels))); ax.set_yticklabels(labels, fontsize=10)

for i in range(len(corr_matrix)):
    for j in range(len(corr_matrix.columns)):
        val = corr_matrix.iloc[i, j]
        ax.text(j, i, f"{val:.3f}", ha="center", va="center",
                fontsize=12, fontweight="bold",
                color="black" if abs(val) < 0.6 else "white")

ax.set_title("Pearson Correlation Matrix", fontsize=14, fontweight="bold")
plt.tight_layout()
save("corr_heatmap.png")

# ── Charts 15–17: Scatter plots (with regression line, coloured by Area) ─────
SCATTER_PAIRS = [
    ("Unemployment_Rate",        "Labour_Participation_Rate",
     "Unemployment Rate (%)",    "Labour Participation Rate (%)"),
    ("Unemployment_Rate",        "Employed",
     "Unemployment Rate (%)",    "Estimated Employed"),
    ("Labour_Participation_Rate","Employed",
     "Labour Participation Rate (%)","Estimated Employed"),
]

AREA_COLORS = {"Rural": "#3b82d4", "Urban": "#e05c3a"}

for x_col, y_col, x_label, y_label in SCATTER_PAIRS:
    fig, ax = plt.subplots(figsize=(9, 6))
    for area, grp in df.groupby("Area"):
        ax.scatter(grp[x_col], grp[y_col],
                   c=AREA_COLORS.get(area, "#888"),
                   alpha=0.45, s=22, label=area, edgecolors="none")
    # overall regression line
    m, b = np.polyfit(df[x_col], df[y_col], 1)
    xs = np.linspace(df[x_col].min(), df[x_col].max(), 200)
    ax.plot(xs, m*xs + b, color="#1a1a1a", linewidth=1.8, linestyle="--", label="Regression")
    r = round(float(corr_matrix.loc[x_col, y_col]), 3)
    ax.set_title(f"{x_label}  vs  {y_label}  (r = {r})", fontsize=13, fontweight="bold")
    ax.set_xlabel(x_label); ax.set_ylabel(y_label)
    ax.legend(fontsize=10)
    slug = f"corr_scatter_{x_col.lower().replace('_','')}_{y_col.lower().replace('_','')}"
    save(f"{slug}.png")

print("\nCorrelation charts saved!")

# compute full corr dict for JSON
corr_dict = {
    r: {c: round(float(corr_matrix.loc[r, c]), 4) for c in corr_matrix.columns}
    for r in corr_matrix.index
}

def _interp(r):
    a = abs(r)
    if   a >= 0.90: strength = "Very strong"
    elif a >= 0.70: strength = "Strong"
    elif a >= 0.50: strength = "Moderate"
    elif a >= 0.30: strength = "Weak"
    else:           strength = "Very weak / negligible"
    direction = "positive" if r >= 0 else "negative"
    return f"{strength} {direction} correlation (r = {r:.3f})"

# ── 5. SAVE SUMMARY JSON for HTML report ─────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 5 — Saving Summary JSON")
print("=" * 60)

summary = {
    "cleaning_audit": {
        "raw_rows":          raw_rows,
        "clean_rows":        int(df.shape[0]),
        "rows_dropped":      rows_dropped,
        "col_names_whitespace": len(col_names_had_whitespace),
        "col_names_whitespace_list": [c.strip() for c in col_names_had_whitespace],
        "text_whitespace":   ws_counts,
        "missing_per_col":   {c: int(v) for c, v in missing_before.items()},
        "rows_with_any_null": rows_with_any_null,
        "duplicate_rows":    dupes,
        "date_dtype_before": "object (string)",
        "date_dtype_after":  "datetime64[ns]",
        "zero_unemployment": zero_ur,
        "zero_unemployment_note": "Retained — represent valid reported zero-unemployment months for small states/UTs",
        "steps": [
            {"step": "Column name whitespace", "action": "Stripped leading/trailing spaces from all 7 column names", "before": f"{len(col_names_had_whitespace)} columns had leading spaces", "after": "All column names clean"},
            {"step": "Text cell whitespace",   "action": "Stripped Region, Frequency, Area values", "before": f"Region: {ws_counts['Region']}, Frequency: {ws_counts['Frequency']}, Area: {ws_counts['Area']} cells had whitespace", "after": "All text values trimmed"},
            {"step": "Date type conversion",   "action": "Parsed Date column from string to datetime64 (dayfirst=True)", "before": "dtype: object (string), e.g. ' 31-05-2019'", "after": "dtype: datetime64[ns], e.g. 2019-05-31"},
            {"step": "Missing values",         "action": f"Dropped {rows_with_any_null} rows where all fields were NaN (blank CSV rows)", "before": f"{rows_with_any_null} rows fully null", "after": "No missing values"},
            {"step": "Duplicate rows",         "action": f"Dropped {dupes} exact duplicate rows (were the same blank rows)", "before": f"{dupes} duplicate rows", "after": "No duplicates"},
        ]
    },
    "total_records":   int(df.shape[0]),
    "total_regions":   int(df["Region"].nunique()),
    "date_range":      f"{df['Date'].min().strftime('%b %Y')} – {df['Date'].max().strftime('%b %Y')}",
    "overall_avg_unemployment":  round(float(df["Unemployment_Rate"].mean()), 2),
    "overall_max_unemployment":  round(float(df["Unemployment_Rate"].max()), 2),
    "overall_min_unemployment":  round(float(df["Unemployment_Rate"].min()), 2),
    "pre_covid_avg":  round(float(pre_covid), 2),
    "post_covid_avg": round(float(post_covid), 2),
    "area_avg": {k: round(float(v), 2) for k, v in area_avg.items()},
    "top10_regions": {k: round(float(v), 2) for k, v in region_avg.head(10).items()},
    "bottom5_regions": {k: round(float(v), 2) for k, v in region_avg.tail(5).items()},
    "descriptive_stats": {
        col: {stat: round(float(val), 2) for stat, val in desc[col].items()}
        for col in desc.columns
    },
    "distribution_stats": {
        col: {
            "mean":     round(float(df[col].mean()), 4),
            "median":   round(float(df[col].median()), 4),
            "std":      round(float(df[col].std()), 4),
            "skew":     round(float(df[col].skew()), 4),
            "kurtosis": round(float(df[col].kurtosis()), 4),
            "iqr":      round(float(df[col].quantile(0.75) - df[col].quantile(0.25)), 4),
            "outliers": int(((df[col] < df[col].quantile(0.25) - 1.5*(df[col].quantile(0.75)-df[col].quantile(0.25))) |
                             (df[col] > df[col].quantile(0.75) + 1.5*(df[col].quantile(0.75)-df[col].quantile(0.25)))).sum()),
            "shape": (
                "Right-skewed (positive)"  if df[col].skew() >  0.5 else
                "Left-skewed (negative)"   if df[col].skew() < -0.5 else
                "Approximately Normal"
            ),
        }
        for col in ["Unemployment_Rate", "Employed", "Labour_Participation_Rate"]
    },
    "cat_value_counts": {
        col: df[col].value_counts().to_dict()
        for col in ["Region", "Frequency", "Area"]
    },
    "correlation": {
        "matrix": corr_dict,
        "pairs": {
            f"{a}__{b}": {
                "r": corr_dict[a][b],
                "interpretation": _interp(corr_dict[a][b]),
                "scatter_key": f"charts/corr_scatter_{a.lower().replace('_','')}_{b.lower().replace('_','')}.png",
            }
            for a, b in [
                ("Unemployment_Rate", "Labour_Participation_Rate"),
                ("Unemployment_Rate", "Employed"),
                ("Labour_Participation_Rate", "Employed"),
            ]
        }
    },
    "charts": [
        {"file": "charts/01_monthly_trend.png",  "title": "Monthly Unemployment Trend"},
        {"file": "charts/02_top10_states.png",   "title": "Top 10 States by Unemployment"},
        {"file": "charts/03_rural_vs_urban.png", "title": "Rural vs Urban Unemployment"},
        {"file": "charts/04_distribution.png",   "title": "Distribution of Unemployment Rate"},
        {"file": "charts/05_boxplot_states.png", "title": "State-wise Box Plot"},
        {"file": "charts/06_heatmap.png",        "title": "Heatmap by Region & Month"},
        {"file": "charts/07_covid_impact.png",   "title": "COVID-19 Impact Comparison"},
        {"file": "charts/dist_unemploymentrate.png",        "title": "Distribution — Unemployment Rate"},
        {"file": "charts/dist_employed.png",                "title": "Distribution — Employed"},
        {"file": "charts/dist_labourparticipationrate.png", "title": "Distribution — Labour Participation Rate"},
        {"file": "charts/dist_region.png",                  "title": "Value Counts — Region"},
        {"file": "charts/dist_frequency.png",               "title": "Value Counts — Frequency"},
        {"file": "charts/dist_area.png",                    "title": "Value Counts — Area"},
        {"file": "charts/corr_heatmap.png",                 "title": "Correlation Heatmap"},
        {"file": "charts/corr_scatter_unemploymentrate_labourparticipationrate.png", "title": "Scatter: UR vs LPR"},
        {"file": "charts/corr_scatter_unemploymentrate_employed.png",                "title": "Scatter: UR vs Employed"},
        {"file": "charts/corr_scatter_labourparticipationrate_employed.png",         "title": "Scatter: LPR vs Employed"},
    ]
}

with open(RESULT_FILE, "w") as f:
    json.dump(summary, f, indent=2)

print(f"Summary saved -> {RESULT_FILE}")

# ── 6. ENCODE ALL CHARTS TO BASE64 JSON ──────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 6 — Encoding charts to base64")
print("=" * 60)

import base64, glob as _glob

charts_b64 = {}
for path in _glob.glob(os.path.join(CHART_DIR, "*.png")):
    with open(path, "rb") as fh:
        charts_b64[path.replace("\\", "/")] = base64.b64encode(fh.read()).decode()
    print(f"  Encoded -> {path}")

with open("results/charts_b64.json", "w") as fh:
    json.dump(charts_b64, fh)

print(f"charts_b64.json saved ({len(charts_b64)} images)")
print("\nAll done!")
