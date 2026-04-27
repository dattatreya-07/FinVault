"""
analytics/indicators.py — RSI, MACD, Bollinger Bands, EMA + Candlestick chart
"""
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
import database as db

DARK_BG = "#1a1a2e"
DARK_FG = "#e0e0e0"
ACCENT  = "#00d4ff"
GREEN   = "#00e676"
RED     = "#ff5252"

def _dark(fig):
    fig.patch.set_facecolor(DARK_BG)

def _dark_ax(ax):
    ax.set_facecolor("#16213e")
    ax.tick_params(colors=DARK_FG, labelsize=7)
    for spine in ax.spines.values():
        spine.set_edgecolor("#2a2a4a")
    ax.xaxis.label.set_color(DARK_FG)
    ax.yaxis.label.set_color(DARK_FG)
    ax.title.set_color(ACCENT)

# ── OHLC Simulation ───────────────────────────────────────────────────────────
def simulate_ohlc(seed_price=100.0, n=60):
    np.random.seed(42)
    prices = [seed_price]
    for _ in range(n - 1):
        prices.append(prices[-1] * (1 + np.random.normal(0, 0.015)))

    data = []
    for i, close in enumerate(prices):
        open_p = prices[i-1] if i > 0 else close * (1 + np.random.uniform(-0.005, 0.005))
        high   = max(open_p, close) * (1 + abs(np.random.normal(0, 0.008)))
        low    = min(open_p, close) * (1 - abs(np.random.normal(0, 0.008)))
        vol    = int(np.random.uniform(100000, 500000))
        data.append({"open": open_p, "high": high, "low": low, "close": close, "volume": vol})
    return data

# ── Moving Average ────────────────────────────────────────────────────────────
def ema(closes: list, period: int) -> np.ndarray:
    arr = np.array(closes, dtype=float)
    k   = 2 / (period + 1)
    result = np.full_like(arr, np.nan)
    result[period - 1] = arr[:period].mean()
    for i in range(period, len(arr)):
        result[i] = arr[i] * k + result[i-1] * (1 - k)
    return result

def sma(closes: list, period: int) -> np.ndarray:
    arr    = np.array(closes, dtype=float)
    result = np.full_like(arr, np.nan)
    for i in range(period - 1, len(arr)):
        result[i] = arr[i - period + 1 : i + 1].mean()
    return result

# ── RSI ───────────────────────────────────────────────────────────────────────
def calc_rsi(closes: list, period: int = 14) -> np.ndarray:
    arr    = np.array(closes, dtype=float)
    delta  = np.diff(arr)
    gain   = np.where(delta > 0, delta, 0.0)
    loss   = np.where(delta < 0, -delta, 0.0)
    avg_g  = np.full(len(arr), np.nan)
    avg_l  = np.full(len(arr), np.nan)
    avg_g[period] = gain[:period].mean()
    avg_l[period] = loss[:period].mean()
    for i in range(period + 1, len(arr)):
        avg_g[i] = (avg_g[i-1] * (period-1) + gain[i-1]) / period
        avg_l[i] = (avg_l[i-1] * (period-1) + loss[i-1]) / period
    rs  = np.where(avg_l == 0, 100, avg_g / avg_l)
    rsi = 100 - 100 / (1 + rs)
    rsi[:period] = np.nan
    return rsi

# ── MACD ──────────────────────────────────────────────────────────────────────
def calc_macd(closes: list, fast=12, slow=26, signal=9):
    ema_fast   = ema(closes, fast)
    ema_slow   = ema(closes, slow)
    macd_line  = ema_fast - ema_slow
    valid      = ~np.isnan(macd_line)
    signal_arr = np.full_like(macd_line, np.nan)
    sig_vals   = ema(macd_line[valid].tolist(), signal)
    signal_arr[valid] = sig_vals
    histogram  = macd_line - signal_arr
    return macd_line, signal_arr, histogram

# ── Bollinger Bands ───────────────────────────────────────────────────────────
def calc_bollinger(closes: list, period=20, std_dev=2):
    ma     = sma(closes, period)
    arr    = np.array(closes, dtype=float)
    std    = np.full_like(arr, np.nan)
    for i in range(period - 1, len(arr)):
        std[i] = arr[i - period + 1 : i + 1].std()
    upper = ma + std_dev * std
    lower = ma - std_dev * std
    return ma, upper, lower

