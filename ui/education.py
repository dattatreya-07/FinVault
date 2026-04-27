"""
ui/education.py — Financial Education module
"""
import tkinter as tk
from tkinter import ttk
import random
import ui.theme as theme

TOPICS = {
    "Mutual Funds 101": {
        "content": """📘 What is a Mutual Fund?
A mutual fund pools money from many investors to invest in stocks, bonds, or other assets.

🔹 Key Concepts:
• NAV (Net Asset Value): Price per unit of the fund
• SIP (Systematic Investment Plan): Invest fixed amounts monthly
• ELSS: Equity Linked Saving Scheme — tax-saving MF with 3-yr lock-in
• Expense Ratio: Annual fee charged by the fund (lower is better)

🔹 Types of Mutual Funds:
• Equity Funds: Invest in stocks (higher risk, higher return)
• Debt Funds: Invest in bonds (lower risk, stable return)
• Hybrid Funds: Mix of equity and debt
• Index Funds: Track an index like Nifty 50

🔹 Who Should Invest?
→ Beginners: Start with Nifty 50 Index Fund via SIP
→ 5+ year horizon: Flexi-cap or Large-cap funds
→ Tax saving: ELSS funds
→ Short term: Liquid or Ultra Short Duration funds

💡 Rule of Thumb:
"Never invest in a fund you don't understand. Always check the fund manager's track record."
""",
        "quiz": [
            {"q": "What does NAV stand for?", "opts": ["Net Asset Value","New Asset Value","Net Annual Value","None"], "ans": 0},
            {"q": "Which MF type has 3-year lock-in and offers tax benefits?", "opts": ["Index Fund","ELSS","Liquid Fund","FoF"], "ans": 1},
            {"q": "SIP stands for?", "opts": ["Systematic Investment Plan","Stock Index Plan","Secured Income Plan","None"], "ans": 0},
        ]
    },
    "Stocks & Equity": {
        "content": """📘 Understanding Stocks
A stock represents ownership (equity) in a company.

🔹 Key Metrics:
• P/E Ratio: Price-to-Earnings — how much you pay per rupee of earnings
• EPS: Earnings Per Share
• Market Cap: Total market value (Price × Shares outstanding)
• Dividend: Share of profit paid to shareholders
• 52-week High/Low: Range of stock price in last year

🔹 Market Indices:
• NIFTY 50: Top 50 large-cap companies on NSE
• BSE SENSEX: Top 30 companies on BSE
• NIFTY Midcap 100 / Smallcap 100

🔹 Types of Orders:
• Market Order: Execute at current price
• Limit Order: Execute at specified price or better
• Stop-Loss: Automatically sell if price falls to a level

🔹 Key Strategies:
→ Long-term: Buy quality large-caps, hold 5-10 years
→ Dividend investing: Choose stocks with consistent dividend history
→ Index investing: Buy Nifty ETF for diversification

⚠️ Avoid: Penny stocks, tips-based trading, leverage (MTF)
""",
        "quiz": [
            {"q": "P/E ratio measures?", "opts": ["Price per rupee of earnings","Price and equity","Profit estimate","None"], "ans": 0},
            {"q": "What is a Dividend?", "opts": ["Tax paid to govt","Share of company profit paid to shareholders","Interest on bonds","None"], "ans": 1},
            {"q": "Nifty 50 contains top companies from?", "opts": ["BSE","NSE","Both","Neither"], "ans": 1},
        ]
    },
    "Options Trading Basics": {
        "content": """📘 Introduction to Options
An option gives the right (not obligation) to buy/sell an asset at a set price.

🔹 Types:
• Call Option: Right to BUY at strike price
• Put Option: Right to SELL at strike price

🔹 Key Terms:
• Strike Price (K): Fixed price in the contract
• Spot Price (S): Current market price
• Premium: Cost of buying the option
• Expiry Date: Date option contract expires
• ITM / ATM / OTM: In-the-money / At-the-money / Out-of-the-money

🔹 Greeks at a Glance:
• Delta: Price sensitivity (Call: 0→1, Put: -1→0)
• Gamma: Rate of change of delta (highest at ATM)
• Theta: Time decay — options lose value every day
• Vega: Sensitivity to volatility changes

🔹 Safe Beginner Strategies:
→ Buy Call: Bullish on stock
→ Buy Put: Bearish or hedging existing holding
→ Covered Call: Own stock + sell call (income strategy)
→ Protective Put: Own stock + buy put (insurance)

⚠️ NEVER sell naked options without proper understanding of risk.
""",
        "quiz": [
            {"q": "A Call option gives the right to?", "opts": ["Sell","Buy","Both","Neither"], "ans": 1},
            {"q": "Theta represents?", "opts": ["Price sensitivity","Time decay","Volatility sensitivity","Rate sensitivity"], "ans": 1},
            {"q": "Which Greek is highest for ATM options?", "opts": ["Delta","Theta","Gamma","Rho"], "ans": 2},
        ]
    },
    "Fixed Income & Bonds": {
        "content": """📘 Fixed Income Investing
Fixed income instruments provide regular interest payments and return of principal.

🔹 Types:
• Government Bonds (G-Secs): Issued by RBI; lowest risk
• Corporate Bonds (NCDs): Issued by companies; higher risk/return
• Fixed Deposits (FDs): Bank deposits; insured up to ₹5L by DICGC
• Public Provident Fund (PPF): 15-year lock-in; tax-free returns

🔹 Key Metrics:
• Coupon Rate: Annual interest as % of face value
• Yield to Maturity (YTM): Effective annual return if held to maturity
• Duration: Sensitivity to interest rate changes
• Credit Rating: AAA (safest) → D (default)

🔹 Interest Rate Impact:
→ If rates rise → bond prices fall
→ If rates fall → bond prices rise

🔹 When to Invest?
• Capital preservation: G-Secs, PSU bonds, AAA-rated NCDs
• Regular income: REC/NHAI bonds, PPF
• Short-term parking: Liquid MFs (better than savings account)
""",
        "quiz": [
            {"q": "DICGC insures bank deposits up to?", "opts": ["₹1L","₹2L","₹5L","₹10L"], "ans": 2},
            {"q": "When interest rates rise, bond prices?", "opts": ["Rise","Fall","Stay same","Double"], "ans": 1},
            {"q": "AAA rating means?", "opts": ["High risk","Default","Highest safety","Moderate risk"], "ans": 2},
        ]
    },
    "Personal Finance Basics": {
        "content": """📘 Pillars of Personal Finance

🔹 1. Emergency Fund
• Keep 6 months of expenses in liquid instruments
• Use: Liquid MF or savings account
• Do NOT invest emergency fund in stocks

🔹 2. Insurance
• Term Insurance: ₹1 Crore cover for ~₹8,000/yr (pure protection)
• Health Insurance: ₹5-10L family floater at minimum
• Never mix insurance and investment

🔹 3. Budgeting (50-30-20 Rule)
• 50% → Needs (rent, food, utilities)
• 30% → Wants (entertainment, dining)
• 20% → Savings & Investment

🔹 4. Debt Management
• Pay off high-interest debt first (credit cards: 36-42% pa)
• EMI should not exceed 40% of income
• Avoid personal loans for non-essentials

🔹 5. Retirement Planning
• Start early: ₹5,000/mo SIP for 30 years at 12% = ₹1.7 Crore!
• Use NPS for tax benefit under 80CCD(1B)

💡 Wealth Formula:
Wealth = Income - Expenses + (Investment × Returns × Time)
""",
        "quiz": [
            {"q": "Emergency fund should cover how many months of expenses?", "opts": ["1-2","3-4","6","12"], "ans": 2},
            {"q": "50-30-20 rule: 20% is for?", "opts": ["Wants","Needs","Savings & Investment","Tax"], "ans": 2},
            {"q": "Which type of insurance is pure protection (no investment)?", "opts": ["Endowment","ULIP","Term","Whole Life"], "ans": 2},
        ]
    },
}

