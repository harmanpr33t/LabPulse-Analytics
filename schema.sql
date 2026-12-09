CREATE TABLE IF NOT EXISTS lab_samples (
    sample_id TEXT PRIMARY KEY,
    collection_date TEXT NOT NULL,
    branch_name TEXT NOT NULL,
    collection_channel TEXT NOT NULL,
    department TEXT NOT NULL,
    test_panel TEXT NOT NULL,
    test_fee REAL NOT NULL CHECK (test_fee > 0),
    sla_target_hours INTEGER NOT NULL CHECK (sla_target_hours > 0),
    turnaround_hours REAL NOT NULL CHECK (turnaround_hours >= 0),
    sla_met INTEGER NOT NULL CHECK (sla_met IN (0, 1)),
    report_status TEXT NOT NULL
);

CREATE VIEW IF NOT EXISTS vw_branch_performance AS
SELECT
    branch_name,
    COUNT(*) AS total_samples,
    ROUND(SUM(test_fee), 2) AS total_revenue,
    ROUND(AVG(turnaround_hours), 1) AS avg_tat_hours,
    ROUND(100.0 * AVG(sla_met), 1) AS sla_compliance_pct,
    SUM(CASE WHEN sla_met = 0 THEN 1 ELSE 0 END) AS sla_breaches,
    SUM(CASE WHEN report_status = 'RETEST_REQUIRED' THEN 1 ELSE 0 END) AS retest_count
FROM lab_samples
GROUP BY branch_name;
