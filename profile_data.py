import pandas as pd
import numpy as np

# ── Load ──────────────────────────────────────────────────────────────────────
df = pd.read_csv("Unemployment in India.csv", sep=",", encoding="utf-8-sig")
df = df.dropna(how="all")
df.columns = [c.strip() for c in df.columns]
df["Date"] = pd.to_datetime(df["Date"].str.strip(), dayfirst=True)

# ── 1. info() ─────────────────────────────────────────────────────────────────
print("=" * 70)
print("1. df.info()")
print("=" * 70)
df.info()

# ── 2. Per-column profile (dtype, na%, unique count, example values) ───────────
print("\n" + "=" * 70)
print("2. COLUMN PROFILE  (dtype | na% | uniq | examples)")
print("=" * 70)
for col in df.columns:
    dtype  = str(df[col].dtype)
    na_pct = df[col].isna().mean() * 100
    uniq   = df[col].nunique(dropna=True)
    examples = df[col].dropna().unique()[:3].tolist()
    print(f"  {col:<45}  dtype={dtype:<10}  na%={na_pct:5.1f}  uniq={uniq:5}  ex={examples}")

# ── 3. Classify columns ───────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("3. COLUMN CLASSIFICATION  (ID / numeric / categorical / datetime / text)")
print("=" * 70)
classification = {
    "Region":                                "categorical",
    "Date":                                  "datetime",
    "Frequency":                             "categorical (constant)",
    "Estimated Unemployment Rate (%)":       "numeric (continuous)",
    "Estimated Employed":                    "numeric (continuous)",
    "Estimated Labour Participation Rate (%)": "numeric (continuous)",
    "Area":                                  "categorical (binary)",
}
for col, cls in classification.items():
    print(f"  {col:<45}  {cls}")

# ── 4. Duplicate rows ─────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("4. DUPLICATE ROWS")
print("=" * 70)
full_dupes = df.duplicated().sum()
grain_dupes = df.duplicated(subset=["Region", "Date", "Area"]).sum()
print(f"  Full duplicate rows       : {full_dupes}")
print(f"  Grain-key duplicate rows  : {grain_dupes}  (Region + Date + Area)")

# ── 5. desc().T  (numeric columns) ───────────────────────────────────────────
print("\n" + "=" * 70)
print("5. df.describe().T  (numeric columns)")
print("=" * 70)
print(df.describe().T.to_string())

# ── 6. Categorical describe().T ───────────────────────────────────────────────
print("\n" + "=" * 70)
print("6. df.describe(include='object').T  (categorical / text columns)")
print("=" * 70)
cat_df = df.copy()
cat_df["Date_str"] = cat_df["Date"].dt.strftime("%Y-%m-%d")
print(cat_df.drop(columns=["Date"]).describe(include="object").T.to_string())

# ── 7. NA map ─────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("7. NA MAP  (count and % per column)")
print("=" * 70)
na_map = pd.DataFrame({
    "na_count": df.isna().sum(),
    "na_pct":   (df.isna().mean() * 100).round(2),
})
print(na_map.to_string())

# ── 8. Data dictionary ────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("8. DATA DICTIONARY")
print("=" * 70)
data_dict = {
    "Region": {
        "type": "categorical", "na%": 0.0, "uniq": 28,
        "range/top": "Andhra Pradesh ... West Bengal",
        "meaning": "Indian state or union territory name"
    },
    "Date": {
        "type": "datetime", "na%": 0.0, "uniq": df["Date"].nunique(),
        "range/top": f"{df['Date'].min().date()} to {df['Date'].max().date()}",
        "meaning": "Month-end date of the CMIE survey observation"
    },
    "Frequency": {
        "type": "categorical (constant)", "na%": 0.0, "uniq": 1,
        "range/top": "Monthly",
        "meaning": "Data collection frequency; always Monthly -- constant, can be dropped"
    },
    "Estimated Unemployment Rate (%)": {
        "type": "numeric", "na%": round(df["Estimated Unemployment Rate (%)"].isna().mean()*100, 2),
        "uniq": df["Estimated Unemployment Rate (%)"].nunique(),
        "range/top": f"{df['Estimated Unemployment Rate (%)'].min():.2f} to {df['Estimated Unemployment Rate (%)'].max():.2f}",
        "meaning": "% of labour force without work (CMIE estimate); spikes in Apr-May 2020 lockdown"
    },
    "Estimated Employed": {
        "type": "numeric", "na%": round(df["Estimated Employed"].isna().mean()*100, 2),
        "uniq": df["Estimated Employed"].nunique(),
        "range/top": f"{df['Estimated Employed'].min():,.0f} to {df['Estimated Employed'].max():,.0f}",
        "meaning": "Absolute employed headcount for that region/month/area (CMIE estimate)"
    },
    "Estimated Labour Participation Rate (%)": {
        "type": "numeric", "na%": round(df["Estimated Labour Participation Rate (%)"].isna().mean()*100, 2),
        "uniq": df["Estimated Labour Participation Rate (%)"].nunique(),
        "range/top": f"{df['Estimated Labour Participation Rate (%)'].min():.2f} to {df['Estimated Labour Participation Rate (%)'].max():.2f}",
        "meaning": "% of working-age population actively in the labour force (CMIE estimate)"
    },
    "Area": {
        "type": "categorical (binary)", "na%": 0.0, "uniq": 2,
        "range/top": "Rural | Urban",
        "meaning": "Rural or Urban area classification; splits each state-month into two rows"
    },
}
for col, props in data_dict.items():
    print(f"\n  Column : {col}")
    for k, v in props.items():
        print(f"    {k:<12}: {v}")

