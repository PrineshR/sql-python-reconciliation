-- Compares synthetic source extracts against an aggregated reporting mart.
WITH src AS (
    SELECT
        org_unit,
        period_yyyymm,
        COUNT(DISTINCT staff_id) AS src_headcount,
        ROUND(SUM(fte), 2) AS src_fte
    FROM staging_source_extract
    GROUP BY org_unit, period_yyyymm
),
tgt AS (
    SELECT
        org_unit,
        period_yyyymm,
        headcount AS tgt_headcount,
        ROUND(fte, 2) AS tgt_fte
    FROM reporting_headcount_mart
)
SELECT
    COALESCE(src.org_unit, tgt.org_unit) AS org_unit,
    COALESCE(src.period_yyyymm, tgt.period_yyyymm) AS period_yyyymm,
    COALESCE(src.src_headcount, 0) AS src_headcount,
    COALESCE(tgt.tgt_headcount, 0) AS tgt_headcount,
    COALESCE(src.src_headcount, 0) - COALESCE(tgt.tgt_headcount, 0) AS headcount_diff,
    ROUND(COALESCE(src.src_fte, 0) - COALESCE(tgt.tgt_fte, 0), 2) AS fte_diff
FROM src
FULL OUTER JOIN tgt
    ON src.org_unit = tgt.org_unit
   AND src.period_yyyymm = tgt.period_yyyymm
WHERE COALESCE(src.src_headcount, 0) <> COALESCE(tgt.tgt_headcount, 0)
   OR ABS(COALESCE(src.src_fte, 0) - COALESCE(tgt.tgt_fte, 0)) > 0.01;
