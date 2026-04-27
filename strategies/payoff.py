"""
strategies/payoff.py — Options strategy payoff diagrams
"""
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from options.black_scholes import call_price, put_price

DARK_BG = "#1a1a2e"
DARK_FG = "#e0e0e0"
ACCENT  = "#00d4ff"
GREEN   = "#00e676"
RED     = "#ff5252"
ORANGE  = "#ff9800"

STRATEGIES = {
    "Long Call":        "Buy 1 Call. Profit = unlimited. Loss = premium paid.",
    "Long Put":         "Buy 1 Put. Profit when price falls. Loss = premium paid.",
    "Covered Call":     "Own stock + Sell 1 Call. Caps upside; reduces cost basis.",
    "Protective Put":   "Own stock + Buy 1 Put. Insurance against downside.",
    "Bull Call Spread": "Buy lower-strike call + Sell higher-strike call. Limited profit/loss.",
    "Bear Put Spread":  "Buy higher-strike put + Sell lower-strike put. Bearish limited risk.",
    "Long Straddle":    "Buy 1 Call + Buy 1 Put at same strike. Profit from big moves.",
    "Long Strangle":    "Buy OTM Call + OTM Put. Cheaper than straddle; needs bigger move.",
    "Butterfly":        "Buy 1 ITM Call + Sell 2 ATM Calls + Buy 1 OTM Call. Low cost, limited range.",
    "Iron Condor":      "Sell OTM Call Spread + Sell OTM Put Spread. Profit in range-bound market.",
}

def _payoff(strategy: str, S_range, spot, K, premium_call, premium_put, width=50):
    profits = []
    for S in S_range:
        if strategy == "Long Call":
            p = max(S - K, 0) - premium_call
        elif strategy == "Long Put":
            p = max(K - S, 0) - premium_put
        elif strategy == "Covered Call":
            stock_pl = S - spot
            call_pl  = -(max(S - K, 0) - premium_call)
            p = stock_pl + call_pl
        elif strategy == "Protective Put":
            stock_pl = S - spot
            put_pl   = max(K - S, 0) - premium_put
            p = stock_pl + put_pl
        elif strategy == "Bull Call Spread":
            K2 = K + width
            p  = max(S - K, 0) - premium_call - max(0, S - K2) + premium_call * 0.4
        elif strategy == "Bear Put Spread":
            K2 = K - width
            p  = max(K - S, 0) - premium_put - max(0, K2 - S) + premium_put * 0.4
        elif strategy == "Long Straddle":
            p = max(S - K, 0) + max(K - S, 0) - premium_call - premium_put
        elif strategy == "Long Strangle":
            Kc = K + width * 0.5
            Kp = K - width * 0.5
            p  = max(S - Kc, 0) + max(Kp - S, 0) - premium_call * 0.7 - premium_put * 0.7
        elif strategy == "Butterfly":
            Klo = K - width; Khi = K + width
            p   = (max(S - Klo, 0) - 2*max(S - K, 0) + max(S - Khi, 0)
                   - premium_call * 0.5)
        elif strategy == "Iron Condor":
            Kcp = K + width; Kcs = K + width*0.5
            Kpp = K - width; Kps = K - width*0.5
            short_call = -(max(S - Kcs, 0) - premium_call * 0.3)
            long_call  =  (max(S - Kcp, 0) - premium_call * 0.15)
            short_put  = -(max(Kps - S, 0) - premium_put  * 0.3)
            long_put   =  (max(Kpp - S, 0) - premium_put  * 0.15)
            p = short_call + long_call + short_put + long_put
        else:
            p = 0
        profits.append(p)
    return profits

def render_payoff(parent_frame, strategy: str, spot: float, K: float,
                  T: float, r: float, sigma: float):
    pc = call_price(spot, K, T, r, sigma)
    pp = put_price(spot,  K, T, r, sigma)

    S_range = np.linspace(spot * 0.6, spot * 1.4, 300)
    profits = _payoff(strategy, S_range, spot, K, pc, pp)

    fig = Figure(figsize=(6, 3.8), tight_layout=True)
    ax  = fig.add_subplot(111)
    fig.patch.set_facecolor(DARK_BG)
    ax.set_facecolor("#16213e")
    ax.tick_params(colors=DARK_FG, labelsize=8)
    for spine in ax.spines.values():
        spine.set_edgecolor("#2a2a4a")

    profits_arr = np.array(profits)
    ax.plot(S_range, profits_arr, color=ACCENT, linewidth=2.0)
    ax.fill_between(S_range, profits_arr, 0,
                    where=profits_arr >= 0, alpha=0.2, color=GREEN, label="Profit")
    ax.fill_between(S_range, profits_arr, 0,
                    where=profits_arr < 0,  alpha=0.2, color=RED,   label="Loss")
    ax.axhline(0,  color=DARK_FG, linewidth=0.6, linestyle="--")
    ax.axvline(K,  color=ORANGE,  linewidth=0.8, linestyle=":",   label=f"Strike ₹{K:.0f}")
    ax.axvline(spot, color="#ffeb3b", linewidth=0.8, linestyle=":", label=f"Spot ₹{spot:.0f}")

    ax.set_title(f"{strategy} — Payoff Diagram", color=ACCENT, fontsize=11, fontweight="bold")
    ax.set_xlabel("Stock Price at Expiry (₹)", color=DARK_FG)
    ax.set_ylabel("Profit / Loss (₹)", color=DARK_FG)
    ax.legend(facecolor="#16213e", labelcolor=DARK_FG, fontsize=8)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"₹{v:,.0f}"))
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"₹{v:,.0f}"))

    canvas = FigureCanvasTkAgg(fig, master=parent_frame)
    canvas.draw()
    return canvas.get_tk_widget()
