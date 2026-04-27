"""
reports/pdf_report.py — PDF financial report using reportlab
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles  import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units   import cm
from reportlab.lib          import colors
from reportlab.platypus     import (SimpleDocTemplate, Paragraph, Spacer,
                                    Table, TableStyle, HRFlowable)
from reportlab.lib.enums    import TA_CENTER, TA_LEFT
from datetime import datetime
import os
import database as db
from utils.engine import compute_health_score, generate_recommendations, score_label

NAVY     = colors.HexColor("#1a1a2e")
TEAL     = colors.HexColor("#00d4ff")
GREEN    = colors.HexColor("#00897b")
RED      = colors.HexColor("#e53935")
ORANGE   = colors.HexColor("#fb8c00")
LGREY    = colors.HexColor("#f0f4f8")
DGREY    = colors.HexColor("#37474f")

def generate_report(user_id: int, output_path: str = None) -> str:
    user   = db.get_user(user_id)
    score  = compute_health_score(user_id)
    recs   = generate_recommendations(user_id)
    invs   = db.get_investments(user_id)
    goals  = db.get_goals(user_id)
    label, _ = score_label(score["total"])

    if output_path is None:
        ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
        fname = f"FinVault_Report_{user_id}_{ts}.pdf"
        output_path = os.path.join(os.path.expanduser("~"), "Documents", fname)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    doc = SimpleDocTemplate(output_path, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"],
                         textColor=NAVY, fontSize=20, spaceAfter=4, alignment=TA_CENTER)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"],
                         textColor=TEAL, fontSize=13, spaceBefore=12, spaceAfter=4)
    body = ParagraphStyle("Body", parent=styles["Normal"],
                           textColor=DGREY, fontSize=10, leading=14)
    sub  = ParagraphStyle("Sub", parent=styles["Normal"],
                           textColor=DGREY, fontSize=9, alignment=TA_CENTER)

    def hr():
        return HRFlowable(width="100%", thickness=0.5, color=TEAL, spaceAfter=8)

    story = []

    # ── Cover ──
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("FinVault Pro", h1))
    story.append(Paragraph("Personal Financial Intelligence Report", sub))
    story.append(Spacer(1, 0.3*cm))
    story.append(hr())

    # ── User Details ──
    story.append(Paragraph("User Profile", h2))
    if user:
        udata = [
            ["Name",  user.get("user_name","—"),   "Email", user.get("email","—")],
            ["Phone", user.get("phone_num","—"),    "City",  user.get("city","—")],
            ["DOB",   str(user.get("dob","—")),     "Report Date", datetime.now().strftime("%d %b %Y")],
        ]
        t = Table(udata, colWidths=[3*cm, 6*cm, 3*cm, 5*cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,-1), LGREY),
            ("FONTNAME",   (0,0), (-1,-1), "Helvetica"),
            ("FONTSIZE",   (0,0), (-1,-1), 9),
            ("TEXTCOLOR",  (0,0), (0,-1), NAVY),
            ("TEXTCOLOR",  (2,0), (2,-1), NAVY),
            ("FONTNAME",   (0,0), (0,-1), "Helvetica-Bold"),
            ("FONTNAME",   (2,0), (2,-1), "Helvetica-Bold"),
            ("GRID",       (0,0), (-1,-1), 0.3, colors.white),
            ("ROWBACKGROUNDS", (0,0), (-1,-1), [LGREY, colors.white]),
            ("TOPPADDING",  (0,0), (-1,-1), 5),
            ("BOTTOMPADDING",(0,0), (-1,-1), 5),
        ]))
        story.append(t)
    story.append(Spacer(1, 0.3*cm))
    story.append(hr())

    # ── Financial Score ──
    story.append(Paragraph("Financial Health Score", h2))
    score_color = GREEN if score["total"] >= 60 else (ORANGE if score["total"] >= 40 else RED)
    sdata = [
        ["Overall Score", f"{score['total']}/100  —  {label}"],
        ["Savings Score (30%)",      f"{score['savings_score']} pts"],
        ["Investment Score (25%)",   f"{score['invest_score']} pts"],
        ["Diversification (20%)",    f"{score['divers_score']} pts"],
        ["Expense Control (25%)",    f"{score['expense_score']} pts"],
    ]
    st = Table(sdata, colWidths=[9*cm, 8*cm])
    st.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0), NAVY),
        ("TEXTCOLOR",    (0,0), (-1,0), colors.white),
        ("FONTNAME",     (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,0), 12),
        ("FONTNAME",     (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE",     (0,1), (-1,-1), 10),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [LGREY, colors.white]),
        ("GRID",         (0,0), (-1,-1), 0.3, colors.white),
        ("TOPPADDING",   (0,0), (-1,-1), 6),
        ("BOTTOMPADDING",(0,0), (-1,-1), 6),
    ]))
    story.append(st)
    story.append(Spacer(1, 0.3*cm))
    story.append(hr())

    # ── Financial Summary ──
    story.append(Paragraph("Financial Summary", h2))
    fdata = [
        ["Total Income",       f"₹{score['income']:,.0f}"],
        ["Total Expense",      f"₹{score['expense']:,.0f}"],
        ["Net Savings",        f"₹{max(0, score['income']-score['expense']):,.0f}"],
        ["Total Invested",     f"₹{score['invested']:,.0f}"],
        ["Current Value",      f"₹{score['current_value']:,.0f}"],
        ["Overall Gain/Loss",  f"₹{score['current_value']-score['invested']:,.0f}"],
        ["Asset Types",        str(score['n_asset_types'])],
    ]
    ft = Table(fdata, colWidths=[9*cm, 8*cm])
    ft.setStyle(TableStyle([
        ("FONTNAME",      (0,0), (0,-1), "Helvetica-Bold"),
        ("FONTNAME",      (1,0), (1,-1), "Helvetica"),
        ("FONTSIZE",      (0,0), (-1,-1), 10),
        ("ROWBACKGROUNDS",(0,0), (-1,-1), [LGREY, colors.white]),
        ("GRID",          (0,0), (-1,-1), 0.3, colors.white),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]))
    story.append(ft)
    story.append(Spacer(1, 0.3*cm))
    story.append(hr())

    # ── Portfolio Summary ──
    if invs:
        story.append(Paragraph("Portfolio Summary", h2))
        inv_data = [["#", "Type", "Invested (₹)", "Current (₹)", "Gain/Loss (₹)", "Status"]]
        for i, r in enumerate(invs[:10], 1):
            gain = float(r["current_value"]) - float(r["investment_amt"])
            inv_data.append([
                str(i),
                r["instrument_type"],
                f"₹{float(r['investment_amt']):,.0f}",
                f"₹{float(r['current_value']):,.0f}",
                f"₹{gain:+,.0f}",
                r["status"],
            ])
        it = Table(inv_data, colWidths=[0.8*cm, 2.5*cm, 3.5*cm, 3.5*cm, 3.5*cm, 2.5*cm])
        it.setStyle(TableStyle([
            ("BACKGROUND",  (0,0), (-1,0), NAVY),
            ("TEXTCOLOR",   (0,0), (-1,0), colors.white),
            ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE",    (0,0), (-1,-1), 8),
            ("ROWBACKGROUNDS",(0,1),(-1,-1), [LGREY, colors.white]),
            ("GRID",        (0,0), (-1,-1), 0.3, colors.white),
            ("ALIGN",       (2,0), (-1,-1), "RIGHT"),
            ("TOPPADDING",  (0,0), (-1,-1), 4),
            ("BOTTOMPADDING",(0,0),(-1,-1), 4),
        ]))
        story.append(it)
        story.append(Spacer(1, 0.3*cm))
        story.append(hr())

    # ── Goals ──
    if goals:
        story.append(Paragraph("Financial Goals", h2))
        g_data = [["Label", "Target (₹)", "Duration", "Type", "Exp. Return"]]
        for g in goals:
            g_data.append([
                g["label"],
                f"₹{float(g['goal_amt']):,.0f}",
                f"{g['duration']} months",
                g["saved_type"],
                f"{g['expected_return']}%",
            ])
        gt = Table(g_data, colWidths=[4*cm, 3.5*cm, 3*cm, 3*cm, 3*cm])
        gt.setStyle(TableStyle([
            ("BACKGROUND",  (0,0), (-1,0), NAVY),
            ("TEXTCOLOR",   (0,0), (-1,0), colors.white),
            ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE",    (0,0), (-1,-1), 9),
            ("ROWBACKGROUNDS",(0,1),(-1,-1), [LGREY, colors.white]),
            ("GRID",        (0,0), (-1,-1), 0.3, colors.white),
            ("TOPPADDING",  (0,0), (-1,-1), 4),
            ("BOTTOMPADDING",(0,0),(-1,-1), 4),
        ]))
        story.append(gt)
        story.append(Spacer(1, 0.3*cm))
        story.append(hr())

    # ── Recommendations ──
    story.append(Paragraph("Recommendations", h2))
    for rec in recs:
        story.append(Paragraph(
            f"<b>{rec['icon']} [{rec['priority']}] {rec['title']}</b>",
            ParagraphStyle("RecTitle", parent=body, textColor=NAVY, spaceBefore=6)
        ))
        story.append(Paragraph(rec["detail"], body))
        story.append(Paragraph(f"<i>→ {rec['action']}</i>",
                                ParagraphStyle("RecAct", parent=body, textColor=GREEN, spaceAfter=4)))

    story.append(hr())
    story.append(Paragraph(
        f"Generated by FinVault Pro on {datetime.now().strftime('%d %b %Y %H:%M')}",
        ParagraphStyle("Footer", parent=styles["Normal"], textColor=DGREY,
                        fontSize=8, alignment=TA_CENTER)
    ))

    doc.build(story)
    return output_path
