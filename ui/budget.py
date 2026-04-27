"""
ui/budget.py — Budget: Income, Expense, Overview with charts
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from datetime import datetime as dt
import database as db
import ui.theme as theme


class BudgetScreen(tk.Frame):
    def __init__(self, parent, user_id):
        super().__init__(parent)
        self.user_id = user_id
        T = theme.get()
        self.configure(bg=T["bg"])
        self._build()

    def _build(self):
        T = theme.get()
        # Page title
        hdr = tk.Frame(self, bg=T["bg"])
        hdr.pack(fill="x", padx=20, pady=(14, 0))
        tk.Label(hdr, text="💰  Budget & Expense Tracker",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI", 16, "bold")).pack(side="left")

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=12, pady=8)

        self._tab_overview(nb)
        self._tab_salary(nb)
        self._tab_tax(nb)
        self._tab_monthly_tracker(nb)
        self._tab_simulator(nb)
        self._tab_income(nb)
        self._tab_expense(nb)

    # ── OVERVIEW ─────────────────────────────────────────────────────────────
    def _tab_overview(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="📊  Overview")
        T = theme.get()

        income  = float(db.get_total_income(self.user_id) or 0)
        expense = float(db.get_total_expense(self.user_id) or 0)
        savings     = max(0.0, income - expense)
        sav_rate    = (savings / income * 100) if income > 0 else 0

        # ── Stat cards row ──
        stats = tk.Frame(frame, bg=T["bg"])
        stats.pack(fill="x", padx=16, pady=(12, 6))

        for col, (title, val, color) in enumerate([
            ("Total Income",  f"₹{income:,.0f}",   T["accent2"]),
            ("Total Expense", f"₹{expense:,.0f}",  T["red"]),
            ("Net Savings",   f"₹{savings:,.0f}",  T["accent"]),
            ("Savings Rate",  f"{sav_rate:.1f}%",  T["orange"]),
        ]):
            card = theme.stat_card(stats, title, val, color)
            card.grid(row=0, column=col, padx=6, pady=4, sticky="ew")
            stats.columnconfigure(col, weight=1)

        # ── Charts row ──
        charts = tk.Frame(frame, bg=T["bg"])
        charts.pack(fill="both", expand=True, padx=16, pady=4)
        charts.columnconfigure(0, weight=1)
        charts.columnconfigure(1, weight=1)

        left  = tk.Frame(charts, bg=T["bg"])
        left.grid(row=0, column=0, sticky="nsew", padx=(0,4))
        right = tk.Frame(charts, bg=T["bg"])
        right.grid(row=0, column=1, sticky="nsew", padx=(4,0))

        from analytics.charts import income_expense_chart, expense_breakdown_pie, monthly_income_expense_bar
        try:
            w = income_expense_chart(self.user_id, left)
            if w: w.pack(fill="both", expand=True)
        except Exception as e:
            tk.Label(left, text=f"Chart error:\n{e}", bg=T["bg"], fg=T["red"],
                     font=("Segoe UI",9), wraplength=250).pack(expand=True)

        try:
            w2 = expense_breakdown_pie(self.user_id, right)
            if w2:
                w2.pack(fill="both", expand=True)
            else:
                tk.Label(right, text="No expense data.\nAdd expenses in the Expenses tab.",
                         bg=T["bg"], fg=T["muted"], font=("Segoe UI",10),
                         justify="center").pack(expand=True)
        except Exception as e:
            tk.Label(right, text=f"Chart error:\n{e}", bg=T["bg"], fg=T["red"],
                     font=("Segoe UI",9), wraplength=250).pack(expand=True)

        trend_frame = tk.Frame(frame, bg=T["bg"])
        trend_frame.pack(fill="x", padx=16, pady=(0,8))
        try:
            w3 = monthly_income_expense_bar(self.user_id, trend_frame)
            if w3:
                w3.pack(fill="both", expand=True)
            else:
                tk.Label(trend_frame,
                         text="No monthly data yet. Add income and expense entries to see the comparison chart.",
                         bg=T["bg"], fg=T["muted"], font=("Segoe UI",9)).pack(pady=4)
        except Exception as e:
            tk.Label(trend_frame, text=f"Chart error: {e}",
                     bg=T["bg"], fg=T["red"], font=("Segoe UI",9)).pack()

    # ── INCOME ───────────────────────────────────────────────────────────────
    def _tab_income(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="💵  Income")
        T = theme.get()

        # Split: form left, table right
        pane = tk.Frame(frame, bg=T["bg"])
        pane.pack(fill="both", expand=True, padx=12, pady=10)

        # ── Form ──
        form_outer = tk.Frame(pane, bg=T["card"], bd=0,
                              highlightbackground=T["border"], highlightthickness=1)
        form_outer.pack(side="left", fill="y", padx=(0,10), ipadx=10, ipady=10)

        tk.Label(form_outer, text="Add New Income",
                 bg=T["card"], fg=T["accent"],
                 font=("Segoe UI",12,"bold")).pack(pady=(10,8), padx=14, anchor="w")

        self.inc_vars = {}
        fields = [
            ("Source",               "e.g. Salary, Freelance", False, None),
            ("Amount (₹)",           "e.g. 75000",             False, None),
            ("Income Type",          "",                        True,
             ["Salary","Business","Passive","Rental","Dividends","Other"]),
            ("Date (YYYY-MM-DD)",    str(date.today()),         False, None),
        ]
        for label, placeholder, is_combo, opts in fields:
            tk.Label(form_outer, text=label, bg=T["card"], fg=T["fg"],
                     font=("Segoe UI",10)).pack(anchor="w", padx=14, pady=(6,1))
            if is_combo:
                v = tk.StringVar(value=opts[0])
                cb = ttk.Combobox(form_outer, values=opts, textvariable=v,
                                  state="readonly", width=22)
                cb.pack(padx=14, pady=(0,2), anchor="w")
                self.inc_vars[label] = v
            else:
                e = ttk.Entry(form_outer, width=24)
                if placeholder and label != "Source":
                    e.insert(0, placeholder)
                e.pack(padx=14, pady=(0,2), anchor="w", ipady=3)
                self.inc_vars[label] = e

        btn_frame = tk.Frame(form_outer, bg=T["card"])
        btn_frame.pack(fill="x", padx=14, pady=(14,4))
        ttk.Button(btn_frame, text="➕  Add Income", style="Success.TButton",
                   command=self._add_income).pack(fill="x", ipady=4)

        # Import/Export
        io_frame = tk.Frame(form_outer, bg=T["card"])
        io_frame.pack(fill="x", padx=14, pady=4)
        ttk.Button(io_frame, text="📥 Import CSV", style="Accent.TButton",
                   command=self._import_csv).pack(side="left", padx=(0,4))
        ttk.Button(io_frame, text="📤 Export CSV", style="Accent.TButton",
                   command=self._export_csv).pack(side="left")

        # ── Table ──
        table_frame = tk.Frame(pane, bg=T["bg"])
        table_frame.pack(side="left", fill="both", expand=True)

        tk.Label(table_frame, text="Income History",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",11,"bold")).pack(anchor="w", pady=(0,6))

        cols = ("ID", "Source", "Amount", "Type", "Date")
        self.inc_tree = ttk.Treeview(table_frame, columns=cols,
                                      show="headings", height=16)
        widths = {"ID":50, "Source":160, "Amount":100, "Type":100, "Date":110}
        for c in cols:
            self.inc_tree.heading(c, text=c)
            self.inc_tree.column(c, width=widths[c], anchor="center")

        sb = ttk.Scrollbar(table_frame, orient="vertical",
                            command=self.inc_tree.yview)
        self.inc_tree.configure(yscrollcommand=sb.set)
        self.inc_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")

        ttk.Button(table_frame, text="🗑  Delete Selected",
                   style="Danger.TButton",
                   command=self._del_income).pack(pady=6, anchor="w")

        self._refresh_income()

    def _add_income(self):
        T = theme.get()
        try:
            source = self.inc_vars["Source"].get().strip()
            amt_s  = self.inc_vars["Amount (₹)"].get().strip()
            itype  = self.inc_vars["Income Type"].get()
            idate  = self.inc_vars["Date (YYYY-MM-DD)"].get().strip()
            if not source:
                messagebox.showerror("Validation", "Source cannot be empty."); return
            if not amt_s:
                messagebox.showerror("Validation", "Amount cannot be empty."); return
            amount = float(amt_s)
            if amount <= 0:
                messagebox.showerror("Validation", "Amount must be positive."); return
            db.add_income(self.user_id, source, amount, itype, idate)
            self._refresh_income()
            # Clear source & amount fields
            self.inc_vars["Source"].delete(0, "end")
            self.inc_vars["Amount (₹)"].delete(0, "end")
            messagebox.showinfo("Success", f"Income of ₹{amount:,.0f} added!")
        except ValueError:
            messagebox.showerror("Validation", "Amount must be a valid number.")

    def _del_income(self):
        sel = self.inc_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a row to delete."); return
        iid = self.inc_tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Delete", f"Delete income record #{iid}?"):
            db.delete_income(iid)
            self._refresh_income()

    def _refresh_income(self):
        self.inc_tree.delete(*self.inc_tree.get_children())
        total = 0.0
        for r in db.get_incomes(self.user_id):
            amt = float(r["amount"])
            total += amt
            self.inc_tree.insert("", "end", values=(
                r["income_id"], r["source"],
                f"₹{amt:,.0f}", r["income_type"],
                str(r["income_date"])[:10]
            ))
        # Total row
        if total > 0:
            self.inc_tree.insert("", "end", values=("", "── TOTAL ──",
                f"₹{total:,.0f}", "", ""), tags=("total",))
            self.inc_tree.tag_configure("total",
                foreground=theme.get()["accent"], font=("Segoe UI",10,"bold"))

    def _import_csv(self):
        from utils.file_io import import_income_csv
        import_income_csv(self.user_id)
        self._refresh_income()

    def _export_csv(self):
        from utils.file_io import export_income_csv
        export_income_csv(self.user_id)

    # ── SALARY ──────────────────────────────────────────────────────────────
    def _tab_salary(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="🧾  Salary")
        T = theme.get()

        outer, inner = theme.scrolled_frame(frame)
        outer.pack(fill="both", expand=True)

        tk.Label(inner, text="Salary Details (used for Tax module)",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",13,"bold")).pack(pady=(14,6), padx=20, anchor="w")
        tk.Label(inner,
                 text="Enter salary components here. HRA/DA are part of salary_details (not expenses).",
                 bg=T["bg"], fg=T["muted"], font=("Segoe UI",9),
                 wraplength=760, justify="left").pack(padx=20, anchor="w")

        sal = db.get_salary_details(self.user_id) or {}
        self.sal_vars = {}

        card = theme.card_frame(inner)
        card.pack(fill="x", padx=20, pady=12)

        form = tk.Frame(card, bg=T["card"])
        form.pack(fill="x", padx=14, pady=12)

        def add_field(row, col, label, key, default="0"):
            tk.Label(form, text=label, bg=T["card"], fg=T["fg"],
                     font=("Segoe UI",10)).grid(row=row, column=col, sticky="w", padx=6, pady=(6,1))
            e = ttk.Entry(form, width=18)
            e.insert(0, str(int(float(sal.get(key, default) or 0))))
            e.grid(row=row+1, column=col, sticky="w", padx=6, pady=(0,6), ipady=3)
            self.sal_vars[key] = e

        add_field(0, 0, "Basic Salary (₹)", "basic_salary")
        add_field(0, 1, "HRA (₹)", "hra")
        add_field(0, 2, "DA (₹)", "da")
        add_field(0, 3, "Other Allowance (₹)", "other_allowance")

        for c in range(4):
            form.columnconfigure(c, weight=1)

        self.sal_gross_var = tk.StringVar(value="Gross Salary: ₹0")
        tk.Label(card, textvariable=self.sal_gross_var,
                 bg=T["card"], fg=T["accent2"],
                 font=("Segoe UI",12,"bold")).pack(anchor="w", padx=14, pady=(0,8))

        btn_row = tk.Frame(card, bg=T["card"])
        btn_row.pack(fill="x", padx=14, pady=(0,12))
        ttk.Button(btn_row, text="💾  Save Salary Details",
                   style="Accent.TButton",
                   command=self._save_salary).pack(side="left", ipadx=16, ipady=3)

        for e in self.sal_vars.values():
            e.bind("<KeyRelease>", lambda ev: self._update_salary_gross())
        self._update_salary_gross()

    def _update_salary_gross(self):
        total = 0.0
        for e in getattr(self, "sal_vars", {}).values():
            try:
                v = float(e.get().strip() or 0)
                total += max(0.0, v)
            except Exception:
                pass
        if hasattr(self, "sal_gross_var"):
            self.sal_gross_var.set(f"Gross Salary: ₹{total:,.0f}")

    def _save_salary(self):
        try:
            def num(key):
                s = self.sal_vars[key].get().strip()
                if s == "":
                    messagebox.showerror("Validation", "All salary fields are required."); raise ValueError()
                v = float(s)
                if v < 0:
                    messagebox.showerror("Validation", "Salary values cannot be negative."); raise ValueError()
                return v

            basic = num("basic_salary")
            hra   = num("hra")
            da    = num("da")
            other = num("other_allowance")
            gross = basic + hra + da + other
            db.upsert_salary_details(self.user_id, basic, hra, da, other, gross)
            self._update_salary_gross()
            messagebox.showinfo("Saved", "✅ Salary details saved.")
        except ValueError:
            # messagebox already shown
            return

    # ── TAX ──────────────────────────────────────────────────────────────
    def _tab_tax(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="🧮  Tax")
        T = theme.get()

        outer, inner = theme.scrolled_frame(frame)
        outer.pack(fill="both", expand=True)

        tk.Label(inner, text="Income Tax (Realistic Calculator)",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",13,"bold")).pack(pady=(14,6), padx=20, anchor="w")
        tk.Label(inner,
                 text="Offline income tax calculation with FY, regime, standard deduction, HRA exemption and common deductions.",
                 bg=T["bg"], fg=T["muted"], font=("Segoe UI",9),
                 wraplength=760, justify="left").pack(padx=20, anchor="w")

        card = theme.card_frame(inner)
        card.pack(fill="x", padx=20, pady=12)

        self.tax_vars = {}

        grid = tk.Frame(card, bg=T["card"])
        grid.pack(fill="x", padx=14, pady=12)

        # FY + Regime
        tk.Label(grid, text="Financial Year", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).grid(row=0, column=0, sticky="w", padx=6, pady=(6,1))
        today = date.today()
        fy_start = today.year if today.month >= 4 else today.year - 1
        fy_default = f"{fy_start}-{str(fy_start+1)[-2:]}"
        fy_opts = [fy_default, f"{fy_start-1}-{str(fy_start)[-2:]}", f"{fy_start+1}-{str(fy_start+2)[-2:]}"]
        self.tax_vars["fy"] = tk.StringVar(value=fy_default)
        ttk.Combobox(grid, values=fy_opts, textvariable=self.tax_vars["fy"],
                     state="readonly", width=14).grid(row=1, column=0, sticky="w", padx=6, pady=(0,6))

        tk.Label(grid, text="Tax Regime", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).grid(row=0, column=1, sticky="w", padx=6, pady=(6,1))
        self.tax_vars["regime"] = tk.StringVar(value="New")
        ttk.Combobox(grid, values=["New", "Old"], textvariable=self.tax_vars["regime"],
                     state="readonly", width=14).grid(row=1, column=1, sticky="w", padx=6, pady=(0,6))

        tk.Label(grid, text="Calculation Date (YYYY-MM-DD)", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).grid(row=0, column=2, sticky="w", padx=6, pady=(6,1))
        dt_e = ttk.Entry(grid, width=18)
        dt_e.insert(0, str(today))
        dt_e.grid(row=1, column=2, sticky="w", padx=6, pady=(0,6), ipady=3)
        self.tax_vars["created_at"] = dt_e

        # HRA section
        tk.Label(grid, text="Rent Paid (Annual) ₹", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).grid(row=2, column=0, sticky="w", padx=6, pady=(10,1))
        rent_e = ttk.Entry(grid, width=18)
        rent_e.insert(0, "0")
        rent_e.grid(row=3, column=0, sticky="w", padx=6, pady=(0,6), ipady=3)
        self.tax_vars["rent_paid"] = rent_e

        tk.Label(grid, text="HRA Received (Annual) ₹ (0 = auto from Salary)", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).grid(row=2, column=1, sticky="w", padx=6, pady=(10,1))
        hra_e = ttk.Entry(grid, width=18)
        hra_e.insert(0, "0")
        hra_e.grid(row=3, column=1, sticky="w", padx=6, pady=(0,6), ipady=3)
        self.tax_vars["hra_received"] = hra_e

        tk.Label(grid, text="Metro City?", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).grid(row=2, column=2, sticky="w", padx=6, pady=(10,1))
        self.tax_vars["is_metro"] = tk.StringVar(value="No")
        ttk.Combobox(grid, values=["No", "Yes"], textvariable=self.tax_vars["is_metro"],
                     state="readonly", width=10).grid(row=3, column=2, sticky="w", padx=6, pady=(0,6))

        # Deductions
        tk.Label(grid, text="80C (max 1.5L) ₹", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).grid(row=4, column=0, sticky="w", padx=6, pady=(10,1))
        d80c = ttk.Entry(grid, width=18); d80c.insert(0, "0")
        d80c.grid(row=5, column=0, sticky="w", padx=6, pady=(0,6), ipady=3)
        self.tax_vars["d80c"] = d80c

        tk.Label(grid, text="80D (Health Ins.) ₹", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).grid(row=4, column=1, sticky="w", padx=6, pady=(10,1))
        d80d = ttk.Entry(grid, width=18); d80d.insert(0, "0")
        d80d.grid(row=5, column=1, sticky="w", padx=6, pady=(0,6), ipady=3)
        self.tax_vars["d80d"] = d80d

        tk.Label(grid, text="NPS 80CCD(1B) ₹", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).grid(row=4, column=2, sticky="w", padx=6, pady=(10,1))
        dnps = ttk.Entry(grid, width=18); dnps.insert(0, "0")
        dnps.grid(row=5, column=2, sticky="w", padx=6, pady=(0,6), ipady=3)
        self.tax_vars["dnps"] = dnps

        tk.Label(grid, text="Other deductions ₹", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).grid(row=6, column=0, sticky="w", padx=6, pady=(10,1))
        doth = ttk.Entry(grid, width=18); doth.insert(0, "0")
        doth.grid(row=7, column=0, sticky="w", padx=6, pady=(0,6), ipady=3)
        self.tax_vars["dother"] = doth

        for c in range(3):
            grid.columnconfigure(c, weight=1)

        btn_row = tk.Frame(card, bg=T["card"])
        btn_row.pack(fill="x", padx=14, pady=(0,12))
        ttk.Button(btn_row, text="🧮  Calculate & Save",
                   style="Success.TButton",
                   command=self._calc_tax).pack(side="left", ipadx=14, ipady=3)

        self.tax_out_var = tk.StringVar(value="No calculation yet.")
        tk.Label(card, textvariable=self.tax_out_var, bg=T["card"], fg=T["accent2"],
                 font=("Segoe UI",11,"bold"), justify="left").pack(anchor="w", padx=14, pady=(0,12))

    def _calc_tax(self):
        sal = db.get_salary_details(self.user_id)
        if not sal:
            messagebox.showerror("Salary Required", "Please save Salary Details first (Salary tab).")
            return

        try:
            fy = self.tax_vars["fy"].get().strip()
            regime = self.tax_vars["regime"].get().strip()
            created_at = self.tax_vars["created_at"].get().strip()
            if created_at == "":
                messagebox.showerror("Validation", "Date cannot be empty.")
                return
            # Validate date format
            dt.strptime(created_at, "%Y-%m-%d")

            def num_entry(key):
                s = self.tax_vars[key].get().strip()
                v = float(s) if s != "" else 0.0
                if v < 0:
                    raise ValueError()
                return v

            rent_paid = num_entry("rent_paid")
            hra_received = num_entry("hra_received")
            d80c = num_entry("d80c")
            d80d = num_entry("d80d")
            dnps = num_entry("dnps")
            dother = num_entry("dother")
            is_metro = 1 if self.tax_vars["is_metro"].get() == "Yes" else 0

            # Salary is stored as MONTHLY in Salary tab; tax works on ANNUAL income.
            monthly_gross = float(sal.get("gross_salary") or 0.0)
            monthly_basic_plus_da = float(sal.get("basic_salary") or 0.0) + float(sal.get("da") or 0.0)
            annual_gross = monthly_gross * 12.0
            annual_basic_plus_da = monthly_basic_plus_da * 12.0

            # If HRA Received annual is left as 0, auto-derive from monthly HRA
            if hra_received == 0.0:
                hra_received = float(sal.get("hra") or 0.0) * 12.0

            # Standard deduction (commonly applicable for salaried)
            standard_deduction = 50000.0

            # HRA exemption (old regime). Under new regime, typically not allowed; we'll compute but ignore.
            hra_exempt = self._hra_exemption(hra_received, rent_paid, annual_basic_plus_da, is_metro)

            # Deductions caps
            d80c_eff = min(d80c, 150000.0)
            dnps_eff = min(dnps, 50000.0)
            d80d_eff = d80d
            dother_eff = dother

            if regime == "New":
                # Conservative rule: only standard deduction considered here (common for new regime).
                allowed_deductions = 0.0
                hra_allowed = 0.0
            else:
                allowed_deductions = d80c_eff + d80d_eff + dnps_eff + dother_eff
                hra_allowed = hra_exempt

            taxable = max(0.0, annual_gross - standard_deduction - hra_allowed - allowed_deductions)

            tax_before = self._tax_slabs(taxable, regime=regime)
            rebate = self._rebate_87a(taxable, regime=regime, tax=tax_before)
            tax_after = max(0.0, tax_before - rebate)
            cess = round(tax_after * 0.04, 2)
            total = round(tax_after + cess, 2)

            calc_id = db.add_tax_calculation(self.user_id, taxable, tax_after, cess, total, created_at)
            db.add_tax_calculation_details(
                calc_id=calc_id,
                user_id=self.user_id,
                fy=fy,
                regime=regime,
                gross_salary=annual_gross,
                standard_deduction=standard_deduction,
                basic_plus_da=annual_basic_plus_da,
                hra_received=hra_received,
                rent_paid=rent_paid,
                is_metro=is_metro,
                hra_exempt=hra_exempt,
                deduction_80c=d80c_eff,
                deduction_80d=d80d_eff,
                deduction_nps_80ccd1b=dnps_eff,
                other_deductions=dother_eff,
                taxable_income=taxable,
                tax_before_rebate=tax_before,
                rebate_87a=rebate,
                tax_after_rebate=tax_after,
                cess=cess,
                total_tax=total,
                created_at=created_at
            )

            self.tax_out_var.set(
                f"FY: {fy}   |   Regime: {regime}\n"
                f"Gross Salary (Monthly): ₹{monthly_gross:,.0f}\n"
                f"Gross Salary (Annual): ₹{annual_gross:,.0f}\n"
                f"Standard Deduction: ₹{standard_deduction:,.0f}\n"
                f"HRA Exemption (computed): ₹{hra_exempt:,.0f}  ({'applied' if regime=='Old' else 'not applied in New'})\n"
                f"Deductions Applied: ₹{(allowed_deductions if regime=='Old' else 0):,.0f}\n"
                f"Taxable Income: ₹{taxable:,.0f}\n"
                f"Tax Before Rebate: ₹{tax_before:,.0f}\n"
                f"Rebate 87A: ₹{rebate:,.0f}\n"
                f"Tax After Rebate: ₹{tax_after:,.0f}\n"
                f"Cess (4%): ₹{cess:,.0f}\n"
                f"Total Tax Payable: ₹{total:,.0f}"
            )
            messagebox.showinfo("Saved", "✅ Tax calculation saved.")
        except ValueError:
            messagebox.showerror("Validation", "Enter valid numeric values (non-negative) and a valid date (YYYY-MM-DD).")

    def _hra_exemption(self, hra_received: float, rent_paid: float,
                       basic_plus_da: float, is_metro: int) -> float:
        """HRA exemption (old regime): min(HRA, rent-10%salary, 50%/40% salary)."""
        if hra_received <= 0 or rent_paid <= 0 or basic_plus_da <= 0:
            return 0.0
        a = hra_received
        b = max(0.0, rent_paid - 0.10 * basic_plus_da)
        c = (0.50 if is_metro else 0.40) * basic_plus_da
        return round(max(0.0, min(a, b, c)), 2)

    def _tax_slabs(self, taxable: float, regime: str = "New") -> float:
        """
        India-style slabs (commonly used):
        New:
          0-3L 0%, 3-6L 5%, 6-9L 10%, 9-12L 15%, 12-15L 20%, >15L 30%
        Old:
          0-2.5L 0%, 2.5-5L 5%, 5-10L 20%, >10L 30%
        """
        tax = 0.0
        if regime == "New":
            slabs = [
                (300000, 0.00),
                (300000, 0.05),
                (300000, 0.10),
                (300000, 0.15),
                (300000, 0.20),
                (float("inf"), 0.30),
            ]
        else:
            slabs = [
                (250000, 0.00),
                (250000, 0.05),
                (500000, 0.20),
                (float("inf"), 0.30),
            ]
        remaining = taxable
        for cap, rate in slabs:
            if remaining <= 0:
                break
            amt = min(remaining, cap)
            tax += amt * rate
            remaining -= amt
        return round(tax, 2)

    def _rebate_87a(self, taxable: float, regime: str, tax: float) -> float:
        """
        Rebate logic (common reference):
        - Old regime: up to 5L taxable income → rebate up to tax amount
        - New regime: up to 7L taxable income → rebate up to tax amount
        """
        limit = 700000.0 if regime == "New" else 500000.0
        if taxable <= limit:
            return round(min(tax, tax), 2)
        return 0.0

    # ── MONTHLY TRACKER ──────────────────────────────────────────────────────
    def _tab_monthly_tracker(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="🗓️  Monthly Tracker")
        T = theme.get()

        outer, inner = theme.scrolled_frame(frame)
        outer.pack(fill="both", expand=True)

        tk.Label(inner, text="Monthly Income & Expense Tracking",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",13,"bold")).pack(pady=(14,6), padx=20, anchor="w")
        tk.Label(inner,
                 text="Tracks month-wise totals and highlights months where expenses rise.",
                 bg=T["bg"], fg=T["muted"], font=("Segoe UI",9),
                 wraplength=760, justify="left").pack(padx=20, anchor="w")

        table_card = theme.card_frame(inner)
        table_card.pack(fill="both", expand=True, padx=20, pady=12)

        cols = ("Month", "Income", "Expense", "Savings", "Expense Δ MoM", "Top Expense Rise")
        self.month_tree = ttk.Treeview(table_card, columns=cols, show="headings", height=12)
        widths = {"Month":90, "Income":120, "Expense":120, "Savings":120, "Expense Δ MoM":120, "Top Expense Rise":220}
        for c in cols:
            self.month_tree.heading(c, text=c)
            self.month_tree.column(c, width=widths[c], anchor="center")
        self.month_tree.column("Top Expense Rise", anchor="w")
        sb = ttk.Scrollbar(table_card, orient="vertical", command=self.month_tree.yview)
        self.month_tree.configure(yscrollcommand=sb.set)
        self.month_tree.pack(side="left", fill="both", expand=True, padx=(10,0), pady=10)
        sb.pack(side="left", fill="y", pady=10)

        btn_row = tk.Frame(inner, bg=T["bg"])
        btn_row.pack(fill="x", padx=20, pady=(0,12))
        ttk.Button(btn_row, text="🔄 Refresh", style="Accent.TButton",
                   command=self._refresh_monthly_tracker).pack(side="left", ipadx=12, ipady=3)

        self._refresh_monthly_tracker()

    def _refresh_monthly_tracker(self):
        if not hasattr(self, "month_tree"):
            return
        self.month_tree.delete(*self.month_tree.get_children())

        inc_rows = db.get_monthly_income_summary(self.user_id) or []
        exp_rows = db.get_monthly_expense_summary(self.user_id) or []
        by_cat   = db.get_monthly_expense_by_category(self.user_id) or []

        inc_map = {r["month"]: float(r["total"] or 0) for r in inc_rows}
        exp_map = {r["month"]: float(r["total"] or 0) for r in exp_rows}

        cat_map = {}
        for r in by_cat:
            m = r["month"]
            cat = str(r.get("category") or "Other")
            cat_map.setdefault(m, {})[cat] = float(r.get("total") or 0)

        months = sorted(set(list(inc_map.keys()) + list(exp_map.keys())))
        prev_exp = None
        prev_cat = None
        for m in months:
            inc = inc_map.get(m, 0.0)
            exp = exp_map.get(m, 0.0)
            sav = max(0.0, inc - exp)
            mom = ""
            top_rise = ""
            if prev_exp is not None:
                diff = exp - prev_exp
                mom = f"₹{diff:+,.0f}"

                # Find top category rise vs previous month
                cur_c = cat_map.get(m, {})
                pre_c = prev_cat or {}
                best = None
                for cat, val in cur_c.items():
                    d = val - float(pre_c.get(cat, 0.0))
                    if best is None or d > best[1]:
                        best = (cat, d)
                if best and best[1] > 0:
                    top_rise = f"{best[0]}  (₹{best[1]:+,.0f})"
            prev_exp = exp
            prev_cat = cat_map.get(m, {})

            self.month_tree.insert("", "end", values=(
                m,
                f"₹{inc:,.0f}",
                f"₹{exp:,.0f}",
                f"₹{sav:,.0f}",
                mom,
                top_rise
            ))

    # ── WHAT-IF SIMULATOR ──────────────────────────────────────────────────────
    def _tab_simulator(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="🧪  Simulator")
        T = theme.get()

        outer, inner = theme.scrolled_frame(frame)
        outer.pack(fill="both", expand=True)

        tk.Label(inner, text="What-If + Forecast Simulator (No Database Changes)",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",13,"bold")).pack(pady=(14,6), padx=20, anchor="w")
        tk.Label(inner,
                 text="Try changes to income/expense/investment and forecast your next months based on your history. Simulated values are not saved.",
                 bg=T["bg"], fg=T["muted"], font=("Segoe UI",9),
                 wraplength=760, justify="left").pack(padx=20, anchor="w")

        card = theme.card_frame(inner)
        card.pack(fill="x", padx=20, pady=12)

        self.sim_vars = {}

        form = tk.Frame(card, bg=T["card"])
        form.pack(fill="x", padx=14, pady=12)

        fields = [
            ("Δ Income (₹)", "inc_delta", "0"),
            ("Δ Expense (₹)", "exp_delta", "0"),
            ("Δ Investment (₹)", "inv_delta", "0"),
        ]
        for i, (lbl, key, default) in enumerate(fields):
            tk.Label(form, text=lbl, bg=T["card"], fg=T["fg"],
                     font=("Segoe UI",10)).grid(row=0, column=i, sticky="w", padx=6, pady=(6,1))
            e = ttk.Entry(form, width=18)
            e.insert(0, default)
            e.grid(row=1, column=i, sticky="w", padx=6, pady=(0,6), ipady=3)
            self.sim_vars[key] = e
            form.columnconfigure(i, weight=1)

        proj = tk.Frame(card, bg=T["card"])
        proj.pack(fill="x", padx=14, pady=(0, 10))
        tk.Label(proj, text="Forecast (months)", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).grid(row=0, column=0, sticky="w", padx=6, pady=(6,1))
        self.sim_vars["horizon"] = tk.StringVar(value="6")
        ttk.Combobox(proj, values=["3", "6", "12", "24"], textvariable=self.sim_vars["horizon"],
                     state="readonly", width=6).grid(row=1, column=0, sticky="w", padx=6, pady=(0,6))

        tk.Label(proj, text="Income growth %/month", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).grid(row=0, column=1, sticky="w", padx=6, pady=(6,1))
        ig = ttk.Entry(proj, width=10); ig.insert(0, "0.5")
        ig.grid(row=1, column=1, sticky="w", padx=6, pady=(0,6), ipady=2)
        self.sim_vars["inc_growth"] = ig

        tk.Label(proj, text="Expense inflation %/month", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).grid(row=0, column=2, sticky="w", padx=6, pady=(6,1))
        eg = ttk.Entry(proj, width=10); eg.insert(0, "0.7")
        eg.grid(row=1, column=2, sticky="w", padx=6, pady=(0,6), ipady=2)
        self.sim_vars["exp_growth"] = eg

        for c in range(3):
            proj.columnconfigure(c, weight=1)

        btn_row = tk.Frame(card, bg=T["card"])
        btn_row.pack(fill="x", padx=14, pady=(0,12))
        ttk.Button(btn_row, text="🔄  Recalculate",
                   style="Accent.TButton",
                   command=self._recalc_sim).pack(side="left", ipadx=14, ipady=3)

        self.sim_out_var = tk.StringVar(value="")
        tk.Label(card, textvariable=self.sim_out_var, bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10), justify="left").pack(anchor="w", padx=14, pady=(0,12))

        self._recalc_sim()

    def _recalc_sim(self):
        try:
            inc = float(db.get_total_income(self.user_id) or 0)
            exp = float(db.get_total_expense(self.user_id) or 0)
            inv = float(db.get_total_invested(self.user_id) or 0)

            inc_d = float(self.sim_vars["inc_delta"].get().strip() or 0)
            exp_d = float(self.sim_vars["exp_delta"].get().strip() or 0)
            inv_d = float(self.sim_vars["inv_delta"].get().strip() or 0)

            sim_inc = max(0.0, inc + inc_d)
            sim_exp = max(0.0, exp + exp_d)
            sim_inv = max(0.0, inv + inv_d)

            cur_save = max(0.0, inc - exp)
            sim_save = max(0.0, sim_inc - sim_exp)

            # Forecast using monthly summaries as baseline
            horizon = int(self.sim_vars["horizon"].get() or "6")
            inc_g = float(self.sim_vars["inc_growth"].get().strip() or 0) / 100.0
            exp_g = float(self.sim_vars["exp_growth"].get().strip() or 0) / 100.0

            inc_rows = db.get_monthly_income_summary(self.user_id) or []
            exp_rows = db.get_monthly_expense_summary(self.user_id) or []
            last_inc = float(inc_rows[-1]["total"]) if inc_rows else (inc / 6 if inc else 0.0)
            last_exp = float(exp_rows[-1]["total"]) if exp_rows else (exp / 6 if exp else 0.0)

            # Apply simulation deltas distributed over 1 month baseline
            base_inc_m = max(0.0, last_inc + inc_d)
            base_exp_m = max(0.0, last_exp + exp_d)

            proj_sav = 0.0
            proj_lines = []
            inc_m = base_inc_m
            exp_m = base_exp_m
            for i in range(1, horizon + 1):
                sav_m = max(0.0, inc_m - exp_m)
                proj_sav += sav_m
                if i in (1, 3, 6, 12, 24):
                    proj_lines.append(f"  Month {i}: Income ₹{inc_m:,.0f}, Expense ₹{exp_m:,.0f}, Savings ₹{sav_m:,.0f}")
                inc_m *= (1.0 + inc_g)
                exp_m *= (1.0 + exp_g)

            self.sim_out_var.set(
                "Current vs Simulated\n"
                f"- Income:  ₹{inc:,.0f}  →  ₹{sim_inc:,.0f}\n"
                f"- Expense: ₹{exp:,.0f}  →  ₹{sim_exp:,.0f}\n"
                f"- Savings: ₹{cur_save:,.0f}  →  ₹{sim_save:,.0f}\n"
                f"- Invested: ₹{inv:,.0f}  →  ₹{sim_inv:,.0f}\n"
                "\nForecast (offline projection)\n"
                f"- Horizon: {horizon} months\n"
                f"- Expected total savings over horizon: ₹{proj_sav:,.0f}\n" +
                ("\n" + "\n".join(proj_lines) if proj_lines else "")
            )
        except ValueError:
            messagebox.showerror("Validation", "Simulator inputs must be numeric (use 0 for no change).")

    # ── EXPENSE ──────────────────────────────────────────────────────────────
    def _tab_expense(self, nb):
        frame = ttk.Frame(nb)
        nb.add(frame, text="💸  Expenses")
        T = theme.get()

        outer, inner = theme.scrolled_frame(frame)
        outer.pack(fill="both", expand=True)

        tk.Label(inner, text="Expense Ledger",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",13,"bold")).pack(pady=(0,6), padx=20, anchor="w")
        tk.Label(inner,
                 text="Record day-to-day expenses with a date. These are stored in the corrected EXPENSES table.",
                 bg=T["bg"], fg=T["muted"], font=("Segoe UI",9),
                 wraplength=760, justify="left").pack(padx=20, anchor="w")

        # Month/Year filter row
        filter_row = tk.Frame(inner, bg=T["bg"])
        filter_row.pack(fill="x", padx=20, pady=(10,8))

        tk.Label(filter_row, text="Filter Month:", bg=T["bg"], fg=T["fg"],
                 font=("Segoe UI",10)).pack(side="left")

        months = ["All","01","02","03","04","05","06","07","08","09","10","11","12"]
        self.exp_filter_month = tk.StringVar(value="All")
        ttk.Combobox(filter_row, values=months, textvariable=self.exp_filter_month,
                     state="readonly", width=6).pack(side="left", padx=(4,8))

        import datetime as dt_mod
        current_year = dt_mod.date.today().year
        years = ["All"] + [str(y) for y in range(current_year, current_year-5, -1)]
        self.exp_filter_year = tk.StringVar(value=str(current_year))
        tk.Label(filter_row, text="Year:", bg=T["bg"], fg=T["fg"],
                 font=("Segoe UI",10)).pack(side="left")
        ttk.Combobox(filter_row, values=years, textvariable=self.exp_filter_year,
                     state="readonly", width=8).pack(side="left", padx=(4,8))

        ttk.Button(filter_row, text="🔍 Filter", style="Accent.TButton",
                   command=self._refresh_expense_entries).pack(side="left", padx=4)
        ttk.Button(filter_row, text="📋 Show All", style="Accent.TButton",
                   command=self._show_all_expenses).pack(side="left", padx=4)

        ledger = tk.Frame(inner, bg=T["bg"])
        ledger.pack(fill="x", padx=20, pady=(10, 14))

        form_outer = tk.Frame(ledger, bg=T["card"], bd=0,
                              highlightbackground=T["border"], highlightthickness=1)
        form_outer.pack(side="left", fill="y", padx=(0, 12), ipadx=10, ipady=10)

        self.exp_entry_vars = {}

        tk.Label(form_outer, text="New Expense Entry",
                 bg=T["card"], fg=T["accent2"],
                 font=("Segoe UI",12,"bold")).pack(pady=(10,8), padx=14, anchor="w")

        tk.Label(form_outer, text="Category", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).pack(anchor="w", padx=14, pady=(6,1))
        cat_opts = ["Rent", "Groceries", "Utilities", "Insurance", "Entertainment",
                    "EMI", "Healthcare", "Transport", "Education", "Other"]
        self.exp_entry_vars["Category"] = tk.StringVar(value=cat_opts[0])
        ttk.Combobox(form_outer, values=cat_opts,
                    textvariable=self.exp_entry_vars["Category"],
                    state="readonly", width=22).pack(padx=14, pady=(0,2), anchor="w")

        tk.Label(form_outer, text="Amount (₹)", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).pack(anchor="w", padx=14, pady=(6,1))
        amt_e = ttk.Entry(form_outer, width=24)
        amt_e.pack(padx=14, pady=(0,2), anchor="w", ipady=3)
        self.exp_entry_vars["Amount (₹)"] = amt_e

        tk.Label(form_outer, text="Date (YYYY-MM-DD)", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).pack(anchor="w", padx=14, pady=(6,1))
        date_e = ttk.Entry(form_outer, width=24)
        date_e.insert(0, str(date.today()))
        date_e.pack(padx=14, pady=(0,2), anchor="w", ipady=3)
        self.exp_entry_vars["Date (YYYY-MM-DD)"] = date_e

        tk.Label(form_outer, text="Note (optional)", bg=T["card"], fg=T["fg"],
                 font=("Segoe UI",10)).pack(anchor="w", padx=14, pady=(6,1))
        note_e = ttk.Entry(form_outer, width=24)
        note_e.pack(padx=14, pady=(0,2), anchor="w", ipady=3)
        self.exp_entry_vars["Note"] = note_e

        ttk.Button(form_outer, text="➕  Add Expense", style="Success.TButton",
                   command=self._add_expense_entry).pack(fill="x", padx=14, pady=(14,6), ipady=4)

        table_frame = tk.Frame(ledger, bg=T["bg"])
        table_frame.pack(side="left", fill="both", expand=True)

        tk.Label(table_frame, text="Expense History",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",11,"bold")).pack(anchor="w", pady=(0,6))

        cols = ("ID", "Category", "Amount", "Date", "Note")
        self.exp_entry_tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=12)
        widths = {"ID":50, "Category":120, "Amount":100, "Date":110, "Note":240}
        for c in cols:
            self.exp_entry_tree.heading(c, text=c)
            self.exp_entry_tree.column(c, width=widths[c], anchor="center")
        self.exp_entry_tree.column("Note", anchor="w")

        sb = ttk.Scrollbar(table_frame, orient="vertical", command=self.exp_entry_tree.yview)
        self.exp_entry_tree.configure(yscrollcommand=sb.set)
        self.exp_entry_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")

        ttk.Button(table_frame, text="🗑  Delete Selected",
                   style="Danger.TButton",
                   command=self._del_expense_entry).pack(pady=6, anchor="w")

        self._refresh_expense_entries()

    def _add_expense_entry(self):
        try:
            cat = self.exp_entry_vars["Category"].get().strip()
            amt_s = self.exp_entry_vars["Amount (₹)"].get().strip()
            edate = self.exp_entry_vars["Date (YYYY-MM-DD)"].get().strip()
            note = self.exp_entry_vars["Note"].get().strip()

            if not amt_s:
                messagebox.showerror("Validation", "Amount cannot be empty."); return
            amount = float(amt_s)
            if amount <= 0:
                messagebox.showerror("Validation", "Amount must be positive."); return
            if not edate:
                messagebox.showerror("Validation", "Date cannot be empty."); return
            # Validate date format early
            dt.strptime(edate, "%Y-%m-%d")

            db.add_expense(self.user_id, cat, amount, edate, note)
            self._refresh_expense_entries()

            self.exp_entry_vars["Amount (₹)"].delete(0, "end")
            self.exp_entry_vars["Note"].delete(0, "end")
            messagebox.showinfo("Success", f"Expense of ₹{amount:,.0f} added!")
        except ValueError:
            messagebox.showerror("Validation", "Enter a valid amount and date (YYYY-MM-DD).")

    def _del_expense_entry(self):
        sel = self.exp_entry_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a row to delete."); return
        eid = self.exp_entry_tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Delete", f"Delete expense entry #{eid}?"):
            db.delete_expense(eid)
            self._refresh_expense_entries()

    def _refresh_expense_entries(self):
        if not hasattr(self, "exp_entry_tree"):
            return
        self.exp_entry_tree.delete(*self.exp_entry_tree.get_children())

        # Get filter values
        filter_month = getattr(self, 'exp_filter_month', None)
        filter_year  = getattr(self, 'exp_filter_year', None)
        sel_month = filter_month.get() if filter_month else "All"
        sel_year  = filter_year.get()  if filter_year  else "All"

        total = 0.0
        for r in db.get_expenses(self.user_id):
            edate_str = str(r["expense_date"])[:10]
            # Apply month/year filter
            if sel_year != "All":
                if not edate_str.startswith(sel_year):
                    continue
            if sel_month != "All":
                parts = edate_str.split("-")
                if len(parts) >= 2 and parts[1] != sel_month:
                    continue

            amt = float(r["amount"])
            total += amt
            self.exp_entry_tree.insert("", "end", values=(
                r["expense_id"],
                r["category"],
                f"₹{amt:,.0f}",
                edate_str,
                (r.get("note") or "")
            ))

        if total > 0:
            self.exp_entry_tree.insert("", "end", values=("", "── TOTAL ──",
                f"₹{total:,.0f}", "", ""), tags=("total",))
            self.exp_entry_tree.tag_configure("total",
                foreground=theme.get()["accent"], font=("Segoe UI",10,"bold"))

    def _show_all_expenses(self):
        """Reset filters and show all expenses."""
        if hasattr(self, 'exp_filter_month'):
            self.exp_filter_month.set("All")
        if hasattr(self, 'exp_filter_year'):
            self.exp_filter_year.set("All")
        self._refresh_expense_entries()
