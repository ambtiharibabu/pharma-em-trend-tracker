import pandas as pd
import os

df = pd.read_csv("data/processed/em_records_flagged.csv", parse_dates=["date"])

# --- Room Summary Table ---
# Count Alert and Action exceedances per room
exc = df[df["exceedance_flag"] == True]  # filter to exceedances only

room_summary = (
    exc.groupby(["room_id", "exceedance_type"])
    .size()                          # count rows per group
    .unstack(fill_value=0)           # pivot exceedance_type into columns
    .reset_index()
)

# Make sure both Alert and Action columns exist even if one room had zero of either
for col in ["Alert", "Action"]:
    if col not in room_summary.columns:
        room_summary[col] = 0

room_summary["Total_Exceedances"] = room_summary["Alert"] + room_summary["Action"]
room_summary = room_summary.sort_values("Total_Exceedances", ascending=False)

print("=== Room Summary ===")
print(room_summary.to_string(index=False))

# --- Weekly Trend Table ---
# Resample exceedances by ISO week so we can chart them over time
df["week"] = df["date"].dt.to_period("W").dt.start_time  # week start date for each record

weekly_trend = (
    df[df["exceedance_flag"] == True]
    .groupby(["week", "room_id"])
    .size()
    .reset_index(name="exceedance_count")
)

print("\n=== Weekly Trend (first 10 rows) ===")
print(weekly_trend.head(10).to_string(index=False))

# --- Flag rooms with repeat adverse events (3+ exceedances in any single week) ---
repeat_rooms = weekly_trend[weekly_trend["exceedance_count"] >= 3]["room_id"].unique()
print(f"\n⚠️  Rooms with repeat adverse events (3+ in one week): {list(repeat_rooms)}")

# Save both tables for use in the Excel export step
os.makedirs("outputs", exist_ok=True)
room_summary.to_csv("outputs/room_summary.csv", index=False)
weekly_trend.to_csv("outputs/weekly_trend.csv", index=False)

print("\n✅ Saved room_summary.csv and weekly_trend.csv to outputs/")