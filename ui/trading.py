"""
ui/trading.py — Trading: Charts, Search & Compare, Options, Strategies, Patterns
"""
import tkinter as tk
from tkinter import ttk, messagebox
import database as db
import ui.theme as theme
from analytics.indicators import render_technical_chart, simulate_ohlc
from options.black_scholes import greeks, call_price, put_price
from strategies.payoff import render_payoff, STRATEGIES

# ── Candlestick pattern data ──────────────────────────────────────────────────
CS_PATTERNS = [
    {"name":"Doji",             "type":"Neutral", "signal":"⚪",
     "desc":"Open and close nearly equal, forming a cross.",
     "interp":"Indecision — watch for breakout direction."},
    {"name":"Hammer",           "type":"Bullish", "signal":"🟢",
     "desc":"Small body at top with long lower shadow (≥2× body).",
     "interp":"Bullish reversal after downtrend. Buyers stepping in."},
    {"name":"Inverted Hammer",  "type":"Bullish", "signal":"🟢",
     "desc":"Small body at bottom with long upper shadow.",
     "interp":"Bullish reversal — confirm with next candle."},
    {"name":"Bullish Engulfing","type":"Bullish", "signal":"🟢",
     "desc":"Large green candle fully engulfs the prior red candle.",
     "interp":"Strong bullish reversal. Buyers overwhelmed sellers."},
    {"name":"Bearish Engulfing","type":"Bearish", "signal":"🔴",
     "desc":"Large red candle fully engulfs the prior green candle.",
     "interp":"Strong bearish reversal. Sellers overwhelmed buyers."},
    {"name":"Morning Star",     "type":"Bullish", "signal":"🟢",
     "desc":"3-candle pattern: big red, small doji/body, big green.",
     "interp":"Reliable bullish reversal at market bottoms."},
    {"name":"Evening Star",     "type":"Bearish", "signal":"🔴",
     "desc":"3-candle pattern: big green, small doji/body, big red.",
     "interp":"Reliable bearish reversal at market tops."},
    {"name":"Shooting Star",    "type":"Bearish", "signal":"🔴",
     "desc":"Small body near low with long upper shadow after uptrend.",
     "interp":"Bearish reversal — bulls tried to rally but failed."},
    {"name":"Spinning Top",     "type":"Neutral", "signal":"⚪",
     "desc":"Small body with equal upper and lower shadows.",
     "interp":"Indecision between buyers and sellers."},
    {"name":"Marubozu",         "type":"Bullish/Bearish", "signal":"🔵",
     "desc":"Full body candle with no shadows at all.",
     "interp":"Strong momentum in candle direction; no indecision."},
    {"name":"Three White Soldiers", "type":"Bullish", "signal":"🟢",
     "desc":"Three consecutive long green candles, each closing higher than the last.",
     "interp":"Strong bullish reversal. Sustained buying pressure over 3 sessions."},
    {"name":"Three Black Crows",    "type":"Bearish", "signal":"🔴",
     "desc":"Three consecutive long red candles, each closing lower than the last.",
     "interp":"Strong bearish reversal. Sustained selling pressure over 3 sessions."},
    {"name":"Piercing Line",    "type":"Bullish", "signal":"🟢",
     "desc":"Red candle followed by green candle that opens below prior low and closes above midpoint of red body.",
     "interp":"Bullish reversal — buyers pushed price back above 50% of prior loss."},
    {"name":"Dark Cloud Cover", "type":"Bearish", "signal":"🔴",
     "desc":"Green candle followed by red candle that opens above prior high and closes below midpoint of green body.",
     "interp":"Bearish reversal — sellers pushed price below 50% of prior gain."},
    {"name":"Tweezer Top",      "type":"Bearish", "signal":"🔴",
     "desc":"Two candles with matching highs at a resistance level.",
     "interp":"Bearish reversal — failed twice at the same high level."},
    {"name":"Tweezer Bottom",   "type":"Bullish", "signal":"🟢",
     "desc":"Two candles with matching lows at a support level.",
     "interp":"Bullish reversal — held support twice at the same low level."},
    {"name":"Bullish Harami",   "type":"Bullish", "signal":"🟢",
     "desc":"Large red candle followed by small green candle contained within the red body.",
     "interp":"Bullish reversal — selling pressure is fading, buyers entering."},
    {"name":"Bearish Harami",   "type":"Bearish", "signal":"🔴",
     "desc":"Large green candle followed by small red candle contained within the green body.",
     "interp":"Bearish reversal — buying pressure is fading, sellers entering."},
    {"name":"Dragonfly Doji",   "type":"Bullish", "signal":"🟢",
     "desc":"Doji with a long lower shadow and no upper shadow. Open, close, and high are at the same level.",
     "interp":"Bullish reversal — sellers pushed price down but buyers recovered fully."},
    {"name":"Gravestone Doji",  "type":"Bearish", "signal":"🔴",
     "desc":"Doji with a long upper shadow and no lower shadow. Open, close, and low are at the same level.",
     "interp":"Bearish reversal — buyers pushed price up but sellers rejected fully."},
]

