"""
customer_churn_score.py
-----------------------
Northstar Electric — Retail Electric Customer Churn Risk Scoring
Author: Kedren Reade Sitton

PURPOSE:
    Score retail electric customers by churn risk using a combination of:
        - Days until contract expiration
        - Usage trend (increasing usage = higher value = higher risk loss)
        - Account age (newer accounts churn more)
        - Prior renewal history

    Outputs a prioritized call list for the customer retention team,
    sorted by churn risk (highest first).

USAGE:
    python customer_churn_score.py --customers data/customers.csv \
                                   --usage data/usage_history.csv \
                                   --out data/churn_risk_report.csv

PIPELINE STAGES:
    1. Extract  — load customer and usage data
    2. Feature engineering — compute risk signals
    3. Score    — weighted risk model (no ML needed for v1; upgrade path included)
    4. Output   — prioritized call list with alert tier

UPGRADE PATH (Phase 3):
    Replace the weighted scoring model with scikit-learn LogisticRegression
    or LSTM time-series model once sufficient historical churn data exists.
    The feature engineering layer below is designed to feed either approach.
"""

import pandas as pd
import numpy as np
import argparse
import logging
from pathlib import Path
from datetime import datetime, timedelta

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)

TODAY = datetime.today()

# ---------------------------------------------------------------------------
# Alert tier thresholds (days until contract expiration)
# ---------------------------------------------------------------------------
ALERT_TIERS = {
    "RED":    30,    # Urgent — call this week
    "AMBER":  60,    # Soon — call within 2 weeks
    "YELLOW": 90,    # Upcoming — add to outreach queue
}

# ---------------------------------------------------------------------------
# Churn risk weights (v1 heuristic model — replace with ML in Phase 3)
# ---------------------------------------------------------------------------
WEIGHTS = {
    "days_to_expiry_score":    0.40,   # Most predictive
    "usage_trend_score":       0.25,   # Rising usage = higher value customer at risk
    "account_age_score":       0.20,   # Newer accounts more likely to churn
    "no_prior_renewal_score":  0.15,   # First-time renewal = unknown loyalty
}


# ---------------------------------------------------------------------------
# Extract
# ---------------------------------------------------------------------------

def load_customers(filepath: str) -> pd.DataFrame:
    """
    Expected columns:
        customer_id, customer_name, contract_start, contract_end,
        account_created, prior_renewals, account_tier
    """
    df = pd.read_csv(filepath, parse_dates=["contract_start", "contract_end", "account_created"])
    log.info(f"Loaded {len(df)} customers from {filepath}")
    return df


def load_usage(filepath: str) -> pd.DataFrame:
    """
    Expected columns:
        customer_id, usage_month (YYYY-MM), kwh_usage
    """
    df = pd.read_csv(filepath, parse_dates=["usage_month"])
    log.info(f"Loaded {len(df)} usage records from {filepath}")
    return df


# ---------------------------------------------------------------------------
# Feature Engineering
# ---------------------------------------------------------------------------

def compute_usage_trend(usage_df: pd.DataFrame) -> pd.DataFrame:
    """
    For each customer, compute the linear trend of monthly usage
    over the last 6 months. Positive slope = increasing usage = higher value.
    Returns a DataFrame with customer_id and usage_trend_slope.
    """
    results = []
    cutoff = TODAY - timedelta(days=180)
    recent = usage_df[usage_df["usage_month"] >= cutoff].copy()

    for cid, group in recent.groupby("customer_id"):
        group = group.sort_values("usage_month")
        if len(group) < 2:
            slope = 0.0
        else:
            x = np.arange(len(group))
            slope = np.polyfit(x, group["kwh_usage"], 1)[0]
        results.append({"customer_id": cid, "usage_trend_slope": slope})

    return pd.DataFrame(results)


