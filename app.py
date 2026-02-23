"""
Signal Pro — Professional Stock Trading Signal & Research App
Run:  streamlit run app.py
"""

import streamlit as st
import pandas as pd
import time

# ── Page config (must be first Streamlit call) ───────────────────────────────
st.set_page_config(
    page_title="Signal Pro",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Google Fonts + Custom CSS ─────────────────────────────────────────────────
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>
  /* ── Base ── */
  html, body, [class*="css"] {
    font-family: 'Space Mono', monospace;
    background-color: #0a0e17;
    color: #e2e8f0;
  }
  .stApp { background-color: #0a0e17; }

  /* ── Sidebar ── */
  section[data-testid="stSidebar"] {
    background-color: #0d1220;
    border-right: 1px solid #1e2d45;
  }
  section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }

  /* ── Headings ── */
  h1, h2, h3 { font-family: 'Syne', sans-serif !important; }

  /* ── Tabs ── */
  .stTabs [data-baseweb="tab-list"] {
    background-color: #0d1220;
    border-bottom: 1px solid #1e2d45;
    gap: 4px;
  }
  .stTabs [data-baseweb="tab"] {
    background-color: transparent;
    color: #64748b;
    font-family: 'Space Mono', monospace;
    font-size: 12px;
    padding: 10px 20px;
    border-radius: 4px 4px 0 0;
    border: 1px solid transparent;
  }
  .stTabs [aria-selected="true"] {
    background-color: #131929 !important;
    color: #38bdf8 !important;
    border-color: #1e2d45 !important;
    border-bottom-color: #131929 !important;
  }
  .stTabs [data-baseweb="tab"]:hover { color: #e2e8f0 !important; }

  /* ── Buttons ── */
  .stButton > button {
    background: linear-gradient(135deg, #1e3a5f, #1e2d45);
    color: #38bdf8;
    border: 1px solid #38bdf8;
    border-radius: 4px;
    font-family: 'Space Mono', monospace;
    font-size: 12px;
    padding: 8px 20px;
    transition: all 0.2s;
  }
  .stButton > button:hover {
    background: linear-gradient(135deg, #38bdf8, #818cf8);
    color: #0a0e17;
    border-color: transparent;
  }

  /* ── Metric cards ── */
  [data-testid="metric-container"] {
    background-color: #0d1220;
    border: 1px solid #1e2d45;
    border-radius: 8px;
    padding: 12px;
  }
  [data-testid="metric-container"] label { color: #64748b !important; font-size: 11px; }
  [data-testid="metric-container"] [data-testid="metric-value"] { font-size: 22px; }

  /* ── Input fields ── */
  .stTextInput input, .stSelectbox div[data-baseweb="select"] {
    background-color: #0d1220 !important;
    border-color: #1e2d45 !important;
    color: #e2e8f0 !important;
    font-family: 'Space Mono', monospace;
  }

  /* ── DataFrames ── */
  .stDataFrame, [data-testid="stDataFrame"] { border: 1px solid #1e2d45; border-radius: 8px; }

  /* ── Signal verdict boxes ── */
  .verdict-bullish {
    background: linear-gradient(135deg, rgba(34,197,94,0.15), rgba(34,197,94,0.05));
    border: 1px solid #22c55e;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 4px 0;
  }
  .verdict-bearish {
    background: linear-gradient(135deg, rgba(239,68,68,0.15), rgba(239,68,68,0.05));
    border: 1px solid #ef4444;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 4px 0;
  }
  .verdict-neutral {
    background: linear-gradient(135deg, rgba(100,116,139,0.15), rgba(100,116,139,0.05));
    border: 1px solid #64748b;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 4px 0;
  }
  .verdict-mixed {
    background: linear-gradient(135deg, rgba(129,140,248,0.15), rgba(129,140,248,0.05));
    border: 1px solid #818cf8;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 4px 0;
  }
  .verdict-label {
    font-family: 'Syne', sans-serif;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: 0.05em;
  }
  .verdict-detail { font-size: 11px; color: #94a3b8; margin-top: 4px; }

  /* ── Overall signal banner ── */
  .signal-banner {
    border-radius: 10px;
    padding: 16px 24px;
    text-align: center;
    margin: 16px 0;
  }
  .signal-banner-title {
    font-family: 'Syne', sans-serif;
    font-size: 28px;
    font-weight: 800;
    letter-spacing: 0.08em;
  }
  .signal-banner-sub { font-size: 12px; color: #94a3b8; margin-top: 6px; }

  /* ── EU ticker table ── */
  .eu-table {
    background-color: #0d1220;
    border: 1px solid #1e2d45;
    border-radius: 8px;
    padding: 12px;
    font-size: 11px;
  }
  .eu-table tr { border-bottom: 1px solid #1e2d45; }
  .eu-table td { padding: 4px 12px; }
  .eu-table td:first-child { color: #38bdf8; font-weight: bold; }

  /* ── App header ── */
  .app-header {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 8px 0 16px 0;
    border-bottom: 1px solid #1e2d45;
    margin-bottom: 20px;
  }
  .app-title {
    font-family: 'Syne', sans-serif;
    font-size: 26px;
    font-weight: 800;
    background: linear-gradient(90deg, #38bdf8, #818cf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }
  .app-subtitle { font-size: 11px; color: #64748b; letter-spacing: 0.1em; }

  /* ── Alert cards ── */
  .alert-card {
    background-color: #0d1220;
    border: 1px solid #1e2d45;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 6px 0;
  }
  .alert-triggered { border-color: #22c55e; }

  /* ── Backtest stat box ── */
  .stat-box {
    background-color: #0d1220;
    border: 1px solid #1e2d45;
    border-radius: 8px;
    padding: 16px;
    text-align: center;
  }
  .stat-value { font-family: 'Syne', sans-serif; font-size: 22px; font-weight: 700; }
  .stat-label { font-size: 10px; color: #64748b; letter-spacing: 0.08em; text-transform: uppercase; margin-top: 4px; }

  /* ── Hide Streamlit branding ── */
  #MainMenu, footer, header { visibility: hidden; }
  .stDeployButton { display: none; }
</style>
""", unsafe_allow_html=True)

# ── Module imports ────────────────────────────────────────────────────────────
from modules.data import (
    fetch_ohlcv, fetch_current_price, EU_SUFFIX_GUIDE,
    PERIODS, INTERVALS,
)
from modules.indicators import add_all_indicators
from modules.signals import (
    rsi_signal, macd_signal, bollinger_signal, ema_signal,
    overall_verdict, scanner_row,
)
from modules.charts import candlestick_chart, backtest_chart, equity_curve_chart
from modules.backtest import run_backtest, STRATEGIES
from modules.alerts import (
    load_alerts, save_alerts, add_alert, delete_alert,
    clear_all_alerts, check_all_alerts, reset_triggered,
    CONDITION_TYPES,
)

# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def verdict_html(verdict: str, detail: str, indicator: str = "") -> str:
    css = {
        "Bullish": "verdict-bullish",
        "Bearish": "verdict-bearish",
        "Neutral": "verdict-neutral",
        "Mixed":   "verdict-mixed",
    }.get(verdict, "verdict-neutral")
    icon = {"Bullish": "▲", "Bearish": "▼", "Neutral": "◆", "Mixed": "◇"}.get(verdict, "◆")
    color = {"Bullish": "#22c55e", "Bearish": "#ef4444",
             "Neutral": "#64748b", "Mixed": "#818cf8"}.get(verdict, "#64748b")
    label = f"{indicator} — " if indicator else ""
    return f"""
    <div class="{css}">
      <div class="verdict-label" style="color:{color}">{icon} {label}{verdict.upper()}</div>
      <div class="verdict-detail">{detail}</div>
    </div>
    """


def banner_html(verdict: str, score: int, total: int, bull: int, bear: int) -> str:
    css_map = {
        "Bullish": ("verdict-bullish", "#22c55e", "▲"),
        "Bearish": ("verdict-bearish", "#ef4444", "▼"),
        "Neutral": ("verdict-neutral", "#64748b", "◆"),
        "Mixed":   ("verdict-mixed",   "#818cf8", "◇"),
    }
    css, color, icon = css_map.get(verdict, css_map["Neutral"])
    sub = f"{bull} Bullish  ·  {bear} Bearish  ·  {total - bull - bear} Neutral"
    return f"""
    <div class="signal-banner {css}">
      <div class="signal-banner-title" style="color:{color}">{icon} {verdict.upper()}</div>
      <div class="signal-banner-sub">{sub}</div>
    </div>
    """


def stat_box(label: str, value: str, color: str = "#e2e8f0") -> str:
    return f"""
    <div class="stat-box">
      <div class="stat-value" style="color:{color}">{value}</div>
      <div class="stat-label">{label}</div>
    </div>
    """


# ─────────────────────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 16px 0 20px 0;">
      <div style="font-family:'Syne',sans-serif; font-size:22px; font-weight:800;
                  background:linear-gradient(90deg,#38bdf8,#818cf8);
                  -webkit-background-clip:text; -webkit-text-fill-color:transparent;
                  background-clip:text;">
        📈 Signal Pro
      </div>
      <div style="font-size:10px; color:#64748b; letter-spacing:0.12em; margin-top:4px;">
        TRADING TERMINAL
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### EU Ticker Reference")
    eu_rows = "".join(
        f"<tr><td>{suffix}</td><td>{name}</td></tr>"
        for suffix, name in EU_SUFFIX_GUIDE.items()
    )
    st.markdown(
        f'<table class="eu-table"><tbody>{eu_rows}</tbody></table>',
        unsafe_allow_html=True,
    )

    st.divider()
    st.markdown("""
    <div style="font-size:10px; color:#64748b; line-height:1.8;">
      <b style="color:#38bdf8;">Examples</b><br>
      AAPL · MSFT · TSLA<br>
      NVDA · AMZN · GOOGL<br>
      BARC.L · ADS.DE<br>
      ASML.AS · LVMH.PA<br>
      ENI.MI · SAN.MC<br><br>
      Data via Yahoo Finance<br>
      Indicators: RSI · MACD<br>
      BB · EMA 20/50
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# App header
# ─────────────────────────────────────────────────────────────────────────────

st.markdown("""
<div class="app-header">
  <div>
    <div class="app-title">Signal Pro</div>
    <div class="app-subtitle">PROFESSIONAL TRADING SIGNAL & RESEARCH TERMINAL</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# Tabs
# ─────────────────────────────────────────────────────────────────────────────

tab_dashboard, tab_scanner, tab_backtest, tab_alerts = st.tabs([
    "📊  Dashboard",
    "🔍  Watchlist Scanner",
    "⚡  Backtest",
    "🔔  Alerts",
])


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════

with tab_dashboard:

    # Controls row
    ctrl_col1, ctrl_col2, ctrl_col3, ctrl_col4 = st.columns([2, 2, 2, 2])
    with ctrl_col1:
        ticker = st.text_input("Ticker Symbol", value="AAPL", placeholder="e.g. AAPL, BARC.L",
                               key="dash_ticker").strip().upper()
    with ctrl_col2:
        period = st.selectbox("Time Range", list(PERIODS.keys()),
                              format_func=lambda k: PERIODS[k], index=4, key="dash_period")
    with ctrl_col3:
        interval = st.selectbox("Interval", list(INTERVALS.keys()),
                                format_func=lambda k: INTERVALS[k], index=6, key="dash_interval")
    with ctrl_col4:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        run_btn = st.button("▶  Analyse", key="dash_run", use_container_width=True)

    # Indicator toggles
    tog_col1, tog_col2, tog_col3, tog_col4 = st.columns(4)
    show_rsi  = tog_col1.checkbox("RSI",             value=True, key="tog_rsi")
    show_macd = tog_col2.checkbox("MACD",            value=True, key="tog_macd")
    show_bb   = tog_col3.checkbox("Bollinger Bands", value=True, key="tog_bb")
    show_ema  = tog_col4.checkbox("EMA 20/50",       value=True, key="tog_ema")

    st.divider()

    if ticker:
        with st.spinner(f"Fetching {ticker}..."):
            df_raw = fetch_ohlcv(ticker, period=period, interval=interval)
            price_info = fetch_current_price(ticker)

        if df_raw.empty:
            st.error(
                f"Could not load data for **{ticker}**. "
                "Check the symbol and try again. For EU stocks add the exchange suffix "
                "(e.g. BARC.L, ADS.DE, ASML.AS)."
            )
        else:
            df = add_all_indicators(df_raw)

            # Price summary row
            p_col1, p_col2, p_col3, p_col4, p_col5 = st.columns(5)
            price   = price_info.get("price")
            chg     = price_info.get("change")
            chg_pct = price_info.get("change_pct")

            chg_str     = f"{chg:+.4f}"     if chg is not None     else "—"
            chg_pct_str = f"{chg_pct:+.2f}%" if chg_pct is not None else "—"

            p_col1.metric("Price",    f"{price:.4f}" if price else "—", chg_pct_str)
            p_col2.metric("Change",   chg_str)
            p_col3.metric("Volume",   f"{int(df['Volume'].iloc[-1]):,}" if not df.empty else "—")
            p_col4.metric("High (bar)", f"{df['High'].iloc[-1]:.4f}" if not df.empty else "—")
            p_col5.metric("Low (bar)",  f"{df['Low'].iloc[-1]:.4f}"  if not df.empty else "—")

            st.divider()

            # Chart
            fig = candlestick_chart(
                df, ticker,
                show_rsi=show_rsi,
                show_macd=show_macd,
                show_bb=show_bb,
                show_ema=show_ema,
            )
            st.plotly_chart(fig, use_container_width=True)

            st.divider()

            # Signal verdicts
            st.markdown(
                "<h3 style='font-family:Syne,sans-serif; color:#38bdf8;'>Signal Verdicts</h3>",
                unsafe_allow_html=True,
            )

            active_signals = []
            sig_cols = st.columns(4)

            with sig_cols[0]:
                s = rsi_signal(df)
                active_signals.append(s)
                st.markdown(verdict_html(s["verdict"], s["detail"], "RSI"), unsafe_allow_html=True)

            with sig_cols[1]:
                s = macd_signal(df)
                active_signals.append(s)
                st.markdown(verdict_html(s["verdict"], s["detail"], "MACD"), unsafe_allow_html=True)

            with sig_cols[2]:
                s = bollinger_signal(df)
                active_signals.append(s)
                st.markdown(verdict_html(s["verdict"], s["detail"], "BB"), unsafe_allow_html=True)

            with sig_cols[3]:
                s = ema_signal(df)
                active_signals.append(s)
                st.markdown(verdict_html(s["verdict"], s["detail"], "EMA"), unsafe_allow_html=True)

            # Overall verdict banner
            ov = overall_verdict(active_signals)
            st.markdown(
                banner_html(
                    ov["verdict"], ov["score"], ov["total"],
                    ov["bullish"], ov["bearish"],
                ),
                unsafe_allow_html=True,
            )

            # Data table expander
            with st.expander("Raw OHLCV Data"):
                display_df = df[["Open", "High", "Low", "Close", "Volume",
                                  "RSI", "MACD", "MACD_Signal", "EMA_20", "EMA_50"]].tail(50)
                st.dataframe(
                    display_df.style.format({
                        "Open": "{:.4f}", "High": "{:.4f}", "Low": "{:.4f}",
                        "Close": "{:.4f}", "Volume": "{:,.0f}",
                        "RSI": "{:.2f}", "MACD": "{:.4f}",
                        "MACD_Signal": "{:.4f}",
                        "EMA_20": "{:.4f}", "EMA_50": "{:.4f}",
                    }),
                    use_container_width=True,
                )


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — WATCHLIST SCANNER
# ═══════════════════════════════════════════════════════════════════════════════

with tab_scanner:
    st.markdown(
        "<h3 style='font-family:Syne,sans-serif; color:#38bdf8;'>Watchlist Scanner</h3>",
        unsafe_allow_html=True,
    )

    scan_col1, scan_col2, scan_col3 = st.columns([3, 2, 1])
    with scan_col1:
        watchlist_input = st.text_input(
            "Tickers (comma separated)",
            value="AAPL, MSFT, TSLA, NVDA, AMZN",
            placeholder="AAPL, MSFT, BARC.L, ADS.DE",
            key="scanner_input",
        )
    with scan_col2:
        scan_period = st.selectbox("Period", list(PERIODS.keys()),
                                   format_func=lambda k: PERIODS[k], index=4, key="scan_period")
    with scan_col3:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        scan_btn = st.button("🔍  Scan All", key="scan_run", use_container_width=True)

    if scan_btn and watchlist_input:
        tickers = [t.strip().upper() for t in watchlist_input.split(",") if t.strip()]
        if not tickers:
            st.warning("Enter at least one ticker.")
        else:
            rows = []
            prog = st.progress(0, text="Scanning...")
            for i, t in enumerate(tickers):
                prog.progress((i + 1) / len(tickers), text=f"Scanning {t}…")
                df_s = fetch_ohlcv(t, period=scan_period, interval="1d")
                if not df_s.empty:
                    df_s = add_all_indicators(df_s)
                pi = fetch_current_price(t)
                rows.append(scanner_row(t, df_s, pi))
            prog.empty()

            if rows:
                result_df = pd.DataFrame(rows)

                # Style the table
                def row_style(row):
                    sig = row.get("Signal", "Neutral")
                    if sig == "Bullish":
                        return ["background-color: rgba(34,197,94,0.12)"] * len(row)
                    elif sig == "Bearish":
                        return ["background-color: rgba(239,68,68,0.12)"] * len(row)
                    return [""] * len(row)

                st.dataframe(
                    result_df.style.apply(row_style, axis=1),
                    use_container_width=True,
                    hide_index=True,
                )

                # Summary chips
                bull_count = sum(1 for r in rows if r["Signal"] == "Bullish")
                bear_count = sum(1 for r in rows if r["Signal"] == "Bearish")
                neut_count = len(rows) - bull_count - bear_count

                chip_cols = st.columns(3)
                chip_cols[0].markdown(
                    f"<div style='text-align:center; color:#22c55e; font-size:20px; font-weight:700;'>"
                    f"▲ {bull_count}<br><span style='font-size:11px;color:#64748b;'>BULLISH</span></div>",
                    unsafe_allow_html=True,
                )
                chip_cols[1].markdown(
                    f"<div style='text-align:center; color:#ef4444; font-size:20px; font-weight:700;'>"
                    f"▼ {bear_count}<br><span style='font-size:11px;color:#64748b;'>BEARISH</span></div>",
                    unsafe_allow_html=True,
                )
                chip_cols[2].markdown(
                    f"<div style='text-align:center; color:#64748b; font-size:20px; font-weight:700;'>"
                    f"◆ {neut_count}<br><span style='font-size:11px;color:#64748b;'>NEUTRAL/MIXED</span></div>",
                    unsafe_allow_html=True,
                )
    elif not scan_btn:
        st.info("Enter tickers above and click **Scan All** to see the signal summary table.")


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — BACKTEST
# ═══════════════════════════════════════════════════════════════════════════════

with tab_backtest:
    st.markdown(
        "<h3 style='font-family:Syne,sans-serif; color:#38bdf8;'>Strategy Backtest</h3>",
        unsafe_allow_html=True,
    )

    bt_col1, bt_col2, bt_col3, bt_col4 = st.columns([2, 2, 2, 1])
    with bt_col1:
        bt_ticker = st.text_input("Ticker", value="AAPL", key="bt_ticker").strip().upper()
    with bt_col2:
        bt_strategy = st.selectbox("Strategy", list(STRATEGIES.keys()), key="bt_strategy")
    with bt_col3:
        bt_period = st.selectbox("Period", list(PERIODS.keys()),
                                  format_func=lambda k: PERIODS[k], index=5, key="bt_period")
    with bt_col4:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        bt_btn = st.button("⚡  Run Backtest", key="bt_run", use_container_width=True)

    # Strategy descriptions
    st.markdown("""
    <div style='background:#0d1220; border:1px solid #1e2d45; border-radius:8px;
                padding:12px 16px; font-size:11px; color:#94a3b8; margin-bottom:12px;'>
      <b style='color:#38bdf8;'>RSI Mean Reversion</b> — Buy when RSI recovers above 30 (oversold); sell when RSI falls below 70 (overbought).<br>
      <b style='color:#38bdf8;'>MACD Crossover</b> — Buy when MACD line crosses above Signal line; sell on bearish crossover.<br>
      <b style='color:#38bdf8;'>EMA Cross</b> — Buy on Golden Cross (EMA20 > EMA50); sell on Death Cross (EMA20 < EMA50).
    </div>
    """, unsafe_allow_html=True)

    if bt_btn and bt_ticker:
        with st.spinner(f"Running {bt_strategy} backtest on {bt_ticker}..."):
            df_bt = fetch_ohlcv(bt_ticker, period=bt_period, interval="1d")

        if df_bt.empty:
            st.error(f"No data for **{bt_ticker}**.")
        elif len(df_bt) < 60:
            st.warning(f"Need at least 60 bars. Got {len(df_bt)}. Try a longer period.")
        else:
            result = run_backtest(df_bt, bt_strategy)
            stats  = result["stats"]
            trades = result["trades"]
            equity = result["equity"]
            bah    = result["bah"]
            df_bt_full = result["df"]

            # Summary stats
            st.markdown(
                "<h4 style='font-family:Syne,sans-serif; color:#e2e8f0;'>Results Summary</h4>",
                unsafe_allow_html=True,
            )
            s1, s2, s3, s4, s5 = st.columns(5)

            wr_color   = "#22c55e" if stats["win_rate"] >= 0.5  else "#ef4444"
            ret_color  = "#22c55e" if stats["total_return"] >= 0 else "#ef4444"
            bah_color  = "#22c55e" if stats["bah_return"] >= 0   else "#ef4444"
            alph_color = "#22c55e" if stats["alpha"] >= 0         else "#ef4444"

            s1.markdown(stat_box("Total Trades",   str(stats["total_trades"]),  "#38bdf8"),  unsafe_allow_html=True)
            s2.markdown(stat_box("Win Rate",       f"{stats['win_rate']:.1%}",   wr_color),   unsafe_allow_html=True)
            s3.markdown(stat_box("Strategy Return",f"{stats['total_return']:+.1%}", ret_color), unsafe_allow_html=True)
            s4.markdown(stat_box("Buy & Hold",     f"{stats['bah_return']:+.1%}",  bah_color),  unsafe_allow_html=True)
            s5.markdown(stat_box("Alpha",          f"{stats['alpha']:+.1%}",       alph_color), unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # More stats row
            m1, m2, m3 = st.columns(3)
            m1.markdown(stat_box("Wins", str(stats["wins"]), "#22c55e"), unsafe_allow_html=True)
            m2.markdown(stat_box("Losses", str(stats["losses"]), "#ef4444"), unsafe_allow_html=True)
            m3.markdown(stat_box("Avg Win / Avg Loss",
                                 f"{stats['avg_win']:+.2%} / {stats['avg_loss']:+.2%}",
                                 "#818cf8"),
                        unsafe_allow_html=True)

            st.divider()

            # Backtest chart
            fig_bt = backtest_chart(df_bt_full, trades, bt_ticker, bt_strategy)
            st.plotly_chart(fig_bt, use_container_width=True)

            # Equity curve
            fig_eq = equity_curve_chart(equity, bah, bt_ticker)
            st.plotly_chart(fig_eq, use_container_width=True)

            # Trade log
            if not trades.empty:
                with st.expander("Trade Log"):
                    display_trades = trades.copy()
                    for col in ["price", "entry_price", "pnl"]:
                        if col in display_trades.columns:
                            display_trades[col] = pd.to_numeric(display_trades[col], errors="coerce")
                    st.dataframe(display_trades, use_container_width=True, hide_index=True)
    elif not bt_btn:
        st.info("Select a ticker and strategy above then click **Run Backtest**.")


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — ALERTS
# ═══════════════════════════════════════════════════════════════════════════════

with tab_alerts:
    st.markdown(
        "<h3 style='font-family:Syne,sans-serif; color:#38bdf8;'>Price & Indicator Alerts</h3>",
        unsafe_allow_html=True,
    )

    # ── Add new alert ──
    with st.expander("➕  Add New Alert", expanded=True):
        a_col1, a_col2, a_col3, a_col4 = st.columns([2, 3, 2, 1])
        with a_col1:
            alert_ticker = st.text_input("Ticker", key="alert_ticker", placeholder="e.g. AAPL").strip().upper()
        with a_col2:
            alert_condition = st.selectbox("Condition", CONDITION_TYPES, key="alert_condition")
        with a_col3:
            needs_threshold = any(k in alert_condition for k in ["Below", "Above"])
            alert_threshold = None
            if needs_threshold:
                alert_threshold = st.number_input("Threshold", value=30.0,
                                                  step=0.1, key="alert_threshold")
            else:
                st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
                st.markdown(
                    "<span style='font-size:11px;color:#64748b;'>No threshold needed</span>",
                    unsafe_allow_html=True,
                )
        with a_col4:
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            if st.button("Add Alert", key="add_alert_btn", use_container_width=True):
                if alert_ticker:
                    add_alert(alert_ticker, alert_condition, alert_threshold)
                    st.success(f"Alert added for {alert_ticker} — {alert_condition}")
                    st.rerun()
                else:
                    st.warning("Enter a ticker symbol first.")

    st.divider()

    # ── Check alerts ──
    chk_col1, chk_col2 = st.columns([2, 6])
    with chk_col1:
        check_btn = st.button("🔔  Check Alerts Now", key="check_alerts_btn", use_container_width=True)
    with chk_col2:
        if st.button("🗑  Clear All Alerts", key="clear_alerts_btn"):
            clear_all_alerts()
            st.success("All alerts cleared.")
            st.rerun()

    if check_btn:
        with st.spinner("Checking all alerts against live data..."):
            triggered = check_all_alerts(fetch_ohlcv, fetch_current_price, add_all_indicators)
        if triggered:
            st.success(f"🔔 {len(triggered)} alert(s) triggered!")
            for t in triggered:
                st.markdown(
                    f"""<div class="alert-card alert-triggered">
                    <b style='color:#22c55e;'>🔔 TRIGGERED</b>
                    &nbsp;·&nbsp; <b>{t['ticker']}</b> — {t['condition']}
                    <br><span style='font-size:11px;color:#94a3b8;'>{t.get('triggered_value','')}</span>
                    &nbsp;·&nbsp; <span style='font-size:10px;color:#64748b;'>{t.get('triggered_at','')}</span>
                    </div>""",
                    unsafe_allow_html=True,
                )
        else:
            st.info("No alerts triggered at this time.")

    st.divider()

    # ── Alert list ──
    alerts = load_alerts()
    if not alerts:
        st.markdown(
            "<div style='text-align:center;color:#64748b;padding:40px;'>"
            "No alerts set. Add one above.</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"<div style='font-size:12px;color:#64748b;margin-bottom:8px;'>"
            f"{len(alerts)} alert(s) configured</div>",
            unsafe_allow_html=True,
        )
        for alert in alerts:
            triggered_badge = (
                "<span style='color:#22c55e;font-size:11px;'>● TRIGGERED</span>"
                if alert.get("triggered") else
                "<span style='color:#64748b;font-size:11px;'>○ Watching</span>"
            )
            threshold_str = (
                f" @ {alert['threshold']}" if alert.get("threshold") is not None else ""
            )

            a_row1, a_row2 = st.columns([8, 1])
            with a_row1:
                border_color = "#22c55e" if alert.get("triggered") else "#1e2d45"
                triggered_info = ""
                if alert.get("triggered_value"):
                    triggered_info = (
                        f"<br><span style='font-size:10px;color:#94a3b8;'>"
                        f"{alert['triggered_value']} · {alert.get('triggered_at','')}</span>"
                    )
                st.markdown(
                    f"""<div class="alert-card" style="border-color:{border_color};">
                    {triggered_badge}
                    &nbsp;&nbsp;
                    <b style='color:#e2e8f0;'>{alert['ticker']}</b>
                    <span style='color:#64748b;'> — {alert['condition']}{threshold_str}</span>
                    <span style='font-size:10px;color:#475569;float:right;'>{alert.get('created','')}</span>
                    {triggered_info}
                    </div>""",
                    unsafe_allow_html=True,
                )
            with a_row2:
                if st.button("✕", key=f"del_{alert['id']}", help="Delete alert"):
                    delete_alert(alert["id"])
                    st.rerun()
