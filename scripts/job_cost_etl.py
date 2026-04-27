"""
job_cost_etl.py
---------------
Northstar Electric — Job Cost ETL Pipeline
Author: Kedren Reade Sitton

PURPOSE:
    Ingest job estimate data and actual cost data from CSV exports
    (QuickBooks, dispatch system, or manual entry), compute margin,
    and load into a staging table for the Owner's Dashboard.

USAGE:
    python job_cost_etl.py --estimates data/estimates.csv \
                           --actuals data/actuals.csv \
                           --out data/job_cost_summary.csv

PIPELINE STAGES:
    1. Extract  — read estimate and actual files
    2. Transform — join, compute margin, flag over-budget jobs
    3. Load     — write to summary CSV (or DB if configured)

TODO (Phase 2 upgrade):
    - Replace CSV I/O with MySQL or SQLite connection
    - Add Airflow DAG wrapper for scheduled execution
    - Add email alert when over-budget flag rate exceeds threshold
"""

import pandas as pd
import argparse
import logging
from pathlib import Path
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

OVER_BUDGET_THRESHOLD = 0.10   # Flag jobs where actuals exceed estimate by >10%
REPORT_DATE = datetime.today().strftime("%Y-%m-%d")

# Expected columns (adjust to match your actual export format)
ESTIMATE_COLS = {
    "job_id": str,
    "job_type": str,          # e.g., "Commercial Install", "Service Call", "Residential"
    "customer_id": str,
    "estimate_labor": float,
    "estimate_materials": float,
    "estimate_date": str,
}

ACTUAL_COLS = {
    "job_id": str,
    "actual_labor": float,
    "actual_materials": float,
    "actual_hours": float,
    "completion_date": str,
    "crew_id": str,
}


# ---------------------------------------------------------------------------
# Extract
# ---------------------------------------------------------------------------

def extract(filepath: str, expected_cols: dict) -> pd.DataFrame:
    """Read a CSV file and validate expected columns are present."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    df = pd.read_csv(filepath, dtype=str)
    log.info(f"Loaded {len(df)} rows from {filepath}")

    missing = set(expected_cols.keys()) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns in {filepath}: {missing}")

    # Cast types
    for col, dtype in expected_cols.items():
        if dtype == float:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


# ---------------------------------------------------------------------------
# Transform
# ---------------------------------------------------------------------------

def transform(estimates: pd.DataFrame, actuals: pd.DataFrame) -> pd.DataFrame:
    """
    Join estimates to actuals on job_id.
    Compute:
        - total_estimate     = labor + materials estimate
        - total_actual       = labor + materials actual
        - margin_dollars     = total_estimate - total_actual
        - margin_pct         = margin_dollars / total_estimate
        - over_budget_flag   = True if actuals exceed estimate by > threshold
        - variance_pct       = how far over/under budget as a percentage
    """
    df = estimates.merge(actuals, on="job_id", how="left")
    log.info(f"Joined dataset: {len(df)} rows")

    df["total_estimate"] = df["estimate_labor"] + df["estimate_materials"]
    df["total_actual"] = df["actual_labor"] + df["actual_materials"]
    df["margin_dollars"] = df["total_estimate"] - df["total_actual"]
    df["margin_pct"] = df["margin_dollars"] / df["total_estimate"].replace(0, pd.NA)

    df["variance_pct"] = (df["total_actual"] - df["total_estimate"]) / df["total_estimate"].replace(0, pd.NA)
    df["over_budget_flag"] = df["variance_pct"] > OVER_BUDGET_THRESHOLD

    # Summary stats by job type (for the Owner's Dashboard)
    log.info("\n--- Job Type Profitability Summary ---")
    summary = df.groupby("job_type").agg(
        job_count=("job_id", "count"),
        avg_margin_pct=("margin_pct", "mean"),
        over_budget_count=("over_budget_flag", "sum"),
    ).reset_index()
    log.info(f"\n{summary.to_string(index=False)}")

    return df


# ---------------------------------------------------------------------------
# Load
# ---------------------------------------------------------------------------

def load(df: pd.DataFrame, out_path: str) -> None:
    """Write transformed data to CSV. Replace with DB write in Phase 2."""
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    log.info(f"Wrote {len(df)} rows to {out_path}")

    # Flag summary for operator awareness
    over_budget = df[df["over_budget_flag"] == True]
    if not over_budget.empty:
        log.warning(
            f"⚠️  {len(over_budget)} job(s) exceeded estimate by >{OVER_BUDGET_THRESHOLD:.0%}:\n"
            + over_budget[["job_id", "job_type", "variance_pct"]].to_string(index=False)
        )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Northstar Electric — Job Cost ETL")
    parser.add_argument("--estimates", required=True, help="Path to estimates CSV")
    parser.add_argument("--actuals", required=True, help="Path to actuals CSV")
    parser.add_argument("--out", default=f"data/job_cost_summary_{REPORT_DATE}.csv")
    args = parser.parse_args()

    log.info("=== Job Cost ETL Pipeline Starting ===")
    estimates = extract(args.estimates, ESTIMATE_COLS)
    actuals = extract(args.actuals, ACTUAL_COLS)
    transformed = transform(estimates, actuals)
    load(transformed, args.out)
    log.info("=== Pipeline Complete ✦ ===")


if __name__ == "__main__":
    main()
