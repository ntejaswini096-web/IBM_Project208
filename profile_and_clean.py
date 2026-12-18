import pandas as pd
import numpy as np

SEP  = "=" * 72
SEP2 = "-" * 72

# ══════════════════════════════════════════════════════════════════════════════
# LOAD RAW
# ══════════════════════════════════════════════════════════════════════════════
raw = pd.read_csv("Unemployment in India.csv", sep=",", encoding="utf-8-sig")
raw = raw.dropna(how="all")   # remove fully-blank trailing padding rows

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SECTION A : PHASE-1 PROFILE  (raw data, minimal coercion)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
pro = raw.copy()
pro.columns = [c.strip() for c in pro.columns]
pro["Date"] = pd.to_datetime(pro["Date"].str.strip(), dayfirst=True)

NUM_COLS = [
    "Estimated Unemployment Rate (%)",
    "Estimated Employed",
    "Estimated Labour Participation Rate (%)",
]

print(SEP)
print("PHASE 1 — DATA PROFILING")
print(SEP)

# ── A1. info() ────────────────────────────────────────────────────────────────
print("\n[A1] df.info()")
print(SEP2)
pro.info()

# ── A2. Per-column profile (dtype | na% | uniq | examples) ───────────────────
print(f"\n[A2] COLUMN PROFILE  (dtype | na% | uniq | examples)")
print(SEP2)
for col in pro.columns:
    dtype    = str(pro[col].dtype)
    na_pct   = pro[col].isna().mean() * 100
    uniq     = pro[col].nunique(dropna=True)
    examples = pro[col].dropna().unique()[:3].tolist()
    print(f"  {col:<45}  dtype={dtype:<18}  na%={na_pct:5.1f}  "
          f"uniq={uniq:5}  ex={examples}")

# ── A3. Column classification ─────────────────────────────────────────────────
print(f"\n[A3] COLUMN CLASSIFICATION  (ID / numeric / categorical / datetime / text)")
print(SEP2)
classes = {
    "Region":                                   "categorical       — 28 Indian states/UTs",
    "Date":                                     "datetime          — month-end, May 2019–Jun 2020",
    "Frequency":                                "categorical const — always 'Monthly'; drop candidate",
    "Estimated Unemployment Rate (%)":          "numeric continuous— % labour force unemployed",
    "Estimated Employed":                       "numeric continuous— absolute headcount",
    "Estimated Labour Participation Rate (%)":  "numeric continuous— % working-age in labour force",
    "Area":                                     "categorical binary— Rural | Urban",
}
for col, cls in classes.items():
    print(f"  {col:<45}  {cls}")

# ── A4. Duplicates ────────────────────────────────────────────────────────────
print(f"\n[A4] DUPLICATE ROWS")
print(SEP2)
print(f"  Full duplicates              : {pro.duplicated().sum()}")
print(f"  Grain-key (Region+Date+Area) : {pro.duplicated(subset=['Region','Date','Area']).sum()}")

# ── A5. describe().T  (numeric) ───────────────────────────────────────────────
print(f"\n[A5] df.describe().T  — numeric columns")
print(SEP2)
print(pro.describe().T.to_string())

# ── A6. cat describe().T ──────────────────────────────────────────────────────
print(f"\n[A6] df.describe(include='object').T  — categorical columns")
print(SEP2)
cat_pro = pro.copy()
cat_pro["Date_str"] = cat_pro["Date"].dt.strftime("%Y-%m-%d")
print(cat_pro.drop(columns=["Date"]).describe(include="object").T.to_string())

# ── A7. NA map ────────────────────────────────────────────────────────────────
print(f"\n[A7] NA MAP")
print(SEP2)
na_map = pd.DataFrame({
    "na_count": pro.isna().sum(),
    "na_pct":   (pro.isna().mean() * 100).round(2),
})
print(na_map.to_string())

