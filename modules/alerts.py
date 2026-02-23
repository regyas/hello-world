"""
alerts.py — Alert logic and JSON persistence.
Alerts survive between Streamlit sessions via a local JSON file.
"""

import json
import os
from datetime import datetime
from pathlib import Path
import pandas as pd

ALERTS_FILE = Path("alerts.json")

# Alert condition types
CONDITION_TYPES = [
    "RSI Below",
    "RSI Above",
    "MACD Bullish Crossover",
    "MACD Bearish Crossover",
    "Price Below",
    "Price Above",
    "BB Squeeze (Width < 0.1)",
]


# ─── Persistence ─────────────────────────────────────────────────────────────

def load_alerts() -> list[dict]:
    if ALERTS_FILE.exists():
        try:
            with open(ALERTS_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []


def save_alerts(alerts: list[dict]) -> None:
    with open(ALERTS_FILE, "w") as f:
        json.dump(alerts, f, indent=2, default=str)


def add_alert(ticker: str, condition: str, threshold: float | None = None) -> dict:
    alerts = load_alerts()
    alert = {
        "id": datetime.now().isoformat(),
        "ticker": ticker.strip().upper(),
        "condition": condition,
        "threshold": threshold,
        "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "triggered": False,
        "triggered_at": None,
        "triggered_value": None,
    }
    alerts.append(alert)
    save_alerts(alerts)
    return alert


def delete_alert(alert_id: str) -> None:
    alerts = load_alerts()
    alerts = [a for a in alerts if a["id"] != alert_id]
    save_alerts(alerts)


def clear_all_alerts() -> None:
    save_alerts([])


def reset_triggered(alert_id: str) -> None:
    alerts = load_alerts()
    for a in alerts:
        if a["id"] == alert_id:
            a["triggered"] = False
            a["triggered_at"] = None
            a["triggered_value"] = None
    save_alerts(alerts)


# ─── Alert evaluation ────────────────────────────────────────────────────────

def check_alert(alert: dict, df: pd.DataFrame, price_info: dict) -> tuple[bool, str]:
    """
    Evaluate one alert against current market data.
    Returns (triggered: bool, message: str).
    """
    if df.empty:
        return False, "No data"

    condition = alert["condition"]
    threshold = alert.get("threshold")
    ticker = alert["ticker"]
    price = price_info.get("price")

    def last(col):
        s = df.get(col, pd.Series(dtype=float))
        valid = s.dropna()
        return float(valid.iloc[-1]) if not valid.empty else None

    if condition == "RSI Below":
        rsi = last("RSI")
        if rsi is not None and threshold is not None and rsi < threshold:
            return True, f"{ticker} RSI {rsi:.1f} < {threshold}"

    elif condition == "RSI Above":
        rsi = last("RSI")
        if rsi is not None and threshold is not None and rsi > threshold:
            return True, f"{ticker} RSI {rsi:.1f} > {threshold}"

    elif condition == "MACD Bullish Crossover":
        macd = last("MACD")
        sig = last("MACD_Signal")
        if macd is not None and sig is not None:
            # Check if MACD just crossed above signal
            macd_prev = df["MACD"].dropna()
            sig_prev = df["MACD_Signal"].dropna()
            if len(macd_prev) >= 2 and len(sig_prev) >= 2:
                if macd_prev.iloc[-1] > sig_prev.iloc[-1] and macd_prev.iloc[-2] <= sig_prev.iloc[-2]:
                    return True, f"{ticker} MACD bullish crossover ({macd:.4f} > {sig:.4f})"

    elif condition == "MACD Bearish Crossover":
        macd = last("MACD")
        sig = last("MACD_Signal")
        if macd is not None and sig is not None:
            macd_prev = df["MACD"].dropna()
            sig_prev = df["MACD_Signal"].dropna()
            if len(macd_prev) >= 2 and len(sig_prev) >= 2:
                if macd_prev.iloc[-1] < sig_prev.iloc[-1] and macd_prev.iloc[-2] >= sig_prev.iloc[-2]:
                    return True, f"{ticker} MACD bearish crossover ({macd:.4f} < {sig:.4f})"

    elif condition == "Price Below":
        if price is not None and threshold is not None and price < threshold:
            return True, f"{ticker} price {price:.4f} < {threshold}"

    elif condition == "Price Above":
        if price is not None and threshold is not None and price > threshold:
            return True, f"{ticker} price {price:.4f} > {threshold}"

    elif condition == "BB Squeeze (Width < 0.1)":
        bb_width = last("BB_Width")
        if bb_width is not None and bb_width < 0.1:
            return True, f"{ticker} BB width {bb_width:.3f} — Squeeze detected"

    return False, ""


def check_all_alerts(fetch_fn, fetch_price_fn, add_indicators_fn) -> list[dict]:
    """
    Checks all saved alerts against live data.
    Returns list of dicts describing triggered alerts.
    """
    alerts = load_alerts()
    triggered = []

    for alert in alerts:
        ticker = alert["ticker"]
        try:
            df = fetch_fn(ticker, period="3mo", interval="1d")
            if not df.empty:
                df = add_indicators_fn(df)
            price_info = fetch_price_fn(ticker)
            fired, msg = check_alert(alert, df, price_info)
            if fired:
                alert["triggered"] = True
                alert["triggered_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                alert["triggered_value"] = msg
                triggered.append({**alert, "message": msg})
        except Exception as e:
            pass

    save_alerts(alerts)
    return triggered
