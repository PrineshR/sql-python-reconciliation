from pathlib import Path
import sqlite3

def main(db_path: str = "data/demo.sqlite") -> None:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.executescript("""
        DROP TABLE IF EXISTS staging_source_extract;
        DROP TABLE IF EXISTS reporting_headcount_mart;

        CREATE TABLE staging_source_extract (
            staff_id TEXT,
            org_unit TEXT,
            period_yyyymm TEXT,
            fte REAL
        );

        CREATE TABLE reporting_headcount_mart (
            org_unit TEXT,
            period_yyyymm TEXT,
            headcount INTEGER,
            fte REAL
        );

        INSERT INTO staging_source_extract VALUES
            ('S001', 'UNIT_A', '2026-11', 1.0),
            ('S002', 'UNIT_A', '2026-11', 0.8),
            ('S003', 'UNIT_B', '2026-11', 1.0),
            ('S004', 'UNIT_B', '2026-11', 0.6);

        INSERT INTO reporting_headcount_mart VALUES
            ('UNIT_A', '2026-11', 2, 1.8),
            ('UNIT_B', '2026-11', 1, 1.0); -- intentional discrepancy for demo
    """)
    conn.commit()
    conn.close()

if __name__ == "__main__":
    main()