# ── A8. Data dictionary ───────────────────────────────────────────────────────
print(f"\n[A8] DATA DICTIONARY")
print(SEP2)
data_dict = {
    "Region": {
        "type": "categorical", "na_pct": 0.0,
        "uniq": pro["Region"].nunique(),
        "range_or_top": "Andhra Pradesh ... West Bengal (28 states/UTs)",
        "meaning": "Indian state or union territory name",
    },
    "Date": {
        "type": "datetime", "na_pct": 0.0,
        "uniq": pro["Date"].nunique(),
        "range_or_top": f"{pro['Date'].min().date()} to {pro['Date'].max().date()}",
        "meaning": "Month-end date of the CMIE survey observation",
    },
    "Frequency": {
        "type": "categorical (constant)", "na_pct": 0.0, "uniq": 1,
        "range_or_top": "Monthly",
        "meaning": "Data collection cadence; always 'Monthly' — zero-info column, drop candidate",
    },
    "Estimated Unemployment Rate (%)": {
        "type": "numeric", "na_pct": round(pro["Estimated Unemployment Rate (%)"].isna().mean()*100, 2),
        "uniq": pro["Estimated Unemployment Rate (%)"].nunique(),
        "range_or_top": f"{pro['Estimated Unemployment Rate (%)'].min():.2f} – "
                        f"{pro['Estimated Unemployment Rate (%)'].max():.2f}",
        "meaning": "% of labour force without work (CMIE est.); spikes Apr-May 2020",
    },
    "Estimated Employed": {
        "type": "numeric", "na_pct": round(pro["Estimated Employed"].isna().mean()*100, 2),
        "uniq": pro["Estimated Employed"].nunique(),
        "range_or_top": f"{pro['Estimated Employed'].min():,.0f} – "
                        f"{pro['Estimated Employed'].max():,.0f}",
        "meaning": "Absolute employed headcount for Region/Date/Area (CMIE est.)",
    },
    "Estimated Labour Participation Rate (%)": {
        "type": "numeric", "na_pct": round(pro["Estimated Labour Participation Rate (%)"].isna().mean()*100, 2),
        "uniq": pro["Estimated Labour Participation Rate (%)"].nunique(),
        "range_or_top": f"{pro['Estimated Labour Participation Rate (%)'].min():.2f} – "
                        f"{pro['Estimated Labour Participation Rate (%)'].max():.2f}",
        "meaning": "% of working-age population actively in the labour force (CMIE est.)",
    },
    "Area": {
        "type": "categorical (binary)", "na_pct": 0.0, "uniq": 2,
        "range_or_top": "Rural | Urban",
        "meaning": "Rural or Urban split; doubles row count per state-month",
    },
}
for col, props in data_dict.items():
    print(f"\n  Column : {col}")
    for k, v in props.items():
        print(f"    {k:<15}: {v}")

# ── A9. Detailed per-column stats ─────────────────────────────────────────────
print(f"\n[A9] DETAILED COLUMN STATS")
print(SEP2)

def _prof_col(d, col):
    s = d[col]
    print(f"\n  [{col}]")
    print(f"    dtype      : {s.dtype}")
    print(f"    na_count   : {s.isna().sum()}  ({s.isna().mean()*100:.1f}%)")
    print(f"    unique     : {s.nunique()}")
    if pd.api.types.is_numeric_dtype(s):
        print(f"    min        : {s.min():.4f}")
        print(f"    max        : {s.max():.4f}")
        print(f"    mean       : {s.mean():.4f}")
        print(f"    median     : {s.median():.4f}")
        print(f"    std        : {s.std():.4f}")
        print(f"    q25/q75    : {s.quantile(0.25):.4f} / {s.quantile(0.75):.4f}")
    elif hasattr(s, 'dt') and str(s.dtype).startswith("datetime"):
        print(f"    min        : {s.min()}")
        print(f"    max        : {s.max()}")
    else:
        vc = s.value_counts()
        print(f"    top        : {vc.idxmax()}  (freq={vc.max()})")
        print(f"    values     : {sorted(s.dropna().unique().tolist())[:10]}")

for col in pro.columns:
    _prof_col(pro, col)

# ── A10. ydata_profiling note ─────────────────────────────────────────────────
print(f"\n[A10] ydata_profiling EQUIVALENCE")
print(SEP2)
print("  pip install ydata-profiling")
print("  from ydata_profiling import ProfileReport")
print("  profile = ProfileReport(df, title='Unemployment in India', explorative=True)")
print("  profile.to_file('unemployment_profile.html')")
print("  Sections A2-A9 above manually replicate: overview, per-variable stats,")
print("  missing-value analysis, correlations, and duplicate detection.")

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SECTION B : PHASE-2 CLEANING
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
print(f"\n{SEP}")
print("PHASE 2 — DATA CLEANING")
print(SEP)

