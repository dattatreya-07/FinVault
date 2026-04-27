"""
ui/auth.py — Login and Registration screens
"""
import tkinter as tk
from tkinter import ttk, messagebox
import database as db
import ui.theme as theme

class AuthWindow(tk.Toplevel):
    def __init__(self, master, on_login_success):
        super().__init__(master)
        self.on_login_success = on_login_success
        self.title("FinVault Pro — Sign In")
        self.geometry("460x580")
        self.resizable(False, False)
        T = theme.get()
        self.configure(bg=T["bg"])
        self.grab_set()
        self._build()

    def _build(self):
        T = theme.get()
        # Header
        tk.Label(self, text="FinVault Pro", bg=T["bg"], fg=T["accent"],
                 font=("Segoe UI", 22, "bold")).pack(pady=(30,4))
        tk.Label(self, text="Financial Intelligence Platform",
                 bg=T["bg"], fg=T["muted"], font=("Segoe UI", 10)).pack()

        # Tab switcher
        self.tab_var = tk.StringVar(value="login")
        tab_frame = tk.Frame(self, bg=T["bg"])
        tab_frame.pack(pady=20)
        for label, val in [("Sign In","login"), ("Register","register")]:
            tk.Radiobutton(tab_frame, text=label, variable=self.tab_var,
                           value=val, indicatoron=False,
                           bg=T["btn_bg"], fg=T["btn_fg"], selectcolor=T["accent"],
                           activebackground=T["bg3"], relief="flat",
                           font=("Segoe UI", 10, "bold"), padx=20, pady=6,
                           command=self._switch_tab).pack(side="left", padx=4)

        # Content area
        self.content = tk.Frame(self, bg=T["bg"])
        self.content.pack(fill="both", expand=True, padx=40)

        self._show_login()

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _switch_tab(self):
        if self.tab_var.get() == "login":
            self._show_login()
        else:
            self._show_register()

    def _frow(self, parent, label, show=""):
        T = theme.get()
        tk.Label(parent, text=label, bg=T["bg"], fg=T["fg"],
                 font=("Segoe UI",10), anchor="w").pack(fill="x", pady=(8,1))
        e = ttk.Entry(parent, show=show)
        e.pack(fill="x", ipady=4)
        return e

    def _show_login(self):
        self._clear_content()
        T = theme.get()
        tk.Label(self.content, text="Welcome Back", bg=T["bg"], fg=T["fg"],
                 font=("Segoe UI",14,"bold")).pack(pady=(0,12))
        self.le_email = self._frow(self.content, "Email")
        self.le_pass  = self._frow(self.content, "Password", show="•")
        ttk.Button(self.content, text="Sign In →", style="Accent.TButton",
                   command=self._do_login).pack(fill="x", pady=(20,4), ipady=4)
        tk.Label(self.content, text="Don't have an account? Click Register",
                 bg=T["bg"], fg=T["muted"], font=("Segoe UI",9)).pack()

    def _show_register(self):
        self._clear_content()
        T = theme.get()
        outer, inner = theme.scrolled_frame(self.content)
        outer.pack(fill="both", expand=True)

        tk.Label(inner, text="Create Account", bg=T["bg"], fg=T["fg"],
                 font=("Segoe UI",14,"bold")).pack(pady=(0,10))

        fields = [
            ("Full Name", False), ("Date of Birth (YYYY-MM-DD)", False),
            ("Phone", False), ("Email", False), ("City", False),
            ("Pincode", False), ("Street", False), ("Door No.", False),
            ("Password", True), ("Confirm Password", True),
        ]
        self.reg_entries = {}
        for label, hide in fields:
            self.reg_entries[label] = self._frow(inner, label, show="•" if hide else "")

        ttk.Button(inner, text="Create Account →", style="Success.TButton",
                   command=self._do_register).pack(fill="x", pady=(20,4), ipady=4)

    def _do_login(self):
        email = self.le_email.get().strip()
        pw    = self.le_pass.get().strip()
        if not email or not pw:
            messagebox.showerror("Error", "Please fill all fields.", parent=self)
            return
        user = db.login_user(email, pw)
        if user:
            self.destroy()
            self.on_login_success(user)
        else:
            messagebox.showerror("Login Failed", "Invalid email or password.", parent=self)

    def _do_register(self):
        e = self.reg_entries
        name  = e["Full Name"].get().strip()
        dob   = e["Date of Birth (YYYY-MM-DD)"].get().strip()
        phone = e["Phone"].get().strip()
        email = e["Email"].get().strip()
        city  = e["City"].get().strip()
        pin   = e["Pincode"].get().strip()
        street= e["Street"].get().strip()
        door  = e["Door No."].get().strip()
        pw    = e["Password"].get().strip()
        cpw   = e["Confirm Password"].get().strip()

        if not all([name, dob, phone, email, city, pin, street, door, pw]):
            messagebox.showerror("Error", "All fields are required.", parent=self)
            return
        if pw != cpw:
            messagebox.showerror("Error", "Passwords do not match.", parent=self)
            return
        if len(pw) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters.", parent=self)
            return
        try:
            uid = db.register_user(name, dob, phone, email, city, pin, street, door, pw)
            messagebox.showinfo("Success", f"Account created! User ID: {uid}", parent=self)
            self.tab_var.set("login")
            self._show_login()
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=self)