# ── Full Technical Chart ──────────────────────────────────────────────────────
def render_technical_chart(parent_frame, stock_name="Stock", data=None):
    if data is None:
        data = simulate_ohlc(seed_price=2850, n=60)

    closes  = [d["close"]  for d in data]
    highs   = [d["high"]   for d in data]
    lows    = [d["low"]    for d in data]
    opens   = [d["open"]   for d in data]
    volumes = [d["volume"] for d in data]
    x       = list(range(len(data)))

    fig, axes = plt.subplots(4, 1, figsize=(8, 10),
                              gridspec_kw={"height_ratios": [3,1,1,1]},
                              tight_layout=True)
    _dark(fig)

    # ── Candlestick ──
    ax1 = axes[0]
    _dark_ax(ax1)
    for i, d in enumerate(data):
        color = GREEN if d["close"] >= d["open"] else RED
        ax1.plot([i, i], [d["low"], d["high"]], color=color, linewidth=0.8)
        body_h = abs(d["close"] - d["open"])
        body_y = min(d["close"], d["open"])
        ax1.add_patch(Rectangle((i - 0.3, body_y), 0.6, max(body_h, 0.01), color=color))

    # EMAs
    e9  = ema(closes, 9)
    e20 = ema(closes, 20)
    e50 = ema(closes, 50)
    ax1.plot(x, e9,  color=ACCENT,   linewidth=1.0, label="EMA 9")
    ax1.plot(x, e20, color="#ffeb3b", linewidth=1.0, label="EMA 20")
    ax1.plot(x, e50, color=RED,       linewidth=1.0, label="EMA 50", linestyle="--")

    # Bollinger
    bb_mid, bb_up, bb_lo = calc_bollinger(closes)
    ax1.plot(x, bb_up, color="#7e57c2", linewidth=0.7, linestyle="--", label="BB Upper")
    ax1.plot(x, bb_lo, color="#7e57c2", linewidth=0.7, linestyle="--", label="BB Lower")
    ax1.fill_between(x, bb_up, bb_lo, alpha=0.05, color="#7e57c2")

    ax1.set_title(f"{stock_name} — Technical Analysis", fontsize=12, fontweight="bold")
    ax1.legend(loc="upper left", facecolor="#16213e", labelcolor=DARK_FG, fontsize=7, ncol=3)
    ax1.set_ylabel("Price (₹)", color=DARK_FG)

    # ── Volume ──
    ax2 = axes[1]
    _dark_ax(ax2)
    vol_colors = [GREEN if data[i]["close"] >= data[i]["open"] else RED for i in range(len(data))]
    ax2.bar(x, volumes, color=vol_colors, alpha=0.7, width=0.8)
    ax2.set_ylabel("Volume", color=DARK_FG, fontsize=8)
    ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v/1e6:.1f}M"))

    # ── RSI ──
    ax3 = axes[2]
    _dark_ax(ax3)
    rsi_vals = calc_rsi(closes)
    ax3.plot(x, rsi_vals, color=ACCENT, linewidth=1.2)
    ax3.axhline(70, color=RED,   linewidth=0.7, linestyle="--", alpha=0.7)
    ax3.axhline(30, color=GREEN, linewidth=0.7, linestyle="--", alpha=0.7)
    ax3.fill_between(x, rsi_vals, 70, where=[v is not None and v > 70 for v in rsi_vals],
                     alpha=0.2, color=RED)
    ax3.fill_between(x, rsi_vals, 30, where=[v is not None and v < 30 for v in rsi_vals],
                     alpha=0.2, color=GREEN)
    ax3.set_ylim(0, 100)
    ax3.set_ylabel("RSI", color=DARK_FG, fontsize=8)
    ax3.text(len(x)+0.5, 70, "OB", color=RED,   fontsize=6, va="center")
    ax3.text(len(x)+0.5, 30, "OS", color=GREEN, fontsize=6, va="center")

    # ── MACD ──
    ax4 = axes[3]
    _dark_ax(ax4)
    macd_line, signal_arr, histogram = calc_macd(closes)
    ax4.plot(x, macd_line,  color=ACCENT,  linewidth=1.2, label="MACD")
    ax4.plot(x, signal_arr, color=ORANGE  if False else "#ff9800", linewidth=1.0, label="Signal")
    hist_colors = [GREEN if h >= 0 else RED for h in np.nan_to_num(histogram)]
    ax4.bar(x, histogram, color=hist_colors, alpha=0.6, width=0.8)
    ax4.axhline(0, color=DARK_FG, linewidth=0.4, linestyle="--")
    ax4.set_ylabel("MACD", color=DARK_FG, fontsize=8)
    ax4.legend(loc="upper left", facecolor="#16213e", labelcolor=DARK_FG, fontsize=7)

    canvas = FigureCanvasTkAgg(fig, master=parent_frame)
    canvas.draw()
    return canvas.get_tk_widget()
