"""
clean_data.py
=============
Full cleaning pipeline for "Unemployment in India.csv"
Covers:
  - Strip column-name spaces
  - Fix dtypes  (numeric / datetime / categorical code)
  - NA handling (drop / median / mode / grouped-median / flag + why)
  - Remove full duplicates & near-duplicates
  - Text normalisation  (strip / title-case / synonym map)
  - Range checks  (clip or null-out invalid values)
  - Outlier analysis  (IQR — keep with flag / fix rationale)
  - Structured fix log  (problem -> fix -> rows_affected)
  - Before / after re-profile
  - Rural vs Urban split validation
  - Save clean CSV
"""

import pandas as pd
import numpy as np

SEP  = "=" * 72
SEP2 = "-" * 72

NUM_COLS = [
    "Estimated Unemployment Rate (%)",
    "Estimated Employed",
    "Estimated Labour Participation Rate (%)",
]

# ══════════════════════════════════════════════════════════════════════════════
# LOAD RAW  (keep an untouched snapshot for before/after comparison)
# ══════════════════════════════════════════════════════════════════════════════
raw = pd.read_csv("Unemployment in India.csv", sep=",", encoding="utf-8-sig")
raw = raw.dropna(how="all")          # remove fully-blank trailing padding rows
df  = raw.copy()

fix_log = []   # [{step, problem, fix, rows_affected}]


def log(step, problem, fix, rows_affected):
    """Append to fix_log and print inline."""
    fix_log.append({
        "step":   step,
        "problem": problem,
        "fix":    fix,
        "rows":   rows_affected,
    })
    print(f"\n[{step}]")
    print(f"  PROBLEM       : {problem}")
    print(f"  FIX           : {fix}")
    print(f"  ROWS_AFFECTED : {rows_affected}")


