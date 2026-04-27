"""
utils/file_io.py — CSV/Excel import and export helpers
"""
import csv
import os
from datetime import datetime
from tkinter import filedialog, messagebox
import database as db

def export_income_csv(user_id: int):
    rows = db.get_incomes(user_id)
    if not rows:
        messagebox.showwarning("No Data", "No income records to export.")
        return
    path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV","*.csv")],
        initialfile=f"income_{user_id}_{datetime.now().strftime('%Y%m%d')}.csv"
    )
    if not path:
        return
    _write_csv(path, rows)
    messagebox.showinfo("Exported", f"Saved to {path}")

def export_investments_csv(user_id: int):
    rows = db.get_investments(user_id)
    if not rows:
        messagebox.showwarning("No Data", "No investment records to export.")
        return
    path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV","*.csv")],
        initialfile=f"investments_{user_id}_{datetime.now().strftime('%Y%m%d')}.csv"
    )
    if not path:
        return
    _write_csv(path, rows)
    messagebox.showinfo("Exported", f"Saved to {path}")

def import_income_csv(user_id: int):
    path = filedialog.askopenfilename(filetypes=[("CSV","*.csv")])
    if not path:
        return 0
    count = 0
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                db.add_income(
                    user_id,
                    row.get("source","Unknown"),
                    float(row.get("amount",0)),
                    row.get("income_type","Other"),
                    row.get("income_date", datetime.today().strftime("%Y-%m-%d"))
                )
                count += 1
            except Exception:
                continue
    messagebox.showinfo("Imported", f"{count} income records imported.")
    return count

def _write_csv(path: str, rows: list[dict]):
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
