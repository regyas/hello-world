"""
signals.py — Signal interpretation logic for each indicator.
Returns structured verdict dicts used by the UI.
"""

import pandas as pd
import numpy as np


# ─── Verdict constants ───────────────────────────────────────────────────────
BULLISH = "Bullish"
BEARISH = "Bearish"
NEUTRAL = "Neutral"


def _latest(series: pd.Series):
    return series.dropna().iloc[-1] if not series.dropna().empty else None


# ─── Per-indicator signal functions ─────────────────────────────────────────

def rsi_signal(df: pd.DataFrame) -> dict:
    """RSI signal with value and interpretation."""
    rsi = _latest(df.get("RSI", pd.Series(dtype=float)))
    if rsi is None:
        return {"indicator": "RSI", "value": None, "verdict": NEUTRAL, "detail": "Insufficient data"}

    if rsi < 30:
        verdict = BULLISH
        detail = f"RSI {rsi:.1f} — Oversold (< 30), potential reversal up"
    elif rsi > 70:
        verdict = BEARISH
        detail = f"RSI {rsi:.1f} — Overbought (> 70), potential reversal down"
    elif rsi < 45:
        verdict = BEARISH
        detail = f"RSI {rsi:.1f} — Weak momentum (< 45)"
    elif rsi > 55:
        verdict = BULLISH
        detail = f"RSI {rsi:.1f} — Strong momentum (> 55)"
    else:
        verdict = NEUTRAL
        detail = f"RSI {rsi:.1f} — Neutral zone (45–55)"

    return {"indicator": "RSI", "value": round(rsi, 2), "verdict": verdict, "detail": detail}


def macd_signal(df: pd.DataFrame) -> dict:
    """MACD crossover and histogram trend."""
    macd = df.get("MACD", pd.Series(dtype=float))
    signal = df.get("MACD_Signal", pd.Series(dtype=float))
    hist = df.get("MACD_Hist", pd.Series(dtype=float))

    macd_now = _latest(macd)
    sig_now = _latest(signal)
    hist_now = _latest(hist)

    if macd_now is None or sig_now is None:
        return {"indicator": "MACD", "value": None, "verdict": NEUTRAL, "detail": "Insufficient data"}

    hist_prev = hist.dropna().iloc[-2] if len(hist.dropna()) > 1 else hist_now

    if macd_now > sig_now and hist_now > 0:
        if hist_now > hist_prev:
            verdict = BULLISH
            detail = f"MACD {macd_now:.4f} above signal, histogram rising — Strong bullish"
        else:
            verdict = BULLISH
            detail = f"MACD {macd_now:.4f} above signal — Bullish crossover"
    elif macd_now < sig_now and hist_now < 0:
        if hist_now < hist_prev:
            verdict = BEARISH
            detail = f"MACD {macd_now:.4f} below signal, histogram falling — Strong bearish"
        else:
            verdict = BEARISH
            detail = f"MACD {macd_now:.4f} below signal — Bearish crossover"
    else:
        verdict = NEUTRAL
        detail = f"MACD near signal line — No clear direction"

    return {
        "indicator": "MACD",
        "value": round(macd_now, 4),
        "verdict": verdict,
        "detail": detail,
        "direction": "bullish" if macd_now > sig_now else "bearish",
    }


def bollinger_signal(df: pd.DataFrame) -> dict:
    """Bollinger Band position signal."""
    close = _latest(df.get("Close", pd.Series(dtype=float)))
    upper = _latest(df.get("BB_Upper", pd.Series(dtype=float)))
    lower = _latest(df.get("BB_Lower", pd.Series(dtype=float)))
    pct_b = _latest(df.get("BB_PctB", pd.Series(dtype=float)))

    if close is None or upper is None or lower is None:
        return {"indicator": "Bollinger Bands", "value": None, "verdict": NEUTRAL, "detail": "Insufficient data"}

    if pct_b is None:
        pct_b = (close - lower) / (upper - lower) if upper != lower else 0.5

    if close <= lower:
        verdict = BULLISH
        detail = f"Price at/below lower band (%B={pct_b:.2f}) — Oversold, bounce likely"
        position = "Below Lower Band"
    elif close >= upper:
        verdict = BEARISH
        detail = f"Price at/above upper band (%B={pct_b:.2f}) — Overbought, pullback likely"
        position = "Above Upper Band"
    elif pct_b > 0.6:
        verdict = BULLISH
        detail = f"Price in upper half of bands (%B={pct_b:.2f}) — Bullish momentum"
        position = "Upper Half"
    elif pct_b < 0.4:
        verdict = BEARISH
        detail = f"Price in lower half of bands (%B={pct_b:.2f}) — Bearish pressure"
        position = "Lower Half"
    else:
        verdict = NEUTRAL
        detail = f"Price near midband (%B={pct_b:.2f}) — No strong signal"
        position = "Middle"

    return {
        "indicator": "Bollinger Bands",
        "value": round(pct_b, 3),
        "verdict": verdict,
        "detail": detail,
        "position": position,
    }


