"""
analytics/charts.py — matplotlib charts, CAGR, XIRR
"""
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from datetime import datetime
import database as db
import ui.theme as theme

# ── Style helpers ─────────────────────────────────────────────────────────────
def _colors():
    T = theme.get()
    is_dark = T["bg"] == "#1a1a2e"
    if is_dark:
        return {
            "bg":     "#1a1a2e", "plot_bg": "#16213e",
            "fg":     "#e0e0e0", "grid":    "#2a2a4a",
            "accent": "#00d4ff", "green":   "#00e676",
            "red":    "#ff5252", "orange":  "#ff9800",
            "purple": "#ce93d8", "yellow":  "#ffeb3b",
        }
    else:
        return {
            "bg":     "#f0f4f8", "plot_bg": "#ffffff",
            "fg":     "#1a202c", "grid":    "#dde3ed",
            "accent": "#1a56db", "green":   "#0d7f4f",
            "red":    "#c53030", "orange":  "#c05621",
            "purple": "#6b46c1", "yellow":  "#b7791f",
        }

def _style_fig_ax(fig, ax):
    C = _colors()
    fig.patch.set_facecolor(C["bg"])
    ax.set_facecolor(C["plot_bg"])
    ax.tick_params(colors=C["fg"], labelsize=8)
    ax.xaxis.label.set_color(C["fg"])
    ax.yaxis.label.set_color(C["fg"])
    ax.title.set_color(C["accent"])
    for spine in ax.spines.values():
        spine.set_edgecolor(C["grid"])
    ax.grid(True, color=C["grid"], linewidth=0.5, alpha=0.6)


def _embed(fig, parent):
    canvas = FigureCanvasTkAgg(fig, master=parent)
    canvas.draw()
    return canvas.get_tk_widget()

# ── Income vs Expense vs Savings ─────────────────────────────────────────────
def income_expense_chart(user_id, parent):
    C = _colors()
    income  = float(db.get_total_income(user_id) or 0)
    expense = float(db.get_total_expense(user_id) or 0)
    savings = max(0.0, income - expense)

    fig = Figure(figsize=(5, 3.5), tight_layout=True)
    ax  = fig.add_subplot(111)
    _style_fig_ax(fig, ax)

    cats   = ["Income", "Expense", "Savings"]
    vals   = [income, expense, savings]
    colors = [C["green"], C["red"], C["accent"]]
    bars   = ax.bar(cats, [max(v, 1) for v in vals], color=colors,
                    width=0.5, edgecolor=C["bg"], linewidth=0.8)

    for bar, val in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2,
                bar.get_height() + max(vals)*0.02,
                f"₹{val:,.0f}", ha="center", va="bottom",
                color=C["fg"], fontsize=8, fontweight="bold")

    ax.set_title("Income vs Expense vs Savings", fontsize=11, fontweight="bold")
    ax.set_ylabel("Amount (₹)", color=C["fg"])
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"₹{x/1000:.0f}K"))
    return _embed(fig, parent)

# ── Expense breakdown pie ─────────────────────────────────────────────────────
def expense_breakdown_pie(user_id, parent):
    C   = _colors()
    rows = db.get_expenses(user_id)
    if not rows:
        return None

    # Aggregate by category
    agg = {}
    for r in rows:
        cat = str(r.get("category") or "Other").strip() or "Other"
        # If legacy salary components exist, don't show them as "expenses"
        if cat.upper() in ("HRA", "DA"):
            continue
        agg[cat] = agg.get(cat, 0.0) + float(r.get("amount") or 0)

    pairs = sorted([(k, v) for k, v in agg.items() if v > 0], key=lambda x: x[1], reverse=True)
    if not pairs:
        return None

    labels, vals = zip(*pairs[:8])  # top 8 categories
    colors = [C["accent"],C["green"],C["orange"],C["purple"],C["red"],C["yellow"]][:len(vals)]

    fig = Figure(figsize=(5, 3.5), tight_layout=True)
    ax  = fig.add_subplot(111)
    fig.patch.set_facecolor(C["bg"])
    ax.set_facecolor(C["bg"])

    wedges, texts, autotexts = ax.pie(
        vals, labels=labels, autopct="%1.1f%%", colors=colors,
        startangle=90, wedgeprops={"edgecolor": C["bg"], "linewidth": 1})
    for t in texts + autotexts:
        t.set_color(C["fg"]); t.set_fontsize(8)
    ax.set_title("Expense Breakdown", fontsize=11, color=C["accent"], fontweight="bold")
    return _embed(fig, parent)