CP_PATTERNS = [
    {"name":"Head and Shoulders",         "type":"Reversal",    "signal":"🔴",
     "desc":"Three peaks; middle (head) is highest. Two lower shoulders.",
     "interp":"Bearish reversal. Sell on neckline break with volume."},
    {"name":"Inverse Head and Shoulders", "type":"Reversal",    "signal":"🟢",
     "desc":"Three troughs; middle (head) is lowest. Two higher troughs.",
     "interp":"Bullish reversal. Buy on neckline break with volume."},
    {"name":"Double Top",                 "type":"Reversal",    "signal":"🔴",
     "desc":"Two peaks at same price level with a trough between.",
     "interp":"Bearish reversal. Sell on support break."},
    {"name":"Double Bottom",              "type":"Reversal",    "signal":"🟢",
     "desc":"Two troughs at same price level with a peak between.",
     "interp":"Bullish reversal. Buy on resistance break."},
    {"name":"Ascending Triangle",         "type":"Continuation","signal":"🟢",
     "desc":"Flat upper resistance, rising lower trendline (higher lows).",
     "interp":"Bullish continuation. Buy on breakout above resistance."},
    {"name":"Descending Triangle",        "type":"Continuation","signal":"🔴",
     "desc":"Flat lower support, descending upper trendline (lower highs).",
     "interp":"Bearish continuation. Sell on breakdown below support."},
    {"name":"Symmetrical Triangle",       "type":"Continuation","signal":"🔵",
     "desc":"Converging trendlines; lower highs and higher lows.",
     "interp":"Breakout in prior trend direction. Watch volume."},
    {"name":"Bull Flag",                  "type":"Continuation","signal":"🟢",
     "desc":"Sharp upward move (pole) then small downward channel (flag).",
     "interp":"Bullish continuation. Buy on flag breakout."},
    {"name":"Bear Flag",                  "type":"Continuation","signal":"🔴",
     "desc":"Sharp downward move (pole) then small upward channel (flag).",
     "interp":"Bearish continuation. Sell on flag breakdown."},
    {"name":"Cup and Handle",             "type":"Continuation","signal":"🟢",
     "desc":"U-shaped recovery (cup) followed by small pullback (handle).",
     "interp":"Bullish. Buy on handle breakout with high volume."},
    {"name":"Triple Top",                 "type":"Reversal",    "signal":"🔴",
     "desc":"Three peaks at roughly the same price level with troughs between.",
     "interp":"Strong bearish reversal. Sell when price breaks below the support of the troughs."},
    {"name":"Triple Bottom",              "type":"Reversal",    "signal":"🟢",
     "desc":"Three troughs at roughly the same price level with peaks between.",
     "interp":"Strong bullish reversal. Buy when price breaks above the resistance of the peaks."},
    {"name":"Rising Wedge",               "type":"Reversal",    "signal":"🔴",
     "desc":"Both trendlines slope upward but converge; higher highs and higher lows narrowing.",
     "interp":"Bearish reversal. Momentum weakening — sell on breakdown below the lower trendline."},
    {"name":"Falling Wedge",              "type":"Reversal",    "signal":"🟢",
     "desc":"Both trendlines slope downward but converge; lower highs and lower lows narrowing.",
     "interp":"Bullish reversal. Selling pressure exhausting — buy on breakout above upper trendline."},
    {"name":"Pennant",                    "type":"Continuation","signal":"🔵",
     "desc":"Small symmetrical triangle that forms after a sharp move (pole), converging rapidly.",
     "interp":"Continuation in direction of the pole. Trade on breakout with volume confirmation."},
    {"name":"Rectangle",                  "type":"Continuation","signal":"🔵",
     "desc":"Price consolidates between horizontal support and resistance — forms a box/range.",
     "interp":"Breakout in prior trend direction. Buy above resistance or sell below support."},
    {"name":"Rounding Bottom",            "type":"Reversal",    "signal":"🟢",
     "desc":"Gradual U-shaped price curve over weeks/months, indicating slow sentiment shift.",
     "interp":"Long-term bullish reversal. Buy on breakout above the neckline resistance."},
    {"name":"Diamond Top",                "type":"Reversal",    "signal":"🔴",
     "desc":"Price forms a diamond shape at a top — broadening then narrowing range.",
     "interp":"Bearish reversal. Sell on breakdown below the lower boundary with volume."},
]


