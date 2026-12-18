import sys
sys.path.insert(0, 'C:/Users/bhavy/AppData/Roaming/Python/Python313/site-packages')
import pandas as pd
import numpy as np
from scipy import stats

np.random.seed(42)

df = pd.read_csv("Unemployment in India.csv", sep=",", encoding="utf-8-sig")
df = df.dropna(how="all")
df.columns = [c.strip() for c in df.columns]
df["Date"] = pd.to_datetime(df["Date"].str.strip(), dayfirst=True)
df["Area"] = df["Area"].str.strip().str.title()
df["Region"] = df["Region"].str.strip().str.title()
df["Month"] = df["Date"].dt.to_period("M").astype(str)

U = "Estimated Unemployment Rate (%)"
E = "Estimated Employed"
L = "Estimated Labour Participation Rate (%)"

SEP = "=" * 60

# ── 1. PEARSON & SPEARMAN MATRICES ──────────────────────────
print(SEP)
print("1. PEARSON / SPEARMAN CORRELATION MATRICES")
num = df[[U, E, L]]
p_mat = num.corr(method="pearson").round(4)
s_mat = num.corr(method="spearman").round(4)
print("\nPearson:")
print(p_mat.to_string())
print("\nSpearman:")
print(s_mat.to_string())

# ── 2. TOP-10 |r| PAIRS ─────────────────────────────────────
# encode Area as dummy, Month as cycle features
df_enc = df.copy()
df_enc["Area_bin"] = (df_enc["Area"] == "Urban").astype(int)
df_enc["month_num"] = df_enc["Date"].dt.month
df_enc["year_num"]  = df_enc["Date"].dt.year

feat_cols = [U, E, L, "Area_bin", "month_num", "year_num"]
feat_df = df_enc[feat_cols].dropna()

print(f"\n{SEP}")
print("2. TOP-10 |PEARSON r| PAIRS")
pairs = []
cols = feat_df.columns.tolist()
for i in range(len(cols)):
    for j in range(i+1, len(cols)):
        r, p = stats.pearsonr(feat_df[cols[i]], feat_df[cols[j]])
        pairs.append((abs(r), r, p, cols[i], cols[j]))
pairs.sort(reverse=True)
for rank, (ar, r, p, c1, c2) in enumerate(pairs[:10], 1):
    sig = "*" if p < 0.05 else " "
    print(f"  {rank:2d}. |r|={ar:.4f}  r={r:+.4f}  p={p:.4f}{sig}  [{c1}] vs [{c2}]")

print(f"\n{SEP}")
print("2b. TOP-10 |SPEARMAN rho| PAIRS")
s_pairs = []
for i in range(len(cols)):
    for j in range(i+1, len(cols)):
        rho, p = stats.spearmanr(feat_df[cols[i]], feat_df[cols[j]])
        s_pairs.append((abs(rho), rho, p, cols[i], cols[j]))
s_pairs.sort(reverse=True)
for rank, (ar, r, p, c1, c2) in enumerate(s_pairs[:10], 1):
    sig = "*" if p < 0.05 else " "
    print(f"  {rank:2d}. |rho|={ar:.4f}  rho={r:+.4f}  p={p:.4f}{sig}  [{c1}] vs [{c2}]")

# ── 3. SCATTER TOP-3: summary stats for annotation ──────────
print(f"\n{SEP}")
print("3. TOP-3 SCATTER ANNOTATIONS (Pearson r + outliers)")
top3 = pairs[:3]
for _, (ar, r, p, c1, c2) in enumerate(top3):
    s1, s2 = df_enc[c1], df_enc[c2]
    # z-score outliers
    z1 = np.abs(stats.zscore(s1))
    z2 = np.abs(stats.zscore(s2))
    out_mask = (z1 > 3) | (z2 > 3)
    print(f"\n  [{c1}] vs [{c2}]")
    print(f"    r={r:.4f}  p={p:.6f}  outliers(z>3)={out_mask.sum()}")
    # linear regression
    slope, intercept, rv, pv, se = stats.linregress(s1, s2)
    print(f"    trend: y = {slope:.4f}x + {intercept:.4f}  R²={rv**2:.4f}")

