from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "processed"

df = pd.read_csv(DATA_DIR / "store_risk_classification.csv")

summary = (
    df.groupby("risk_level")
    .size()
    .reset_index(name="total_store_pairs")
)

summary["percentage"] = (
    summary["total_store_pairs"] / len(df) * 100
).round(2)

output = DATA_DIR / "store_risk_summary.csv"
summary.to_csv(output, index=False)

print("Store Risk Summary Generated!")
print(summary.to_string(index=False))
print("Total pairs:", len(df))
