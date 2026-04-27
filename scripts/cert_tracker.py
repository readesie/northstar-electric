"""
cert_tracker.py
---------------
Northstar Electric — Employee Certification & License Expiration Tracker
Author: Kedren Reade Sitton

PURPOSE:
    Track expiration dates for all employee certifications, licenses,
    and insurance requirements. Fire tiered alerts before expiration.

    For an electrical contractor, a lapsed license or expired OSHA cert
    can mean:
        - Failed inspection → job delay → penalty clauses triggered
        - Insurance non-compliance → claim denial
        - State labor board violation → fines
        - Lost contract eligibility

    This is a compliance time bomb that most small contractors manage
    by memory alone. One missed renewal can cost more than this entire
    data infrastructure project.

TIERS:
    🔴 EXPIRED    — already past expiration date (stop-work risk)
    🔴 RED        — expires within 30 days (urgent renewal)
    🟠 AMBER      — expires within 31–60 days (schedule renewal now)
    🟡 YELLOW     — expires within 61–90 days (add to calendar)
    ✅ OK          — more than 90 days out

USAGE:
    python cert_tracker.py --certs data/certifications/employee_certifications.csv \
                           --out data/certifications/cert_alert_report.csv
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
# Extract
# ---------------------------------------------------------------------------

def load_certs(filepath: str) -> pd.DataFrame:
    df = pd.read_csv(filepath, parse_dates=["expiration_date"])
    log.info(f"Loaded {len(df)} certification records for {df['employee_id'].nunique()} employees")
    return df


# ---------------------------------------------------------------------------
# Transform
# ---------------------------------------------------------------------------

def assign_alert_tier(expiration_date) -> tuple:
    """Returns (days_remaining, tier_label, sort_order)."""
    if pd.isna(expiration_date):
        return (None, "⚪ UNKNOWN", 99)
    days = (expiration_date - TODAY).days
    if days < 0:
        return (days, "🔴 EXPIRED",  0)
    elif days <= 30:
        return (days, "🔴 RED",      1)
    elif days <= 60:
        return (days, "🟠 AMBER",    2)
    elif days <= 90:
        return (days, "🟡 YELLOW",   3)
    else:
        return (days, "✅ OK",        4)


def build_cert_report(df: pd.DataFrame) -> pd.DataFrame:
    tiers = df["expiration_date"].apply(assign_alert_tier)
    df["days_remaining"]  = tiers.apply(lambda x: x[0])
    df["alert_tier"]      = tiers.apply(lambda x: x[1])
    df["sort_order"]      = tiers.apply(lambda x: x[2])
    return df.sort_values(["sort_order", "days_remaining"])


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def print_cert_summary(df: pd.DataFrame) -> None:
    log.info("\n" + "="*60)
    log.info("  NORTHSTAR ELECTRIC — CERTIFICATION STATUS REPORT")
    log.info(f"  As of {TODAY.strftime('%B %d, %Y')}")
    log.info("="*60)

    for tier in ["🔴 EXPIRED", "🔴 RED", "🟠 AMBER", "🟡 YELLOW", "✅ OK"]:
        subset = df[df["alert_tier"] == tier]
        if subset.empty:
            continue
        log.info(f"\n  {tier} — {len(subset)} certification(s)")
        if tier in ("🔴 EXPIRED", "🔴 RED", "🟠 AMBER"):
            for _, row in subset.iterrows():
                days_str = (f"EXPIRED {abs(int(row['days_remaining']))} days ago"
                            if row["days_remaining"] < 0
                            else f"expires in {int(row['days_remaining'])} days")
                log.info(
                    f"     {row['employee_name']:<22} "
                    f"{row['certification']:<28} "
                    f"{days_str}"
                )

    expired_count = len(df[df["alert_tier"] == "🔴 EXPIRED"])
    if expired_count:
        log.warning(f"\n  ⚠️  ACTION REQUIRED: {expired_count} certification(s) already EXPIRED.")
        log.warning("     These employees may not be legally permitted to perform certain work.")

    log.info("="*60)


def save_report(df: pd.DataFrame, out_path: str) -> None:
    out_cols = ["employee_id","employee_name","role","certification",
                "issuing_authority","expiration_date","days_remaining",
                "alert_tier","renewal_frequency"]
    out = df[[c for c in out_cols if c in df.columns]]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_path, index=False)
    log.info(f"Full certification report written to: {out_path}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Northstar Electric — Cert Tracker")
    parser.add_argument("--certs", required=True)
    parser.add_argument("--out", default="data/certifications/cert_alert_report.csv")
    args = parser.parse_args()

    log.info("=== Certification Tracker Pipeline Starting ===")
    df = load_certs(args.certs)
    df = build_cert_report(df)
    print_cert_summary(df)
    save_report(df, args.out)
    log.info("=== Pipeline Complete ✦ ===")


if __name__ == "__main__":
    main()