# ── 4. NUMERIC VS CATEGORICAL (box/violin summaries) ─────────
print(f"\n{SEP}")
print("4. NUMERIC VS CATEGORICAL (Area group stats)")
for col in [U, E, L]:
    print(f"\n  [{col}]")
    for area in ["Rural", "Urban"]:
        s = df[df["Area"]==area][col]
        q1, med, q3 = s.quantile([.25,.50,.75])
        iqr = q3-q1
        lo_fence = q1 - 1.5*iqr
        hi_fence = q3 + 1.5*iqr
        out = ((s < lo_fence) | (s > hi_fence)).sum()
        print(f"    {area}: mean={s.mean():.3f}  med={med:.3f}  "
              f"Q1={q1:.3f}  Q3={q3:.3f}  whisker=[{max(s.min(),lo_fence):.3f}, {min(s.max(),hi_fence):.3f}]  "
              f"outliers={out}")

# ── 5. CROSSTAB + CHI2 / CRAMÉR V ───────────────────────────
print(f"\n{SEP}")
print("5. CROSSTAB Area × High-Unemp (>national mean)")
df["high_unemp"] = df[U] > df[U].mean()
ct = pd.crosstab(df["Area"], df["high_unemp"],
                 margins=True, normalize=False)
print(ct.to_string())
print("\nRow percentages:")
ct_pct = pd.crosstab(df["Area"], df["high_unemp"], normalize="index").round(4)*100
print(ct_pct.to_string())
chi2, p_chi, dof, exp = stats.chi2_contingency(
    pd.crosstab(df["Area"], df["high_unemp"]))
n = len(df)
cramers_v = np.sqrt(chi2 / (n * (min(ct.shape)-1)))
print(f"\nchi2={chi2:.4f}  p={p_chi:.6f}  dof={dof}  Cramér's V={cramers_v:.4f}")

# ── 6. PARTIAL CORRELATION: Unemp% vs LPR% controlling for Employed ─
print(f"\n{SEP}")
print("6. PARTIAL CORRELATION: Unemp% vs LPR% (controlling for Employed)")
from scipy.stats import pearsonr
def partial_corr(df_in, x, y, z):
    """Partial correlation of x and y controlling for z."""
    # residuals of x~z and y~z
    slope_xz, int_xz, *_ = stats.linregress(df_in[z], df_in[x])
    slope_yz, int_yz, *_ = stats.linregress(df_in[z], df_in[y])
    res_x = df_in[x] - (slope_xz * df_in[z] + int_xz)
    res_y = df_in[y] - (slope_yz * df_in[z] + int_yz)
    r, p = pearsonr(res_x, res_y)
    return r, p

r_partial, p_partial = partial_corr(df, U, L, E)
r_full, p_full = pearsonr(df[U], df[L])
print(f"  Full Pearson r(Unemp%, LPR%)           = {r_full:.4f}  p={p_full:.4f}")
print(f"  Partial r(Unemp%, LPR% | Employed)     = {r_partial:.4f}  p={p_partial:.4f}")

# ── 7. PAIRPLOT SUMMARY (5 feature corr summary) ─────────────
print(f"\n{SEP}")
print("7. PAIRPLOT SUMMARY (5 features x 5 features)")
pp_cols = [U, E, L, "Area_bin", "month_num"]
pp_df = df_enc[pp_cols]
pp_p = pp_df.corr(method="pearson").round(4)
pp_s = pp_df.corr(method="spearman").round(4)
print("Pearson:")
print(pp_p.to_string())
print("\nSpearman:")
print(pp_s.to_string())

# ── 8. HIGH CORRELATION FLAG |r| > 0.8 ──────────────────────
print(f"\n{SEP}")
print("8. PAIRS WITH |r| > 0.8  (multicollinearity risk)")
high = [(c1, c2, r, p) for (ar, r, p, c1, c2) in pairs if ar > 0.8]
if high:
    for c1, c2, r, p in high:
        print(f"  [{c1}] vs [{c2}]  r={r:.4f}  p={p:.6f}")
else:
    print("  None — no pair has |r| > 0.8  (no multicollinearity concern)")
