"""
data.py — yfinance data fetching with caching and EU ticker support.
"""

import yfinance as yf
import pandas as pd
import streamlit as st

INTERVALS = {
    "1m":  "1 Minute",
    "5m":  "5 Minutes",
    "15m": "15 Minutes",
    "30m": "30 Minutes",
    "1h":  "1 Hour",
    "4h":  "4 Hours",
    "1d":  "1 Day",
    "1wk": "1 Week",
}

PERIODS = {
    "1d":   "1 Day",
    "5d":   "5 Days",
    "1mo":  "1 Month",
    "3mo":  "3 Months",
    "6mo":  "6 Months",
    "1y":   "1 Year",
    "2y":   "2 Years",
    "5y":   "5 Years",
}

EU_SUFFIX_GUIDE = {
    ".L":  "London Stock Exchange (UK)",
    ".DE": "XETRA / Frankfurt (Germany)",
    ".AS": "Euronext Amsterdam (Netherlands)",
    ".PA": "Euronext Paris (France)",
    ".MI": "Borsa Italiana Milan (Italy)",
    ".MC": "Bolsa de Madrid (Spain)",
    ".BR": "Euronext Brussels (Belgium)",
    ".SW": "SIX Swiss Exchange (Switzerland)",
    ".VI": "Vienna Stock Exchange (Austria)",
    ".ST": "Nasdaq Stockholm (Sweden)",
    ".CO": "Nasdaq Copenhagen (Denmark)",
    ".HE": "Nasdaq Helsinki (Finland)",
    ".OL": "Oslo Børs (Norway)",
}


@st.cache_data(ttl=60, show_spinner=False)
def fetch_ohlcv(ticker: str, period: str = "3mo", interval: str = "1d") -> pd.DataFrame:
    """
    Download OHLCV data for a ticker.  Returns a clean DataFrame with columns:
    Open, High, Low, Close, Volume.  Returns empty DataFrame on failure.
    """
    ticker = ticker.strip().upper()
    try:
        df = yf.download(
            ticker,
            period=period,
            interval=interval,
            progress=False,
            auto_adjust=True,
            threads=False,
        )
        if df.empty:
            return pd.DataFrame()

        # Flatten MultiIndex columns produced by yfinance ≥ 0.2
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df = df[["Open", "High", "Low", "Close", "Volume"]].copy()
        df.dropna(subset=["Close"], inplace=True)
        df.index = pd.to_datetime(df.index)
        return df

    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=60, show_spinner=False)
def fetch_current_price(ticker: str) -> dict:
    """
    Returns a dict with keys: price, change, change_pct, name.
    """
    ticker = ticker.strip().upper()
    try:
        t = yf.Ticker(ticker)
        info = t.fast_info
        price = getattr(info, "last_price", None)
        prev_close = getattr(info, "previous_close", None)
        if price is None or prev_close is None:
            hist = fetch_ohlcv(ticker, period="5d", interval="1d")
            if hist.empty:
                return {"price": None, "change": None, "change_pct": None, "name": ticker}
            price = float(hist["Close"].iloc[-1])
            prev_close = float(hist["Close"].iloc[-2]) if len(hist) > 1 else price
        change = price - prev_close
        change_pct = (change / prev_close) * 100 if prev_close else 0
        name = getattr(info, "long_name", ticker)
        return {
            "price": round(price, 4),
            "change": round(change, 4),
            "change_pct": round(change_pct, 2),
            "name": name,
        }
    except Exception:
        return {"price": None, "change": None, "change_pct": None, "name": ticker}


def validate_ticker(ticker: str) -> bool:
    """Quick validation — returns True if at least 2 bars are returned."""
    df = fetch_ohlcv(ticker, period="5d", interval="1d")
    return not df.empty and len(df) >= 2
