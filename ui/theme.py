"""
ui/theme.py — Dark/Light theme + reusable styled widgets
"""
import tkinter as tk
from tkinter import ttk

DARK = {
    "bg":        "#1a1a2e",
    "bg2":       "#16213e",
    "bg3":       "#0f3460",
    "fg":        "#e0e0e0",
    "accent":    "#00d4ff",
    "accent2":   "#00e676",
    "red":       "#ff5252",
    "orange":    "#ff9800",
    "purple":    "#ce93d8",
    "yellow":    "#ffeb3b",
    "border":    "#2a2a4a",
    "entry_bg":  "#0d2137",
    "btn_bg":    "#0f3460",
    "btn_fg":    "#00d4ff",
    "sidebar":   "#16213e",
    "sidebar_fg":"#e0e0e0",
    "card":      "#0d1b2a",
    "muted":     "#8892a4",
}

LIGHT = {
    "bg":        "#f0f4f8",
    "bg2":       "#ffffff",
    "bg3":       "#dde3ed",
    "fg":        "#1a202c",
    "accent":    "#1a56db",
    "accent2":   "#0d7f4f",
    "red":       "#c53030",
    "orange":    "#c05621",
    "purple":    "#6b46c1",
    "yellow":    "#b7791f",
    "border":    "#c8d0dc",
    "entry_bg":  "#ffffff",
    "btn_bg":    "#1a56db",
    "btn_fg":    "#ffffff",
    "sidebar":   "#e2e8f0",
    "sidebar_fg":"#1a202c",
    "card":      "#ffffff",
    "muted":     "#4a5568",
}

_current = DARK

def get():
    return _current

def apply(root: tk.Tk, is_dark: bool):
    global _current
    _current = DARK if is_dark else LIGHT
    T = _current

    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(".", background=T["bg"], foreground=T["fg"], font=("Segoe UI", 10))
    style.configure("TFrame",       background=T["bg"])
    style.configure("Card.TFrame",  background=T["card"])
    style.configure("TLabel",       background=T["bg"], foreground=T["fg"])
    style.configure("Card.TLabel",  background=T["card"], foreground=T["fg"])
    style.configure("Muted.TLabel", background=T["bg"], foreground=T["muted"], font=("Segoe UI", 9))

    style.configure("TEntry",
        fieldbackground=T["entry_bg"], foreground=T["fg"],
        insertcolor=T["fg"], bordercolor=T["border"],
        selectbackground=T["accent"], selectforeground="#ffffff",
        relief="flat", padding=4)

    style.configure("TCombobox",
        fieldbackground=T["entry_bg"], foreground=T["fg"],
        selectbackground=T["bg3"], selectforeground=T["fg"],
        arrowcolor=T["fg"])
    style.map("TCombobox",
        fieldbackground=[("readonly", T["entry_bg"])],
        foreground=[("readonly", T["fg"])])

    style.configure("Accent.TButton",
        background=T["btn_bg"], foreground=T["btn_fg"],
        font=("Segoe UI", 10, "bold"), relief="flat", padding=(14, 6))
    style.map("Accent.TButton",
        background=[("active", T["accent"]), ("pressed", T["bg3"])],
        foreground=[("active", "#ffffff")])

    style.configure("Danger.TButton",
        background=T["red"], foreground="#ffffff",
        font=("Segoe UI", 10, "bold"), relief="flat", padding=(14, 6))
    style.map("Danger.TButton", background=[("active", "#e53e3e")])

    style.configure("Success.TButton",
        background=T["accent2"], foreground="#ffffff",
        font=("Segoe UI", 10, "bold"), relief="flat", padding=(14, 6))
    style.map("Success.TButton", background=[("active", "#38a169")])

    style.configure("TNotebook",
        background=T["bg"], tabmargins=[0, 0, 0, 0], borderwidth=0)
    style.configure("TNotebook.Tab",
        background=T["bg3"], foreground=T["fg"],
        padding=(16, 7), font=("Segoe UI", 10))
    style.map("TNotebook.Tab",
        background=[("selected", T["accent"]), ("active", T["bg2"])],
        foreground=[("selected", "#ffffff"), ("active", T["fg"])])

    style.configure("Treeview",
        background=T["bg2"], fieldbackground=T["bg2"],
        foreground=T["fg"], rowheight=28, borderwidth=0, font=("Segoe UI", 10))
    style.configure("Treeview.Heading",
        background=T["bg3"], foreground=T["accent"],
        font=("Segoe UI", 10, "bold"), relief="flat")
    style.map("Treeview",
        background=[("selected", T["accent"])],
        foreground=[("selected", "#ffffff")])

    style.configure("TScrollbar",
        background=T["bg3"], troughcolor=T["bg"],
        arrowcolor=T["muted"], borderwidth=0)

    root.configure(bg=T["bg"])


def card_frame(parent, **kw):
    T = get()
    return tk.Frame(parent, bg=T["card"], bd=0,
                    highlightbackground=T["border"], highlightthickness=1, **kw)

def section_label(parent, text):
    T = get()
    return tk.Label(parent, text=text, bg=T["bg"], fg=T["accent"],
                    font=("Segoe UI", 12, "bold"))

def form_label(parent, text):
    T = get()
    return tk.Label(parent, text=text, bg=T["bg"], fg=T["fg"], font=("Segoe UI", 10))

def entry_field(parent, width=22):
    return ttk.Entry(parent, width=width)

def accent_button(parent, text, cmd):
    return ttk.Button(parent, text=text, command=cmd, style="Accent.TButton")

def danger_button(parent, text, cmd):
    return ttk.Button(parent, text=text, command=cmd, style="Danger.TButton")

def scrolled_frame(parent):
    T = get()
    outer  = tk.Frame(parent, bg=T["bg"])
    canvas = tk.Canvas(outer, bg=T["bg"], highlightthickness=0)
    sb     = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    inner  = tk.Frame(canvas, bg=T["bg"])
    inner.bind("<Configure>",
               lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=inner, anchor="nw")
    canvas.configure(yscrollcommand=sb.set)
    canvas.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    def _on_mousewheel(e, c=canvas):
        try:
            if c.winfo_exists():
                c.yview_scroll(int(-1*(e.delta/120)), "units")
        except tk.TclError:
            pass

    canvas.bind_all("<MouseWheel>", _on_mousewheel)
    return outer, inner

def stat_card(parent, title, value, color=None):
    T = get()
    c = color or T["accent"]
    f = tk.Frame(parent, bg=T["card"], bd=0,
                 highlightbackground=T["border"], highlightthickness=1)
    tk.Label(f, text=title, bg=T["card"], fg=T["muted"],
             font=("Segoe UI", 9)).pack(pady=(10, 2))
    tk.Label(f, text=value, bg=T["card"], fg=c,
             font=("Segoe UI", 15, "bold")).pack(pady=(0, 10), padx=14)
    return f
