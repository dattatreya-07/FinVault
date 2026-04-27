"""
main.py — FinVault Pro entry point
Title Card → Login/Register → Main App with sidebar navigation
"""
import tkinter as tk
from tkinter import ttk, messagebox
import ui.theme as theme

APP_VERSION = "2.0"

class TitleScreen(tk.Frame):
    def __init__(self, master, on_continue):
        super().__init__(master)
        self.on_continue = on_continue
        T = theme.get()
        self.configure(bg=T["bg"])
        self._build()

    def _build(self):
        T = theme.get()
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        center = tk.Frame(self, bg=T["bg"])
        center.grid(row=0, column=0)

        # Logo / Title
        tk.Label(center, text="FinVault", bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI", 52, "bold")).pack(pady=(60,0))
        tk.Label(center, text="Pro", bg=T["bg"], fg=T["accent2"],
                 font=("Segoe UI", 28, "bold")).pack()
        tk.Label(center, text="Personal Financial Intelligence Platform",
                 bg=T["bg"], fg=T["muted"], font=("Segoe UI", 12)).pack(pady=(4,30))

        # 4 Pillars
        pillars_frame = tk.Frame(center, bg=T["bg"])
        pillars_frame.pack(pady=16)

        pillars = [
            ("📚", "Education",      "#00d4ff", "Learn trading, investing\nand personal finance"),
            ("💰", "Budget",          "#00e676", "Track income, expenses\nand savings goals"),
            ("📈", "Trading",         "#ff9800", "Charts, options, strategies\nand market analysis"),
            ("🏆", "Health Score",    "#ce93d8", "Financial score, recommendations\nand PDF reports"),
        ]
        for icon, title, color, desc in pillars:
            card = tk.Frame(pillars_frame, bg=T["card"], bd=0,
                            highlightbackground=T["border"], highlightthickness=1)
            card.pack(side="left", padx=10, pady=8, ipadx=14, ipady=12)
            tk.Label(card, text=icon, bg=T["card"], font=("Segoe UI",28)).pack()
            tk.Label(card, text=title, bg=T["card"], fg=color,
                     font=("Segoe UI",12,"bold")).pack(pady=(2,2))
            tk.Label(card, text=desc, bg=T["card"], fg=T["muted"],
                     font=("Segoe UI",8), justify="center").pack()

        # Enter Button
        btn = tk.Button(center, text="Get Started →",
                        bg=T["btn_bg"], fg=T["btn_fg"],
                        font=("Segoe UI",13,"bold"),
                        relief="flat", padx=32, pady=10,
                        cursor="hand2", command=self.on_continue)
        btn.pack(pady=28)

        tk.Label(center, text=f"Version {APP_VERSION}  •  Fully Offline  •  Oracle Database",
                 bg=T["bg"], fg=T["muted"], font=("Segoe UI",8)).pack()


class MainApp(tk.Frame):
    SECTIONS = [
        ("📚", "Education"),
        ("💰", "Budget"),
        ("📈", "Trading"),
        ("🏆", "Health"),
    ]

    def __init__(self, master, user: dict, dark_mode_var: tk.BooleanVar,
                 toggle_theme_cb):
        super().__init__(master)
        self.user           = user
        self.dark_mode_var  = dark_mode_var
        self.toggle_theme   = toggle_theme_cb
        T = theme.get()
        self.configure(bg=T["bg"])
        self._build()

    def _build(self):
        T    = theme.get()
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # ── Sidebar ──
        sidebar = tk.Frame(self, bg=T["sidebar"], width=180)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        # Logo in sidebar
        logo_frame = tk.Frame(sidebar, bg=T["sidebar"])
        logo_frame.pack(fill="x", pady=(12,4))
        tk.Label(logo_frame, text="FinVault Pro", bg=T["sidebar"], fg=T["accent"],
                 font=("Segoe UI",13,"bold")).pack(padx=16, anchor="w")
        tk.Label(logo_frame, text=f"👤 {self.user.get('user_name','User')[:16]}",
                 bg=T["sidebar"], fg=T["muted"], font=("Segoe UI",9)).pack(padx=16, anchor="w")

        # Separator
        tk.Frame(sidebar, bg=T["border"], height=1).pack(fill="x", pady=8)

        # Nav buttons
        sfg = T.get("sidebar_fg", T["fg"])
        self.nav_buttons = {}
        for icon, label in self.SECTIONS:
            btn = tk.Button(sidebar, text=f"{icon}  {label}",
                            bg=T["sidebar"], fg=sfg,
                            font=("Segoe UI",11), relief="flat",
                            anchor="w", padx=16, pady=11,
                            cursor="hand2",
                            activebackground=T["bg3"],
                            activeforeground=T["accent"],
                            command=lambda l=label: self._switch(l))
            btn.pack(fill="x")
            self.nav_buttons[label] = btn

        # Bottom: theme toggle + sign out
        tk.Frame(sidebar, bg=T["border"], height=1).pack(fill="x", pady=8, side="bottom")

        tk.Button(sidebar, text="🚪  Sign Out",
                  bg=T["sidebar"], fg=sfg,
                  font=("Segoe UI",10), relief="flat",
                  anchor="w", padx=16, pady=9,
                  cursor="hand2", command=self._sign_out
                  ).pack(side="bottom", fill="x")

        theme_lbl = "☀️  Light Mode" if self.dark_mode_var.get() else "🌙  Dark Mode"
        self.theme_btn = tk.Button(sidebar, text=theme_lbl,
                                   bg=T["sidebar"], fg=sfg,
                                   font=("Segoe UI",10), relief="flat",
                                   anchor="w", padx=16, pady=9, cursor="hand2",
                                   command=self._do_toggle_theme)
        self.theme_btn.pack(side="bottom", fill="x")

        # ── Content Area ──
        self.content_area = tk.Frame(self, bg=T["bg"])
        self.content_area.grid(row=0, column=1, sticky="nsew")

        self._switch("Education")


    def _switch(self, section: str):
        T = theme.get()
        sfg = T.get("sidebar_fg", T["fg"])
        # Update button highlight
        for lbl, btn in self.nav_buttons.items():
            if lbl == section:
                btn.config(bg=T["bg3"], fg=T["accent"], font=("Segoe UI",11,"bold"))
            else:
                btn.config(bg=T["sidebar"], fg=sfg, font=("Segoe UI",11))

        for w in self.content_area.winfo_children():
            w.destroy()

        uid = self.user["user_id"]

        if section == "Education":
            from ui.education import EducationScreen
            frame = EducationScreen(self.content_area, uid)
        elif section == "Budget":
            from ui.budget import BudgetScreen
            frame = BudgetScreen(self.content_area, uid)
        elif section == "Trading":
            from ui.trading import TradingScreen
            frame = TradingScreen(self.content_area, uid)
        elif section == "Health":
            from ui.health import HealthScreen
            frame = HealthScreen(self.content_area, uid)
        else:
            frame = tk.Frame(self.content_area, bg=T["bg"])

        frame.pack(fill="both", expand=True)

    def _do_toggle_theme(self):
        self.toggle_theme()

    def _sign_out(self):
        if messagebox.askyesno("Sign Out", "Are you sure you want to sign out?"):
            self.master.winfo_toplevel().event_generate("<<SignOut>>")


class FinVaultApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("FinVault Pro")
        self.root.geometry("1280x800")
        self.root.minsize(900, 600)

        self.dark_mode = tk.BooleanVar(value=True)
        theme.apply(self.root, is_dark=True)

        self.root.bind("<<SignOut>>", lambda e: self._show_title())

        self._show_title()
        self.root.mainloop()

    def _clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def _show_title(self):
        self._clear()
        screen = TitleScreen(self.root, on_continue=self._show_auth)
        screen.pack(fill="both", expand=True)

    def _show_auth(self):
        from ui.auth import AuthWindow
        AuthWindow(self.root, on_login_success=self._show_main)

    def _show_main(self, user: dict):
        self._clear()
        app = MainApp(self.root, user, self.dark_mode, self._toggle_theme)
        app.pack(fill="both", expand=True)

    def _toggle_theme(self):
        self.dark_mode.set(not self.dark_mode.get())
        theme.apply(self.root, is_dark=self.dark_mode.get())
        # Rebuild current view
        for w in self.root.winfo_children():
            if isinstance(w, MainApp):
                # Re-bind user from the existing app
                user = w.user
                w.destroy()
                app = MainApp(self.root, user, self.dark_mode, self._toggle_theme)
                app.pack(fill="both", expand=True)
                break


if __name__ == "__main__":
    FinVaultApp()
