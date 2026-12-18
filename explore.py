import pandas as pd

df = pd.read_csv("Unemployment in India.csv", sep=",", encoding="utf-8-sig")
df = df.dropna(how="all")          # drop fully-blank trailing rows

print("=== HEAD ===")
print(df.head())

print("\n=== TAIL ===")
print(df.tail())

print("\n=== SAMPLE(10) ===")
print(df.sample(10, random_state=42))

print("\n=== SHAPE ===")
print("Rows:", df.shape[0], "| Cols:", df.shape[1])

print("\n=== DTYPES ===")
print(df.dtypes)

print("\n=== DESCRIBE ===")
print(df.describe(include="all"))

print("\n=== COLUMNS ===")
print(df.columns.tolist())

df.columns = [c.strip() for c in df.columns]
df["Date"] = pd.to_datetime(df["Date"].str.strip(), dayfirst=True)

print("\n=== GRAIN (Region + Date + Area) unique rows vs total ===")
grain_cols = ["Region", "Date", "Area"]
print("Total rows:", len(df))
print("Unique grain:", df[grain_cols].drop_duplicates().shape[0])

print("\n=== POTENTIAL PRIMARY KEY CHECK (Region + Date + Area) ===")
pk_dupes = df[df.duplicated(subset=grain_cols, keep=False)]
print("Duplicate grain rows:", len(pk_dupes))

print("\n=== COLUMN MEANINGS ===")
col_meanings = {
    "Region":                              "Indian state or union territory name",
    "Date":                                "Month-end date for the observation (monthly frequency)",
    "Frequency":                           "Data collection frequency — always 'Monthly' in this dataset",
    "Estimated Unemployment Rate (%)":     "% of labour force that is unemployed (CMIE estimate)",
    "Estimated Employed":                  "Absolute number of employed persons (CMIE estimate)",
    "Estimated Labour Participation Rate (%)": "% of working-age population actively in the labour force",
    "Area":                                "Rural or Urban classification of the observation",
}
for col, meaning in col_meanings.items():
    print(f"  {col:<45} : {meaning}")

print("\n=== TIME COVERAGE ===")
print("Min date:", df["Date"].min(), "| Max date:", df["Date"].max())

print("\n=== PLACE COVERAGE ===")
print("Distinct regions:", df["Region"].nunique())
print(sorted(df["Region"].dropna().unique()))

print("\n=== ROW COUNT BY YEAR ===")
print(df["Date"].dt.year.value_counts().sort_index())

print("\n=== ROWS WHERE YEAR == 2020 ===")
print("Count:", (df["Date"].dt.year == 2020).sum())

print("\n=== 1-LINE ROW DEFINITION ===")
print("Each row = one (Region, Date, Area) combination reporting monthly CMIE labour-market estimates for a specific Indian state/UT, rural/urban split.")

print("\n=== 3-5 ANALYTICAL QUESTIONS ===")
questions = [
    "1. Which regions experienced the sharpest unemployment spike during the COVID-19 lockdown (Apr–May 2020)?",
    "2. Is the rural–urban unemployment gap consistent across states, or does it vary significantly by region?",
    "3. How did the Labour Participation Rate trend before, during, and after the Apr 2020 lockdown nationally?",
    "4. Which states maintained the lowest average unemployment rate throughout the full observation window?",
    "5. Is there a seasonal pattern in unemployment rates visible in the pre-COVID months (May 2019 – Feb 2020)?",
]
for q in questions:
    print(" ", q)

print("\n=== SOURCE / LICENCE NOTE ===")
print("Dataset: 'Unemployment in India' — sourced from CMIE (Centre for Monitoring Indian Economy) via Kaggle.")
print("Kaggle licence: typically CC0 / Data files licence — verify on the dataset's Kaggle page before commercial use.")