# ── Monthly income vs expense bar chart ───────────────────────────────────────
def monthly_income_expense_bar(user_id, parent):
    C    = _colors()
    inc_rows = db.get_monthly_income_summary(user_id)
    exp_rows = db.get_monthly_expense_summary(user_id)
    if not inc_rows and not exp_rows:
        return None

    # Merge all months
    all_months = sorted(set(
        [r["month"] for r in inc_rows] + [r["month"] for r in exp_rows]
    ))
    inc_map = {r["month"]: float(r["total"]) for r in inc_rows}
    exp_map = {r["month"]: float(r["total"]) for r in exp_rows}

    inc_vals = [inc_map.get(m, 0) for m in all_months]
    exp_vals = [exp_map.get(m, 0) for m in all_months]

    x = np.arange(len(all_months))
    w = 0.35

    fig = Figure(figsize=(6, 3), tight_layout=True)
    ax  = fig.add_subplot(111)
    _style_fig_ax(fig, ax)

    bars_inc = ax.bar(x - w/2, inc_vals, w, label="Income",  color=C["green"], edgecolor=C["bg"], linewidth=0.8)
    bars_exp = ax.bar(x + w/2, exp_vals, w, label="Expense", color=C["red"],   edgecolor=C["bg"], linewidth=0.8)

    # Value labels on bars
    max_val = max(max(inc_vals, default=1), max(exp_vals, default=1))
    for bar, val in zip(bars_inc, inc_vals):
        if val > 0:
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max_val*0.02,
                    f"₹{val/1000:.0f}K", ha="center", va="bottom",
                    color=C["green"], fontsize=6, fontweight="bold")
    for bar, val in zip(bars_exp, exp_vals):
        if val > 0:
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max_val*0.02,
                    f"₹{val/1000:.0f}K", ha="center", va="bottom",
                    color=C["red"], fontsize=6, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(all_months, rotation=45, ha="right", fontsize=7)
    ax.set_title("Monthly Income vs Expense", fontsize=11, fontweight="bold")
    ax.set_ylabel("Amount (₹)", color=C["fg"])
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"₹{v/1000:.0f}K"))
    ax.legend(facecolor=C["plot_bg"], labelcolor=C["fg"], fontsize=8)
    return _embed(fig, parent)

# ── Portfolio allocation pie ──────────────────────────────────────────────────
def portfolio_allocation_pie(user_id, parent):
    C    = _colors()
    rows = db.get_investment_by_type(user_id)
    if not rows:
        return None
    labels = [r["instrument_type"] for r in rows]
    vals   = [float(r["val"]) for r in rows]
    colors = [C["accent"],C["green"],C["orange"],C["purple"],C["red"],C["yellow"]][:len(vals)]

    fig = Figure(figsize=(5, 3.5), tight_layout=True)
    ax  = fig.add_subplot(111)
    fig.patch.set_facecolor(C["bg"]); ax.set_facecolor(C["bg"])
    ax.pie(vals, labels=labels, autopct="%1.1f%%", colors=colors,
           startangle=90, wedgeprops={"edgecolor": C["bg"]})
    for t in ax.texts: t.set_color(C["fg"]); t.set_fontsize(8)
    ax.set_title("Portfolio Allocation", fontsize=11, color=C["accent"], fontweight="bold")
    return _embed(fig, parent)

# ── Investment growth bar ─────────────────────────────────────────────────────
def investment_growth_chart(user_id, parent):
    C    = _colors()
    rows = db.get_investments(user_id)
    if not rows:
        return None
    invested = [float(r["investment_amt"]) for r in rows]
    current  = [float(r["current_value"])  for r in rows]
    labels   = [f"{r['instrument_type']}\n#{r['invest_id']}" for r in rows]
    x, w     = np.arange(len(labels)), 0.35

    fig = Figure(figsize=(6, 3.5), tight_layout=True)
    ax  = fig.add_subplot(111)
    _style_fig_ax(fig, ax)

    ax.bar(x - w/2, invested, w, label="Invested", color=C["orange"], edgecolor=C["bg"])
    ax.bar(x + w/2, current,  w, label="Current",  color=C["green"],  edgecolor=C["bg"])
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=7)
    ax.set_title("Investment Growth", fontsize=11, fontweight="bold")
    ax.legend(facecolor=C["plot_bg"], labelcolor=C["fg"], fontsize=8)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"₹{v/1000:.0f}K"))
    return _embed(fig, parent)

