from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "processed"

df = pd.read_csv(DATA_DIR / "store_cannibalization_analysis.csv")

def classify_risk(row):
    if row["distance_km"] <= 2 and row["jaccard_overlap_percentage"] >= 20:
        return "High"
    elif row["distance_km"] <= 3 and row["jaccard_overlap_percentage"] >= 10:
        return "Medium"
    return "Low"

df["risk_level"] = df.apply(classify_risk, axis=1)

output = DATA_DIR / "store_risk_classification.csv"
df.to_csv(output, index=False)

print("Store Risk Classification Completed!")
print(df["risk_level"].value_counts())
print("Total store pairs:", len(df))
print("Output:", output)