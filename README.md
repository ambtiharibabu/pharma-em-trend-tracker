# Pharma Environmental Monitoring Trend Tracker

A Python-based environmental monitoring (EM) data review tool simulating daily
compliance workflows in a pharmaceutical manufacturing facility.
Built as a portfolio project targeting Environmental Controls Analyst roles
in pharma/compounding environments (GDP-aligned).

---

## What This Project Does

Generates 500 synthetic cleanroom monitoring records across 6 rooms and 4
monitoring types, flags Alert and Action limit exceedances, and produces an
audit-ready Excel report with trend analysis — mirroring the daily EM data
review described in pharma QA job descriptions.

---

## Cleanroom Zones Monitored

| Room | ISO Class | Monitoring Types |
|------|-----------|-----------------|
| Room_A, Room_B | ISO 5 | Viable air, Non-viable air, Surface, Particle count |
| Room_C, Room_D | ISO 7 | Viable air, Non-viable air, Surface, Particle count |
| Room_E, Room_F | ISO 8 | Viable air, Non-viable air, Surface, Particle count |

---

## Exceedance Logic

| Type | Definition |
|------|-----------|
| **Alert** | Result ≥ Alert limit — early warning, increased monitoring required |
| **Action** | Result ≥ Action limit — mandatory investigation + CAPA |

---

## Key Results

| Metric | Value |
|--------|-------|
| Total records | 500 |
| Action exceedances | 21 |
| Alert exceedances | 43 |
| Clean records | 436 |
| Highest-risk room | Room_E (18 total exceedances) |

---

## Trend Chart — Weekly Exceedances by Cleanroom

![Exceedance Trend Chart](outputs/trend_chart.png)

---

## Output Files

| File | Description |
|------|-------------|
| `data/raw/em_records_raw.csv` | 500-row synthetic EM dataset |
| `data/processed/em_records_flagged.csv` | Flagged records with exceedance columns |
| `outputs/EM_Trend_Report.xlsx` | 3-sheet audit-ready Excel report |
| `outputs/trend_chart.png` | Weekly exceedance trend chart by room |

### Excel Report Structure
- **Sheet 1 — All Records:** Full 500-row dataset, Action rows highlighted red, Alert rows yellow
- **Sheet 2 — Exceedances Only:** 64 flagged records sorted by severity
- **Sheet 3 — Room Summary:** Exceedance counts per room + embedded trend chart

---

## How to Run

```bash
# Install dependencies
pip install faker numpy pandas openpyxl matplotlib

# Step 1 — Generate synthetic data
python src/generate_data.py

# Step 2 — Flag exceedances
python src/flag_exceedances.py

# Step 3 — Build room summary + weekly trend
python src/build_summary.py

# Step 4 — Export Excel report + chart
python src/export_report.py
```

---

## Tech Stack

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.x | Core scripting |
| Faker | latest | Synthetic analyst/batch IDs |
| NumPy | latest | Randomized result values |
| Pandas | latest | Data transformation + flagging |
| openpyxl | latest | Excel report generation |
| Matplotlib | latest | Trend chart (PNG + embedded) |

---

## Pharma Context

This project simulates workflows aligned to:
- **USP <1116>** — Microbiological control of aseptic environments
- **EU GMP Annex 1** — Cleanroom environmental monitoring requirements
- **GDP (Good Documentation Practices)** — Audit-ready record structure

---

*Built by Haribabu Ambati | MSBA, Wichita State University*  
*[LinkedIn](https://linkedin.com/in/haribabuambati) | [GitHub](https://github.com/ambtiharibabu)*