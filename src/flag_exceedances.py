import pandas as pd
import os

# Read the raw CSV generated in Step 1
df = pd.read_csv("data/raw/em_records_raw.csv", parse_dates=["date"])

# --- Re-apply exceedance logic cleanly (source of truth lives here) ---
# This overwrites whatever was set during generation — processing script owns the flags

def classify_exceedance(row):
    if row["result_value"] >= row["action_limit"]:
        return True, "Action"
    elif row["result_value"] >= row["alert_limit"]:
        return True, "Alert"
    else:
        return False, "None"

# Apply the function across every row, returns two columns at once
df[["exceedance_flag", "exceedance_type"]] = df.apply(
    classify_exceedance, axis=1, result_type="expand"
)

# Add a severity sort order column — useful for sorting in Excel report
severity_order = {"Action": 1, "Alert": 2, "None": 3}
df["severity_rank"] = df["exceedance_type"].map(severity_order)

# Sort: worst exceedances first, then by date
df = df.sort_values(["severity_rank", "date"]).reset_index(drop=True)

# Save processed file
os.makedirs("data/processed", exist_ok=True)
df.to_csv("data/processed/em_records_flagged.csv", index=False)

# Summary printout
total = len(df)
actions = (df["exceedance_type"] == "Action").sum()
alerts  = (df["exceedance_type"] == "Alert").sum()

print(f"✅ Flagged {total} records saved to data/processed/em_records_flagged.csv")
print(f"   Action exceedances : {actions}")
print(f"   Alert exceedances  : {alerts}")
print(f"   Clean records      : {total - actions - alerts}")
print("\nTop 3 worst records:")
print(df[df["exceedance_type"] == "Action"].head(3)[
    ["date","room_id","monitoring_type","result_value","action_limit","exceedance_type"]
].to_string(index=False))