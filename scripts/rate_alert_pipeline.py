"""
rate_alert_pipeline.py
----------------------
Northstar Electric — Retail Electric Rate Spread Monitor
Author: Kedren Reade Sitton

PURPOSE:
    Monitor the spread between wholesale electricity buy rates and
    customer sell rates in real time (or on a scheduled basis).
    Alert when margin compresses below a configured threshold.

    This is a stub for Phase 3. In Phase 1–2, run as a scheduled script
    pulling from a manually-maintained rate file. In Phase 3, replace the
    mock source with a live REST API (e.g., EIA API, PJM data, or your
    retail supplier's feed) and optionally wrap in Kafka for streaming.

UPGRADE PATH:
    Phase 1: Run manually or via cron on a CSV of rates
    Phase 2: Scheduled Airflow DAG, SQLite persistence
    Phase 3: Kafka consumer for real-time rate feed + WebSocket dashboard

USAGE:
    python rate_alert_pipeline.py --rates data/rate_feed.csv \
                                  --customers data/customer_rates.csv \
                                  --alert-threshold 0.02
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

TODAY = datetime.today()


# ---------------------------------------------------------------------------
# Extract
# ---------------------------------------------------------------------------

def load_wholesale_rates(filepath: str) -> pd.DataFrame:
    """
    Expected columns:
        rate_date, hour (0–23), zone, wholesale_rate_per_kwh
    
    In Phase 3, replace this with a Kafka consumer or REST API call.
    Example REST source: EIA Open Data API (api.eia.gov)
    """
    df = pd.read_csv(filepath, parse_dates=["rate_date"])
    log.info(f"Loaded {len(df)} wholesale rate records")
    return df


def load_customer_sell_rates(filepath: str) -> pd.DataFrame:
    """
    Expected columns:
        customer_id, account_tier, sell_rate_per_kwh, zone, rate_effective_date
    """
    df = pd.read_csv(filepath, parse_dates=["rate_effective_date"])
    log.info(f"Loaded {len(df)} customer sell rate records")
    return df


# ---------------------------------------------------------------------------
# Transform: Compute Spread
# ---------------------------------------------------------------------------

def compute_spread(wholesale: pd.DataFrame, customer_rates: pd.DataFrame) -> pd.DataFrame:
    """
    Join wholesale rates to customer sell rates by zone.
    Compute margin spread per customer tier.

    spread = sell_rate - wholesale_rate
    margin_pct = spread / sell_rate
    """
    # Use daily average wholesale rate by zone
    daily_wholesale = wholesale.groupby(["rate_date", "zone"]).agg(
        avg_wholesale_rate=("wholesale_rate_per_kwh", "mean")
    ).reset_index()

    # Use most recent sell rate per customer
    latest_sell = customer_rates.sort_values("rate_effective_date").groupby("customer_id").last().reset_index()

    # Cross-join on zone (in practice, join on zone + date window)
    # Simplified here — expand to date-range join in production
    spread_df = latest_sell.merge(
        daily_wholesale[daily_wholesale["rate_date"] == daily_wholesale["rate_date"].max()],
        on="zone",
        how="left"
    )

    spread_df["spread_per_kwh"] = spread_df["sell_rate_per_kwh"] - spread_df["avg_wholesale_rate"]
    spread_df["margin_pct"] = spread_df["spread_per_kwh"] / spread_df["sell_rate_per_kwh"]

    return spread_df


# ---------------------------------------------------------------------------
# Alert
# ---------------------------------------------------------------------------

def evaluate_alerts(spread_df: pd.DataFrame, threshold: float) -> None:
    """Log alerts for customers where margin has compressed below threshold."""
    compressed = spread_df[spread_df["margin_pct"] < threshold]

    if compressed.empty:
        log.info(f"✅ All spreads above {threshold:.1%} threshold. No alerts.")
    else:
        log.warning(
            f"\n⚠️  MARGIN ALERT: {len(compressed)} customer tier(s) below {threshold:.1%}:\n"
            + compressed[["customer_id", "account_tier", "zone", "spread_per_kwh", "margin_pct"]]
              .to_string(index=False)
        )
        log.warning("ACTION: Review pricing for affected tiers. Consider rate adjustment or hedging.")


# ---------------------------------------------------------------------------
# Load
# ---------------------------------------------------------------------------

def save_spread_report(spread_df: pd.DataFrame, out_path: str) -> None:
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    spread_df.to_csv(out_path, index=False)
    log.info(f"Spread report written to {out_path}")


# ---------------------------------------------------------------------------
# Phase 3 Stub: Kafka Consumer
# ---------------------------------------------------------------------------

def kafka_consumer_stub():
    """
    Phase 3 upgrade: Replace CSV-based rate loading with a Kafka consumer.
    
    Pseudocode (do not execute — requires Kafka broker):
    
        from kafka import KafkaConsumer
        import json

        consumer = KafkaConsumer(
            "oes-wholesale-rates",
            bootstrap_servers=["localhost:9092"],
            value_deserializer=lambda m: json.loads(m.decode("utf-8"))
        )

        for message in consumer:
            rate = message.value  # {"zone": "PJM-W", "rate": 0.042, "timestamp": "..."}
            process_rate(rate)
    
    See: MIT xPRO Data Engineering curriculum — Kafka streaming module
    See also: Apache NiFi for low-code rate feed ingestion alternative
    """
    pass


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Northstar Electric — Rate Spread Monitor")
    parser.add_argument("--rates", required=True, help="Wholesale rate feed CSV")
    parser.add_argument("--customers", required=True, help="Customer sell rates CSV")
    parser.add_argument("--alert-threshold", type=float, default=0.02,
                        help="Margin % below which to fire alert (default: 2%%)")
    parser.add_argument("--out", default=f"data/rate_spread_{TODAY.strftime('%Y-%m-%d')}.csv")
    args = parser.parse_args()

    log.info("=== Rate Spread Monitor Pipeline Starting ===")
    wholesale = load_wholesale_rates(args.rates)
    customer_rates = load_customer_sell_rates(args.customers)
    spread_df = compute_spread(wholesale, customer_rates)
    evaluate_alerts(spread_df, args.alert_threshold)
    save_spread_report(spread_df, args.out)
    log.info("=== Pipeline Complete ✦ ===")


if __name__ == "__main__":
    main()