def ema_signal(df: pd.DataFrame) -> dict:
    """EMA 20/50 crossover and price position signal."""
    close = _latest(df.get("Close", pd.Series(dtype=float)))
    ema20 = _latest(df.get("EMA_20", pd.Series(dtype=float)))
    ema50 = _latest(df.get("EMA_50", pd.Series(dtype=float)))

    if close is None or ema20 is None or ema50 is None:
        return {"indicator": "EMA 20/50", "value": None, "verdict": NEUTRAL, "detail": "Insufficient data"}

    ema20_prev = df["EMA_20"].dropna().iloc[-2] if len(df["EMA_20"].dropna()) > 1 else ema20
    ema50_prev = df["EMA_50"].dropna().iloc[-2] if len(df["EMA_50"].dropna()) > 1 else ema50

    golden_cross = ema20 > ema50 and ema20_prev <= ema50_prev
    death_cross = ema20 < ema50 and ema20_prev >= ema50_prev

    if golden_cross:
        verdict = BULLISH
        detail = f"Golden Cross: EMA20 ({ema20:.2f}) crossed above EMA50 ({ema50:.2f})"
        cross = "Golden Cross"
    elif death_cross:
        verdict = BEARISH
        detail = f"Death Cross: EMA20 ({ema20:.2f}) crossed below EMA50 ({ema50:.2f})"
        cross = "Death Cross"
    elif ema20 > ema50 and close > ema20:
        verdict = BULLISH
        detail = f"Price ({close:.2f}) above EMA20 ({ema20:.2f}) > EMA50 ({ema50:.2f}) — Bullish trend"
        cross = "EMA20 > EMA50"
    elif ema20 < ema50 and close < ema20:
        verdict = BEARISH
        detail = f"Price ({close:.2f}) below EMA20 ({ema20:.2f}) < EMA50 ({ema50:.2f}) — Bearish trend"
        cross = "EMA20 < EMA50"
    elif ema20 > ema50:
        verdict = BULLISH
        detail = f"EMA20 ({ema20:.2f}) above EMA50 ({ema50:.2f}) — Moderate bullish"
        cross = "EMA20 > EMA50"
    else:
        verdict = BEARISH
        detail = f"EMA20 ({ema20:.2f}) below EMA50 ({ema50:.2f}) — Moderate bearish"
        cross = "EMA20 < EMA50"

    return {
        "indicator": "EMA 20/50",
        "value": round(ema20, 4),
        "verdict": verdict,
        "detail": detail,
        "cross": cross,
    }


# ─── Overall verdict ─────────────────────────────────────────────────────────

def overall_verdict(signals: list[dict]) -> dict:
    """
    Aggregates per-indicator signals into one overall verdict.
    Returns dict with verdict, score, breakdown.
    """
    scores = []
    for s in signals:
        v = s.get("verdict", NEUTRAL)
        if v == BULLISH:
            scores.append(1)
        elif v == BEARISH:
            scores.append(-1)
        else:
            scores.append(0)

    if not scores:
        return {"verdict": NEUTRAL, "score": 0, "bullish": 0, "bearish": 0, "neutral": 0}

    total = len(scores)
    bull = scores.count(1)
    bear = scores.count(-1)
    neut = scores.count(0)
    net = sum(scores)

    if net > 0 and bull > bear:
        verdict = BULLISH
    elif net < 0 and bear > bull:
        verdict = BEARISH
    else:
        verdict = "Mixed" if bull > 0 and bear > 0 else NEUTRAL

    return {
        "verdict": verdict,
        "score": net,
        "total": total,
        "bullish": bull,
        "bearish": bear,
        "neutral": neut,
    }


# ─── Scanner helpers ─────────────────────────────────────────────────────────

def scanner_row(ticker: str, df: pd.DataFrame, price_info: dict) -> dict:
    """Build a single scanner table row for a ticker."""
    if df.empty:
        return {
            "Ticker": ticker,
            "Price": "—",
            "Change %": "—",
            "RSI": "—",
            "MACD Dir": "—",
            "BB Position": "—",
            "EMA Cross": "—",
            "Signal": NEUTRAL,
        }

    rsi_s = rsi_signal(df)
    macd_s = macd_signal(df)
    bb_s = bollinger_signal(df)
    ema_s = ema_signal(df)
    ov = overall_verdict([rsi_s, macd_s, bb_s, ema_s])

    price = price_info.get("price")
    chg_pct = price_info.get("change_pct")

    return {
        "Ticker": ticker,
        "Price": f"{price:.4f}" if price else "—",
        "Change %": f"{chg_pct:+.2f}%" if chg_pct is not None else "—",
        "RSI": f"{rsi_s['value']:.1f}" if rsi_s["value"] else "—",
        "MACD Dir": macd_s.get("direction", "—").title(),
        "BB Position": bb_s.get("position", "—"),
        "EMA Cross": ema_s.get("cross", "—"),
        "Signal": ov["verdict"],
    }
