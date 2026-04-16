import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.drawing.image import Image as XLImage
import os

# --- Load data ---
df          = pd.read_csv("data/processed/em_records_flagged.csv", parse_dates=["date"])
room_sum    = pd.read_csv("outputs/room_summary.csv")
weekly      = pd.read_csv("outputs/weekly_trend.csv", parse_dates=["week"])

# Drop the helper column before exporting
df = df.drop(columns=["severity_rank"], errors="ignore")

# ── Step A: Generate trend chart PNG ─────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5))

for room in sorted(weekly["room_id"].unique()):
    room_data = weekly[weekly["room_id"] == room]
    ax.plot(room_data["week"], room_data["exceedance_count"], marker="o", label=room)

ax.set_title("Weekly Exceedance Trend by Cleanroom", fontsize=13, fontweight="bold")
ax.set_xlabel("Week")
ax.set_ylabel("Exceedance Count")
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))  # format x-axis as "Oct 13"
ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2)) # show every 2nd week
plt.xticks(rotation=45)
plt.legend(title="Room")
plt.tight_layout()

chart_path = "outputs/trend_chart.png"
plt.savefig(chart_path, dpi=150)
plt.close()
print("✅ Trend chart saved")

# ── Step B: Write Excel with 3 sheets ────────────────────────────────────────
report_path = "outputs/EM_Trend_Report.xlsx"

with pd.ExcelWriter(report_path, engine="openpyxl") as writer:
    # Sheet 1 — All Records
    df.to_excel(writer, sheet_name="All Records", index=False)

    # Sheet 2 — Exceedances Only
    exc_df = df[df["exceedance_flag"] == True].copy()
    exc_df.to_excel(writer, sheet_name="Exceedances Only", index=False)

    # Sheet 3 — Room Summary
    room_sum.to_excel(writer, sheet_name="Room Summary", index=False)

print("✅ Excel file written — applying formatting...")

# ── Step C: Apply formatting with openpyxl ───────────────────────────────────
wb = load_workbook(report_path)

# Color fills
action_fill = PatternFill("solid", fgColor="FF9999")  # red for Action rows
alert_fill  = PatternFill("solid", fgColor="FFE599")  # yellow for Alert rows
header_fill = PatternFill("solid", fgColor="1F4E79")  # dark blue headers
header_font = Font(bold=True, color="FFFFFF")          # white bold text

def format_sheet(ws, exceedance_col_index):
    # Bold + color header row
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    # Auto-width columns
    for col in ws.columns:
        max_len = max(len(str(cell.value)) if cell.value else 0 for cell in col)
        ws.column_dimensions[col[0].column_letter].width = max_len + 4

    # Color rows by exceedance type (only if sheet has that column)
    if exceedance_col_index:
        for row in ws.iter_rows(min_row=2):
            exc_val = row[exceedance_col_index - 1].value  # column index is 1-based
            if exc_val == "Action":
                for cell in row: cell.fill = action_fill
            elif exc_val == "Alert":
                for cell in row: cell.fill = alert_fill

# Find column index of "exceedance_type" in each sheet
def get_col_index(ws, col_name):
    for i, cell in enumerate(ws[1], start=1):
        if cell.value == col_name:
            return i
    return None

for sheet_name in ["All Records", "Exceedances Only"]:
    ws = wb[sheet_name]
    idx = get_col_index(ws, "exceedance_type")
    format_sheet(ws, idx)

# Format Room Summary sheet (no exceedance_type column)
ws_sum = wb["Room Summary"]
format_sheet(ws_sum, None)

# ── Step D: Embed chart image into Room Summary sheet ────────────────────────
img = XLImage(chart_path)
img.anchor = "F2"           # place chart starting at column F row 2
ws_sum.add_image(img)

wb.save(report_path)
print(f"✅ Formatted Excel report saved → {report_path}")
print(f"   Sheets: All Records ({len(df)} rows) | Exceedances Only ({len(exc_df)} rows) | Room Summary")