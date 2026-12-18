import sys, json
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
df["Month"] = df["Date"].dt.strftime("%Y-%m")

U = "Estimated Unemployment Rate (%)"
E = "Estimated Employed"
L = "Estimated Labour Participation Rate (%)"

# 1. Monthly national mean (all, rural, urban)
monthly_all = df.groupby("Month")[U].mean().round(2)
monthly_r   = df[df["Area"]=="Rural"].groupby("Month")[U].mean().round(2)
monthly_u   = df[df["Area"]=="Urban"].groupby("Month")[U].mean().round(2)
months = monthly_all.index.tolist()
print("MONTHS:", json.dumps(months))
print("ALL:  ", json.dumps(monthly_all.tolist()))
print("RURAL:", json.dumps(monthly_r.reindex(months).tolist()))
print("URBAN:", json.dumps(monthly_u.reindex(months).tolist()))

# 2. State mean Unemp% (all time + pre-lockdown + lockdown)
pre_lock = df[df["Date"] < "2020-04-01"]
lock     = df[df["Date"].isin(pd.to_datetime(["2020-04-30","2020-05-31"]))]

state_all  = df.groupby("Region")[U].mean().round(2).sort_values(ascending=False)
state_pre  = pre_lock.groupby("Region")[U].mean().round(2)
state_lock = lock.groupby("Region")[U].mean().round(2)

print("\nSTATE ALL:", json.dumps(state_all.to_dict()))
print("STATE PRE:", json.dumps(state_pre.to_dict()))
print("STATE LOCK:", json.dumps(state_lock.to_dict()))

common = sorted(set(state_pre.index) & set(state_lock.index))
delta  = {r: round(float(state_lock[r] - state_pre[r]), 2) for r in common}
print("STATE DELTA (lock-pre):", json.dumps(delta))

# 3. Rural vs Urban facet by month
ru_month = df.groupby(["Month","Area"])[U].mean().unstack().round(2)
print("\nRU_MONTH RURAL:", json.dumps(ru_month["Rural"].tolist()))
print("RU_MONTH URBAN:", json.dumps(ru_month["Urban"].tolist()))

# 4. Top/bottom 5 states overall
top5    = state_all.head(5)
bot5    = state_all.tail(5)
print("\nTOP5:", json.dumps(top5.to_dict()))
print("BOT5:", json.dumps(bot5.to_dict()))

# 5. 95% CIs per state (mean Unemp%)
state_ci = {}
for region in df["Region"].unique():
    s = df[df["Region"]==region][U].dropna()
    if len(s) > 1:
        n = len(s); m = s.mean(); se = s.std()/np.sqrt(n)
        t_ = stats.t.ppf(0.975, df=n-1)
        state_ci[region] = {"mean": round(m,2), "lo": round(m-t_*se,2), "hi": round(m+t_*se,2), "n": n}
print("\nSTATE_CI:", json.dumps(state_ci))

# 6. Peak bar: highest single observation
peak = df.loc[df[U].idxmax()]
print(f"\nPEAK: region={peak['Region']} date={peak['Date'].strftime('%Y-%m')} area={peak['Area']} val={peak[U]:.2f}")

# 7. National mean line value
nat_mean = round(float(df[U].mean()), 2)
print(f"NATIONAL MEAN: {nat_mean}")

# 8. Pre-lockdown vs lockdown
pre_mean  = round(float(pre_lock[U].mean()), 2)
lock_mean = round(float(lock[U].mean()), 2)
print(f"PRE_MEAN={pre_mean}  LOCK_MEAN={lock_mean}  DELTA={round(lock_mean-pre_mean,2)}")

# 9. Top factor: strongest predictor of high Unemp%
# already computed: Area chi2 V=0.095, lockdown paired d=0.899 -> lockdown is top factor
print("\nTOP FACTOR: COVID-19 lockdown (Apr-May 2020), Cohen d=0.899 (large), mean delta=+14.58pp")

# 10. Insight CIs
for label, s in [("Pre-lockdown", pre_lock[U]), ("Lockdown", lock[U])]:
    n=len(s); m=s.mean(); se=s.std()/np.sqrt(n); t_=stats.t.ppf(0.975, df=n-1)
    print(f"{label}: mean={m:.2f} 95%CI=({m-t_*se:.2f},{m+t_*se:.2f}) n={n}")
