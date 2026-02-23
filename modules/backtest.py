"""
backtest.py — Strategy backtesting engine.
Strategies: RSI Mean Reversion, MACD Crossover, EMA Cross.
"""

import pandas as pd
import numpy as np
from modules.indicators import add_all_indicators


# ─── Strategy generators ─────────────────────────────────────────────────────

def _rsi_strategy(df: pd.DataFrame) -> pd.DataFrame:
    """
    RSI Mean Reversion:
      Buy when RSI crosses from below 30 (oversold recovery)
      Sell when RSI crosses from above 70 (overbought exhaustion)
    """
    signals = pd.DataFrame(index=df.index)
    signals["signal"] = 0
    rsi = df["RSI"]

    for i in range(1, len(rsi)):
        if pd.isna(rsi.iloc[i]) or pd.isna(rsi.iloc[i - 1]):
            continue
        if rsi.iloc[i - 1] < 30 and rsi.iloc[i] >= 30:
            signals.iloc[i, signals.columns.get_loc("signal")] = 1   # buy
        elif rsi.iloc[i - 1] > 70 and rsi.iloc[i] <= 70:
            signals.iloc[i, signals.columns.get_loc("signal")] = -1  # sell

    return signals


def _macd_strategy(df: pd.DataFrame) -> pd.DataFrame:
    """
    MACD Crossover:
      Buy when MACD crosses above Signal line
      Sell when MACD crosses below Signal line
    """
    signals = pd.DataFrame(index=df.index)
    signals["signal"] = 0
    macd = df["MACD"]
    sig = df["MACD_Signal"]

    for i in range(1, len(macd)):
        if pd.isna(macd.iloc[i]) or pd.isna(sig.iloc[i]):
            continue
        if macd.iloc[i - 1] <= sig.iloc[i - 1] and macd.iloc[i] > sig.iloc[i]:
            signals.iloc[i, signals.columns.get_loc("signal")] = 1
        elif macd.iloc[i - 1] >= sig.iloc[i - 1] and macd.iloc[i] < sig.iloc[i]:
            signals.iloc[i, signals.columns.get_loc("signal")] = -1

    return signals


def _ema_strategy(df: pd.DataFrame) -> pd.DataFrame:
    """
    EMA Cross:
      Buy when EMA20 crosses above EMA50 (golden cross)
      Sell when EMA20 crosses below EMA50 (death cross)
    """
    signals = pd.DataFrame(index=df.index)
    signals["signal"] = 0
    ema20 = df["EMA_20"]
    ema50 = df["EMA_50"]

    for i in range(1, len(ema20)):
        if pd.isna(ema20.iloc[i]) or pd.isna(ema50.iloc[i]):
            continue
        if ema20.iloc[i - 1] <= ema50.iloc[i - 1] and ema20.iloc[i] > ema50.iloc[i]:
            signals.iloc[i, signals.columns.get_loc("signal")] = 1
        elif ema20.iloc[i - 1] >= ema50.iloc[i - 1] and ema20.iloc[i] < ema50.iloc[i]:
            signals.iloc[i, signals.columns.get_loc("signal")] = -1

    return signals


STRATEGIES = {
    "RSI Mean Reversion": _rsi_strategy,
    "MACD Crossover": _macd_strategy,
    "EMA Cross": _ema_strategy,
}


# ─── Backtest engine ─────────────────────────────────────────────────────────

def run_backtest(df: pd.DataFrame, strategy_name: str) -> dict:
    """
    Run a backtest for the given strategy.
    Returns a dict with:
      - trades: DataFrame of buy/sell events
      - equity: pd.Series of cumulative returns
      - bah: pd.Series of buy-and-hold returns
      - stats: dict with summary statistics
    """
    df = add_all_indicators(df.copy())
    strategy_fn = STRATEGIES.get(strategy_name, _macd_strategy)
    signals = strategy_fn(df)

    close = df["Close"]
    trades = []
    position = 0          # 0 = flat, 1 = long
    entry_price = None
    entry_date = None

    for i in range(len(signals)):
        sig = signals["signal"].iloc[i]
        date = signals.index[i]
        price = close.iloc[i]

        if sig == 1 and position == 0:
            position = 1
            entry_price = price
            entry_date = date
            trades.append({"date": date, "type": "buy", "price": float(price)})

        elif sig == -1 and position == 1:
            position = 0
            pnl = (price - entry_price) / entry_price
            trades.append({
                "date": date,
                "type": "sell",
                "price": float(price),
                "entry_price": float(entry_price),
                "entry_date": entry_date,
                "pnl": float(pnl),
                "win": pnl > 0,
            })
            entry_price = None
            entry_date = None

    # Close open position at last bar
    if position == 1 and entry_price is not None:
        last_price = close.iloc[-1]
        pnl = (last_price - entry_price) / entry_price
        trades.append({
            "date": close.index[-1],
            "type": "sell",
            "price": float(last_price),
            "entry_price": float(entry_price),
            "entry_date": entry_date,
            "pnl": float(pnl),
            "win": pnl > 0,
        })

    trades_df = pd.DataFrame(trades)

    # Equity curve
    equity = _build_equity_curve(signals, close)
    bah = (close / close.iloc[0]) - 1

    # Stats
    completed = [t for t in trades if t.get("pnl") is not None]
    total_trades = len(completed)
    wins = [t for t in completed if t.get("win")]
    losses = [t for t in completed if not t.get("win")]
    win_rate = len(wins) / total_trades if total_trades > 0 else 0

    total_return = float(equity.max()) if not equity.empty else 0.0
    # Use the last non-zero equity value as the final return
    nonzero = equity[equity != 0]
    total_return = float(nonzero.iloc[-1]) if not nonzero.empty else 0.0
    bah_return = float(bah.iloc[-1]) if not bah.empty else 0.0

    avg_win = float(np.mean([t["pnl"] for t in wins])) if wins else 0.0
    avg_loss = float(np.mean([t["pnl"] for t in losses])) if losses else 0.0

    stats = {
        "total_trades": total_trades,
        "wins": len(wins),
        "losses": len(losses),
        "win_rate": win_rate,
        "total_return": total_return,
        "bah_return": bah_return,
        "avg_win": avg_win,
        "avg_loss": avg_loss,
        "alpha": total_return - bah_return,
    }

    return {
        "trades": trades_df,
        "equity": equity,
        "bah": bah,
        "stats": stats,
        "df": df,
    }


def _build_equity_curve(signals: pd.DataFrame, close: pd.Series) -> pd.Series:
    """
    Simulate portfolio value by accumulating daily bar returns while in position.
    Returns cumulative return series (0 = no return, 0.10 = +10%).
    """
    portfolio = 1.0
    position = 0
    values = []

    for i in range(len(signals)):
        sig = signals["signal"].iloc[i]
        price = float(close.iloc[i])
        prev_price = float(close.iloc[i - 1]) if i > 0 else price

        if sig == 1 and position == 0:
            position = 1
        elif sig == -1 and position == 1:
            position = 0

        if position == 1 and i > 0 and prev_price > 0:
            daily_ret = (price / prev_price) - 1
            portfolio *= (1 + daily_ret)

        values.append(portfolio - 1.0)

    return pd.Series(values, index=signals.index)
