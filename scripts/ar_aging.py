"""
ar_aging.py
-----------
Northstar Electric — Accounts Receivable Aging Analysis
Author: Kedren Reade Sitton

PURPOSE:
    Ingest open invoice data (from QuickBooks CSV export or manual entry)
    and produce an A/R aging report bucketed into standard aging tiers:
        Current (0–30 days)
        31–60 days
        61–90 days
        90+ days  ← where cash flow pain lives

    Also identifies chronic slow-pay customers — those who appear in the
    61–90 or 90+ bucket repeatedly across multiple invoices.

    This is likely the single fastest-ROI pipeline in the repo. Most
    small electrical contractors are carrying 30–120 days of unpaid
    invoices without a clear picture of the full exposure.

USAGE:
    python ar_aging.py --ar data/ar/accounts_receivable.csv \
                       --out data/ar/ar_aging_report.csv

QUICK WIN:
    Run this once against a QuickBooks export. The 90+ bucket total
    is almost always a number the owner has never seen in one place.
"""

import pandas as pd
import argparse
import logging
from pathlib import Path
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

TODAY = datetime.today()

# ---------------------------------------------------------------------------
# Aging bucket definitions
# ---------------------------------------------------------------------------
BUCKETS = [
    ("Current (0–30)",  0,   30),
    ("31–60 days",      31,  60),
    ("61–90 days",      61,  90),
    ("90+ days",        91,  9999),
]

CHRONIC_THRESHOLD = 2   # invoices in 61+ bucket = chronic slow payer


# ---------------------------------------------------------------------------
# Extract
# ---------------------------------------------------------------------------

def load_ar(filepath: str) -> pd.DataFrame:
    df = pd.read_csv(filepath, parse_dates=["invoice_date", "due_date"])
    log.info(f"Loaded {len(df)} invoice records")

    # Recompute days_outstanding from today to be precise
    df["days_outstanding"] = (TODAY - df["invoice_date"]).dt.days

    # Only open balances
    open_df = df[df["balance_due"] > 0].copy()
    log.info(f"  → {len(open_df)} open invoices with outstanding balance")
    return open_df


# ---------------------------------------------------------------------------
# Transform
# ---------------------------------------------------------------------------

def assign_bucket(days: int) -> str:
    for label, low, high in BUCKETS:
        if low <= days <= high:
            return label
    return "90+ days"


def build_aging_report(df: pd.DataFrame) -> pd.DataFrame:
    df["aging_bucket"] = df["days_outstanding"].apply(assign_bucket)
    return df


def identify_chronic_slow_payers(df: pd.DataFrame) -> pd.DataFrame:
    """Flag customers with multiple invoices in 61+ day buckets."""
    late = df[df["days_outstanding"] > 60]
    chronic = (
        late.groupby(["customer_id", "customer_name"])
            .agg(late_invoice_count=("invoice_id", "count"),
                 total_late_balance=("balance_due", "sum"))
            .reset_index()
            .query("late_invoice_count >= @CHRONIC_THRESHOLD")
            .sort_values("total_late_balance", ascending=False)
    )
    return chronic


# ---------------------------------------------------------------------------
# Output / Summary
# ---------------------------------------------------------------------------

def print_aging_summary(df: pd.DataFrame) -> None:
    log.info("\n" + "="*55)
    log.info("  NORTHSTAR ELECTRIC — A/R AGING SUMMARY")
    log.info(f"  As of {TODAY.strftime('%B %d, %Y')}")
    log.info("="*55)

    bucket_summary = (
        df.groupby("aging_bucket")
          .agg(invoice_count=("invoice_id","count"),
               total_balance=("balance_due","sum"))
          .reindex([b[0] for b in BUCKETS])
          .fillna(0)
    )

    for bucket, row in bucket_summary.iterrows():
        marker = " ⚠️ " if "90+" in bucket else ("  !" if "61" in bucket else "   ")
        log.info(f"{marker}{bucket:<20} {int(row['invoice_count']):>4} invoices   ${row['total_balance']:>10,.2f}")

    total = df["balance_due"].sum()
    overdue_90 = df[df["days_outstanding"] > 90]["balance_due"].sum()
    log.info("-"*55)
    log.info(f"   TOTAL OUTSTANDING:              ${total:>10,.2f}")
    log.info(f"   90+ DAYS (critical):            ${overdue_90:>10,.2f}  ({overdue_90/total*100:.1f}% of total)")
    log.info("="*55)


def print_chronic_slow_payers(chronic: pd.DataFrame) -> None:
    if chronic.empty:
        log.info("✅ No chronic slow-pay customers identified.")
        return
    log.warning(f"\n🔴 CHRONIC SLOW-PAY CUSTOMERS ({len(chronic)} identified):")
    log.warning("   These customers have {CHRONIC_THRESHOLD}+ invoices over 60 days outstanding.\n")
    for _, row in chronic.iterrows():
        log.warning(
            f"   {row['customer_name']:<35} "
            f"{int(row['late_invoice_count'])} late invoices   "
            f"${row['total_late_balance']:>8,.2f} at risk"
        )


def save_report(df: pd.DataFrame, out_path: str) -> None:
    cols = ["invoice_id","customer_id","customer_name","invoice_date",
            "due_date","amount_due","balance_due","days_outstanding","aging_bucket","job_id"]
    out = df[[c for c in cols if c in df.columns]].sort_values(
        ["aging_bucket","days_outstanding"], ascending=[True, False])
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_path, index=False)
    log.info(f"\nFull aging report written to: {out_path}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Northstar Electric — A/R Aging Analysis")
    parser.add_argument("--ar",  required=True, help="Accounts receivable CSV")
    parser.add_argument("--out", default="data/ar/ar_aging_report.csv")
    args = parser.parse_args()

    log.info("=== A/R Aging Pipeline Starting ===")
    df = load_ar(args.ar)
    df = build_aging_report(df)
    chronic = identify_chronic_slow_payers(df)

    print_aging_summary(df)
    print_chronic_slow_payers(chronic)
    save_report(df, args.out)
    log.info("=== Pipeline Complete ✦ ===")


if __name__ == "__main__":
    main()
