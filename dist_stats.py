import pandas as pd
import numpy as np
from scipy import stats

df = pd.read_csv("Unemployment in India.csv", sep=",", encoding="utf-8-sig")
df = df.dropna(how="all")
df.columns = [c.strip() for c in df.columns]
df["Date"] = pd.to_datetime(df["Date"].str.strip(), dayfirst=True)

NUM_COLS = {
    "Unemp%": "Estimated Unemployment Rate (%)",
    "Employed": "Estimated Employed",
    "LPR%": "Estimated Labour Participation Rate (%)",
}

SEP = "=" * 60

print(SEP)
print("1. MODE / IQR / MIN / MAX / KURTOSIS TABLE")
print(SEP)
for label, col in NUM_COLS.items():
    s = df[col]
    mode_val = s.mode().iloc[0]
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    kurt = s.kurt()
    skew = s.skew()
    if abs(skew) < 0.5:
        shape = "Approximately symmetric"
    elif skew > 0:
        shape = "Right-skewed (positive)"
    else:
        shape = "Left-skewed (negative)"
    print(f"\n  [{label}]  ({col})")
    print(f"    mode     : {mode_val:.4f}")
    print(f"    min      : {s.min():.4f}")
    print(f"    max      : {s.max():.4f}")
    print(f"    IQR      : {iqr:.4f}  (Q1={q1:.4f}, Q3={q3:.4f})")
    print(f"    skewness : {skew:.4f}  -> {shape}")
    print(f"    kurtosis : {kurt:.4f}  (excess; normal=0)")

print(f"\n{SEP}")
print("2. D'AGOSTINO-PEARSON NORMALITY TEST (p-value)")
print(SEP)
for label, col in NUM_COLS.items():
    s = df[col].dropna()
    stat, p = stats.normaltest(s)
    normal = "PASS (normal)" if p > 0.05 else "FAIL (not normal)"
    print(f"  [{label}]  stat={stat:.4f}  p={p:.6f}  -> {normal}")

print(f"\n{SEP}")
print("3. Z-SCORE > 3 OUTLIERS")
print(SEP)
for label, col in NUM_COLS.items():
    s = df[col].dropna()
    z = np.abs(stats.zscore(s))
    out_mask = z > 3
    n_out = out_mask.sum()
    out_vals = s[out_mask].sort_values(ascending=False).head(5).round(2).tolist()
    out_regions = df.loc[s[out_mask].index, "Region"].tolist()
    out_dates   = df.loc[s[out_mask].index, "Date"].dt.strftime("%Y-%m").tolist()
    print(f"  [{label}]  z>3 count={n_out}  top vals={out_vals}")
    for r,d,v in zip(out_regions, out_dates, s[out_mask].sort_values(ascending=False).head(5).values):
        print(f"    {r:25s}  {d}  val={v:.2f}")

print(f"\n{SEP}")
print("4. LOG / SQRT TRANSFORM (|skew|>1 columns)")
print(SEP)
for label, col in NUM_COLS.items():
    s = df[col].dropna()
    skew_raw = s.skew()
    if abs(skew_raw) > 1:
        # log (add 1 to handle zeros)
        s_log  = np.log1p(s.clip(lower=0))
        s_sqrt = np.sqrt(s.clip(lower=0))
        sk_log  = s_log.skew()
        sk_sqrt = s_sqrt.skew()
        print(f"  [{label}]  raw_skew={skew_raw:.4f}  log1p_skew={sk_log:.4f}  sqrt_skew={sk_sqrt:.4f}")
        best = "log1p" if abs(sk_log) < abs(sk_sqrt) else "sqrt"
        print(f"           Best transform: {best}")
    else:
        print(f"  [{label}]  skew={skew_raw:.4f}  |skew|<=1  -> no transform needed")

print(f"\n{SEP}")
print("5. CATEGORICAL value_counts with %")
print(SEP)
for col in ["Area", "Region"]:
    vc = df[col].value_counts()
    pct = (vc / len(df) * 100).round(2)
    print(f"\n  [{col}]")
    for v, c, p in zip(vc.index, vc.values, pct.values):
        print(f"    {str(v):30s}  count={c:4d}  pct={p:.2f}%")

print(f"\n{SEP}")
print("6. MONTHLY DISTRIBUTION: mean Unemp% per month")
print(SEP)
monthly = df.groupby("Date")["Estimated Unemployment Rate (%)"].agg(["mean","std","min","max"]).round(2)
monthly.index = monthly.index.strftime("%Y-%m")
print(monthly.to_string())

print(f"\n{SEP}")
print("7. RURAL vs URBAN group stats (Unemp% / LPR%)")
print(SEP)
for col in ["Estimated Unemployment Rate (%)", "Estimated Labour Participation Rate (%)"]:
    print(f"\n  [{col}]")
    grp = df.groupby("Area")[col].agg(["mean","median","std","min","max"]).round(2)
    print(grp.to_string())
