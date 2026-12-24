from pathlib import Path
import sqlite3

def run_checks(db_path: str = "data/demo.sqlite", report_path: str = "reports/reconciliation.md") -> int:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # Duplicate key check on synthetic staging extract
    dups = cur.execute("""
        SELECT staff_id, period_yyyymm, COUNT(*)
        FROM staging_source_extract
        GROUP BY staff_id, period_yyyymm
        HAVING COUNT(*) > 1
    """).fetchall()

    # Null / out-of-range FTE check
    bad_fte = cur.execute("""
        SELECT staff_id, fte
        FROM staging_source_extract
        WHERE fte IS NULL OR fte <= 0 OR fte > 1.5
    """).fetchall()

    # SQLite-compatible reconciliation query (LEFT JOIN + anti-join)
    mismatches = cur.execute("""
        WITH src AS (
            SELECT org_unit, period_yyyymm, COUNT(DISTINCT staff_id) AS src_hc, ROUND(SUM(fte), 2) AS src_fte
            FROM staging_source_extract
            GROUP BY org_unit, period_yyyymm
        ),
        tgt AS (
            SELECT org_unit, period_yyyymm, headcount AS tgt_hc, ROUND(fte, 2) AS tgt_fte
            FROM reporting_headcount_mart
        )
        SELECT src.org_unit, src.period_yyyymm, src.src_hc, tgt.tgt_hc, src.src_fte, tgt.tgt_fte
        FROM src
        LEFT JOIN tgt USING (org_unit, period_yyyymm)
        WHERE COALESCE(src.src_hc, 0) <> COALESCE(tgt.tgt_hc, 0)
           OR ABS(COALESCE(src.src_fte, 0) - COALESCE(tgt.tgt_fte, 0)) > 0.01
    """).fetchall()
    conn.close()

    Path(report_path).parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Reconciliation Report (Synthetic Data)",
        f"- Duplicate keys: {len(dups)}",
        f"- Invalid FTE rows: {len(bad_fte)}",
        f"- Variance rows: {len(mismatches)}",
        "",
        "## Variances",
    ]
    for row in mismatches:
        lines.append(f"- `{row[0]}` ({row[1]}): src_hc={row[2]}, tgt_hc={row[3]}, src_fte={row[4]}, tgt_fte={row[5]}")
    Path(report_path).write_text("\n".join(lines) + "\n", encoding="utf-8")

    return 1 if (dups or bad_fte or mismatches) else 0

if __name__ == "__main__":
    raise SystemExit(run_checks())
