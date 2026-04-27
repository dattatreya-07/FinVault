"""
ui/health.py — Financial Health: Score, Recommendations, Goals, Portfolio, PDF
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import database as db
import ui.theme as theme
from utils.engine import (compute_health_score, score_label,
                           generate_recommendations, goal_savings_plan,
                           suggest_investments)


class HealthScreen(tk.Frame):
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
        tk.Label(hdr, text="🏆  Financial Health Dashboard",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",16,"bold")).pack(side="left")

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=12, pady=8)

        self._tab_profile(nb)
        self._tab_score(nb)
        self._tab_recs(nb)
        self._tab_goals(nb)
        self._tab_portfolio(nb)
        self._tab_report(nb)

    # ── USER PROFILE ─────────────────────────────────────────────────────────
    def _tab_profile(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="👤  Profile")
        T = theme.get()

        outer, inner = theme.scrolled_frame(frame)
        outer.pack(fill="both", expand=True)

        tk.Label(inner, text="User Profile (for reports & tax)",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",13,"bold")).pack(padx=16, pady=(14,4), anchor="w")
        tk.Label(inner, text="Optional details used in PDF outputs. Stored offline in Oracle.",
                 bg=T["bg"], fg=T["muted"], font=("Segoe UI",9)).pack(padx=16, anchor="w")

        prof = db.get_user_profile(self.user_id) or {}

        card = theme.card_frame(inner)
        card.pack(fill="x", padx=16, pady=10)

        self.prof_vars = {}
        fields = [
            ("PAN No", "pan_no"),
            ("Aadhaar No", "aadhaar_no"),
            ("Employer Name", "employer_name"),
            ("Designation", "designation"),
            ("Address Line 1", "address_line1"),
            ("Address Line 2", "address_line2"),
            ("City", "city"),
            ("State", "state"),
            ("Pincode", "pincode"),
        ]

        form = tk.Frame(card, bg=T["card"])
        form.pack(fill="x", padx=12, pady=12)
        for i, (lbl, key) in enumerate(fields):
            r = i // 2
            c = (i % 2) * 2
            tk.Label(form, text=lbl, bg=T["card"], fg=T["fg"],
                     font=("Segoe UI",10)).grid(row=r*2, column=c, sticky="w", padx=6, pady=(6,1))
            e = ttk.Entry(form, width=30)
            e.insert(0, str(prof.get(key, "") or ""))
            e.grid(row=r*2+1, column=c, sticky="w", padx=6, pady=(0,6), ipady=3)
            self.prof_vars[key] = e
            form.columnconfigure(c, weight=1)

        btn_row = tk.Frame(card, bg=T["card"])
        btn_row.pack(fill="x", padx=12, pady=(0,12))
        ttk.Button(btn_row, text="💾 Save Profile", style="Accent.TButton",
                   command=self._save_profile).pack(side="left", ipadx=12, ipady=3)

    def _save_profile(self):
        try:
            vals = {k: self.prof_vars[k].get().strip() for k in self.prof_vars}
            if vals.get("pincode") and not vals["pincode"].replace(" ", "").isdigit():
                messagebox.showerror("Validation", "Pincode must be numeric.")
                return
            db.upsert_user_profile(self.user_id, **vals)
            messagebox.showinfo("Saved", "✅ Profile saved.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ── HEALTH SCORE ─────────────────────────────────────────────────────────
    def _tab_score(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="🏆  Health Score")
        T = theme.get()

        score       = compute_health_score(self.user_id)
        label, sclr = score_label(score["total"])

        outer, inner = theme.scrolled_frame(frame)
        outer.pack(fill="both", expand=True)

        # Big score hero card
        hero = theme.card_frame(inner)
        hero.pack(fill="x", padx=20, pady=(16,8))

        left_h = tk.Frame(hero, bg=T["card"])
        left_h.pack(side="left", padx=20, pady=16)
        tk.Label(left_h, text=str(score["total"]), bg=T["card"],
                 fg=sclr, font=("Segoe UI",56,"bold")).pack()
        tk.Label(left_h, text="/ 100", bg=T["card"], fg=T["muted"],
                 font=("Segoe UI",14)).pack()

        right_h = tk.Frame(hero, bg=T["card"])
        right_h.pack(side="left", fill="both", expand=True, pady=16)
        tk.Label(right_h, text="Overall Financial Health", bg=T["card"],
                 fg=T["fg"], font=("Segoe UI",14,"bold")).pack(anchor="w")
        tk.Label(right_h, text=label, bg=T["card"], fg=sclr,
                 font=("Segoe UI",13)).pack(anchor="w", pady=4)

        # Advice blurb
        if score["total"] >= 80:
            advice = "Excellent! Your finances are very well managed. Keep investing and review your goals annually."
        elif score["total"] >= 60:
            advice = "Good job! A few improvements in savings rate or diversification will push you to excellent."
        elif score["total"] >= 40:
            advice = "Average. Focus on increasing savings rate, adding insurance, and starting SIP investments."
        else:
            advice = "Needs improvement. Start with an emergency fund, get insurance, and cut unnecessary expenses."
        tk.Label(right_h, text=advice, bg=T["card"], fg=T["muted"],
                 font=("Segoe UI",9), wraplength=500, justify="left").pack(anchor="w")

        ttk.Button(right_h, text="✅ Improve My Score (Action Plan)", style="Accent.TButton",
                   command=lambda: self._show_score_plan(score)).pack(anchor="w", pady=(8, 0))

        # Score breakdown bars
        tk.Label(inner, text="Score Breakdown", bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",12,"bold")).pack(padx=20, pady=(12,4), anchor="w")

        components = [
            ("💰 Savings Rate (30 pts)",       score["savings_score"],  30, T["accent2"]),
            ("📈 Investment Returns (25 pts)",  score["invest_score"],   25, T["accent"]),
            ("🌐 Diversification (20 pts)",     score["divers_score"],   20, T["orange"]),
            ("💸 Expense Control (25 pts)",     score["expense_score"],  25, T["purple"]),
        ]
        for title, val, mx, color in components:
            row = tk.Frame(inner, bg=T["bg"])
            row.pack(fill="x", padx=20, pady=4)
            tk.Label(row, text=title, bg=T["bg"], fg=T["fg"],
                     font=("Segoe UI",10), width=28, anchor="w").pack(side="left")
            # Bar container
            bar_bg = tk.Frame(row, bg=T["border"], height=14, width=240)
            bar_bg.pack(side="left", padx=8); bar_bg.pack_propagate(False)
            pct = min(1.0, val/mx) if mx else 0
            bar_fg = tk.Frame(bar_bg, bg=color, height=14,
                               width=max(4, int(240*pct)))
            bar_fg.place(x=0, y=0, relheight=1)
            tk.Label(row, text=f"{val:.1f} / {mx}", bg=T["bg"], fg=color,
                     font=("Segoe UI",10,"bold")).pack(side="left", padx=6)

        # Financial summary grid
        tk.Frame(inner, bg=T["border"], height=1).pack(fill="x", padx=20, pady=10)
        tk.Label(inner, text="Financial Summary", bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",12,"bold")).pack(padx=20, anchor="w")

        grid = tk.Frame(inner, bg=T["bg"])
        grid.pack(fill="x", padx=20, pady=8)
        income   = score["income"]
        expense  = score["expense"]
        savings  = max(0, income - expense)
        invested = score["invested"]
        current  = score["current_value"]
        gain     = current - invested

        items = [
            ("Total Income",   f"₹{income:,.0f}",   T["accent2"]),
            ("Total Expense",  f"₹{expense:,.0f}",  T["red"]),
            ("Net Savings",    f"₹{savings:,.0f}",  T["accent"]),
            ("Total Invested", f"₹{invested:,.0f}", T["orange"]),
            ("Current Value",  f"₹{current:,.0f}",  T["accent2"]),
            ("Overall Gain",   f"₹{gain:+,.0f}",
             T["accent2"] if gain >= 0 else T["red"]),
        ]
        for i, (title, val, color) in enumerate(items):
            card = theme.stat_card(grid, title, val, color)
            card.grid(row=i//3, column=i%3, padx=6, pady=4, sticky="ew")
        for c in range(3):
            grid.columnconfigure(c, weight=1)

    def _show_score_plan(self, score: dict):
        income = float(score.get("income") or 0)
        expense = float(score.get("expense") or 0)
        invested = float(score.get("invested") or 0)
        savings = max(0.0, income - expense)
        savings_rate = (savings / income) if income > 0 else 0.0

        # Targets to reach "Good/Excellent"
        target_savings_rate = 0.25
        needed_monthly_cut = 0.0
        if income > 0:
            target_savings = income * target_savings_rate
            needed_monthly_cut = max(0.0, target_savings - savings)

        plan = []
        plan.append(f"Current savings rate: {savings_rate*100:.1f}%")
        if needed_monthly_cut > 0:
            plan.append(f"To reach ~{target_savings_rate*100:.0f}% savings rate, reduce expenses by ~₹{needed_monthly_cut:,.0f} per month (or increase income).")
        else:
            plan.append("Your savings rate is already strong. Focus on diversification and consistent investing.")

        if not db.has_insurance(self.user_id):
            plan.append("Add insurance (health + term). This improves stability and health recommendations.")

        # Investing guideline
        if savings > 0:
            sip = round((savings * 0.3) / 500) * 500
            sip = max(500, sip)
            plan.append(f"Start/Increase SIP: invest ~₹{sip:,.0f}/month from savings (index fund + debt + gold mix).")
        if invested < income * 3:
            plan.append("Build emergency fund first (3–6 months of expenses), then invest more aggressively.")

        # Expense control
        if income > 0 and (expense / income) > 0.7:
            plan.append("Expense ratio is high. Use Monthly Tracker to identify top rising categories (Rent/EMI/Entertainment) and set caps.")

        messagebox.showinfo("Health Score Action Plan", "\n\n".join(plan))

    # ── RECOMMENDATIONS ───────────────────────────────────────────────────────
    def _tab_recs(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="💡  Recommendations")
        T = theme.get()

        outer, inner = theme.scrolled_frame(frame)
        outer.pack(fill="both", expand=True)

        tk.Label(inner, text="Personalised Recommendations",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",13,"bold")).pack(padx=16, pady=(14,4), anchor="w")

        recs = generate_recommendations(self.user_id)
        prio_colors = [T["red"],T["red"],T["orange"],T["accent"],T["accent2"],T["muted"],T["muted"]]

        for rec in recs:
            card = theme.card_frame(inner)
            card.pack(fill="x", padx=16, pady=5)

            hdr_row = tk.Frame(card, bg=T["card"])
            hdr_row.pack(fill="x", padx=12, pady=(10,2))
            pc = prio_colors[min(rec["priority"]-1, 6)]
            tk.Label(hdr_row, text=f"  #{rec['priority']} ", bg=pc, fg="#ffffff",
                     font=("Segoe UI",9,"bold"), relief="flat",
                     padx=4, pady=2).pack(side="left")
            tk.Label(hdr_row, text=f"  {rec['icon']} {rec['title']}",
                     bg=T["card"], fg=T["fg"],
                     font=("Segoe UI",11,"bold")).pack(side="left", padx=6)

            tk.Label(card, text=rec["detail"], bg=T["card"], fg=T["muted"],
                     font=("Segoe UI",9), wraplength=660,
                     justify="left").pack(fill="x", padx=14, pady=3)
            tk.Label(card, text=f"→  {rec['action']}", bg=T["card"],
                     fg=T["accent"], font=("Segoe UI",9,"italic"),
                     wraplength=660).pack(fill="x", padx=14, pady=(0,10))

        # Suggested investments
        tk.Frame(inner, bg=T["border"], height=1).pack(fill="x", padx=16, pady=8)
        tk.Label(inner, text="Suggested Investment Allocation",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",12,"bold")).pack(padx=16, pady=(0,4), anchor="w")

        for sug in suggest_investments(self.user_id):
            card = theme.card_frame(inner)
            card.pack(fill="x", padx=16, pady=4)
            lf = tk.Frame(card, bg=T["card"])
            lf.pack(side="left", fill="both", expand=True, padx=12, pady=8)
            rf = tk.Frame(card, bg=T["card"])
            rf.pack(side="right", padx=14, pady=8)

            tk.Label(lf, text=sug["name"], bg=T["card"], fg=T["accent"],
                     font=("Segoe UI",11,"bold")).pack(anchor="w")
            tk.Label(lf,
                     text=f"[{sug['type']}]  Risk: {sug['risk']}  |  Horizon: {sug['horizon']}",
                     bg=T["card"], fg=T["muted"],
                     font=("Segoe UI",8)).pack(anchor="w")
            tk.Label(lf, text=sug["why"], bg=T["card"], fg=T["fg"],
                     font=("Segoe UI",9), wraplength=520).pack(anchor="w", pady=2)
            tk.Label(rf, text=f"₹{sug['amount']:,.0f}/mo",
                     bg=T["card"], fg=T["accent2"],
                     font=("Segoe UI",13,"bold")).pack()
            tk.Label(rf, text="suggested SIP", bg=T["card"],
                     fg=T["muted"], font=("Segoe UI",8)).pack()

    # ── GOALS ─────────────────────────────────────────────────────────────────
    def _tab_goals(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="🎯  Goals")
        T = theme.get()

        split = tk.Frame(frame, bg=T["bg"])
        split.pack(fill="both", expand=True, padx=12, pady=10)

        # ── Add goal form ──
        form_card = theme.card_frame(split)
        form_card.pack(side="left", fill="y", padx=(0,10), ipadx=8, ipady=8)

        tk.Label(form_card, text="Add New Goal", bg=T["card"],
                 fg=T["accent"], font=("Segoe UI",12,"bold")).pack(
            pady=(10,6), padx=12, anchor="w")

        self.goal_vars = {}
        g_fields = [
            ("Goal Label",          "e.g. Europe Trip",  False, None),
            ("Target Amount (₹)",   "500000",            False, None),
            ("Duration (months)",   "36",                False, None),
            ("Save via",            "",                  True,
             ["SIP","RD","FD","Mutual Fund","Other"]),
            ("Expected Return (%)", "12",                False, None),
        ]
        for label, default, is_combo, opts in g_fields:
            tk.Label(form_card, text=label, bg=T["card"], fg=T["fg"],
                     font=("Segoe UI",10)).pack(anchor="w", padx=12, pady=(6,1))
            if is_combo:
                v = tk.StringVar(value=opts[0])
                ttk.Combobox(form_card, values=opts, textvariable=v,
                             state="readonly", width=22).pack(padx=12, pady=(0,2), anchor="w")
                self.goal_vars[label] = v
            else:
                e = ttk.Entry(form_card, width=24)
                if default: e.insert(0, default)
                e.pack(padx=12, pady=(0,2), anchor="w", ipady=3)
                self.goal_vars[label] = e

        ttk.Button(form_card, text="➕ Add Goal", style="Success.TButton",
                   command=self._add_goal).pack(fill="x", padx=12, pady=(14,6), ipady=4)

        # ── Right: goal list + savings plan ──
        right_f = tk.Frame(split, bg=T["bg"])
        right_f.pack(side="left", fill="both", expand=True)

        tk.Label(right_f, text="Your Goals", bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",11,"bold")).pack(anchor="w", pady=(0,4))

        cols = ("ID","Label","Target","Duration","Type","Return%")
        self.goal_tree = ttk.Treeview(right_f, columns=cols,
                                       show="headings", height=8)
        col_w = {"ID":45,"Label":160,"Target":100,"Duration":90,"Type":80,"Return%":70}
        for c in cols:
            self.goal_tree.heading(c, text=c)
            self.goal_tree.column(c, width=col_w[c], anchor="center")
        sb = ttk.Scrollbar(right_f, orient="vertical", command=self.goal_tree.yview)
        self.goal_tree.configure(yscrollcommand=sb.set)
        self.goal_tree.pack(side="left", fill="x", expand=True)
        sb.pack(side="left", fill="y")

        btn_row = tk.Frame(right_f, bg=T["bg"])
        btn_row.pack(fill="x", pady=4)
        ttk.Button(btn_row, text="📊 Show Plan", style="Accent.TButton",
                   command=self._show_goal_plan).pack(side="left", padx=(0,6))
        ttk.Button(btn_row, text="🗑 Delete", style="Danger.TButton",
                   command=self._del_goal).pack(side="left")

        # Savings plan output panel
        self.plan_frame = tk.Frame(right_f, bg=T["bg"])
        self.plan_frame.pack(fill="both", expand=True, pady=8)

        self._refresh_goals()

    def _add_goal(self):
        try:
            label = self.goal_vars["Goal Label"].get().strip()
            amt   = float(self.goal_vars["Target Amount (₹)"].get())
            dur   = int(self.goal_vars["Duration (months)"].get())
            stype = self.goal_vars["Save via"].get()
            ret   = float(self.goal_vars["Expected Return (%)"].get())
            if not label:
                messagebox.showerror("Validation","Label is required."); return
            if amt <= 0 or dur <= 0:
                messagebox.showerror("Validation","Amount and duration must be positive."); return
            db.add_goal(self.user_id, amt, dur, stype, label, ret)
            self._refresh_goals()
            messagebox.showinfo("Added","Goal added successfully!")
        except ValueError:
            messagebox.showerror("Validation","Enter valid numbers for amount, duration, return.")

    def _del_goal(self):
        sel = self.goal_tree.selection()
        if not sel:
            messagebox.showwarning("Select","Select a goal to delete."); return
        gid = self.goal_tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Delete",f"Delete goal #{gid}?"):
            db.delete_goal(gid)
            self._refresh_goals()

    def _refresh_goals(self):
        self.goal_tree.delete(*self.goal_tree.get_children())
        for g in db.get_goals(self.user_id):
            self.goal_tree.insert("","end", values=(
                g["goal_id"], g["label"],
                f"₹{float(g['goal_amt']):,.0f}",
                f"{g['duration']} mo",
                g["saved_type"],
                f"{g['expected_return']}%"
            ))

    def _show_goal_plan(self):
        sel = self.goal_tree.selection()
        if not sel:
            messagebox.showinfo("Select","Select a goal to show its savings plan."); return
        vals = self.goal_tree.item(sel[0])["values"]
        T    = theme.get()
        for w in self.plan_frame.winfo_children(): w.destroy()
        try:
            amt = float(str(vals[2]).replace("₹","").replace(",",""))
            dur = int(str(vals[3]).replace(" mo",""))
            ret = float(str(vals[5]).replace("%",""))
        except Exception: return

        plan = goal_savings_plan(amt, dur, ret)
        tk.Label(self.plan_frame, text=f"💡 Savings Plan: {vals[1]}",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",12,"bold")).pack(anchor="w", pady=(4,6))

        plan_card = theme.card_frame(self.plan_frame)
        plan_card.pack(fill="x", pady=4)
        rows = [
            ("Monthly SIP",         f"₹{plan['monthly_sip']:,.2f}",       T["accent"]),
            ("Weekly Saving",        f"₹{plan['weekly']:,.2f}",             T["accent2"]),
            ("Daily Saving",         f"₹{plan['daily']:,.2f}",              T["orange"]),
            ("Lumpsum Equivalent",   f"₹{plan['lumpsum']:,.2f}",            T["purple"]),
            ("Total SIP Invested",   f"₹{plan['total_invested_sip']:,.2f}", T["fg"]),
            ("Returns (Interest)",   f"₹{plan['total_returns_sip']:,.2f}",  T["accent2"]),
        ]
        for label, val, color in rows:
            row = tk.Frame(plan_card, bg=T["card"])
            row.pack(fill="x", padx=12, pady=3)
            tk.Label(row, text=label+":", bg=T["card"], fg=T["muted"],
                     font=("Segoe UI",10), width=22, anchor="w").pack(side="left")
            tk.Label(row, text=val, bg=T["card"], fg=color,
                     font=("Segoe UI",11,"bold")).pack(side="left")

    # ── PORTFOLIO ─────────────────────────────────────────────────────────────
    def _tab_portfolio(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="📦  Portfolio")
        T = theme.get()

        outer, inner = theme.scrolled_frame(frame)
        outer.pack(fill="both", expand=True)

        # ── Add Investment Form ──
        tk.Label(inner, text="➕  Add New Investment",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",12,"bold")).pack(padx=16, pady=(12,6), anchor="w")

        form_row = tk.Frame(inner, bg=T["bg"])
        form_row.pack(fill="x", padx=16, pady=(0,8))

        form_card = tk.Frame(form_row, bg=T["card"], bd=0,
                             highlightbackground=T["border"], highlightthickness=1)
        form_card.pack(fill="x", ipadx=8, ipady=8)

        fields_frame = tk.Frame(form_card, bg=T["card"])
        fields_frame.pack(fill="x", padx=12, pady=8)

        self.invest_vars = {}

        # Row 1
        r1 = tk.Frame(fields_frame, bg=T["card"])
        r1.pack(fill="x", pady=2)

        tk.Label(r1, text="Instrument Type:", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).pack(side="left", padx=(0,4))
        inv_types = ["Stock","Mutual Fund","Bond","FD","Gold","Crypto","PPF","NPS","Other"]
        self.invest_vars["type"] = tk.StringVar(value=inv_types[0])
        ttk.Combobox(r1, values=inv_types, textvariable=self.invest_vars["type"],
                     state="readonly", width=14).pack(side="left", padx=(0,12))

        tk.Label(r1, text="Amount (₹):", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).pack(side="left", padx=(0,4))
        amt_e = ttk.Entry(r1, width=12)
        amt_e.pack(side="left", padx=(0,12), ipady=3)
        self.invest_vars["amount"] = amt_e

        tk.Label(r1, text="Est. Return %:", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).pack(side="left", padx=(0,4))
        ret_e = ttk.Entry(r1, width=8)
        ret_e.insert(0, "12")
        ret_e.pack(side="left", padx=(0,12), ipady=3)
        self.invest_vars["return_pct"] = ret_e

        # Row 2
        r2 = tk.Frame(fields_frame, bg=T["card"])
        r2.pack(fill="x", pady=2)

        tk.Label(r2, text="Date (YYYY-MM-DD):", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).pack(side="left", padx=(0,4))
        from datetime import date as dt_date
        date_e = ttk.Entry(r2, width=14)
        date_e.insert(0, str(dt_date.today()))
        date_e.pack(side="left", padx=(0,12), ipady=3)
        self.invest_vars["date"] = date_e

        tk.Label(r2, text="Status:", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).pack(side="left", padx=(0,4))
        statuses = ["Active","Closed","Matured"]
        self.invest_vars["status"] = tk.StringVar(value=statuses[0])
        ttk.Combobox(r2, values=statuses, textvariable=self.invest_vars["status"],
                     state="readonly", width=10).pack(side="left", padx=(0,12))

        ttk.Button(r2, text="➕ Add Investment", style="Success.TButton",
                   command=self._add_investment).pack(side="left", padx=8, ipady=2)

        # ── Charts ──
        chart_row = tk.Frame(inner, bg=T["bg"])
        chart_row.pack(fill="x", padx=16, pady=8)
        chart_row.columnconfigure(0, weight=1)
        chart_row.columnconfigure(1, weight=1)

        from analytics.charts import portfolio_allocation_pie, pnl_chart

        left_c = tk.Frame(chart_row, bg=T["bg"])
        left_c.grid(row=0, column=0, sticky="nsew", padx=(0,4))
        right_c = tk.Frame(chart_row, bg=T["bg"])
        right_c.grid(row=0, column=1, sticky="nsew", padx=(4,0))

        try:
            w = portfolio_allocation_pie(self.user_id, left_c)
            if w:
                w.pack(fill="both", expand=True)
            else:
                tk.Label(left_c,
                         text="No investments yet.\nAdd investments to see your portfolio.",
                         bg=T["bg"], fg=T["muted"],
                         font=("Segoe UI",10), justify="center").pack(expand=True)
        except Exception as e:
            tk.Label(left_c, text=f"Chart error:\n{e}", bg=T["bg"],
                     fg=T["red"], font=("Segoe UI",9), wraplength=250).pack(expand=True)

        try:
            w2 = pnl_chart(self.user_id, right_c)
            if w2:
                w2.pack(fill="both", expand=True)
            else:
                tk.Label(right_c,
                         text="No P&L data yet.",
                         bg=T["bg"], fg=T["muted"],
                         font=("Segoe UI",10), justify="center").pack(expand=True)
        except Exception as e:
            tk.Label(right_c, text=f"P&L chart error:\n{e}", bg=T["bg"],
                     fg=T["red"], font=("Segoe UI",9), wraplength=250).pack(expand=True)

        # ── Summary stats ──
        invs    = db.get_investments(self.user_id)
        total_i = sum(float(r["investment_amt"]) for r in invs)
        total_c = sum(float(r["current_value"])  for r in invs)
        total_g = total_c - total_i
        pct     = (total_g / total_i * 100) if total_i > 0 else 0

        stats = tk.Frame(inner, bg=T["bg"])
        stats.pack(fill="x", padx=16, pady=(0,6))
        for col, (title, val, color) in enumerate([
            ("Total Invested",   f"₹{total_i:,.0f}", T["orange"]),
            ("Current Value",    f"₹{total_c:,.0f}", T["accent2"]),
            ("Total Gain/Loss",  f"₹{total_g:+,.0f}",
             T["accent2"] if total_g >= 0 else T["red"]),
            ("Overall Return",   f"{pct:+.2f}%",
             T["accent2"] if pct >= 0 else T["red"]),
        ]):
            card = theme.stat_card(stats, title, val, color)
            card.grid(row=0, column=col, padx=6, pady=4, sticky="ew")
            stats.columnconfigure(col, weight=1)

        # ── Investments table ──
        tk.Label(inner, text="Investment Details",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",11,"bold")).pack(anchor="w", padx=16)

        tbl_frame = tk.Frame(inner, bg=T["bg"])
        tbl_frame.pack(fill="both", expand=True, padx=16, pady=(4,8))

        cols = ("ID","Type","Invested","Current Value","Gain/Loss","Return%","Status","Date")
        self.invest_tree = ttk.Treeview(tbl_frame, columns=cols, show="headings", height=8)
        col_w = {"ID":45,"Type":90,"Invested":110,"Current Value":110,
                 "Gain/Loss":100,"Return%":80,"Status":80,"Date":100}
        for c in cols:
            self.invest_tree.heading(c, text=c)
            self.invest_tree.column(c, width=col_w[c], anchor="center")

        sb = ttk.Scrollbar(tbl_frame, orient="vertical", command=self.invest_tree.yview)
        self.invest_tree.configure(yscrollcommand=sb.set)
        self.invest_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")

        btn_row = tk.Frame(inner, bg=T["bg"])
        btn_row.pack(fill="x", padx=16, pady=(0,8))
        ttk.Button(btn_row, text="🗑  Delete Selected Investment",
                   style="Danger.TButton",
                   command=self._del_investment).pack(side="left")

        self._refresh_investments()

    def _add_investment(self):
        """Add a new investment with estimated return percentage."""
        try:
            itype   = self.invest_vars["type"].get()
            amt_s   = self.invest_vars["amount"].get().strip()
            ret_s   = self.invest_vars["return_pct"].get().strip()
            idate   = self.invest_vars["date"].get().strip()
            status  = self.invest_vars["status"].get()

            if not amt_s:
                messagebox.showerror("Validation", "Amount is required."); return
            amount = float(amt_s)
            if amount <= 0:
                messagebox.showerror("Validation", "Amount must be positive."); return
            ret_pct = float(ret_s) if ret_s else 12.0

            # Calculate estimated current value based on return %
            # Simple: current = invested * (1 + return_pct/100)
            from datetime import datetime as dt_cls
            try:
                inv_date = dt_cls.strptime(idate, "%Y-%m-%d")
                days_held = (dt_cls.now() - inv_date).days
                years_held = max(days_held / 365.0, 0)
                current_value = amount * (1 + ret_pct / 100.0) ** years_held
            except Exception:
                current_value = amount * (1 + ret_pct / 100.0)

            db.add_investment(self.user_id, itype, 0, amount,
                              idate, round(current_value, 2), status)
            self._refresh_investments()
            self.invest_vars["amount"].delete(0, "end")
            messagebox.showinfo("Success", f"Investment of ₹{amount:,.0f} in {itype} added!")
        except ValueError:
            messagebox.showerror("Validation", "Enter valid numbers for amount and return %.")

    def _del_investment(self):
        """Delete selected investment."""
        if not hasattr(self, 'invest_tree'):
            return
        sel = self.invest_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select an investment to delete."); return
        iid = self.invest_tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Delete", f"Delete investment #{iid}?"):
            db.delete_investment(iid)
            self._refresh_investments()

    def _refresh_investments(self):
        """Refresh the investment table."""
        if not hasattr(self, 'invest_tree'):
            return
        self.invest_tree.delete(*self.invest_tree.get_children())
        invs = db.get_investments(self.user_id)
        for r in invs:
            inv  = float(r["investment_amt"])
            cur  = float(r["current_value"])
            gain = cur - inv
            pct2 = (gain / inv * 100) if inv > 0 else 0
            tag  = "gain" if gain >= 0 else "loss"
            self.invest_tree.insert("","end", values=(
                r["invest_id"], r["instrument_type"],
                f"₹{inv:,.0f}", f"₹{cur:,.0f}",
                f"₹{gain:+,.0f}", f"{pct2:+.1f}%",
                r["status"], str(r["invest_date"])[:10]
            ), tags=(tag,))

        T = theme.get()
        self.invest_tree.tag_configure("gain", foreground=T["accent2"])
        self.invest_tree.tag_configure("loss", foreground=T["red"])

    # ── PDF REPORT ────────────────────────────────────────────────────────────
    def _tab_report(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="📄  PDF Report")
        T = theme.get()

        center = tk.Frame(frame, bg=T["bg"])
        center.pack(expand=True)

        tk.Label(center, text="📄  Generate Financial Report",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",16,"bold")).pack(pady=(40,8))
        tk.Label(center,
                 text="Creates a comprehensive PDF including:\n"
                      "• User profile & financial summary\n"
                      "• Health score with component breakdown\n"
                      "• Portfolio investment table\n"
                      "• Goal tracker\n"
                      "• Top 5 personalised recommendations",
                 bg=T["bg"], fg=T["fg"],
                 font=("Segoe UI",10), justify="center").pack(pady=8)

        self.pdf_path_var = tk.StringVar()
        path_row = tk.Frame(center, bg=T["bg"])
        path_row.pack(pady=10)
        ttk.Entry(path_row, textvariable=self.pdf_path_var, width=44).pack(
            side="left", padx=4, ipady=3)
        ttk.Button(path_row, text="📁 Browse", style="Accent.TButton",
                   command=self._browse_pdf).pack(side="left")

        ttk.Button(center, text="📥  Generate & Save PDF Report",
                   style="Success.TButton",
                   command=self._gen_pdf).pack(pady=16, ipadx=24, ipady=6)

        ttk.Button(center, text="🧾  Generate Form-16 (Tax PDF)",
                   style="Accent.TButton",
                   command=self._gen_form16).pack(pady=(0, 10), ipadx=18, ipady=4)

        self.pdf_status = tk.Label(center, text="", bg=T["bg"],
                                    fg=T["accent2"], font=("Segoe UI",10))
        self.pdf_status.pack()

    def _browse_pdf(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF","*.pdf")],
            initialfile=f"FinVault_Report_{self.user_id}.pdf")
        if path:
            self.pdf_path_var.set(path)

    def _gen_pdf(self):
        try:
            from reports.pdf_report import generate_report
            path  = self.pdf_path_var.get().strip() or None
            saved = generate_report(self.user_id, path)
            self.pdf_status.config(text=f"✅ Saved: {saved}")
            messagebox.showinfo("Success", f"Report saved:\n{saved}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _gen_form16(self):
        try:
            from reports.form16_report import generate_form16
            saved = generate_form16(self.user_id, None)
            self.pdf_status.config(text=f"✅ Form-16 Saved: {saved}")
            messagebox.showinfo("Success", f"Form-16 saved:\n{saved}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
