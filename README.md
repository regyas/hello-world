# Signal Pro — Professional Trading Signal & Research Terminal

A dark-themed, professional stock trading signal and research app built with Python and Streamlit.

---

## Features

### Tab 1 — Dashboard
- Candlestick chart with overlaid indicators (Bollinger Bands, EMA 20/50)
- Separate RSI and MACD sub-panels
- Per-indicator signal verdicts (Bullish / Bearish / Neutral)
- Overall aggregated verdict banner
- Live price, change %, volume metrics
- EU exchange suffix support

### Tab 2 — Watchlist Scanner
- Multi-ticker batch analysis
- Summary table: Ticker, Price, Change %, RSI, MACD Direction, BB Position, EMA Cross, Signal
- Bullish rows highlighted green, bearish rows highlighted red
- Bullish / Bearish / Neutral count summary

### Tab 3 — Backtest
- Strategies: RSI Mean Reversion, MACD Crossover, EMA Cross
- Buy/sell markers on the price chart
- Equity curve vs Buy-and-Hold comparison
- Stats: Total Trades, Win Rate, Total Return %, Buy & Hold Return, Alpha
- Full trade log

### Tab 4 — Alerts
- Set alerts per ticker: RSI Below/Above, MACD crossover, Price Below/Above, BB Squeeze
- Alerts persist to `alerts.json` between sessions
- "Check Alerts Now" evaluates all alerts against live data
- Clear individual alerts or all at once

---

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/regyas/signal-pro.git
cd signal-pro

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run
streamlit run app.py
```

---

## EU Ticker Reference

| Suffix | Exchange |
|--------|----------|
| `.L`   | London Stock Exchange (UK) |
| `.DE`  | XETRA / Frankfurt (Germany) |
| `.AS`  | Euronext Amsterdam (Netherlands) |
| `.PA`  | Euronext Paris (France) |
| `.MI`  | Borsa Italiana Milan (Italy) |
| `.MC`  | Bolsa de Madrid (Spain) |
| `.BR`  | Euronext Brussels (Belgium) |
| `.SW`  | SIX Swiss Exchange (Switzerland) |
| `.ST`  | Nasdaq Stockholm (Sweden) |
| `.CO`  | Nasdaq Copenhagen (Denmark) |
| `.HE`  | Nasdaq Helsinki (Finland) |
| `.OL`  | Oslo Børs (Norway) |

**Examples:** `BARC.L`, `ADS.DE`, `ASML.AS`, `LVMH.PA`, `ENI.MI`

---

## Project Structure

```
signal-pro/
├── app.py                  # Main Streamlit entry point
├── requirements.txt
├── alerts.json             # Auto-created on first alert
├── README.md
└── modules/
    ├── __init__.py
    ├── data.py             # yfinance data fetching & caching
    ├── indicators.py       # RSI, MACD, Bollinger Bands, EMA (pure pandas/numpy)
    ├── signals.py          # Signal interpretation & scanner row logic
    ├── charts.py           # Plotly chart builders
    ├── alerts.py           # Alert logic & JSON persistence
    └── backtest.py         # Backtesting engine
```

---

## Design

- **Background:** Dark Navy `#0a0e17`
- **Bullish:** Green `#22c55e`
- **Bearish:** Red `#ef4444`
- **Accents:** Purple `#818cf8` / Cyan `#38bdf8`
- **Fonts:** Space Mono (monospace terminal) + Syne (headings)

---

## Requirements

- Python 3.10+
- streamlit ≥ 1.32
- yfinance ≥ 0.2.37
- pandas ≥ 2.1
- numpy ≥ 1.26
- plotly ≥ 5.20

All indicators (RSI, MACD, Bollinger Bands, EMA) are implemented from scratch
using pure pandas/numpy — no additional TA library required.
