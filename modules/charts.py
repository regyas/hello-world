"""
charts.py — Plotly chart builders for all tabs.
All charts use the dark trading terminal colour scheme.
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

# ─── Palette ────────────────────────────────────────────────────────────────
BG       = "#0a0e17"
GRID     = "#1a2035"
TEXT     = "#e2e8f0"
BULLISH  = "#22c55e"
BEARISH  = "#ef4444"
PURPLE   = "#818cf8"
CYAN     = "#38bdf8"
ORANGE   = "#fb923c"
YELLOW   = "#facc15"
MUTED    = "#64748b"

LAYOUT_BASE = dict(
    paper_bgcolor=BG,
    plot_bgcolor=BG,
    font=dict(color=TEXT, family="Space Mono, monospace"),
    margin=dict(l=10, r=10, t=40, b=10),
    legend=dict(
        bgcolor="rgba(10,14,23,0.8)",
        bordercolor=GRID,
        borderwidth=1,
        font=dict(size=11),
    ),
    xaxis=dict(
        gridcolor=GRID,
        showgrid=True,
        zeroline=False,
        tickfont=dict(size=10),
    ),
    yaxis=dict(
        gridcolor=GRID,
        showgrid=True,
        zeroline=False,
        tickfont=dict(size=10),
        side="right",
    ),
)


def _apply_base(fig: go.Figure, title: str = "") -> go.Figure:
    fig.update_layout(**LAYOUT_BASE, title=dict(text=title, font=dict(size=14, color=CYAN)))
    return fig


# ─── Main Dashboard Candlestick Chart ───────────────────────────────────────

def candlestick_chart(
    df: pd.DataFrame,
    ticker: str,
    show_rsi: bool = True,
    show_macd: bool = True,
    show_bb: bool = True,
    show_ema: bool = True,
) -> go.Figure:
    """
    Multi-panel chart: Candlestick + Volume | RSI | MACD
    Bollinger Bands and EMAs are overlaid on the candle panel.
    """
    # Decide subplot rows
    subplot_rows = 1          # candle + volume always
    row_heights = [0.55]
    specs = [[{"secondary_y": True}]]

    if show_rsi:
        subplot_rows += 1
        row_heights.append(0.22)
        specs.append([{"secondary_y": False}])
    if show_macd:
        subplot_rows += 1
        row_heights.append(0.23)
        specs.append([{"secondary_y": False}])

    fig = make_subplots(
        rows=subplot_rows,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=row_heights,
        specs=specs,
    )

    # ── Candlesticks ──
    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            name=ticker,
            increasing_line_color=BULLISH,
            decreasing_line_color=BEARISH,
            increasing_fillcolor=BULLISH,
            decreasing_fillcolor=BEARISH,
            line=dict(width=1),
        ),
        row=1, col=1,
    )

    # ── Volume bars ──
    colors = [BULLISH if c >= o else BEARISH
              for c, o in zip(df["Close"], df["Open"])]
    fig.add_trace(
        go.Bar(
            x=df.index,
            y=df["Volume"],
            name="Volume",
            marker_color=colors,
            opacity=0.4,
            showlegend=False,
        ),
        row=1, col=1, secondary_y=True,
    )

    # ── Bollinger Bands ──
    if show_bb and "BB_Upper" in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df.index, y=df["BB_Upper"],
                name="BB Upper", line=dict(color=PURPLE, width=1, dash="dot"),
                showlegend=True,
            ),
            row=1, col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=df.index, y=df["BB_Middle"],
                name="BB Mid", line=dict(color=PURPLE, width=1),
                showlegend=True,
            ),
            row=1, col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=df.index, y=df["BB_Lower"],
                name="BB Lower", line=dict(color=PURPLE, width=1, dash="dot"),
                fill="tonexty",
                fillcolor="rgba(129,140,248,0.06)",
                showlegend=True,
            ),
            row=1, col=1,
        )

    # ── EMA lines ──
    if show_ema:
        if "EMA_20" in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df.index, y=df["EMA_20"],
                    name="EMA 20", line=dict(color=CYAN, width=1.5),
                ),
                row=1, col=1,
            )
        if "EMA_50" in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df.index, y=df["EMA_50"],
                    name="EMA 50", line=dict(color=ORANGE, width=1.5),
                ),
                row=1, col=1,
            )

    # ── RSI panel ──
    current_row = 2
    if show_rsi and "RSI" in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df.index, y=df["RSI"],
                name="RSI", line=dict(color=YELLOW, width=1.5),
            ),
            row=current_row, col=1,
        )
        fig.add_hline(y=70, line_dash="dot", line_color=BEARISH, line_width=1,
                      row=current_row, col=1)
        fig.add_hline(y=30, line_dash="dot", line_color=BULLISH, line_width=1,
                      row=current_row, col=1)
        fig.add_hrect(y0=30, y1=70, fillcolor="rgba(255,255,255,0.02)",
                      line_width=0, row=current_row, col=1)
        fig.update_yaxes(
            title_text="RSI", range=[0, 100],
            row=current_row, col=1,
            gridcolor=GRID, tickfont=dict(size=9), side="right",
        )
        current_row += 1

    # ── MACD panel ──
    if show_macd and "MACD" in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df.index, y=df["MACD"],
                name="MACD", line=dict(color=CYAN, width=1.5),
            ),
            row=current_row, col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=df.index, y=df["MACD_Signal"],
                name="Signal", line=dict(color=ORANGE, width=1.5),
            ),
            row=current_row, col=1,
        )
        hist_colors = [BULLISH if v >= 0 else BEARISH
                       for v in df["MACD_Hist"].fillna(0)]
        fig.add_trace(
            go.Bar(
                x=df.index, y=df["MACD_Hist"],
                name="Histogram",
                marker_color=hist_colors,
                opacity=0.7,
            ),
            row=current_row, col=1,
        )
        fig.add_hline(y=0, line_color=MUTED, line_width=1,
                      row=current_row, col=1)
        fig.update_yaxes(
            title_text="MACD",
            row=current_row, col=1,
            gridcolor=GRID, tickfont=dict(size=9), side="right",
        )

    # ── Axis styling ──
    fig.update_xaxes(
        gridcolor=GRID, showgrid=True, zeroline=False,
        rangeslider_visible=False, tickfont=dict(size=9),
    )
    fig.update_yaxes(
        gridcolor=GRID, showgrid=True, zeroline=False,
    )
    fig.update_yaxes(
        title_text="Price", row=1, col=1, secondary_y=False,
        tickfont=dict(size=9), side="right",
    )
    fig.update_yaxes(
        title_text="Volume", row=1, col=1, secondary_y=True,
        showgrid=False, tickfont=dict(size=9),
    )

    fig.update_layout(
        paper_bgcolor=BG,
        plot_bgcolor=BG,
        font=dict(color=TEXT, family="Space Mono, monospace"),
        margin=dict(l=10, r=60, t=40, b=10),
        title=dict(text=f"{ticker} — Trading Chart", font=dict(size=14, color=CYAN)),
        legend=dict(bgcolor="rgba(10,14,23,0.85)", bordercolor=GRID,
                    borderwidth=1, font=dict(size=10), orientation="h",
                    yanchor="bottom", y=1.01, xanchor="right", x=1),
        hovermode="x unified",
        height=620 + (120 if show_rsi else 0) + (120 if show_macd else 0),
    )

    return fig


# ─── Backtest Chart ──────────────────────────────────────────────────────────

def backtest_chart(df: pd.DataFrame, trades: pd.DataFrame, ticker: str, strategy: str) -> go.Figure:
    """Candlestick with buy/sell markers for backtest results."""
    fig = go.Figure()

    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df["Open"], high=df["High"],
            low=df["Low"], close=df["Close"],
            name=ticker,
            increasing_line_color=BULLISH,
            decreasing_line_color=BEARISH,
            increasing_fillcolor=BULLISH,
            decreasing_fillcolor=BEARISH,
            line=dict(width=1),
        )
    )

    if not trades.empty:
        buys = trades[trades["type"] == "buy"]
        sells = trades[trades["type"] == "sell"]

        if not buys.empty:
            fig.add_trace(go.Scatter(
                x=buys["date"], y=buys["price"],
                mode="markers",
                marker=dict(symbol="triangle-up", size=12, color=BULLISH, line=dict(width=1, color="white")),
                name="Buy",
            ))
        if not sells.empty:
            fig.add_trace(go.Scatter(
                x=sells["date"], y=sells["price"],
                mode="markers",
                marker=dict(symbol="triangle-down", size=12, color=BEARISH, line=dict(width=1, color="white")),
                name="Sell",
            ))

    fig.update_layout(
        paper_bgcolor=BG, plot_bgcolor=BG,
        font=dict(color=TEXT, family="Space Mono, monospace"),
        margin=dict(l=10, r=60, t=40, b=10),
        title=dict(text=f"{ticker} — {strategy} Backtest", font=dict(size=14, color=CYAN)),
        legend=dict(bgcolor="rgba(10,14,23,0.85)", bordercolor=GRID,
                    borderwidth=1, font=dict(size=10)),
        xaxis=dict(gridcolor=GRID, rangeslider_visible=False),
        yaxis=dict(gridcolor=GRID, side="right"),
        hovermode="x unified",
        height=500,
    )
    return fig


def equity_curve_chart(equity: pd.Series, bah: pd.Series, ticker: str) -> go.Figure:
    """Equity curve vs buy-and-hold comparison."""
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=equity.index, y=equity.values,
        name="Strategy", line=dict(color=CYAN, width=2),
    ))
    fig.add_trace(go.Scatter(
        x=bah.index, y=bah.values,
        name="Buy & Hold", line=dict(color=MUTED, width=1.5, dash="dot"),
    ))

    fig.update_layout(
        paper_bgcolor=BG, plot_bgcolor=BG,
        font=dict(color=TEXT, family="Space Mono, monospace"),
        margin=dict(l=10, r=10, t=40, b=10),
        title=dict(text=f"{ticker} — Equity Curve", font=dict(size=14, color=CYAN)),
        legend=dict(bgcolor="rgba(10,14,23,0.85)", bordercolor=GRID, borderwidth=1),
        xaxis=dict(gridcolor=GRID),
        yaxis=dict(gridcolor=GRID, tickformat=".1%", side="right"),
        hovermode="x unified",
        height=280,
    )
    return fig