# ── P&L over time line chart ──────────────────────────────────────────────────
def pnl_chart(user_id, parent):
    C    = _colors()
    rows = db.get_investments(user_id)
    if not rows:
        return None
    labels = [f"#{r['invest_id']}" for r in rows]
    gains  = [float(r["current_value"]) - float(r["investment_amt"]) for r in rows]
    colors = [C["green"] if g >= 0 else C["red"] for g in gains]

    fig = Figure(figsize=(6, 3), tight_layout=True)
    ax  = fig.add_subplot(111)
    _style_fig_ax(fig, ax)

    bars = ax.bar(labels, gains, color=colors, edgecolor=C["bg"], linewidth=0.8)
    ax.axhline(0, color=C["fg"], linewidth=0.8, linestyle="--", alpha=0.5)
    for bar, val in zip(bars, gains):
        ax.text(bar.get_x() + bar.get_width()/2,
                bar.get_height() + (max(gains)-min(gains))*0.02,
                f"₹{val:+,.0f}", ha="center", va="bottom",
                color=C["fg"], fontsize=7)
    ax.set_title("Profit / Loss per Investment", fontsize=11, fontweight="bold")
    ax.set_ylabel("P&L (₹)", color=C["fg"])
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"₹{v:,.0f}"))
    return _embed(fig, parent)

# ── Riskometer gauge ──────────────────────────────────────────────────────────
def riskometer(risk_label, parent):
    C   = _colors()
    val = {"Low": 0.17, "Medium": 0.5, "High": 0.83}.get(risk_label, 0.5)

    fig = Figure(figsize=(3.2, 2), tight_layout=True)
    ax  = fig.add_subplot(111)
    fig.patch.set_facecolor(C["bg"])
    ax.set_facecolor(C["bg"])
    ax.set_xlim(-1.2, 1.2); ax.set_ylim(-0.25, 1.15); ax.axis("off")

    for color, a1, a2 in [(C["green"], 0, 60), (C["orange"], 60, 120), (C["red"], 120, 180)]:
        theta = np.linspace(np.radians(a1), np.radians(a2), 50)
        ax.fill_between(np.cos(theta), 0.7*np.sin(theta), np.sin(theta),
                        color=color, alpha=0.85)

    angle = np.radians(180 * (1 - val))
    ax.annotate("", xy=(0.8*np.cos(angle), 0.8*np.sin(angle)), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color=C["fg"], lw=2))
    rcolor = C["green"] if risk_label=="Low" else C["red"] if risk_label=="High" else C["orange"]
    ax.text(0, -0.15, risk_label, ha="center", color=rcolor,
            fontsize=10, fontweight="bold")
    ax.text(-1.05, 0.05, "LOW",  color=C["green"], fontsize=7)
    ax.text( 0.65, 0.05, "HIGH", color=C["red"],   fontsize=7)
    ax.set_title("Risk Meter", color=C["accent"], fontsize=9)
    return _embed(fig, parent)