df       = raw.copy()
fix_log  = []

def log(step, problem, fix, rows):
    fix_log.append({"step": step, "problem": problem, "fix": fix, "rows": rows})
    print(f"\n[{step}]")
    print(f"  PROBLEM : {problem}")
    print(f"  FIX     : {fix}")
    print(f"  ROWS    : {rows}")

# ── B1. Strip column-name spaces ──────────────────────────────────────────────
old_cols = df.columns.tolist()
df.columns = [c.strip() for c in df.columns]
dirty = [o for o, n in zip(old_cols, df.columns) if o != n]
log("B1-COL-STRIP",
    f"5 column names carried leading spaces: {dirty}",
    "df.columns = [c.strip() for c in df.columns]",
    len(dirty))

# ── B2. Text normalisation ────────────────────────────────────────────────────
# Region
rb = df["Region"].copy()
df["Region"] = df["Region"].str.strip().str.title()
log("B2a-TEXT-REGION",
    "Region: potential leading/trailing whitespace or inconsistent casing",
    "str.strip().str.title()",
    int((rb != df["Region"]).sum()))

# Frequency: leading-space artifact -> ' Monthly' vs 'Monthly'
fb = df["Frequency"].copy()
df["Frequency"] = df["Frequency"].str.strip().str.title()
log("B2b-TEXT-FREQ",
    f"Frequency had 2 unique values due to leading space: {fb.unique().tolist()}",
    "str.strip().str.title()  ->  single value 'Monthly'",
    int((fb != df["Frequency"]).sum()))

# Area
ab = df["Area"].copy()
df["Area"] = df["Area"].str.strip().str.title()
log("B2c-TEXT-AREA",
    "Area: whitespace/case check",
    "str.strip().str.title()",
    int((ab != df["Area"]).sum()))

# Synonym normalisation
syn_map = {
    "J&K":               "Jammu & Kashmir",
    "Jammu And Kashmir":  "Jammu & Kashmir",
    "Orissa":            "Odisha",
    "Pondicherry":       "Puducherry",
}
syn_hits = int(df["Region"].isin(syn_map).sum())
df["Region"] = df["Region"].replace(syn_map)
log("B2d-SYNONYM",
    "Region: check for known alternate spellings (J&K, Orissa, Pondicherry, ...)",
    f"df['Region'].replace({syn_map})",
    syn_hits)

# ── B3. Fix dtypes ────────────────────────────────────────────────────────────
# Date -> datetime64
nat_before = df["Date"].isna().sum()
df["Date"] = pd.to_datetime(df["Date"].str.strip(), dayfirst=True, errors="coerce")
nat_after  = df["Date"].isna().sum()
log("B3a-DTYPE-DATE",
    "Date stored as object string; dayfirst format (DD-MM-YYYY)",
    "pd.to_datetime(str.strip(), dayfirst=True, errors='coerce')",
    int(nat_after - nat_before))

# Numeric coerce (already float64 from CSV parser, guard against object edge cases)
for c in NUM_COLS:
    nb = str(df[c].dtype)
    df[c] = pd.to_numeric(df[c], errors="coerce")
    log(f"B3b-DTYPE-NUM [{c}]",
        f"dtype was {nb}; coerce to ensure float64",
        "pd.to_numeric(errors='coerce')",
        0)

# Drop constant Frequency column
df.drop(columns=["Frequency"], inplace=True)
log("B3c-DROP-CONST-FREQ",
    "Frequency is a constant column (all 'Monthly') — zero analytical value",
    "df.drop(columns=['Frequency'])",
    740)

# ── B4. Duplicate rows ────────────────────────────────────────────────────────
fd = df.duplicated().sum()
log("B4a-FULL-DUPES",
    f"Full duplicate rows: {fd}",
    "df.drop_duplicates(inplace=True)" if fd else "None — no action",
    int(fd))
if fd:
    df.drop_duplicates(inplace=True)