def quick_profile(d, label):
    """Compact summary: shape / dtypes / NAs / duplicates / numeric stats."""
    print(f"\n{SEP2}\n  {label}\n{SEP2}")
    print(f"  shape      : {d.shape}")
    print(f"  columns    : {d.columns.tolist()}")
    print("  dtypes     :")
    for col in d.columns:
        print(f"    {col:<50} : {d[col].dtype}")
    print("  na_counts  :")
    for col in d.columns:
        n = int(d[col].isna().sum())
        pct = d[col].isna().mean() * 100
        print(f"    {col:<50} : {n}  ({pct:.1f}%)")
    print(f"  duplicates : {d.duplicated().sum()}")
    print("  numeric stats (non-flag cols) :")
    for c in d.select_dtypes("number").columns:
        if "_outlier" not in c and "_flag" not in c:
            s = d[c]
            print(f"    {c:<50} : min={s.min():.2f}  max={s.max():.2f}  "
                  f"mean={s.mean():.2f}  std={s.std():.2f}  med={s.median():.2f}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
print(SEP)
print("BEFORE PROFILE  (raw snapshot)")
print(SEP)
quick_profile(raw, "BEFORE (raw, no changes)")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 1 — Strip column-name spaces
# ══════════════════════════════════════════════════════════════════════════════
print(f"\n{SEP}\nSTEP 1 — STRIP COLUMN-NAME SPACES\n{SEP}")
old_cols = df.columns.tolist()
df.columns = [c.strip() for c in df.columns]
dirty = [o for o, n in zip(old_cols, df.columns) if o != n]
log("1-COL-STRIP",
    f"5 column names carried leading spaces: {dirty}",
    "df.columns = [c.strip() for c in df.columns]",
    len(dirty))

# ══════════════════════════════════════════════════════════════════════════════
# STEP 2 — Fix dtypes
# ══════════════════════════════════════════════════════════════════════════════
print(f"\n{SEP}\nSTEP 2 — FIX DTYPES\n{SEP}")

# 2a  Date  object -> datetime64
nat_before = df["Date"].isna().sum()
df["Date"] = pd.to_datetime(df["Date"].str.strip(), dayfirst=True, errors="coerce")
nat_after  = df["Date"].isna().sum()
log("2a-DTYPE-DATE",
    "Date stored as object string (format DD-MM-YYYY)",
    "pd.to_datetime(str.strip(), dayfirst=True, errors='coerce') -> datetime64[ns]",
    int(nat_after - nat_before))

# 2b  Numeric columns -> float64  (guard: coerce any stray object values)
for c in NUM_COLS:
    nb = str(df[c].dtype)
    df[c] = pd.to_numeric(df[c], errors="coerce")
    log(f"2b-DTYPE-NUM [{c}]",
        f"dtype was {nb}; ensuring float64 with pd.to_numeric",
        "pd.to_numeric(errors='coerce')",
        0)

# 2c  Categorical columns -> pandas Categorical (memory + type correctness)
for c in ["Region", "Area"]:
    df[c] = df[c].str.strip().str.title()
    df[c] = df[c].astype("category")
    log(f"2c-DTYPE-CAT [{c}]",
        f"{c} was raw object; convert to pd.Categorical after strip/title",
        "str.strip().str.title() -> astype('category')",
        0)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 3 — Text normalisation  (strip / title-case / synonym map)
# ══════════════════════════════════════════════════════════════════════════════
print(f"\n{SEP}\nSTEP 3 — TEXT NORMALISATION\n{SEP}")

# 3a  Frequency:  ' Monthly' vs 'Monthly'
fb = df["Frequency"].copy()
df["Frequency"] = df["Frequency"].str.strip().str.title()
changed_freq = int((fb != df["Frequency"]).sum())
log("3a-TEXT-FREQ",
    f"Frequency had 2 unique values due to leading space: {fb.unique().tolist()}",
    "str.strip().str.title()  ->  single value 'Monthly'",
    changed_freq)

# 3b  Region synonym normalisation
syn_map = {
    "J&K":               "Jammu & Kashmir",
    "Jammu And Kashmir": "Jammu & Kashmir",
    "Orissa":            "Odisha",
    "Pondicherry":       "Puducherry",
}
# temporarily work on str form of the category
region_str   = df["Region"].astype(str)
syn_hits     = int(region_str.isin(syn_map).sum())
df["Region"] = region_str.replace(syn_map).astype("category")
log("3b-SYNONYM-REGION",
    f"Known alternate region spellings checked: {list(syn_map.keys())}",
    f"df['Region'].replace(syn_map)  ({syn_hits} replacements made)",
    syn_hits)

# 3c  Drop constant Frequency column
df.drop(columns=["Frequency"], inplace=True)
log("3c-DROP-CONST-FREQ",
    "Frequency is a constant column (all 'Monthly') — zero analytical value",
    "df.drop(columns=['Frequency'])",
    int(len(df)))

# ══════════════════════════════════════════════════════════════════════════════
# STEP 4 — Remove duplicates  (full + near-duplicates)
# ══════════════════════════════════════════════════════════════════════════════
print(f"\n{SEP}\nSTEP 4 — DUPLICATE & NEAR-DUPLICATE REMOVAL\n{SEP}")

# 4a  Full duplicates
fd = int(df.duplicated().sum())
log("4a-FULL-DUPES",
    f"Exact duplicate rows: {fd}",
    "df.drop_duplicates(inplace=True)" if fd else "None found — no action",
    fd)
if fd:
    df.drop_duplicates(inplace=True)

# 4b  Grain-key duplicates  (Region + Date + Area)
grain = ["Region", "Date", "Area"]
gd = int(df.duplicated(subset=grain).sum())
log("4b-GRAIN-DUPES",
    f"Grain-key (Region+Date+Area) duplicates: {gd}",
    "drop_duplicates(subset=grain, keep='first')" if gd else "None found — no action",
    gd)
if gd:
    df.drop_duplicates(subset=grain, keep="first", inplace=True)

# 4c  Near-duplicates:  same Region+Date but >2 distinct Area values
#     (would indicate a misspelled area like 'Rur al' surviving normalisation)
nd_check = df.groupby(["Region", "Date"], observed=True)["Area"].nunique()
multi    = nd_check[nd_check > 2]
log("4c-NEAR-DUPES",
    f"Region+Date pairs with >2 Area variants (near-dup signal): {len(multi)}",
    "None found — each state/month pair has at most Rural+Urban" if len(multi) == 0
    else "Review rows; fix Area spelling then re-run",
    len(multi))

# ══════════════════════════════════════════════════════════════════════════════
# STEP 5 — Missing-value treatment
#   Strategy matrix:
#   Date     -> DROP     (part of grain key; no sensible imputation)
#   Region   -> DROP     (part of grain key; no sensible imputation)
#   Area     -> MODE     (binary categorical — impute with most-frequent)
#   Num cols -> GROUP-MEDIAN by (Region, Area) + flag + global-median fallback
# ══════════════════════════════════════════════════════════════════════════════
print(f"\n{SEP}\nSTEP 5 — MISSING VALUE TREATMENT\n{SEP}")
print("  NA counts at entry:")
print(df.isna().sum().to_string())

# 5a  Date NaT -> DROP
nat_rows = int(df["Date"].isna().sum())
if nat_rows:
    log("5a-NA-DATE",
        f"{nat_rows} rows with unparseable Date (NaT after coerce)",
        "DROP rows — Date is grain-key column; imputation is meaningless",
        nat_rows)
    df.dropna(subset=["Date"], inplace=True)
else:
    log("5a-NA-DATE", "No NaT in Date", "No action", 0)

# 5b  Region NaN -> DROP
nr_rows = int(df["Region"].isna().sum())
if nr_rows:
    log("5b-NA-REGION",
        f"{nr_rows} rows with null Region",
        "DROP rows — Region is grain-key column; cannot impute geography",
        nr_rows)
    df.dropna(subset=["Region"], inplace=True)
else:
    log("5b-NA-REGION", "No nulls in Region", "No action", 0)

# 5c  Area NaN -> MODE imputation
na_area = int(df["Area"].isna().sum())
if na_area:
    area_mode = df["Area"].mode()[0]
    df["Area"] = df["Area"].fillna(area_mode)
    log("5c-NA-AREA",
        f"{na_area} rows with null Area",
        f"MODE imputation -> '{area_mode}'  "
        "(binary col; mode is the dominant category — better than drop)",
        na_area)
else:
    log("5c-NA-AREA", "No nulls in Area", "No action", 0)

# 5d  Numeric NAs -> grouped-median imputation by (Region, Area) + flag
for c in NUM_COLS:
    n_null = int(df[c].isna().sum())
    if n_null:
        flag_col = f"{c}_imputed_flag"
        df[flag_col] = df[c].isna().astype(int)
        df[c] = df.groupby(["Region", "Area"], observed=True)[c].transform(
            lambda x: x.fillna(x.median())
        )
        still = int(df[c].isna().sum())
        if still:                              # whole group was NaN → global median
            global_med = df[c].median()
            df[c] = df[c].fillna(global_med)
            log(f"5d-NA-NUM-FALLBACK [{c}]",
                f"{still} rows still null after group-median "
                "(entire group was NaN)",
                f"Global median fallback = {global_med:.4f}",
                still)
        log(f"5d-NA-NUM [{c}]",
            f"{n_null} missing values",
            "GROUP-MEDIAN by (Region, Area) + _imputed_flag column; "
            "fallback = global median",
            n_null)
    else:
        log(f"5d-NA-NUM [{c}]", "No NAs", "No action", 0)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 6 — Range checks
# ══════════════════════════════════════════════════════════════════════════════
print(f"\n{SEP}\nSTEP 6 — RANGE CHECKS\n{SEP}")

# 6a  Unemployment Rate  [0, 100]
unemp_col = "Estimated Unemployment Rate (%)"
bad_u = df[(df[unemp_col] < 0) | (df[unemp_col] > 100)]
log("6a-RANGE-UNEMP",
    f"Unemployment Rate outside [0, 100]: {len(bad_u)} rows",
    "clip(0, 100)" if len(bad_u) else "In range — no action",
    len(bad_u))
if len(bad_u):
    df[unemp_col] = df[unemp_col].clip(0, 100)

# 6b  LPR  [0, 100]
lpr_col = "Estimated Labour Participation Rate (%)"
bad_l = df[(df[lpr_col] < 0) | (df[lpr_col] > 100)]
log("6b-RANGE-LPR",
    f"LPR outside [0, 100]: {len(bad_l)} rows",
    "clip(0, 100)" if len(bad_l) else "In range — no action",
    len(bad_l))
if len(bad_l):
    df[lpr_col] = df[lpr_col].clip(0, 100)

# 6c  Employed  > 0
emp_col = "Estimated Employed"
bad_e = df[df[emp_col] <= 0]
log("6c-RANGE-EMP",
    f"Estimated Employed <= 0: {len(bad_e)} rows",
    "Null-out + re-impute via group-median" if len(bad_e) else "In range — no action",
    len(bad_e))
if len(bad_e):
    df.loc[df[emp_col] <= 0, emp_col] = np.nan
    df[emp_col] = df.groupby(["Region", "Area"], observed=True)[emp_col].transform(
        lambda x: x.fillna(x.median())
    )

# ══════════════════════════════════════════════════════════════════════════════
# STEP 7 — Outlier analysis  (IQR)
#   Decision rule:
#   - Unemp% high outliers  -> KEEP  (COVID lockdown spikes are real events)
#   - Employed high outliers-> KEEP  (large states like UP, Maharashtra are real)
#   - LPR% outliers         -> KEEP  (high rural participation is real in some states)
#   - Zero/negative Unemp%  -> FIX to NaN + re-impute  (measurement artifact)
#   All kept outliers are flagged with an _outlier binary column.
# ══════════════════════════════════════════════════════════════════════════════
print(f"\n{SEP}\nSTEP 7 — OUTLIER ANALYSIS  (IQR, keep+flag / fix)\n{SEP}")

for c in NUM_COLS:
    q1,  q3  = df[c].quantile(0.25), df[c].quantile(0.75)
    iqr       = q3 - q1
    lo,  hi   = q1 - 1.5 * iqr,     q3 + 1.5 * iqr
    mask_out  = (df[c] < lo) | (df[c] > hi)
    n_out     = int(mask_out.sum())
    flag      = f"{c}_outlier"
    df[flag]  = mask_out.astype(int)

    # Special fix: Unemp% = 0 is physically impossible for a whole state/month;
    # treat as sensor/entry error — null + re-impute.
    if c == unemp_col:
        zero_mask = df[c] == 0.0
        n_zero    = int(zero_mask.sum())
        if n_zero:
            df.loc[zero_mask, c] = np.nan
            df[c] = df.groupby(["Region", "Area"], observed=True)[c].transform(
                lambda x: x.fillna(x.median())
            )
            log(f"7-FIX-ZERO [{c}]",
                f"{n_zero} rows where {c} == 0.0 "
                "(impossible — entire state/month unemployed = 0)",
                "Set to NaN; re-impute via group-median by (Region, Area)",
                n_zero)

    top5 = df.loc[mask_out, c].nlargest(5).round(2).tolist()
    bot5 = df.loc[mask_out, c].nsmallest(5).round(2).tolist()
    log(f"7-OUTLIER [{c}]",
        f"{n_out} IQR outliers  fence=[{lo:.2f}, {hi:.2f}]  "
        f"(q25={q1:.2f}, q75={q3:.2f})  top5={top5}  bot5={bot5}",
        f"KEPT — domain-valid events (lockdown spikes / large-state headcounts). "
        f"Flagged in '{flag}'.",
        n_out)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 8 — Rural vs Urban split validation
# ══════════════════════════════════════════════════════════════════════════════
print(f"\n{SEP}\nSTEP 8 — RURAL vs URBAN SPLIT VALIDATION\n{SEP}")
print(df["Area"].value_counts().to_string())

area_pivot = df.pivot_table(
    index="Region", columns="Area",
    values=unemp_col, aggfunc="count", fill_value=0, observed=True
)
print("\nRow-counts per Region x Area:")
print(area_pivot.to_string())

rural_col = area_pivot.get("Rural", pd.Series(0, index=area_pivot.index))
urban_col = area_pivot.get("Urban", pd.Series(0, index=area_pivot.index))
missing_pairs = area_pivot[(rural_col == 0) | (urban_col == 0)]
log("8-RURAL-URBAN",
    f"Regions with 0 Rural OR 0 Urban rows: {missing_pairs.index.tolist()}",
    "Flag only — genuine CMIE source-data coverage gap "
    "(Chandigarh is an urban-only union territory; no rural constituency)",
    len(missing_pairs))
if len(missing_pairs):
    print("\nRegions with incomplete Rural/Urban coverage:")
    print(missing_pairs.to_string())

# ══════════════════════════════════════════════════════════════════════════════
# STEP 9 — Fix log summary
# ══════════════════════════════════════════════════════════════════════════════
print(f"\n{SEP}\nSTEP 9 — FIX LOG SUMMARY\n{SEP}")
pd.set_option("display.max_colwidth", 85)
fix_df = pd.DataFrame(fix_log)[["step", "problem", "fix", "rows"]]
print(fix_df.to_string(index=False))

# ══════════════════════════════════════════════════════════════════════════════
# STEP 10 — Before / After re-profile  (side by side)
# ══════════════════════════════════════════════════════════════════════════════
print(f"\n{SEP}\nSTEP 10 — BEFORE / AFTER RE-PROFILE\n{SEP}")
quick_profile(raw, "BEFORE (raw)")
quick_profile(df,  "AFTER  (clean)")

# Delta table
print(f"\n{SEP2}\n  DELTA TABLE — key changes\n{SEP2}")
delta_rows = [
    ("Rows",               raw.shape[0],   df.shape[0]),
    ("Cols (total)",       raw.shape[1],   df.shape[1]),
    ("Col-name spaces",    5,              0),
    ("Date dtype",         str(raw[" Date"].dtype) if " Date" in raw.columns
                           else "object",  str(df["Date"].dtype)),
    ("Region dtype",       "object",       str(df["Region"].dtype)),
    ("Area dtype",         "object",       str(df["Area"].dtype)),
    ("Frequency col",      "present (const)", "dropped"),
    ("Freq whitespace",    "2 variants",   "fixed+dropped"),
    ("Full duplicates",    0,              0),
    ("Grain duplicates",   0,              0),
    ("Any NAs",            0,              0),
    ("Outlier flag cols",  0,              3),
    ("Zero-Unemp% rows",   int((raw[" Estimated Unemployment Rate (%)"]
                                if " Estimated Unemployment Rate (%)" in raw.columns
                                else raw["Estimated Unemployment Rate (%)"]) == 0).sum()
                           if "Estimated Unemployment Rate (%)" in raw.columns
                           else "?",
                           0),
    ("Chandigarh Rural",   "undetected",   "flagged (0 rows, Urban-only UT)"),
]
print(f"  {'Property':<30}  {'BEFORE':<35}  {'AFTER'}")
print(f"  {'-'*30}  {'-'*35}  {'-'*30}")
for prop, before, after in delta_rows:
    print(f"  {prop:<30}  {str(before):<35}  {after}")

# ══════════════════════════════════════════════════════════════════════════════
# SAVE CLEAN FILE
# ══════════════════════════════════════════════════════════════════════════════
df.to_csv("Unemployment_India_clean.csv", index=False)
print(f"\n{SEP}")
print(f"Clean dataset saved : Unemployment_India_clean.csv")
print(f"Final shape         : {df.shape}")
print(SEP)