class EducationScreen(tk.Frame):
    def __init__(self, parent, user_id):
        super().__init__(parent)
        self.user_id = user_id
        T = theme.get()
        self.configure(bg=T["bg"])
        self.quiz_score = 0
        self.quiz_total = 0
        self.topic_scores = {}  # track per-topic scores
        self._build()

    def _build(self):
        T = theme.get()
        tk.Label(self, text="Financial Education", bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",16,"bold")).pack(pady=(12,4), anchor="w", padx=20)

        pane = tk.PanedWindow(self, orient="horizontal", bg=T["bg"],
                               sashrelief="flat", sashwidth=4)
        pane.pack(fill="both", expand=True, padx=12, pady=8)

        # Sidebar: topic list
        left = tk.Frame(pane, bg=T["sidebar"], width=200)
        pane.add(left, minsize=160)

        tk.Label(left, text="Topics", bg=T["sidebar"], fg=T["accent"],
                 font=("Segoe UI",11,"bold")).pack(pady=(16,8), padx=12, anchor="w")

        self.topic_listbox = tk.Listbox(left, bg=T["sidebar"], fg=T["fg"],
                                         selectbackground=T["bg3"],
                                         selectforeground=T["accent"],
                                         borderwidth=0, highlightthickness=0,
                                         font=("Segoe UI",10), activestyle="none",
                                         cursor="hand2")
        for topic in TOPICS:
            self.topic_listbox.insert("end", f"  {topic}")
        self.topic_listbox.pack(fill="both", expand=True, padx=4, pady=4)
        self.topic_listbox.bind("<<ListboxSelect>>", self._on_topic_select)

        # Right: content + quiz + certification
        right = tk.Frame(pane, bg=T["bg"])
        pane.add(right, minsize=400)

        self.content_nb = ttk.Notebook(right)
        self.content_nb.pack(fill="both", expand=True)

        self.learn_frame = ttk.Frame(self.content_nb)
        self.quiz_frame  = ttk.Frame(self.content_nb)
        self.cert_frame  = ttk.Frame(self.content_nb)
        self.content_nb.add(self.learn_frame, text="📖 Learn")
        self.content_nb.add(self.quiz_frame,  text="🧠 Quiz")
        self.content_nb.add(self.cert_frame,  text="🎓 Certification")

        self.content_text = tk.Text(self.learn_frame, bg=T["bg2"], fg=T["fg"],
                                     font=("Segoe UI",10), wrap="word",
                                     borderwidth=0, padx=16, pady=12,
                                     insertbackground=T["fg"])
        sb = ttk.Scrollbar(self.learn_frame, orient="vertical",
                            command=self.content_text.yview)
        self.content_text.configure(yscrollcommand=sb.set)
        self.content_text.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        # Score display
        self.score_lbl = tk.Label(right, text="", bg=T["bg"], fg=T["accent2"],
                                   font=("Segoe UI",10,"bold"))
        self.score_lbl.pack(anchor="e", padx=16, pady=4)

        # Build certification tab
        self._build_cert_tab()

        # Select first topic
        self.topic_listbox.selection_set(0)
        self._load_topic(list(TOPICS.keys())[0])

    def _on_topic_select(self, event):
        sel = self.topic_listbox.curselection()
        if not sel:
            return
        topic = list(TOPICS.keys())[sel[0]]
        self._load_topic(topic)

    def _load_topic(self, topic: str):
        T = theme.get()
        data = TOPICS[topic]

        # Learn tab
        self.content_text.config(state="normal")
        self.content_text.delete("1.0","end")
        self.content_text.insert("end", data["content"])
        self.content_text.config(state="disabled")

        # Quiz tab
        for w in self.quiz_frame.winfo_children():
            w.destroy()
        self._build_quiz(self.quiz_frame, data["quiz"], topic)

    def _build_quiz(self, parent, questions, topic):
        T = theme.get()
        outer, inner = theme.scrolled_frame(parent)
        outer.pack(fill="both", expand=True)

        tk.Label(inner, text=f"Certification Quiz: {topic}", bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",12,"bold")).pack(pady=(12,6), padx=16, anchor="w")

        tk.Label(inner, text="Score 80% or above across all topics to earn your FinVault Pro Certificate!",
                 bg=T["bg"], fg=T["muted"], font=("Segoe UI",9)).pack(padx=16, anchor="w", pady=(0,8))

        self.q_vars = []
        for qi, q in enumerate(questions):
            card = theme.card_frame(inner)
            card.pack(fill="x", padx=16, pady=6)

            tk.Label(card, text=f"Q{qi+1}. {q['q']}", bg=T["card"], fg=T["fg"],
                     font=("Segoe UI",10,"bold"), wraplength=560, justify="left"
                     ).pack(anchor="w", padx=12, pady=(10,4))

            var = tk.IntVar(value=-1)
            self.q_vars.append((var, q["ans"]))
            for oi, opt in enumerate(q["opts"]):
                tk.Radiobutton(card, text=opt, variable=var, value=oi,
                               bg=T["card"], fg=T["fg"], selectcolor=T["bg3"],
                               activebackground=T["card"],
                               font=("Segoe UI",10)).pack(anchor="w", padx=20, pady=2)

        ttk.Button(inner, text="✅ Submit Quiz", style="Accent.TButton",
                   command=lambda: self._submit_quiz(inner, topic)
                   ).pack(pady=(16,4), padx=16)

        self.result_lbl = tk.Label(inner, text="", bg=T["bg"], fg=T["accent2"],
                                    font=("Segoe UI",11,"bold"))
        self.result_lbl.pack()

    def _submit_quiz(self, parent, topic):
        correct = sum(1 for var, ans in self.q_vars if var.get() == ans)
        total   = len(self.q_vars)
        self.quiz_score += correct
        self.quiz_total += total
        self.topic_scores[topic] = {"correct": correct, "total": total}

        T = theme.get()
        color = T["accent2"] if correct == total else (T["orange"] if correct > 0 else T["red"])
        pct = (correct/total*100) if total > 0 else 0
        self.result_lbl.config(
            text=f"Score: {correct}/{total} ({pct:.0f}%) ✓ | Session Total: {self.quiz_score}/{self.quiz_total}",
            fg=color
        )
        self.score_lbl.config(text=f"Session Score: {self.quiz_score}/{self.quiz_total}")

        # Update certification tab
        self._refresh_cert_tab()

    def _build_cert_tab(self):
        """Build the certification tab with progress and download."""
        T = theme.get()
        for w in self.cert_frame.winfo_children():
            w.destroy()

        outer, inner = theme.scrolled_frame(self.cert_frame)
        outer.pack(fill="both", expand=True)
        self.cert_inner = inner

        tk.Label(inner, text="🎓  FinVault Pro Certification",
                 bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI",14,"bold")).pack(pady=(16,4), padx=16, anchor="w")

        tk.Label(inner, text="Complete quizzes in all topics and score 80% or above to earn your certificate.",
                 bg=T["bg"], fg=T["muted"], font=("Segoe UI",10),
                 wraplength=600, justify="left").pack(padx=16, anchor="w", pady=(0,12))

        # Progress card
        progress_card = theme.card_frame(inner)
        progress_card.pack(fill="x", padx=16, pady=6)

        tk.Label(progress_card, text="📊 Quiz Progress", bg=T["card"], fg=T["accent"],
                 font=("Segoe UI",11,"bold")).pack(anchor="w", padx=12, pady=(10,6))

        self.cert_progress_frame = tk.Frame(progress_card, bg=T["card"])
        self.cert_progress_frame.pack(fill="x", padx=12, pady=(0,10))

        # Overall stats card
        self.cert_stats_frame = tk.Frame(inner, bg=T["bg"])
        self.cert_stats_frame.pack(fill="x", padx=16, pady=8)

        # Certificate download area
        self.cert_download_frame = tk.Frame(inner, bg=T["bg"])
        self.cert_download_frame.pack(fill="x", padx=16, pady=8)

        self._refresh_cert_tab()

    def _refresh_cert_tab(self):
        """Update the certification tab with current progress."""
        T = theme.get()

        # Update progress for each topic
        for w in self.cert_progress_frame.winfo_children():
            w.destroy()

        all_topics = list(TOPICS.keys())
        completed = 0
        total_correct = 0
        total_questions = 0

        for topic in all_topics:
            row = tk.Frame(self.cert_progress_frame, bg=T["card"])
            row.pack(fill="x", pady=2)

            if topic in self.topic_scores:
                sc = self.topic_scores[topic]
                pct = (sc["correct"]/sc["total"]*100) if sc["total"] > 0 else 0
                status_icon = "✅" if pct >= 80 else "⚠️"
                status_color = T["accent2"] if pct >= 80 else T["orange"]
                status_text = f"{sc['correct']}/{sc['total']} ({pct:.0f}%)"
                completed += 1
                total_correct += sc["correct"]
                total_questions += sc["total"]
            else:
                status_icon = "⬜"
                status_color = T["muted"]
                status_text = "Not attempted"

            tk.Label(row, text=f"{status_icon}  {topic}", bg=T["card"], fg=T["fg"],
                     font=("Segoe UI",10), width=28, anchor="w").pack(side="left", padx=4)
            tk.Label(row, text=status_text, bg=T["card"], fg=status_color,
                     font=("Segoe UI",10,"bold")).pack(side="left", padx=8)

        # Overall stats
        for w in self.cert_stats_frame.winfo_children():
            w.destroy()

        overall_pct = (total_correct/total_questions*100) if total_questions > 0 else 0
        passed = overall_pct >= 80 and completed == len(all_topics)

        stats_card = theme.card_frame(self.cert_stats_frame)
        stats_card.pack(fill="x", pady=4)

        stat_row = tk.Frame(stats_card, bg=T["card"])
        stat_row.pack(fill="x", padx=12, pady=10)

        for title, val, color in [
            ("Topics Completed", f"{completed}/{len(all_topics)}", T["accent"]),
            ("Total Score", f"{total_correct}/{total_questions}", T["accent2"] if overall_pct >= 80 else T["orange"]),
            ("Overall %", f"{overall_pct:.1f}%", T["accent2"] if overall_pct >= 80 else T["red"]),
            ("Status", "✅ PASSED" if passed else "📝 In Progress",
             T["accent2"] if passed else T["muted"]),
        ]:
            cell = tk.Frame(stat_row, bg=T["card"])
            cell.pack(side="left", fill="x", expand=True, padx=6)
            tk.Label(cell, text=title, bg=T["card"], fg=T["muted"],
                     font=("Segoe UI",9)).pack()
            tk.Label(cell, text=val, bg=T["card"], fg=color,
                     font=("Segoe UI",13,"bold")).pack()

        # Download certificate button
        for w in self.cert_download_frame.winfo_children():
            w.destroy()

        if passed:
            cert_card = theme.card_frame(self.cert_download_frame)
            cert_card.pack(fill="x", pady=8)

            tk.Label(cert_card, text="🏆 Congratulations! You have earned your FinVault Pro Certificate!",
                     bg=T["card"], fg=T["accent2"],
                     font=("Segoe UI",12,"bold")).pack(padx=16, pady=(12,4))
            tk.Label(cert_card, text="Download your certificate as a professional PDF document.",
                     bg=T["card"], fg=T["muted"],
                     font=("Segoe UI",10)).pack(padx=16, pady=(0,8))

            ttk.Button(cert_card, text="📥  Download Certificate PDF",
                       style="Success.TButton",
                       command=lambda: self._download_certificate(overall_pct, total_correct, total_questions)
                       ).pack(padx=16, pady=(4,14), ipadx=20, ipady=6)
        else:
            info_card = theme.card_frame(self.cert_download_frame)
            info_card.pack(fill="x", pady=8)

            remaining = len(all_topics) - completed
            tk.Label(info_card, text="📋 Requirements for Certification:",
                     bg=T["card"], fg=T["accent"],
                     font=("Segoe UI",11,"bold")).pack(anchor="w", padx=16, pady=(12,4))
            tk.Label(info_card,
                     text=f"• Complete all {len(all_topics)} topic quizzes ({remaining} remaining)\n"
                          f"• Score at least 80% overall (current: {overall_pct:.1f}%)\n"
                          f"• Retake quizzes to improve your score",
                     bg=T["card"], fg=T["fg"],
                     font=("Segoe UI",10), justify="left").pack(anchor="w", padx=16, pady=(0,12))

    def _download_certificate(self, pct, correct, total):
        """Generate and save a PDF certificate."""
        try:
            from tkinter import filedialog
            path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF", "*.pdf")],
                initialfile=f"FinVault_Certificate_{self.user_id}.pdf")
            if not path:
                return

            self._generate_certificate_pdf(path, pct, correct, total)
            from tkinter import messagebox
            messagebox.showinfo("Certificate Saved", f"✅ Certificate saved:\n{path}")
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Error", f"Failed to generate certificate:\n{e}")

    def _generate_certificate_pdf(self, path, pct, correct, total):
        """Generate a professional certification PDF."""
        import os
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                        Table, TableStyle, HRFlowable)
        from reportlab.lib.enums import TA_CENTER
        from datetime import datetime
        import hashlib

        page_w, page_h = landscape(A4)
        os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)

        doc = SimpleDocTemplate(path, pagesize=landscape(A4),
                                leftMargin=3*cm, rightMargin=3*cm,
                                topMargin=2*cm, bottomMargin=2*cm)

        NAVY    = colors.HexColor("#1a1a2e")
        TEAL    = colors.HexColor("#00d4ff")
        GREEN   = colors.HexColor("#00897b")
        GOLD    = colors.HexColor("#FFD700")
        LGREY   = colors.HexColor("#f0f4f8")
        DGREY   = colors.HexColor("#37474f")

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle("CertTitle", parent=styles["Heading1"],
                                      textColor=NAVY, fontSize=28, alignment=TA_CENTER,
                                      spaceAfter=6, fontName="Helvetica-Bold")
        subtitle_style = ParagraphStyle("CertSub", parent=styles["Normal"],
                                         textColor=TEAL, fontSize=14, alignment=TA_CENTER,
                                         spaceAfter=8, fontName="Helvetica")
        name_style = ParagraphStyle("CertName", parent=styles["Heading1"],
                                     textColor=NAVY, fontSize=24, alignment=TA_CENTER,
                                     spaceAfter=8, fontName="Helvetica-Bold")
        body_style = ParagraphStyle("CertBody", parent=styles["Normal"],
                                     textColor=DGREY, fontSize=12, alignment=TA_CENTER,
                                     leading=18)
        footer_style = ParagraphStyle("CertFooter", parent=styles["Normal"],
                                       textColor=DGREY, fontSize=9, alignment=TA_CENTER)

        # Get user name
        import database as db_mod
        user = db_mod.get_user(self.user_id)
        user_name = user.get("user_name", "Student") if user else "Student"

        now = datetime.now()
        cert_id = hashlib.md5(f"{self.user_id}-{now.isoformat()}".encode()).hexdigest()[:12].upper()

        story = []

        # Border line
        story.append(HRFlowable(width="100%", thickness=3, color=TEAL, spaceAfter=12))
        story.append(Spacer(1, 0.5*cm))

        story.append(Paragraph("🏆", ParagraphStyle("Icon", parent=styles["Normal"],
                                                      fontSize=40, alignment=TA_CENTER)))
        story.append(Spacer(1, 0.3*cm))
        story.append(Paragraph("CERTIFICATE OF COMPLETION", title_style))
        story.append(Paragraph("FinVault Pro — Financial Intelligence Platform", subtitle_style))

        story.append(Spacer(1, 0.5*cm))
        story.append(HRFlowable(width="60%", thickness=1, color=GOLD, spaceAfter=12))

        story.append(Paragraph("This is to certify that", body_style))
        story.append(Spacer(1, 0.3*cm))
        story.append(Paragraph(f"<b>{user_name}</b>", name_style))
        story.append(Spacer(1, 0.3*cm))

        story.append(Paragraph(
            "has successfully completed the <b>FinVault Pro Financial Education Program</b> "
            f"covering all {len(TOPICS)} modules with a comprehensive examination.",
            body_style
        ))

        story.append(Spacer(1, 0.5*cm))

        # Score table
        score_data = [
            ["Modules Completed", "Score", "Percentage", "Result"],
            [f"{len(TOPICS)}/{len(TOPICS)}", f"{correct}/{total}", f"{pct:.1f}%", "PASSED ✓"],
        ]
        st = Table(score_data, colWidths=[5*cm, 4*cm, 4*cm, 4*cm])
        st.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), NAVY),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE", (0,0), (-1,-1), 11),
            ("BACKGROUND", (0,1), (-1,1), LGREY),
            ("TEXTCOLOR", (3,1), (3,1), GREEN),
            ("FONTNAME", (0,1), (-1,1), "Helvetica-Bold"),
            ("GRID", (0,0), (-1,-1), 0.5, colors.white),
            ("ALIGN", (0,0), (-1,-1), "CENTER"),
            ("TOPPADDING", (0,0), (-1,-1), 8),
            ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ]))
        story.append(st)

        story.append(Spacer(1, 0.5*cm))

        # Topics covered
        topics_text = " • ".join(TOPICS.keys())
        story.append(Paragraph(
            f"<i>Modules: {topics_text}</i>",
            ParagraphStyle("Topics", parent=body_style, fontSize=9, textColor=DGREY)
        ))

        story.append(Spacer(1, 0.8*cm))
        story.append(HRFlowable(width="60%", thickness=1, color=GOLD, spaceAfter=12))

        story.append(Paragraph(
            f"Certificate ID: {cert_id}  |  Date: {now.strftime('%d %B %Y')}",
            footer_style
        ))
        story.append(Paragraph(
            "Issued by FinVault Pro — Personal Financial Intelligence Platform",
            footer_style
        ))

        story.append(Spacer(1, 0.3*cm))
        story.append(HRFlowable(width="100%", thickness=3, color=TEAL))

        doc.build(story)