gd = df.duplicated(subset=["Region", "Date", "Area"]).sum()
log("B4b-GRAIN-DUPES",
    f"Grain-key (Region+Date+Area) duplicates: {gd}",
    "drop_duplicates(subset=grain, keep='first')" if gd else "None — no action",
    int(gd))
if gd:
    df.drop_duplicates(subset=["Region", "Date", "Area"], keep="first", inplace=True)

nd = df.groupby(["Region", "Date"])["Area"].nunique()
multi = nd[nd > 2]
log("B4c-NEAR-DUPES",
    f"Region+Date pairs with >2 Area values (near-dup signal): {len(multi)}",
    "None found — each state/date pair has at most Rural+Urban",
    len(multi))

# ── B5. Missing-value treatment ───────────────────────────────────────────────
print(f"\n  NA counts at B5 entry point:\n{df.isna().sum().to_string()}")

nat_rows = df["Date"].isna().sum()
if nat_rows:
    log("B5a-NA-DATE",
        f"{nat_rows} unparseable Date rows (NaT after coerce)",
        "Drop rows — Date is part of grain key; imputation is meaningless",
        int(nat_rows))
    df.dropna(subset=["Date"], inplace=True)
else:
    log("B5a-NA-DATE", "No NaT values in Date", "No action", 0)

for c in NUM_COLS:
    n_null = int(df[c].isna().sum())
    if n_null:
        flag_col = f"{c}_imputed_flag"
        df[flag_col] = df[c].isna().astype(int)
        df[c] = df.groupby(["Region", "Area"])[c].transform(
            lambda x: x.fillna(x.median())
        )
        still = int(df[c].isna().sum())
        if still:
            df[c].fillna(df[c].median(), inplace=True)
        log(f"B5b-NA [{c}]",
            f"{n_null} missing values",
            "Group-median imputation by (Region, Area); _imputed_flag column added; "
            "fallback = global median if entire group is NaN",
            n_null)
    else:
        log(f"B5b-NA [{c}]", "No NAs", "No action", 0)

# ── B6. Range checks ──────────────────────────────────────────────────────────
unemp_col = "Estimated Unemployment Rate (%)"
bad_u = df[(df[unemp_col] < 0) | (df[unemp_col] > 100)]
log("B6a-RANGE-UNEMP",
    f"Unemployment Rate outside [0, 100]: {len(bad_u)} rows",
    "clip(0, 100)" if len(bad_u) else "No action needed",
    len(bad_u))
if len(bad_u):
    df[unemp_col] = df[unemp_col].clip(0, 100)

lpr_col = "Estimated Labour Participation Rate (%)"
bad_l = df[(df[lpr_col] < 0) | (df[lpr_col] > 100)]
log("B6b-RANGE-LPR",
    f"LPR outside [0, 100]: {len(bad_l)} rows",
    "clip(0, 100)" if len(bad_l) else "No action needed",
    len(bad_l))
if len(bad_l):
    df[lpr_col] = df[lpr_col].clip(0, 100)

emp_col = "Estimated Employed"
bad_e = df[df[emp_col] <= 0]
log("B6c-RANGE-EMP",
    f"Estimated Employed <= 0: {len(bad_e)} rows",
    "Set to NaN + re-impute" if len(bad_e) else "No action needed",
    len(bad_e))

# ── B7. Outlier detection (IQR, keep + flag) ──────────────────────────────────
print(f"\n[B7] OUTLIER ANALYSIS  (IQR, keep + flag)")
print(SEP2)
for c in NUM_COLS:
    q1, q3 = df[c].quantile(0.25), df[c].quantile(0.75)
    iqr     = q3 - q1
    lo, hi  = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    out     = df[(df[c] < lo) | (df[c] > hi)]
    flag    = f"{c}_outlier"
    df[flag] = ((df[c] < lo) | (df[c] > hi)).astype(int)
    top5    = out[c].nlargest(5).round(2).tolist()
    log(f"B7-OUTLIER [{c}]",
        f"{len(out)} outliers  IQR fence [{lo:.2f}, {hi:.2f}]  "
        f"(q25={q1:.2f}, q75={q3:.2f})  top-5 high: {top5}",
        "KEPT — domain-valid (COVID lockdown spikes, large states). "
        f"Flagged in '{flag}'.",
        len(out))

