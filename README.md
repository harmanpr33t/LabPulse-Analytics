# LabPulse Analytics — Diagnostic Lab Operations & SQL Explorer

An interactive diagnostic lab analytics and SQL reporting dashboard built with **Python, Pandas, SQLite, SQL Views, and Streamlit**.

## Highlights
- **3,600 Diagnostic Lab Records (`data/lab_samples_2026.csv`):** Tracks test panels, lab branches, collection channels, test fees, turnaround hours, SLA compliance, and report statuses.
- **SQLite Database & Analytical View (`schema.sql`, `db.py`):** Stores sample records and exposes `vw_branch_performance` for branch-level revenue, turnaround time, SLA metrics, and breach counts.
- **Interactive Dashboard & Live SQL Runner (`app.py`, `queries.py`):** Includes branch/panel/channel filters, charts, CSV export, and a live SQL query runner with preset and custom `SELECT` queries.

## Visual Previews

### Branch Revenue & Test Panel Turnaround Time
![Branch Revenue & Panel TAT](screenshots/branch_revenue_and_tat.png)

### Channel Volume Summary
![Channel Summary](screenshots/channel_and_sql_summary.png)

## How to Run

```bash
python db.py
python queries.py
python -m streamlit run app.py
```
