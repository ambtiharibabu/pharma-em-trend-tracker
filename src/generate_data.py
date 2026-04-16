import pandas as pd
import numpy as np
from faker import Faker
import os

fake = Faker()
np.random.seed(42)  # makes results reproducible every run

# --- Configuration ---
N_RECORDS = 500
ROOMS = ["Room_A", "Room_B", "Room_C", "Room_D", "Room_E", "Room_F"]
ROOM_CLASSES = {"Room_A": "ISO5", "Room_B": "ISO5",
                "Room_C": "ISO7", "Room_D": "ISO7",
                "Room_E": "ISO8", "Room_F": "ISO8"}

MONITORING_TYPES = ["viable_air", "non_viable_air", "surface", "particle_count"]

# Alert and Action limits per monitoring type (realistic pharma values)
# Alert = early warning; Action = must investigate. Action is always higher than Alert.
LIMITS = {
    "viable_air":      {"alert": 10,   "action": 50},
    "non_viable_air":  {"alert": 100,  "action": 200},
    "surface":         {"alert": 5,    "action": 25},
    "particle_count":  {"alert": 3520, "action": 29000},
}

records = []

for _ in range(N_RECORDS):
    room = np.random.choice(ROOMS)
    m_type = np.random.choice(MONITORING_TYPES)
    alert_lim = LIMITS[m_type]["alert"]
    action_lim = LIMITS[m_type]["action"]

    # Most results are normal (below alert); ~15% chance of exceedance
    if np.random.rand() < 0.85:
        # Normal result: random value between 0 and alert limit
        result = round(np.random.uniform(0, alert_lim * 0.9), 2)
    elif np.random.rand() < 0.6:
        # Alert exceedance: between alert and action limit
        result = round(np.random.uniform(alert_lim, action_lim), 2)
    else:
        # Action exceedance: above action limit
        result = round(np.random.uniform(action_lim, action_lim * 1.5), 2)

    # Determine exceedance type based on result vs limits
    if result >= action_lim:
        exc_type = "Action"
        exc_flag = True
    elif result >= alert_lim:
        exc_type = "Alert"
        exc_flag = True
    else:
        exc_type = "None"
        exc_flag = False

    records.append({
        "date":             fake.date_between(start_date="-180d", end_date="today"),
        "room_id":          room,
        "room_class":       ROOM_CLASSES[room],
        "monitoring_type":  m_type,
        "result_value":     result,
        "alert_limit":      alert_lim,
        "action_limit":     action_lim,
        "exceedance_flag":  exc_flag,
        "exceedance_type":  exc_type,
        "analyst_id":       fake.bothify(text="AN-###"),   # e.g. AN-472
        "batch_id":         fake.bothify(text="BT-????##") # e.g. BT-xkr84
    })

df = pd.DataFrame(records)
df["date"] = pd.to_datetime(df["date"])  # convert to proper date format for sorting
df = df.sort_values("date").reset_index(drop=True)

# Save raw CSV
os.makedirs("data/raw", exist_ok=True)
df.to_csv("data/raw/em_records_raw.csv", index=False)

print(f"✅ Generated {len(df)} records")
print(f"   Exceedances: {df['exceedance_flag'].sum()} ({round(df['exceedance_flag'].mean()*100,1)}%)")
print(f"   Date range: {df['date'].min().date()} → {df['date'].max().date()}")
print(df.head(3).to_string())