class TradingScreen(tk.Frame):
    def __init__(self, parent, user_id):
        super().__init__(parent)
        self.user_id = user_id
        T = theme.get()
        self.configure(bg=T["bg"])
        self._build()

    def _build(self):
        T = theme.get()
        hdr = tk.Frame(self, bg=T["bg"])
        hdr.pack(fill="x", padx=20, pady=(14,0))
        tk.Label(hdr, text="📈  Trading & Stock Market",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",16,"bold")).pack(side="left")

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=12, pady=8)

        self._tab_charts(nb)
        self._tab_search(nb)
        self._tab_options(nb)
        self._tab_strategies(nb)
        self._tab_candlesticks(nb)
        self._tab_chart_patterns(nb)

    # ── CHARTS ────────────────────────────────────────────────────────────────
    def _tab_charts(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="📈  Charts")
        T = theme.get()

        ctrl = tk.Frame(frame, bg=T["bg"])
        ctrl.pack(fill="x", padx=16, pady=8)

        tk.Label(ctrl, text="Stock:", bg=T["bg"], fg=T["fg"],
                 font=("Segoe UI",10)).pack(side="left")

        stocks = db.get_all_stocks()
        self.chart_stock_var = tk.StringVar()
        names = [f"{s['stock_id']} — {s['stock_name']}" for s in stocks]
        if not names:
            names = ["10 — Reliance Industries"]
        cb = ttk.Combobox(ctrl, values=names, textvariable=self.chart_stock_var,
                          state="readonly", width=30)
        cb.pack(side="left", padx=8)
        cb.current(0)

        ttk.Button(ctrl, text="Load Chart", style="Accent.TButton",
                   command=lambda: self._load_chart(chart_frame)
                   ).pack(side="left", padx=6)

        chart_frame = tk.Frame(frame, bg=T["bg"])
        chart_frame.pack(fill="both", expand=True, padx=16, pady=4)
        self._load_chart(chart_frame)

    def _load_chart(self, parent):
        for w in parent.winfo_children():
            w.destroy()
        T = theme.get()
        val = self.chart_stock_var.get()
        try:
            sid   = int(val.split(" — ")[0].strip())
            stock = db.get_stock(sid)
            name  = stock["stock_name"] if stock else "Stock"
            price = float(stock["unit_price"]) if stock else 2850
        except Exception:
            name, price = "Simulated Stock", 2850
        data   = simulate_ohlc(seed_price=price, n=60)
        widget = render_technical_chart(parent, stock_name=name, data=data)
        widget.pack(fill="both", expand=True)

    # ── SEARCH & COMPARE ─────────────────────────────────────────────────────
    def _tab_search(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="🔍  Search & Compare")
        T = theme.get()

        # Search bar
        bar = tk.Frame(frame, bg=T["bg"])
        bar.pack(fill="x", padx=16, pady=10)

        tk.Label(bar, text="Search:", bg=T["bg"], fg=T["fg"],
                 font=("Segoe UI",10)).pack(side="left")
        self.search_entry = ttk.Entry(bar, width=26)
        self.search_entry.pack(side="left", padx=8, ipady=3)

        self.search_type = tk.StringVar(value="All")
        ttk.Combobox(bar, values=["All","Stocks","Mutual Funds","Bonds","Commodities","FDs"],
                     textvariable=self.search_type, state="readonly", width=14
                     ).pack(side="left", padx=4)

        ttk.Button(bar, text="🔍 Search", style="Accent.TButton",
                   command=self._do_search).pack(side="left", padx=6)
        ttk.Button(bar, text="📋 Load All", style="Accent.TButton",
                   command=self._load_all).pack(side="left", padx=4)
        ttk.Button(bar, text="⚖️ Compare Selected", style="Success.TButton",
                   command=self._compare_selected).pack(side="left", padx=4)

        # Main split: table | detail panel
        split = tk.Frame(frame, bg=T["bg"])
        split.pack(fill="both", expand=True, padx=16, pady=4)

        # Table
        table_f = tk.Frame(split, bg=T["bg"])
        table_f.pack(side="left", fill="both", expand=True)

        cols = ("Name","Type","Price/NAV","Return%","Risk","Min Invest")
        self.result_tree = ttk.Treeview(table_f, columns=cols,
                                         show="headings", height=18,
                                         selectmode="extended")
        widths = {"Name":200,"Type":100,"Price/NAV":100,"Return%":80,"Risk":80,"Min Invest":90}
        for c in cols:
            self.result_tree.heading(c, text=c)
            self.result_tree.column(c, width=widths[c], anchor="center")

        sb = ttk.Scrollbar(table_f, orient="vertical", command=self.result_tree.yview)
        self.result_tree.configure(yscrollcommand=sb.set)
        self.result_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")
        self.result_tree.bind("<ButtonRelease-1>", self._on_row_click)

        # Detail + Compare panel
        self.detail_panel = tk.Frame(split, bg=T["card"], bd=0,
                                      highlightbackground=T["border"],
                                      highlightthickness=1, width=240)
        self.detail_panel.pack(side="left", fill="y", padx=(10,0))
        self.detail_panel.pack_propagate(False)

        tk.Label(self.detail_panel, text="Detail / Compare",
                 bg=T["card"], fg=T["accent"],
                 font=("Segoe UI",11,"bold")).pack(pady=(10,4), padx=10, anchor="w")
        self.detail_content = tk.Frame(self.detail_panel, bg=T["card"])
        self.detail_content.pack(fill="both", expand=True, padx=6)

        self._load_all()

    def _load_all(self):
        self.result_tree.delete(*self.result_tree.get_children())
        self._insert_stocks(db.get_all_stocks())
        self._insert_mfs(db.get_all_mf())
        for b in db.get_all_bonds():
            self.result_tree.insert("","end", values=(
                b["bond_name"],"Bond",
                f"₹{float(b['face_value']):,.0f}",
                f"{b['interest_rate']}%",
                b["risk_level"],
                f"₹{float(b['min_invest']):,.0f}"
            ), tags=("bond",))
        for c in db.get_all_commodities():
            self.result_tree.insert("","end", values=(
                c["com_name"], c["com_type"],
                f"₹{float(c['market_price']):,.2f}",
                f"{c['return_percent']}%",
                c["risk_level"],
                f"₹{float(c['min_invest']):,.0f}"
            ), tags=("commodity",))
        for f in db.get_all_fd():
            self.result_tree.insert("","end", values=(
                f["bank_name"],"FD",
                f"₹{float(f['min_invest']):,.0f}",
                f"{f['interest_rate']}%",
                "Low",
                f"₹{float(f['min_invest']):,.0f}"
            ), tags=("fd",))
        self._color_rows()

    def _insert_stocks(self, rows):
        for s in rows:
            self.result_tree.insert("","end", values=(
                s["stock_name"], s.get("stock_type","Stock"),
                f"₹{float(s['unit_price']):,.2f}",
                f"{s['return_percent']}%",
                s["risk_level"],
                f"₹{float(s['min_invest']):,.0f}"
            ), tags=("stock",))

    def _insert_mfs(self, rows):
        for m in rows:
            self.result_tree.insert("","end", values=(
                m["fund_name"],"Mutual Fund",
                f"₹{float(m['nav']):.2f}",
                f"{m['return_percent']}%",
                m["risk_level"],
                f"₹{float(m['min_invest']):,.0f}"
            ), tags=("mf",))

    def _color_rows(self):
        T = theme.get()
        self.result_tree.tag_configure("stock",     foreground=T["accent"])
        self.result_tree.tag_configure("mf",        foreground=T["accent2"])
        self.result_tree.tag_configure("bond",      foreground=T["orange"])
        self.result_tree.tag_configure("commodity", foreground=T["purple"])
        self.result_tree.tag_configure("fd",        foreground=T["yellow"])

    def _do_search(self):
        q     = self.search_entry.get().strip()
        stype = self.search_type.get()
        self.result_tree.delete(*self.result_tree.get_children())
        if stype in ("All","Stocks"):
            rows = db.search_stocks(q) if q else db.get_all_stocks()
            self._insert_stocks(rows)
        if stype in ("All","Mutual Funds"):
            rows = db.search_mf(q) if q else db.get_all_mf()
            self._insert_mfs(rows)
        if stype in ("All","Bonds"):
            for b in db.get_all_bonds():
                if not q or q.lower() in b["bond_name"].lower():
                    self.result_tree.insert("","end", values=(
                        b["bond_name"],"Bond",
                        f"₹{float(b['face_value']):,.0f}",
                        f"{b['interest_rate']}%",
                        b["risk_level"],
                        f"₹{float(b['min_invest']):,.0f}"
                    ), tags=("bond",))
        if stype in ("All","Commodities"):
            for c in db.get_all_commodities():
                if not q or q.lower() in c["com_name"].lower():
                    self.result_tree.insert("","end", values=(
                        c["com_name"], c["com_type"],
                        f"₹{float(c['market_price']):,.2f}",
                        f"{c['return_percent']}%",
                        c["risk_level"],
                        f"₹{float(c['min_invest']):,.0f}"
                    ), tags=("commodity",))
        if stype in ("All","FDs"):
            for f in db.get_all_fd():
                if not q or q.lower() in f["bank_name"].lower():
                    self.result_tree.insert("","end", values=(
                        f["bank_name"],"FD",
                        f"₹{float(f['min_invest']):,.0f}",
                        f"{f['interest_rate']}%",
                        "Low",
                        f"₹{float(f['min_invest']):,.0f}"
                    ), tags=("fd",))
        self._color_rows()

    def _on_row_click(self, event):
        sel = self.result_tree.selection()
        if not sel: return
        vals = self.result_tree.item(sel[0])["values"]
        self._show_detail(vals)

    def _show_detail(self, vals):
        T = theme.get()
        for w in self.detail_content.winfo_children():
            w.destroy()

        fields = [
            ("📌 Name",       vals[0], T["accent"]),
            ("Type",          vals[1], T["fg"]),
            ("Price / NAV",   vals[2], T["accent2"]),
            ("1Y Return",     vals[3], T["orange"]),
            ("Risk Level",    vals[4], T["purple"]),
            ("Min Investment",vals[5], T["fg"]),
        ]
        for label, val, color in fields:
            row = tk.Frame(self.detail_content, bg=T["card"])
            row.pack(fill="x", pady=2)
            tk.Label(row, text=label+":", bg=T["card"], fg=T["muted"],
                     font=("Segoe UI",8), width=14, anchor="w").pack(side="left")
            tk.Label(row, text=str(val), bg=T["card"], fg=color,
                     font=("Segoe UI",9,"bold"), wraplength=120,
                     anchor="w").pack(side="left")

        # Riskometer
        risk = str(vals[4]) if len(vals) > 4 else "Medium"
        from analytics.charts import riskometer
        try:
            rw = riskometer(risk, self.detail_content)
            if rw: rw.pack(pady=6)
        except Exception:
            pass

        # Return rating badge
        try:
            ret_str = str(vals[3]).replace("%","").strip()
            ret_val = float(ret_str)
            rating  = "⭐⭐⭐" if ret_val >= 15 else "⭐⭐" if ret_val >= 10 else "⭐"
            color   = T["accent2"] if ret_val >= 15 else T["orange"] if ret_val >= 10 else T["red"]
            tk.Label(self.detail_content, text=f"Return Rating: {rating}",
                     bg=T["card"], fg=color,
                     font=("Segoe UI",10,"bold")).pack(pady=4)
        except Exception:
            pass

    def _compare_selected(self):
        sel = self.result_tree.selection()
        if len(sel) < 2:
            messagebox.showinfo("Compare","Select 2 or more rows to compare (hold Ctrl to multi-select).")
            return
        T = theme.get()
        for w in self.detail_content.winfo_children():
            w.destroy()

        tk.Label(self.detail_content, text="⚖️ Comparison",
                 bg=T["card"], fg=T["accent"],
                 font=("Segoe UI",11,"bold")).pack(pady=(4,6))

        rows = [self.result_tree.item(s)["values"] for s in sel[:4]]
        cols = ["Name","Type","Price","Return%","Risk","Min Invest"]

        for i, col in enumerate(cols):
            hdr_row = tk.Frame(self.detail_content, bg=T["bg3"])
            hdr_row.pack(fill="x", pady=1)
            tk.Label(hdr_row, text=col, bg=T["bg3"], fg=T["accent"],
                     font=("Segoe UI",9,"bold"), width=13, anchor="w").pack(side="left", padx=4)
            for row in rows:
                val = str(row[i]) if i < len(row) else "—"
                color = T["fg"]
                if i == 3:  # Return
                    try:
                        rv = float(val.replace("%",""))
                        color = T["accent2"] if rv >= 15 else T["orange"] if rv >= 10 else T["red"]
                    except: pass
                tk.Label(hdr_row, text=val, bg=T["bg3"], fg=color,
                         font=("Segoe UI",8), width=12, wraplength=90,
                         anchor="w").pack(side="left", padx=2)

        # Highlight best return
        try:
            returns = [float(str(r[3]).replace("%","")) for r in rows]
            best_i  = returns.index(max(returns))
            tk.Label(self.detail_content,
                     text=f"✅ Best Return: {rows[best_i][0]}",
                     bg=T["card"], fg=T["accent2"],
                     font=("Segoe UI",9,"bold"),
                     wraplength=200).pack(pady=6)
        except Exception:
            pass

    # ── OPTIONS GREEKS ────────────────────────────────────────────────────────
    def _tab_options(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="⚙️  Options Greeks")
        T = theme.get()

        left  = tk.Frame(frame, bg=T["bg"])
        left.pack(side="left", fill="y", padx=20, pady=14)
        right = tk.Frame(frame, bg=T["bg"])
        right.pack(side="left", fill="both", expand=True, padx=10, pady=14)

        tk.Label(left, text="Black-Scholes Calculator",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",12,"bold")).pack(anchor="w", pady=(0,10))

        params = [
            ("Spot Price (S)",       "2850"),
            ("Strike Price (K)",     "2900"),
            ("Volatility σ (0–1)",   "0.25"),
            ("Time to Expiry (yrs)", "0.25"),
            ("Risk-Free Rate (0–1)", "0.07"),
        ]
        self.opt_e = {}
        for label, default in params:
            r = tk.Frame(left, bg=T["bg"])
            r.pack(fill="x", pady=4)
            tk.Label(r, text=label, bg=T["bg"], fg=T["fg"],
                     font=("Segoe UI",10), width=22, anchor="w").pack(side="left")
            e = ttk.Entry(r, width=12)
            e.insert(0, default)
            e.pack(side="left", ipady=3)
            self.opt_e[label] = e

        self.opt_type = tk.StringVar(value="call")
        r2 = tk.Frame(left, bg=T["bg"])
        r2.pack(fill="x", pady=4)
        tk.Label(r2, text="Option Type", bg=T["bg"], fg=T["fg"],
                 font=("Segoe UI",10), width=22, anchor="w").pack(side="left")
        ttk.Combobox(r2, values=["call","put"],
                     textvariable=self.opt_type,
                     state="readonly", width=10).pack(side="left")

        ttk.Button(left, text="⚡ Calculate Greeks",
                   style="Accent.TButton",
                   command=lambda: self._calc_greeks(right)
                   ).pack(fill="x", pady=14, ipady=4)

        self.greeks_frame = right
        self._calc_greeks(right)

    def _calc_greeks(self, parent):
        for w in parent.winfo_children():
            w.destroy()
        T = theme.get()
        try:
            S     = float(self.opt_e["Spot Price (S)"].get())
            K     = float(self.opt_e["Strike Price (K)"].get())
            sigma = float(self.opt_e["Volatility σ (0–1)"].get())
            Tv    = float(self.opt_e["Time to Expiry (yrs)"].get())
            r     = float(self.opt_e["Risk-Free Rate (0–1)"].get())
            otype = self.opt_type.get()
        except ValueError:
            messagebox.showerror("Error","Enter valid numbers."); return

        g     = greeks(S, K, Tv, r, sigma, otype)
        price = call_price(S,K,Tv,r,sigma) if otype=="call" else put_price(S,K,Tv,r,sigma)
        itm   = (S > K) if otype=="call" else (S < K)
        moneyness = "ITM" if itm else ("ATM" if abs(S-K)<10 else "OTM")

        tk.Label(parent, text="Option Pricing & Greeks",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",13,"bold")).pack(pady=(4,10))

        # Summary cards
        summary = tk.Frame(parent, bg=T["bg"])
        summary.pack(fill="x", padx=10)
        for i, (title, val, color) in enumerate([
            ("Option Price",  f"₹{price:.2f}",  T["accent2"]),
            ("Moneyness",     moneyness,          T["orange"] if moneyness=="OTM" else T["accent2"]),
            ("Type",          otype.upper(),      T["accent"]),
        ]):
            c = theme.stat_card(summary, title, val, color)
            c.grid(row=0, column=i, padx=6, pady=4, sticky="ew")
            summary.columnconfigure(i, weight=1)

        # Greeks cards
        descs = {
            "Delta (Δ)": "Price change per ₹1 move in spot. Call: 0→1, Put: -1→0",
            "Gamma (Γ)": "Rate of delta change. Highest at ATM. Risk of large delta swings.",
            "Theta (Θ)": "Daily time decay. Option loses this value each day.",
            "Vega  (υ)": "Change per 1% shift in implied volatility.",
            "Rho   (ρ)": "Change per 1% shift in risk-free interest rate.",
        }
        greek_vals = [
            ("Delta (Δ)", g["delta"], T["accent"]),
            ("Gamma (Γ)", g["gamma"], T["orange"]),
            ("Theta (Θ)", g["theta"], T["red"]),
            ("Vega  (υ)", g["vega"],  T["purple"]),
            ("Rho   (ρ)", g["rho"],   T["yellow"]),
        ]
        for label, val, color in greek_vals:
            card = theme.card_frame(parent)
            card.pack(fill="x", padx=10, pady=3)
            left_f = tk.Frame(card, bg=T["card"])
            left_f.pack(side="left", fill="both", expand=True, padx=10, pady=8)
            tk.Label(left_f, text=label, bg=T["card"], fg=T["fg"],
                     font=("Segoe UI",10,"bold")).pack(anchor="w")
            tk.Label(left_f, text=descs.get(label,""), bg=T["card"],
                     fg=T["muted"], font=("Segoe UI",8),
                     wraplength=300, justify="left").pack(anchor="w")
            tk.Label(card, text=str(val), bg=T["card"], fg=color,
                     font=("Segoe UI",14,"bold")).pack(side="right", padx=14)

    # ── STRATEGIES ────────────────────────────────────────────────────────────
    def _tab_strategies(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="📐  Strategies")
        T = theme.get()

        top = tk.Frame(frame, bg=T["bg"])
        top.pack(fill="x", padx=16, pady=8)

        tk.Label(top, text="Strategy:", bg=T["bg"], fg=T["fg"]).pack(side="left")
        self.strat_var = tk.StringVar(value=list(STRATEGIES.keys())[0])
        ttk.Combobox(top, values=list(STRATEGIES.keys()),
                     textvariable=self.strat_var,
                     state="readonly", width=26).pack(side="left", padx=8)

        param_defaults = [("Spot","2850"),("Strike","2900"),
                          ("σ","0.25"),("T(yr)","0.25"),("r","0.07")]
        self.strat_params = {}
        for lbl, dflt in param_defaults:
            tk.Label(top, text=lbl+":", bg=T["bg"], fg=T["fg"],
                     font=("Segoe UI",9)).pack(side="left", padx=(8,2))
            e = ttk.Entry(top, width=6)
            e.insert(0, dflt); e.pack(side="left", padx=2)
            self.strat_params[lbl] = e

        ttk.Button(top, text="📊 Plot Payoff",
                   style="Accent.TButton",
                   command=lambda: self._plot_strategy(plot_frame)
                   ).pack(side="left", padx=10)

        self.strat_desc_lbl = tk.Label(frame, text="",
                                        bg=T["bg"], fg=T["muted"],
                                        font=("Segoe UI",9),
                                        wraplength=800, justify="left")
        self.strat_desc_lbl.pack(fill="x", padx=20, pady=4)

        plot_frame = tk.Frame(frame, bg=T["bg"])
        plot_frame.pack(fill="both", expand=True, padx=16)

        self.strat_var.trace("w", lambda *_: self._update_strat_desc())
        self._update_strat_desc()
        self._plot_strategy(plot_frame)

    def _update_strat_desc(self):
        self.strat_desc_lbl.config(
            text="📋 " + STRATEGIES.get(self.strat_var.get(), ""))

    def _plot_strategy(self, parent):
        for w in parent.winfo_children(): w.destroy()
        try:
            S  = float(self.strat_params["Spot"].get())
            K  = float(self.strat_params["Strike"].get())
            sv = float(self.strat_params["σ"].get())
            Tv = float(self.strat_params["T(yr)"].get())
            rv = float(self.strat_params["r"].get())
            w  = render_payoff(parent, self.strat_var.get(), S, K, Tv, rv, sv)
            w.pack(fill="both", expand=True)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ── CANDLESTICK CHEAT SHEET ───────────────────────────────────────────────
    def _tab_candlesticks(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="🕯️  Candlesticks")
        T = theme.get()

        tk.Label(frame, text="Candlestick Pattern Reference",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",13,"bold")).pack(pady=(10,4), padx=16, anchor="w")

        split = tk.Frame(frame, bg=T["bg"])
        split.pack(fill="both", expand=True, padx=16, pady=4)

        # Left: pattern list
        list_frame = tk.Frame(split, bg=T["card"], bd=0,
                               highlightbackground=T["border"],
                               highlightthickness=1, width=220)
        list_frame.pack(side="left", fill="y", padx=(0,8))
        list_frame.pack_propagate(False)

        tk.Label(list_frame, text="Patterns", bg=T["card"], fg=T["accent"],
                 font=("Segoe UI",10,"bold")).pack(pady=(8,4), padx=10, anchor="w")

        self.cs_listbox = tk.Listbox(list_frame, bg=T["card"], fg=T["fg"],
                                      selectbackground=T["accent"],
                                      selectforeground="#ffffff",
                                      borderwidth=0, highlightthickness=0,
                                      font=("Segoe UI",10), activestyle="none",
                                      cursor="hand2")
        for p in CS_PATTERNS:
            self.cs_listbox.insert("end", f"  {p['signal']} {p['name']}")
        self.cs_listbox.pack(fill="both", expand=True, padx=4, pady=4)
        self.cs_listbox.bind("<<ListboxSelect>>", self._on_cs_select)

        # Right: detail + drawing
        self.cs_detail = tk.Frame(split, bg=T["bg"])
        self.cs_detail.pack(side="left", fill="both", expand=True)

        self.cs_listbox.selection_set(0)
        self._show_cs_pattern(CS_PATTERNS[0])

    def _on_cs_select(self, event):
        sel = self.cs_listbox.curselection()
        if not sel: return
        self._show_cs_pattern(CS_PATTERNS[sel[0]])

    def _show_cs_pattern(self, p):
        T = theme.get()
        for w in self.cs_detail.winfo_children(): w.destroy()

        ptype_color = (T["accent2"] if "Bullish" in p["type"]
                       else T["red"] if "Bearish" in p["type"] else T["orange"])

        # Header
        hdr = tk.Frame(self.cs_detail, bg=T["bg"])
        hdr.pack(fill="x", pady=(0,6))
        tk.Label(hdr, text=f"{p['signal']} {p['name']}", bg=T["bg"],
                 fg=ptype_color, font=("Segoe UI",14,"bold")).pack(side="left")
        tk.Label(hdr, text=f"  [{p['type']}]", bg=T["bg"], fg=T["muted"],
                 font=("Segoe UI",10)).pack(side="left")

        # Canvas drawing
        canvas_card = theme.card_frame(self.cs_detail)
        canvas_card.pack(fill="x", pady=6, padx=4)
        cv = tk.Canvas(canvas_card, width=320, height=180,
                        bg=T["card"], highlightthickness=0)
        cv.pack(pady=8, padx=10)

        from analytics.charts import draw_candlestick_pattern
        draw_candlestick_pattern(cv, p["name"].lower())

        # Description cards
        for label, text, color in [
            ("📖 Description",  p["desc"],   T["fg"]),
            ("💡 Interpretation",p["interp"], ptype_color),
        ]:
            card = theme.card_frame(self.cs_detail)
            card.pack(fill="x", pady=3, padx=4)
            tk.Label(card, text=label, bg=T["card"], fg=T["accent"],
                     font=("Segoe UI",10,"bold")).pack(anchor="w", padx=12, pady=(8,2))
            tk.Label(card, text=text, bg=T["card"], fg=color,
                     font=("Segoe UI",10), wraplength=580,
                     justify="left").pack(anchor="w", padx=12, pady=(0,8))

        # Trade tips
        tips_card = theme.card_frame(self.cs_detail)
        tips_card.pack(fill="x", pady=3, padx=4)
        tk.Label(tips_card, text="⚠️ Trading Tips", bg=T["card"],
                 fg=T["orange"], font=("Segoe UI",10,"bold")).pack(
            anchor="w", padx=12, pady=(8,2))
        tips = ("Always confirm with volume. One candle is never enough — "
                "use confluence with support/resistance, trend, and other indicators. "
                "Never trade against the higher timeframe trend.")
        tk.Label(tips_card, text=tips, bg=T["card"], fg=T["muted"],
                 font=("Segoe UI",9), wraplength=580,
                 justify="left").pack(anchor="w", padx=12, pady=(0,8))

    # ── CHART PATTERNS ────────────────────────────────────────────────────────
    def _tab_chart_patterns(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="🔷  Chart Patterns")
        T = theme.get()

        tk.Label(frame, text="Chart Pattern Reference",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",13,"bold")).pack(pady=(10,4), padx=16, anchor="w")

        split = tk.Frame(frame, bg=T["bg"])
        split.pack(fill="both", expand=True, padx=16, pady=4)

        # Left list
        list_frame = tk.Frame(split, bg=T["card"], bd=0,
                               highlightbackground=T["border"],
                               highlightthickness=1, width=220)
        list_frame.pack(side="left", fill="y", padx=(0,8))
        list_frame.pack_propagate(False)

        tk.Label(list_frame, text="Patterns", bg=T["card"], fg=T["accent"],
                 font=("Segoe UI",10,"bold")).pack(pady=(8,4), padx=10, anchor="w")

        self.cp_listbox = tk.Listbox(list_frame, bg=T["card"], fg=T["fg"],
                                      selectbackground=T["accent"],
                                      selectforeground="#ffffff",
                                      borderwidth=0, highlightthickness=0,
                                      font=("Segoe UI",10), activestyle="none",
                                      cursor="hand2")
        for p in CP_PATTERNS:
            self.cp_listbox.insert("end", f"  {p['signal']} {p['name']}")
        self.cp_listbox.pack(fill="both", expand=True, padx=4, pady=4)
        self.cp_listbox.bind("<<ListboxSelect>>", self._on_cp_select)

        # Right detail
        self.cp_detail = tk.Frame(split, bg=T["bg"])
        self.cp_detail.pack(side="left", fill="both", expand=True)

        self.cp_listbox.selection_set(0)
        self._show_cp_pattern(CP_PATTERNS[0])

    def _on_cp_select(self, event):
        sel = self.cp_listbox.curselection()
        if not sel: return
        self._show_cp_pattern(CP_PATTERNS[sel[0]])

    def _show_cp_pattern(self, p):
        T = theme.get()
        for w in self.cp_detail.winfo_children(): w.destroy()

        ptype_color = (T["accent2"] if p["type"]=="Continuation"
                       else T["red"] if "Bearish" in p["signal"]
                       else T["accent2"] if "Bullish" in p["signal"] else T["orange"])

        hdr = tk.Frame(self.cp_detail, bg=T["bg"])
        hdr.pack(fill="x", pady=(0,6))
        tk.Label(hdr, text=f"{p['signal']} {p['name']}", bg=T["bg"],
                 fg=T["accent"], font=("Segoe UI",14,"bold")).pack(side="left")
        tk.Label(hdr, text=f"  [{p['type']}]", bg=T["bg"], fg=T["muted"],
                 font=("Segoe UI",10)).pack(side="left")

        # Canvas
        canvas_card = theme.card_frame(self.cp_detail)
        canvas_card.pack(fill="x", pady=6, padx=4)
        cv = tk.Canvas(canvas_card, width=320, height=180,
                        bg=T["card"], highlightthickness=0)
        cv.pack(pady=8, padx=10)
        from analytics.charts import draw_candlestick_pattern
        draw_candlestick_pattern(cv, p["name"].lower())

        for label, text, color in [
            ("📖 Description",   p["desc"],   T["fg"]),
            ("💡 Trading Signal", p["interp"], ptype_color),
        ]:
            card = theme.card_frame(self.cp_detail)
            card.pack(fill="x", pady=3, padx=4)
            tk.Label(card, text=label, bg=T["card"], fg=T["accent"],
                     font=("Segoe UI",10,"bold")).pack(anchor="w", padx=12, pady=(8,2))
            tk.Label(card, text=text, bg=T["card"], fg=color,
                     font=("Segoe UI",10), wraplength=580,
                     justify="left").pack(anchor="w", padx=12, pady=(0,8))

        # Volume note
        vol_card = theme.card_frame(self.cp_detail)
        vol_card.pack(fill="x", pady=3, padx=4)
        tk.Label(vol_card, text="📊 Volume Confirmation", bg=T["card"],
                 fg=T["orange"], font=("Segoe UI",10,"bold")).pack(
            anchor="w", padx=12, pady=(8,2))
        tk.Label(vol_card,
                 text="Breakouts from chart patterns must be confirmed with above-average volume. "
                      "A breakout on low volume has high failure rate. "
                      "Use the pattern alongside trend analysis and support/resistance levels.",
                 bg=T["card"], fg=T["muted"],
                 font=("Segoe UI",9), wraplength=580,
                 justify="left").pack(anchor="w", padx=12, pady=(0,8))