# ── 9. Per-column detailed profile (Region, Date, Freq, Unemp%, Emp, LPR%, Area) ──
print("\n" + "=" * 70)
print("9. DETAILED COLUMN PROFILES")
print("=" * 70)

profiles = {
    "Region": {
        "type": "categorical",
        "na%":  df["Region"].isna().mean() * 100,
        "uniq": df["Region"].nunique(),
        "top":  df["Region"].value_counts().idxmax(),
        "top_freq": df["Region"].value_counts().max(),
        "all_values": sorted(df["Region"].dropna().unique()),
    },
    "Date": {
        "type": "datetime",
        "na%":  df["Date"].isna().mean() * 100,
        "uniq": df["Date"].nunique(),
        "min":  df["Date"].min(),
        "max":  df["Date"].max(),
    },
    "Frequency": {
        "type": "categorical (constant)",
        "na%":  df["Frequency"].isna().mean() * 100,
        "uniq": df["Frequency"].nunique(),
        "top":  df["Frequency"].value_counts().idxmax(),
    },
    "Estimated Unemployment Rate (%)": {
        "type": "numeric",
        "na%":  df["Estimated Unemployment Rate (%)"].isna().mean() * 100,
        "uniq": df["Estimated Unemployment Rate (%)"].nunique(),
        "min":  df["Estimated Unemployment Rate (%)"].min(),
        "max":  df["Estimated Unemployment Rate (%)"].max(),
        "mean": df["Estimated Unemployment Rate (%)"].mean(),
        "std":  df["Estimated Unemployment Rate (%)"].std(),
        "median": df["Estimated Unemployment Rate (%)"].median(),
    },
    "Estimated Employed": {
        "type": "numeric",
        "na%":  df["Estimated Employed"].isna().mean() * 100,
        "uniq": df["Estimated Employed"].nunique(),
        "min":  df["Estimated Employed"].min(),
        "max":  df["Estimated Employed"].max(),
        "mean": df["Estimated Employed"].mean(),
        "std":  df["Estimated Employed"].std(),
        "median": df["Estimated Employed"].median(),
    },
    "Estimated Labour Participation Rate (%)": {
        "type": "numeric",
        "na%":  df["Estimated Labour Participation Rate (%)"].isna().mean() * 100,
        "uniq": df["Estimated Labour Participation Rate (%)"].nunique(),
        "min":  df["Estimated Labour Participation Rate (%)"].min(),
        "max":  df["Estimated Labour Participation Rate (%)"].max(),
        "mean": df["Estimated Labour Participation Rate (%)"].mean(),
        "std":  df["Estimated Labour Participation Rate (%)"].std(),
        "median": df["Estimated Labour Participation Rate (%)"].median(),
    },
    "Area": {
        "type": "categorical (binary)",
        "na%":  df["Area"].isna().mean() * 100,
        "uniq": df["Area"].nunique(),
        "top":  df["Area"].value_counts().idxmax(),
        "value_counts": df["Area"].value_counts().to_dict(),
    },
}

for col, prof in profiles.items():
    print(f"\n  [{col}]")
    for k, v in prof.items():
        if isinstance(v, float):
            print(f"    {k:<14}: {v:.4f}")
        elif isinstance(v, list):
            print(f"    {k:<14}: {v}")
        else:
            print(f"    {k:<14}: {v}")

# ── 10. ydata_profiling comparison note ──────────────────────────────────────
print("\n" + "=" * 70)
print("10. ydata_profiling (pandas-profiling) EQUIVALENCE NOTE")
print("=" * 70)
print("""
  To generate a full ydata_profiling HTML report run:

      from ydata_profiling import ProfileReport
      profile = ProfileReport(df, title="Unemployment in India Profile", explorative=True)
      profile.to_file("unemployment_profile.html")

  The report above (sections 2-9) manually replicates the key statistics
  produced by ydata_profiling:
    - Overview (shape, dtypes, missing, duplicates)
    - Per-variable stats (type, na%, uniq, min/max/top, distribution)
    - Correlations (Pearson/Spearman available via profile.get_description())
  Install: pip install ydata-profiling
""")
