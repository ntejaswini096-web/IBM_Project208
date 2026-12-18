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

U = "Estimated Unemployment Rate (%)"
E = "Estimated Employed"
L = "Estimated Labour Participation Rate (%)"

SEP = "=" * 60

# ── 1. OVERALL DESCRIPTIVE STATS ─────────────────────────────
print(SEP); print("1. OVERALL DESCRIPTIVE STATS")
for label, col in [("Unemp%", U), ("Employed", E), ("LPR%", L)]:
    s = df[col]
    q1, q3 = s.quantile(.25), s.quantile(.75)
    print(f"\n  [{label}]")
    print(f"    n       = {len(s)}")
    print(f"    mean    = {s.mean():.4f}")
    print(f"    median  = {s.median():.4f}")
    print(f"    mode    = {s.mode().iloc[0]:.4f}")
    print(f"    std     = {s.std():.4f}")
    print(f"    IQR     = {q3-q1:.4f}  (Q1={q1:.4f}, Q3={q3:.4f})")
    print(f"    range   = {s.max()-s.min():.4f}  (min={s.min():.4f}, max={s.max():.4f})")
    pcts = [1, 5, 10, 25, 50, 75, 90, 95, 99]
    pct_vals = {p: round(float(s.quantile(p/100)), 4) for p in pcts}
    print(f"    pct     = {pct_vals}")
    cv = s.std()/s.mean()*100
    print(f"    CV      = {cv:.2f}%")

# ── 2. GROUP (AREA) DESCRIPTIVE STATS ────────────────────────
print(f"\n{SEP}"); print("2. GROUP STATS BY AREA")
for label, col in [("Unemp%", U), ("LPR%", L)]:
    print(f"\n  [{label}]")
    for area in ["Rural", "Urban"]:
        s = df[df["Area"]==area][col]
        q1, q3 = s.quantile(.25), s.quantile(.75)
        cv = s.std()/s.mean()*100
        print(f"    {area}: n={len(s)} mean={s.mean():.3f} med={s.median():.3f} "
              f"mode={s.mode().iloc[0]:.3f} std={s.std():.3f} "
              f"IQR={q3-q1:.3f} range={s.max()-s.min():.3f} CV={cv:.2f}%")

# ── 3. SAMPLING DISTRIBUTION 1000 × n=30/300 ─────────────────
print(f"\n{SEP}"); print("3. SAMPLING DISTRIBUTION (1000 samples)")
pop = df[U].values
for n in [30, 300]:
    means = [np.mean(np.random.choice(pop, n, replace=False)) for _ in range(1000)]
    print(f"  n={n:3d}: sampling_mean={np.mean(means):.4f}  "
          f"SE={np.std(means):.4f}  "
          f"theoretical_SE={pop.std()/np.sqrt(n):.4f}  "
          f"95%_CI_of_means=[{np.percentile(means,2.5):.3f},{np.percentile(means,97.5):.3f}]")

# ── 4. STRATIFIED SHARE ───────────────────────────────────────
print(f"\n{SEP}"); print("4. STRATIFIED SHARE (Area)")
total = len(df)
for area in ["Rural","Urban"]:
    n = (df["Area"]==area).sum()
    print(f"  {area}: n={n}  share={n/total*100:.2f}%")

# ── 5. 95% CONFIDENCE INTERVALS ──────────────────────────────
print(f"\n{SEP}"); print("5. 95% CONFIDENCE INTERVALS")
# 5a mean CI for Unemp%
for label, col in [("Unemp%", U), ("LPR%", L)]:
    s = df[col].dropna()
    n = len(s); m = s.mean(); se = s.std()/np.sqrt(n)
    t_crit = stats.t.ppf(0.975, df=n-1)
    lo, hi = m - t_crit*se, m + t_crit*se
    print(f"  [{label}] mean CI: ({lo:.4f}, {hi:.4f})  "
          f"[n={n}, mean={m:.4f}, SE={se:.4f}, t_crit={t_crit:.4f}]")

# 5b proportion CI for Area (Urban proportion)
p_hat = (df["Area"]=="Urban").mean()
n = len(df)
se_p = np.sqrt(p_hat*(1-p_hat)/n)
z95 = 1.96
lo_p, hi_p = p_hat - z95*se_p, p_hat + z95*se_p
print(f"  [Urban proportion] CI: ({lo_p:.4f}, {hi_p:.4f})  "
      f"[p_hat={p_hat:.4f}, SE={se_p:.4f}]")

# ── 6. BOOTSTRAP MEDIAN CI ───────────────────────────────────
print(f"\n{SEP}"); print("6. BOOTSTRAP MEDIAN CI (n_boot=5000)")
for label, col in [("Unemp%", U), ("LPR%", L)]:
    s = df[col].values
    boot_meds = [np.median(np.random.choice(s, len(s), replace=True)) for _ in range(5000)]
    lo, hi = np.percentile(boot_meds, 2.5), np.percentile(boot_meds, 97.5)
    print(f"  [{label}] boot median CI: ({lo:.4f}, {hi:.4f})  "
          f"[observed median={np.median(s):.4f}]")

# ── 7. PERMUTATION TEST: Rural vs Urban Unemp% ───────────────
print(f"\n{SEP}"); print("7. PERMUTATION TEST: Rural vs Urban Unemp% (n_perm=5000)")
rural = df[df["Area"]=="Rural"][U].values
urban = df[df["Area"]=="Urban"][U].values
obs_diff = np.mean(urban) - np.mean(rural)
combined = np.concatenate([rural, urban])
n_rural = len(rural)
perm_diffs = []
for _ in range(5000):
    np.random.shuffle(combined)
    perm_diffs.append(np.mean(combined[:n_rural]) - np.mean(combined[n_rural:]))