# ── Candlestick SVG-style drawing (on tk.Canvas) ─────────────────────────────
def draw_candlestick_pattern(canvas_widget, pattern_name):
    """Draw a representative candlestick diagram on a tk.Canvas widget."""
    T  = theme.get()
    bg = T["bg2"]; green = T["accent2"]; red = T["red"]; fg = T["fg"]
    w, h = 320, 180
    canvas_widget.delete("all")
    canvas_widget.configure(bg=bg)

    def candle(cx, op, cl, hi, lo, color, width=18):
        canvas_widget.create_line(cx, hi, cx, lo, fill=color, width=2)
        y1, y2 = min(op, cl), max(op, cl)
        if y2 - y1 < 3: y2 = y1 + 3
        canvas_widget.create_rectangle(cx-width//2, y1, cx+width//2, y2,
                                        fill=color, outline=color)

    # Scale helper: price → canvas y (inverted)
    def sc(price, lo_p=0, hi_p=100):
        margin = 20
        return h - margin - (price - lo_p) / (hi_p - lo_p) * (h - 2*margin)

    p = pattern_name.lower()

    if "doji" in p:
        mid = h//2
        canvas_widget.create_line(w//2, mid-50, w//2, mid+50, fill=fg, width=2)
        canvas_widget.create_rectangle(w//2-18, mid-2, w//2+18, mid+2, fill=fg, outline=fg)
        canvas_widget.create_text(w//2, h-10, text="Doji — Open ≈ Close", fill=fg, font=("Segoe UI",9))

    elif "hammer" in p and "inv" not in p:
        cx = w//2
        canvas_widget.create_line(cx, 30, cx, 130, fill=green, width=2)
        canvas_widget.create_rectangle(cx-14, 30, cx+14, 65, fill=green, outline=green)
        canvas_widget.create_text(w//2, h-10, text="Hammer — Long lower shadow", fill=fg, font=("Segoe UI",9))

    elif "inverted hammer" in p:
        cx = w//2
        canvas_widget.create_line(cx, 30, cx, 130, fill=green, width=2)
        canvas_widget.create_rectangle(cx-14, 95, cx+14, 130, fill=green, outline=green)
        canvas_widget.create_text(w//2, h-10, text="Inverted Hammer — Long upper shadow", fill=fg, font=("Segoe UI",9))

    elif "bullish engulfing" in p:
        candle(w//2-25, 90, 75, 95, 70, red)
        candle(w//2+25, 100, 60, 105, 55, green)
        canvas_widget.create_text(w//2, h-10, text="Bullish Engulfing", fill=fg, font=("Segoe UI",9))

    elif "bearish engulfing" in p:
        candle(w//2-25, 70, 85, 65, 90, green)
        candle(w//2+25, 60, 100, 55, 105, red)
        canvas_widget.create_text(w//2, h-10, text="Bearish Engulfing", fill=fg, font=("Segoe UI",9))

    elif "morning star" in p:
        candle(w//2-50, 60, 90, 55, 95, red)
        candle(w//2,    93, 88, 97, 84, red, width=10)
        candle(w//2+50, 90, 60, 95, 55, green)
        canvas_widget.create_text(w//2, h-10, text="Morning Star — 3 candle bullish reversal", fill=fg, font=("Segoe UI",9))

    elif "evening star" in p:
        candle(w//2-50, 90, 60, 95, 55, green)
        candle(w//2,    58, 53, 62, 48, green, width=10)
        candle(w//2+50, 55, 90, 50, 95, red)
        canvas_widget.create_text(w//2, h-10, text="Evening Star — 3 candle bearish reversal", fill=fg, font=("Segoe UI",9))

    elif "shooting star" in p:
        cx = w//2
        canvas_widget.create_line(cx, 30, cx, 90, fill=red, width=2)
        canvas_widget.create_rectangle(cx-14, 90, cx+14, 115, fill=red, outline=red)
        canvas_widget.create_line(cx, 115, cx, 125, fill=red, width=2)
        canvas_widget.create_text(w//2, h-10, text="Shooting Star — Long upper shadow", fill=fg, font=("Segoe UI",9))

    elif "spinning top" in p:
        cx = w//2
        canvas_widget.create_line(cx, 30, cx, 70, fill=fg, width=2)
        canvas_widget.create_line(cx, 100, cx, 140, fill=fg, width=2)
        canvas_widget.create_rectangle(cx-14, 70, cx+14, 100, fill=fg, outline=fg)
        canvas_widget.create_text(w//2, h-10, text="Spinning Top — Indecision", fill=fg, font=("Segoe UI",9))

    elif "marubozu" in p:
        cx = w//2
        canvas_widget.create_rectangle(cx-18, 30, cx+18, 140, fill=green, outline=green)
        canvas_widget.create_text(w//2, h-10, text="Marubozu — Full body, no shadows", fill=fg, font=("Segoe UI",9))

    # Chart patterns
    elif "head and shoulders" in p and "inv" not in p:
        pts = [(60,120),(90,90),(120,60),(150,90),(180,60),(210,90),(240,120)]
        flat = [(60,120),(240,120)]
        canvas_widget.create_line([c for pt in pts for c in pt], fill=T["accent"], width=2, smooth=True)
        canvas_widget.create_line(flat[0][0],flat[0][1],flat[1][0],flat[1][1],
                                  fill=red, width=1, dash=(4,2))
        canvas_widget.create_text(w//2, h-10, text="Head & Shoulders — Neckline shown", fill=fg, font=("Segoe UI",9))

    elif "inverse head" in p:
        pts = [(60,60),(90,90),(120,120),(150,90),(180,120),(210,90),(240,60)]
        canvas_widget.create_line([c for pt in pts for c in pt], fill=T["accent2"], width=2, smooth=True)
        canvas_widget.create_line(60,60,240,60, fill=green, width=1, dash=(4,2))
        canvas_widget.create_text(w//2, h-10, text="Inverse H&S — Bullish reversal", fill=fg, font=("Segoe UI",9))

    elif "double top" in p:
        pts = [(60,130),(100,50),(140,130),(180,50),(220,130)]
        canvas_widget.create_line([c for pt in pts for c in pt], fill=T["accent"], width=2, smooth=True)
        canvas_widget.create_line(60,130,220,130, fill=red, width=1, dash=(4,2))
        canvas_widget.create_text(w//2, h-10, text="Double Top — Bearish reversal", fill=fg, font=("Segoe UI",9))

    elif "double bottom" in p:
        pts = [(60,50),(100,130),(140,50),(180,130),(220,50)]
        canvas_widget.create_line([c for pt in pts for c in pt], fill=T["accent2"], width=2, smooth=True)
        canvas_widget.create_line(60,50,220,50, fill=green, width=1, dash=(4,2))
        canvas_widget.create_text(w//2, h-10, text="Double Bottom — Bullish reversal", fill=fg, font=("Segoe UI",9))

    elif "ascending triangle" in p:
        canvas_widget.create_line(60,140, 240,80, fill=T["accent2"], width=2)
        canvas_widget.create_line(60,80,  240,80, fill=T["accent"],  width=2)
        canvas_widget.create_text(w//2, h-10, text="Ascending Triangle — Bullish", fill=fg, font=("Segoe UI",9))

    elif "descending triangle" in p:
        canvas_widget.create_line(60,60,  240,120, fill=red,        width=2)
        canvas_widget.create_line(60,120, 240,120, fill=T["accent"], width=2)
        canvas_widget.create_text(w//2, h-10, text="Descending Triangle — Bearish", fill=fg, font=("Segoe UI",9))

    elif "symmetrical triangle" in p:
        canvas_widget.create_line(60,40,  240,100, fill=red,        width=2)
        canvas_widget.create_line(60,140, 240,100, fill=T["accent2"], width=2)
        canvas_widget.create_text(w//2, h-10, text="Symmetrical Triangle", fill=fg, font=("Segoe UI",9))

    elif "bull flag" in p:
        canvas_widget.create_line(60,140, 120,50, fill=T["accent2"], width=2)
        canvas_widget.create_line(120,50, 180,70, fill=T["accent2"], width=2)
        canvas_widget.create_line(120,70, 180,90, fill=T["accent2"], width=1, dash=(4,2))
        canvas_widget.create_text(w//2, h-10, text="Bull Flag — Bullish continuation", fill=fg, font=("Segoe UI",9))

    elif "bear flag" in p:
        canvas_widget.create_line(60,40, 120,130, fill=red, width=2)
        canvas_widget.create_line(120,130, 180,110, fill=red, width=2)
        canvas_widget.create_line(120,110, 180, 90, fill=red, width=1, dash=(4,2))
        canvas_widget.create_text(w//2, h-10, text="Bear Flag — Bearish continuation", fill=fg, font=("Segoe UI",9))

    elif "cup" in p:
        import math
        pts = []
        for i in range(25):
            angle = math.pi * i / 24
            cx2   = 60 + i * (200/24)
            cy2   = 80 + 60 * math.sin(angle)
            pts.append((int(cx2), int(cy2)))
        canvas_widget.create_line([c for pt in pts for c in pt], fill=T["accent2"], width=2, smooth=True)
        canvas_widget.create_line(220, 80, 260, 95, fill=T["accent2"], width=2)
        canvas_widget.create_text(w//2, h-10, text="Cup & Handle — Bullish breakout", fill=fg, font=("Segoe UI",9))

    # ── New Candlestick Patterns ──
    elif "three white soldiers" in p:
        candle(w//2-50, 100, 75, 105, 70, green)
        candle(w//2,    80,  55, 85,  50, green)
        candle(w//2+50, 60,  35, 65,  30, green)
        canvas_widget.create_text(w//2, h-10, text="Three White Soldiers — Strong bullish", fill=fg, font=("Segoe UI",9))

    elif "three black crows" in p:
        candle(w//2-50, 35, 60, 30, 65, red)
        candle(w//2,    55, 80, 50, 85, red)
        candle(w//2+50, 75, 100, 70, 105, red)
        canvas_widget.create_text(w//2, h-10, text="Three Black Crows — Strong bearish", fill=fg, font=("Segoe UI",9))

    elif "piercing" in p:
        candle(w//2-25, 55, 95, 50, 100, red)
        candle(w//2+25, 100, 70, 105, 65, green)
        canvas_widget.create_text(w//2, h-10, text="Piercing Line — Bullish reversal", fill=fg, font=("Segoe UI",9))

    elif "dark cloud" in p:
        candle(w//2-25, 95, 55, 100, 50, green)
        candle(w//2+25, 50, 80, 45, 85, red)
        canvas_widget.create_text(w//2, h-10, text="Dark Cloud Cover — Bearish reversal", fill=fg, font=("Segoe UI",9))

    elif "tweezer top" in p:
        candle(w//2-25, 95, 60, 100, 55, green)
        candle(w//2+25, 60, 90, 55, 95, red)
        canvas_widget.create_line(40, 55, 280, 55, fill=T["accent"], width=1, dash=(4,2))
        canvas_widget.create_text(w//2, h-10, text="Tweezer Top — Same highs", fill=fg, font=("Segoe UI",9))

    elif "tweezer bottom" in p:
        candle(w//2-25, 60, 95, 55, 100, red)
        candle(w//2+25, 95, 65, 100, 60, green)
        canvas_widget.create_line(40, 100, 280, 100, fill=T["accent"], width=1, dash=(4,2))
        canvas_widget.create_text(w//2, h-10, text="Tweezer Bottom — Same lows", fill=fg, font=("Segoe UI",9))

    elif "bullish harami" in p:
        candle(w//2-25, 55, 105, 50, 110, red, width=24)
        candle(w//2+25, 90, 70, 95, 65, green, width=12)
        canvas_widget.create_text(w//2, h-10, text="Bullish Harami — Small green inside red", fill=fg, font=("Segoe UI",9))

    elif "bearish harami" in p:
        candle(w//2-25, 105, 55, 110, 50, green, width=24)
        candle(w//2+25, 70, 90, 65, 95, red, width=12)
        canvas_widget.create_text(w//2, h-10, text="Bearish Harami — Small red inside green", fill=fg, font=("Segoe UI",9))

    elif "dragonfly" in p:
        cx = w//2
        canvas_widget.create_line(cx, 50, cx, 130, fill=green, width=2)
        canvas_widget.create_rectangle(cx-18, 50, cx+18, 54, fill=green, outline=green)
        canvas_widget.create_text(w//2, h-10, text="Dragonfly Doji — Long lower shadow only", fill=fg, font=("Segoe UI",9))

    elif "gravestone" in p:
        cx = w//2
        canvas_widget.create_line(cx, 30, cx, 110, fill=red, width=2)
        canvas_widget.create_rectangle(cx-18, 106, cx+18, 110, fill=red, outline=red)
        canvas_widget.create_text(w//2, h-10, text="Gravestone Doji — Long upper shadow only", fill=fg, font=("Segoe UI",9))

    # ── New Chart Patterns ──
    elif "triple top" in p:
        pts = [(40,130),(80,50),(120,130),(160,50),(200,130),(240,50),(280,130)]
        canvas_widget.create_line([c for pt in pts for c in pt], fill=T["accent"], width=2, smooth=True)
        canvas_widget.create_line(40,130,280,130, fill=red, width=1, dash=(4,2))
        canvas_widget.create_text(w//2, h-10, text="Triple Top — Bearish reversal", fill=fg, font=("Segoe UI",9))

    elif "triple bottom" in p:
        pts = [(40,50),(80,130),(120,50),(160,130),(200,50),(240,130),(280,50)]
        canvas_widget.create_line([c for pt in pts for c in pt], fill=T["accent2"], width=2, smooth=True)
        canvas_widget.create_line(40,50,280,50, fill=green, width=1, dash=(4,2))
        canvas_widget.create_text(w//2, h-10, text="Triple Bottom — Bullish reversal", fill=fg, font=("Segoe UI",9))

    elif "rising wedge" in p:
        canvas_widget.create_line(60,140, 260,40, fill=red, width=2)
        canvas_widget.create_line(60,100, 260,50, fill=red, width=2)
        canvas_widget.create_text(w//2, h-10, text="Rising Wedge — Bearish", fill=fg, font=("Segoe UI",9))

    elif "falling wedge" in p:
        canvas_widget.create_line(60,40, 260,140, fill=T["accent2"], width=2)
        canvas_widget.create_line(60,80, 260,130, fill=T["accent2"], width=2)
        canvas_widget.create_text(w//2, h-10, text="Falling Wedge — Bullish", fill=fg, font=("Segoe UI",9))

    elif "pennant" in p:
        canvas_widget.create_line(60,140, 120,40, fill=T["accent"], width=2)
        canvas_widget.create_line(120,40, 200,80, fill=T["accent"], width=2)
        canvas_widget.create_line(120,60, 200,80, fill=T["accent"], width=2)
        canvas_widget.create_line(200,80, 260,30, fill=T["accent"], width=2, dash=(3,2))
        canvas_widget.create_text(w//2, h-10, text="Pennant — Continuation", fill=fg, font=("Segoe UI",9))

    elif "rectangle" in p:
        canvas_widget.create_line(60,50, 260,50, fill=T["accent"], width=2)
        canvas_widget.create_line(60,120, 260,120, fill=T["accent"], width=2)
        pts = [(60,120),(100,50),(140,120),(180,50),(220,120),(260,50)]
        canvas_widget.create_line([c for pt in pts for c in pt], fill=fg, width=1.5)
        canvas_widget.create_text(w//2, h-10, text="Rectangle — Range consolidation", fill=fg, font=("Segoe UI",9))

    elif "rounding bottom" in p:
        import math
        pts = []
        for i in range(30):
            angle = math.pi * i / 29
            cx2 = 40 + i * (240/29)
            cy2 = 50 + 80 * math.sin(angle)
            pts.append((int(cx2), int(cy2)))
        canvas_widget.create_line([c for pt in pts for c in pt], fill=T["accent2"], width=2, smooth=True)
        canvas_widget.create_text(w//2, h-10, text="Rounding Bottom — Slow bullish reversal", fill=fg, font=("Segoe UI",9))

    elif "diamond" in p:
        pts = [(160,30),(240,85),(160,140),(80,85),(160,30)]
        canvas_widget.create_line([c for pt in pts for c in pt], fill=red, width=2)
        canvas_widget.create_text(w//2, h-10, text="Diamond Top — Bearish reversal", fill=fg, font=("Segoe UI",9))

    else:
        canvas_widget.create_text(w//2, h//2, text=pattern_name,
                                   fill=fg, font=("Segoe UI", 11, "bold"))


# ── CAGR & XIRR ──────────────────────────────────────────────────────────────
def calc_cagr(bv, ev, years):
    if bv <= 0 or years <= 0: return 0.0
    return ((ev / bv) ** (1 / years) - 1) * 100

def calc_xirr(cashflows, dates):
    if len(cashflows) != len(dates): return 0.0
    def npv(rate):
        t0 = dates[0]
        return sum(cf / ((1+rate)**((d-t0).days/365.0))
                   for cf, d in zip(cashflows, dates))
    rate = 0.1
    for _ in range(100):
        n  = npv(rate)
        dn = sum(-((d-dates[0]).days/365.0)*cf/((1+rate)**((d-dates[0]).days/365.0+1))
                 for cf,d in zip(cashflows, dates))
        if dn == 0: break
        new = rate - n/dn
        if abs(new - rate) < 1e-7: rate = new; break
        rate = new
    return rate * 100
