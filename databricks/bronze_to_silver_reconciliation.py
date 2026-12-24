# Synthetic PySpark / Databricks-style reconciliation sketch (no real data)
from pyspark.sql import functions as F


def reconcile_fte(staging_df, mart_df):
    src = staging_df.groupBy("org_unit", "period_yyyymm").agg(
        F.countDistinct("staff_id").alias("src_headcount"),
        F.round(F.sum("fte"), 2).alias("src_fte"),
    )
    tgt = mart_df.select(
        "org_unit",
        "period_yyyymm",
        F.col("headcount").alias("tgt_headcount"),
        F.round("fte", 2).alias("tgt_fte"),
    )
    return (
        src.join(tgt, ["org_unit", "period_yyyymm"], "full_outer")
        .fillna(0, subset=["src_headcount", "tgt_headcount", "src_fte", "tgt_fte"])
        .withColumn("hc_diff", F.col("src_headcount") - F.col("tgt_headcount"))
        .withColumn("fte_diff", F.round(F.col("src_fte") - F.col("tgt_fte"), 2))
        .filter((F.col("hc_diff") != 0) | (F.abs(F.col("fte_diff")) > 0.01))
    )