p_perm = np.mean(np.abs(perm_diffs) >= abs(obs_diff))
print(f"  observed_diff = {obs_diff:.4f}  p_perm = {p_perm:.4f}")

# ── 8. FORMAL HYPOTHESIS TESTS ───────────────────────────────
print(f"\n{SEP}"); print("8. FORMAL HYPOTHESIS TESTS")

# 8a Independent t-test: Rural vs Urban Unemp%
t_stat, p_t = stats.ttest_ind(urban, rural, equal_var=False)
n1, n2 = len(urban), len(rural)
pooled_std = np.sqrt(((n1-1)*urban.std()**2 + (n2-1)*rural.std()**2)/(n1+n2-2))
cohens_d = (urban.mean()-rural.mean())/pooled_std
print(f"\n  [A] Rural vs Urban Unemp% (Welch t-test)")
print(f"    H0: mean_urban == mean_rural")
print(f"    H1: mean_urban != mean_rural")
print(f"    t={t_stat:.4f}  p={p_t:.6f}  Cohen's d={cohens_d:.4f}")
print(f"    Decision: {'Reject H0' if p_t<0.05 else 'Fail to reject H0'} (alpha=0.05)")
print(f"    Effect size: {'small' if abs(cohens_d)<0.5 else 'medium' if abs(cohens_d)<0.8 else 'large'}")

# 8b One-sample t-test: mean Unemp% == 10%
s = df[U]
t1, p1 = stats.ttest_1samp(s, 10.0)
print(f"\n  [B] One-sample t-test: mean Unemp% == 10%")
print(f"    H0: mu == 10.0  H1: mu != 10.0")
print(f"    t={t1:.4f}  p={p1:.6f}")
print(f"    Decision: {'Reject H0' if p1<0.05 else 'Fail to reject H0'}")
d_1samp = (s.mean()-10.0)/s.std()
print(f"    Cohen's d (vs mu0=10): {d_1samp:.4f}")

# 8c Paired t-test: Pre-lockdown vs Lockdown (state-level means)
pre = df[df["Date"] < "2020-04-01"].groupby("Region")[U].mean()
lock = df[df["Date"].isin(pd.to_datetime(["2020-04-30","2020-05-31"]))].groupby("Region")[U].mean()
common = pre.index.intersection(lock.index)
pre_v, lock_v = pre[common].values, lock[common].values
t_p, p_p = stats.ttest_rel(lock_v, pre_v)
diff = lock_v - pre_v
d_paired = diff.mean() / diff.std()
print(f"\n  [C] Paired t-test: Pre-lockdown vs Lockdown (state-level mean Unemp%)")
print(f"    H0: lockdown_mean == pre_mean  H1: lockdown_mean > pre_mean")
print(f"    n_states={len(common)}  mean_diff={diff.mean():.3f}")
print(f"    t={t_p:.4f}  p={p_p:.6f}")
print(f"    Decision: {'Reject H0' if p_p<0.05 else 'Fail to reject H0'}")
print(f"    Cohen's d (paired): {d_paired:.4f}")

# 8d Pearson correlation: Unemp% vs LPR%
r, p_r = stats.pearsonr(df[U], df[L])
print(f"\n  [D] Pearson r: Unemp% vs LPR%")
print(f"    H0: r == 0  H1: r != 0")
print(f"    r={r:.4f}  p={p_r:.6f}")
print(f"    Decision: {'Reject H0' if p_r<0.05 else 'Fail to reject H0'}")
print(f"    Effect: {'negligible' if abs(r)<0.1 else 'small' if abs(r)<0.3 else 'medium' if abs(r)<0.5 else 'large'}")

# 8e Mann-Whitney U: Rural vs Urban LPR%
rur_lpr = df[df["Area"]=="Rural"][L].values
urb_lpr = df[df["Area"]=="Urban"][L].values
u_stat, p_mw = stats.mannwhitneyu(rur_lpr, urb_lpr, alternative="two-sided")
# rank-biserial r
n1_, n2_ = len(rur_lpr), len(urb_lpr)
r_rb = 1 - (2*u_stat)/(n1_*n2_)
print(f"\n  [E] Mann-Whitney U: Rural vs Urban LPR%")
print(f"    H0: distributions equal  H1: not equal")
print(f"    U={u_stat:.1f}  p={p_mw:.6f}  rank-biserial r={r_rb:.4f}")
print(f"    Decision: {'Reject H0' if p_mw<0.05 else 'Fail to reject H0'}")

# 8f Chi-square: Area distribution uniform?
from scipy.stats import chisquare
obs_area = df["Area"].value_counts().sort_index().values
chi2, p_chi = chisquare(obs_area)
n_cats = len(obs_area)
cramers_v = np.sqrt(chi2/(len(df)*(n_cats-1)))
print(f"\n  [F] Chi-square goodness-of-fit: Area distribution uniform?")
print(f"    H0: uniform  H1: not uniform")
print(f"    chi2={chi2:.4f}  p={p_chi:.4f}  Cramer's V={cramers_v:.4f}")
print(f"    Decision: {'Reject H0' if p_chi<0.05 else 'Fail to reject H0'}")
