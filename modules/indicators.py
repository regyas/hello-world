"""
indicators.py — Pure pandas/numpy technical indicator calculations.
No external TA library required.
"""

import numpy as np
import pandas as pd


# ─────────────────────────────────────────────
# RSI
# ─────────────────────────────────────────────

def calc_rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(com=period - 1, min_periods=period).mean()
    avg_loss = loss.ewm(com=period - 1, min_periods=period).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return rsi.rename("RSI")


# ─────────────────────────────────────────────
# MACD
# ─────────────────────────────────────────────

def calc_macd(
    close: pd.Series,
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
) -> pd.DataFrame:
    ema_fast = close.ewm(span=fast, adjust=False).mean()
    ema_slow = close.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    return pd.DataFrame({
        "MACD": macd_line,
        "Signal": signal_line,
        "Histogram": histogram,
    })


# ─────────────────────────────────────────────
# Bollinger Bands
# ─────────────────────────────────────────────

def calc_bollinger(
    close: pd.Series,
    period: int = 20,
    std_dev: float = 2.0,
) -> pd.DataFrame:
    sma = close.rolling(window=period).mean()
    std = close.rolling(window=period).std()
    upper = sma + std_dev * std
    lower = sma - std_dev * std
    width = (upper - lower) / sma.replace(0, np.nan)
    pct_b = (close - lower) / (upper - lower).replace(0, np.nan)
    return pd.DataFrame({
        "BB_Upper": upper,
        "BB_Middle": sma,
        "BB_Lower": lower,
        "BB_Width": width,
        "BB_PctB": pct_b,
    })


# ─────────────────────────────────────────────
# EMA
# ─────────────────────────────────────────────

def calc_ema(close: pd.Series, period: int) -> pd.Series:
    return close.ewm(span=period, adjust=False).mean().rename(f"EMA_{period}")


# ─────────────────────────────────────────────
# ATR (used internally for backtest risk metrics)
# ─────────────────────────────────────────────

def calc_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    prev_close = close.shift(1)
    tr = pd.concat([
        high - low,
        (high - prev_close).abs(),
        (low - prev_close).abs(),
    ], axis=1).max(axis=1)
    return tr.ewm(com=period - 1, min_periods=period).mean().rename("ATR")


# ─────────────────────────────────────────────
# Composite builder
# ─────────────────────────────────────────────

def add_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adds RSI, MACD, Bollinger Bands, EMA 20/50 columns to the DataFrame.
    Expects columns: Open, High, Low, Close, Volume.
    """
    out = df.copy()
    close = out["Close"]
    high = out["High"]
    low = out["Low"]

    out["RSI"] = calc_rsi(close)

    macd_df = calc_macd(close)
    out["MACD"] = macd_df["MACD"]
    out["MACD_Signal"] = macd_df["Signal"]
    out["MACD_Hist"] = macd_df["Histogram"]

    bb_df = calc_bollinger(close)
    out["BB_Upper"] = bb_df["BB_Upper"]
    out["BB_Middle"] = bb_df["BB_Middle"]
    out["BB_Lower"] = bb_df["BB_Lower"]
    out["BB_PctB"] = bb_df["BB_PctB"]

    out["EMA_20"] = calc_ema(close, 20)
    out["EMA_50"] = calc_ema(close, 50)
    out["ATR"] = calc_atr(high, low, close)

    return out
