from pathlib import Path
import pandas as pd
from db import get_connection, init_and_load_db

BASE_DIR = Path(__file__).resolve().parent
REPORTS_DIR = BASE_DIR / "reports"

PRESET_QUERIES = {
    "1. Branch Revenue & SLA Summary": """
        SELECT
            branch_name,
            total_samples,
            total_revenue,
            avg_tat_hours,
            sla_compliance_pct,
            sla_breaches,
            retest_count
        FROM vw_branch_performance
        ORDER BY total_revenue DESC
    """,
    "2. Test Panel Volume & Revenue": """
        SELECT
            test_panel,
            department,
            COUNT(*) AS sample_count,
            ROUND(SUM(test_fee), 2) AS total_revenue,
            ROUND(AVG(turnaround_hours), 1) AS avg_tat_hours,
            ROUND(100.0 * AVG(sla_met), 1) AS sla_compliance_pct
        FROM lab_samples
        GROUP BY test_panel, department
        ORDER BY total_revenue DESC
    """,
    "3. Collection Channel Comparison": """
        SELECT
            collection_channel,
            COUNT(*) AS sample_count,
            ROUND(SUM(test_fee), 2) AS total_revenue,
            ROUND(AVG(turnaround_hours), 1) AS avg_tat_hours
        FROM lab_samples
        GROUP BY collection_channel
        ORDER BY sample_count DESC
    """,
    "4. Delayed & Retest Samples": """
        SELECT
            sample_id,
            collection_date,
            branch_name,
            collection_channel,
            test_panel,
            test_fee,
            sla_target_hours,
            turnaround_hours,
            report_status
        FROM lab_samples
        WHERE report_status != 'COMPLETED'
        ORDER BY turnaround_hours DESC
        LIMIT 200
    """,
}


def run_query(sql_text: str) -> pd.DataFrame:
    cleaned = sql_text.strip()
    if not cleaned:
        raise ValueError("Please enter a SQL query.")
    first_word = cleaned.split()[0].upper()
    if first_word not in {"SELECT", "WITH", "PRAGMA"}:
        raise ValueError("Only read-only SELECT queries are supported.")
    with get_connection() as conn:
        return pd.read_sql_query(cleaned, conn)


def export_reports() -> dict[str, pd.DataFrame]:
    init_and_load_db()
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    slugs = {
        "1. Branch Revenue & SLA Summary": "branch_performance",
        "2. Test Panel Volume & Revenue": "panel_performance",
        "3. Collection Channel Comparison": "channel_performance",
        "4. Delayed & Retest Samples": "delayed_retest_samples",
    }
    out = {}
    for title, sql in PRESET_QUERIES.items():
        df_res = run_query(sql)
        name = slugs[title]
        df_res.to_csv(REPORTS_DIR / f"{name}.csv", index=False)
        out[name] = df_res
    return out


if __name__ == "__main__":
    reports = export_reports()
    for k, df_r in reports.items():
        print(f"=== {k} ({len(df_r)} rows) ===")
        print(df_r.head(6).to_string(index=False))