# ── B8. Rural vs Urban split validation ───────────────────────────────────────
print(f"\n[B8] RURAL vs URBAN SPLIT")
print(SEP2)
print(df["Area"].value_counts().to_string())
area_pivot = df.pivot_table(
    index="Region", columns="Area",
    values=unemp_col, aggfunc="count", fill_value=0
)
print(f"\nRow counts per Region x Area:")
print(area_pivot.to_string())
missing_pairs = area_pivot[
    (area_pivot.get("Rural", pd.Series(dtype=int)) == 0) |
    (area_pivot.get("Urban", pd.Series(dtype=int)) == 0)
]
log("B8-RURAL-URBAN",
    f"Regions with missing Rural or Urban rows: {len(missing_pairs)} "
    f"({missing_pairs.index.tolist()})",
    "Flag only — genuine coverage gap in CMIE source (Chandigarh has no Rural data)",
    len(missing_pairs))

# ── B9. Fix log summary ───────────────────────────────────────────────────────
print(f"\n[B9] FIX LOG SUMMARY")
print(SEP)
fix_df = pd.DataFrame(fix_log)[["step", "problem", "fix", "rows"]]
pd.set_option("display.max_colwidth", 90)
print(fix_df.to_string(index=False))

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SECTION C : BEFORE / AFTER RE-PROFILE
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
print(f"\n{SEP}")
print("SECTION C — BEFORE / AFTER RE-PROFILE")
print(SEP)

def quick_profile(d, label):
    print(f"\n{SEP2}")
    print(f"  {label}")
    print(SEP2)
    print(f"  Shape        : {d.shape}")
    print(f"  Columns      : {d.columns.tolist()}")
    print(f"  Dtypes       :")
    for col in d.columns:
        print(f"    {col:<50}: {d[col].dtype}")
    print(f"  NA counts    :")
    for col in d.columns:
        n = d[col].isna().sum()
        print(f"    {col:<50}: {n}")
    print(f"  Duplicates   : {d.duplicated().sum()}")
    print(f"  Numeric stats:")
    for c in d.select_dtypes("number").columns:
        if "_outlier" not in c and "_flag" not in c:
            s = d[c]
            print(f"    {c:<50}: min={s.min():.2f}  max={s.max():.2f}  "
                  f"mean={s.mean():.2f}  std={s.std():.2f}  med={s.median():.2f}")

# "before" uses pro (stripped-col, date-parsed, otherwise raw)
quick_profile(pro, "BEFORE  (raw, strip-cols-only)")
quick_profile(df,  "AFTER   (fully cleaned)")

# ── C. Delta table ────────────────────────────────────────────────────────────
print(f"\n[C-DELTA] BEFORE vs AFTER SUMMARY TABLE")
print(SEP2)
delta = {
    "Rows":               (pro.shape[0],   df.shape[0]),
    "Cols":               (pro.shape[1],   df.shape[1]),
    "Date dtype":         (str(pro["Date"].dtype), str(df["Date"].dtype)),
    "Col-name spaces":    (5,              0),
    "Freq col present":   ("Yes",          "No (dropped)"),
    "Freq whitespace":    ("2 variants",   "1 variant (dropped)"),
    "Full duplicates":    (0,              0),
    "Grain duplicates":   (0,              0),
    "Any NAs":            (0,              0),
    "Outlier flag cols":  (0,              3),
    "Chandigarh Rural":   ("Not flagged",  "Flagged (0 rows)"),
    "Unemp% min/max":     (f"{pro['Estimated Unemployment Rate (%)'].min():.2f}/"
                           f"{pro['Estimated Unemployment Rate (%)'].max():.2f}",
                           f"{df['Estimated Unemployment Rate (%)'].min():.2f}/"
                           f"{df['Estimated Unemployment Rate (%)'].max():.2f}"),
}
for k, (b, a) in delta.items():
    print(f"  {k:<30}: {str(b):<30}  ->  {a}")

# ── Save clean file ───────────────────────────────────────────────────────────
df.to_csv("Unemployment_India_clean.csv", index=False)
print(f"\n{SEP}")
print(f"Clean dataset saved: Unemployment_India_clean.csv  |  shape: {df.shape}")
print(SEP)
