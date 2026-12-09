-- 1. Branch-wise Revenue, TAT, SLA Compliance & Breaches
SELECT
    branch_name,
    total_samples,
    total_revenue,
    avg_tat_hours,
    sla_compliance_pct,
    sla_breaches,
    retest_count
FROM vw_branch_performance
ORDER BY total_revenue DESC;

-- 2. Test Panel Volume, Revenue & Turnaround Time
SELECT
    test_panel,
    department,
    COUNT(*) AS sample_count,
    ROUND(SUM(test_fee), 2) AS total_revenue,
    ROUND(AVG(turnaround_hours), 1) AS avg_tat_hours,
    ROUND(100.0 * AVG(sla_met), 1) AS sla_compliance_pct
FROM lab_samples
GROUP BY test_panel, department
ORDER BY total_revenue DESC;

-- 3. Collection Channel Performance
SELECT
    collection_channel,
    COUNT(*) AS sample_count,
    ROUND(SUM(test_fee), 2) AS total_revenue,
    ROUND(AVG(turnaround_hours), 1) AS avg_tat_hours
FROM lab_samples
GROUP BY collection_channel
ORDER BY sample_count DESC;