def engineer_features(customers: pd.DataFrame, usage_trends: pd.DataFrame) -> pd.DataFrame:
    """Compute all risk features and normalize to 0–1 scores."""
    df = customers.merge(usage_trends, on="customer_id", how="left")
    df["usage_trend_slope"] = df["usage_trend_slope"].fillna(0)

    # Days until contract expiration
    df["days_to_expiry"] = (df["contract_end"] - TODAY).dt.days

    # Account age in days
    df["account_age_days"] = (TODAY - df["account_created"]).dt.days

    # --- Score: proximity to expiration (higher = more urgent) ---
    # Invert: 0 days = score 1.0, 90 days = score 0.0, >90 days = score 0
    df["days_to_expiry_score"] = (
        (ALERT_TIERS["YELLOW"] - df["days_to_expiry"].clip(lower=0, upper=ALERT_TIERS["YELLOW"]))
        / ALERT_TIERS["YELLOW"]
    )

    # --- Score: usage trend (normalize to 0–1 based on distribution) ---
    slope_max = df["usage_trend_slope"].abs().max() or 1
    df["usage_trend_score"] = (df["usage_trend_slope"].clip(lower=0) / slope_max)

    # --- Score: account age (newer = higher risk, so invert) ---
    age_max = df["account_age_days"].max() or 1
    df["account_age_score"] = 1 - (df["account_age_days"].clip(upper=age_max) / age_max)

    # --- Score: no prior renewal history ---
    df["no_prior_renewal_score"] = (df["prior_renewals"].fillna(0) == 0).astype(float)

    return df


# ---------------------------------------------------------------------------
# Score
# ---------------------------------------------------------------------------

def compute_churn_risk(df: pd.DataFrame) -> pd.DataFrame:
    """Compute weighted composite churn risk score (0–1)."""
    df["churn_risk_score"] = sum(
        df[feature] * weight
        for feature, weight in WEIGHTS.items()
    )

    # Assign alert tier
    def assign_tier(row):
        d = row["days_to_expiry"]
        if d <= ALERT_TIERS["RED"]:
            return "🔴 RED"
        elif d <= ALERT_TIERS["AMBER"]:
            return "🟠 AMBER"
        elif d <= ALERT_TIERS["YELLOW"]:
            return "🟡 YELLOW"
        else:
            return "✅ OK"

    df["alert_tier"] = df.apply(assign_tier, axis=1)

    return df.sort_values("churn_risk_score", ascending=False)


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def output_report(df: pd.DataFrame, out_path: str) -> None:
    """Write prioritized call list. Log summary for immediate operator review."""
    output_cols = [
        "customer_id", "customer_name", "alert_tier",
        "days_to_expiry", "churn_risk_score",
        "usage_trend_slope", "prior_renewals", "account_tier"
    ]
    out = df[[c for c in output_cols if c in df.columns]]

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_path, index=False)
    log.info(f"Wrote churn risk report to {out_path}")

    # Summary by tier
    log.info("\n--- Churn Alert Summary ---")
    tier_counts = df["alert_tier"].value_counts()
    log.info(f"\n{tier_counts.to_string()}")

    red_accounts = df[df["alert_tier"] == "🔴 RED"]
    if not red_accounts.empty:
        log.warning(
            f"\n🔴 {len(red_accounts)} customer(s) need contact THIS WEEK:\n"
            + red_accounts[["customer_id", "customer_name", "days_to_expiry"]].to_string(index=False)
        )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Northstar Electric — Customer Churn Risk Scoring")
    parser.add_argument("--customers", required=True)
    parser.add_argument("--usage", required=True)
    parser.add_argument("--out", default=f"data/churn_risk_{TODAY.strftime('%Y-%m-%d')}.csv")
    args = parser.parse_args()

    log.info("=== Customer Churn Risk Pipeline Starting ===")
    customers = load_customers(args.customers)
    usage = load_usage(args.usage)
    trends = compute_usage_trend(usage)
    featured = engineer_features(customers, trends)
    scored = compute_churn_risk(featured)
    output_report(scored, args.out)
    log.info("=== Pipeline Complete ✦ ===")


if __name__ == "__main__":
    main()
