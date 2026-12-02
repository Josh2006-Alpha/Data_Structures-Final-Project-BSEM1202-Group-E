"""Colours, fonts and ttk styling shared by every page (dark navy theme)."""
import tkinter as tk
from tkinter import ttk, font as tkfont

BG = "#0B1220"          # window background
PANEL = "#111B2E"       # drawing areas / panels
CARD = "#16233B"        # cards and buttons
CARD_HOVER = "#1E2F4F"
BORDER = "#2A3C5E"
TEXT = "#E6EDF7"
MUTED = "#93A4C0"
ACCENT = "#3B82F6"      # blue
ACCENT_DARK = "#2563EB"
TEAL = "#22D3EE"
GREEN = "#34D399"
AMBER = "#FBBF24"
RED = "#F87171"
PURPLE = "#A78BFA"

UI_FONT = "TkDefaultFont"
MONO_FONT = "TkFixedFont"


def font(size=10, bold=False):
    return (UI_FONT, size, "bold") if bold else (UI_FONT, size)


def mono(size=10, bold=False):
    return (MONO_FONT, size, "bold") if bold else (MONO_FONT, size)


def _first_available(candidates, fallback):
    available = {f.lower(): f for f in tkfont.families()}
    for name in candidates:
        if name.lower() in available:
            return available[name.lower()]
    return fallback


def setup(root):
    """Pick fonts and configure every ttk widget style."""
    global UI_FONT, MONO_FONT
    UI_FONT = _first_available(["Segoe UI", "Helvetica Neue", "Ubuntu", "Noto Sans",
                                "DejaVu Sans", "Arial", "Helvetica"], "TkDefaultFont")
    MONO_FONT = _first_available(["Consolas", "Menlo", "DejaVu Sans Mono", "Liberation Mono",
                                  "Courier New", "Courier"], "TkFixedFont")
    root.configure(bg=BG)
    s = ttk.Style(root)
    s.theme_use("clam")

    s.configure(".", background=BG, foreground=TEXT, font=font(10), bordercolor=BORDER,
                lightcolor=BG, darkcolor=BG, troughcolor=PANEL)
    s.configure("TFrame", background=BG)
    s.configure("TLabel", background=BG, foreground=TEXT)

    s.configure("TButton", background=CARD, foreground=TEXT, padding=(12, 6),
                borderwidth=1, relief="flat", focuscolor=CARD, font=font(10), width=0)
    s.map("TButton", background=[("disabled", PANEL), ("active", CARD_HOVER)],
          foreground=[("disabled", "#5B6B88")])
    s.configure("Accent.TButton", background=ACCENT, foreground="white", font=font(10, True))
    s.map("Accent.TButton", background=[("disabled", PANEL), ("active", ACCENT_DARK)],
          foreground=[("disabled", "#5B6B88")])
    s.configure("Danger.TButton", background="#7F1D1D", foreground="white")
    s.map("Danger.TButton", background=[("disabled", PANEL), ("active", "#991B1B")])

    s.configure("TEntry", fieldbackground=PANEL, foreground=TEXT, insertcolor=TEXT, padding=5,
                bordercolor=BORDER)
    s.configure("TSpinbox", fieldbackground=PANEL, foreground=TEXT, insertcolor=TEXT,
                arrowcolor=TEXT, padding=4, bordercolor=BORDER)
    s.configure("TCombobox", fieldbackground=PANEL, background=CARD, foreground=TEXT,
                arrowcolor=TEXT, padding=4, bordercolor=BORDER)
    s.map("TCombobox", fieldbackground=[("readonly", PANEL)], foreground=[("readonly", TEXT)],
          selectbackground=[("readonly", PANEL)], selectforeground=[("readonly", TEXT)])
    root.option_add("*TCombobox*Listbox.background", PANEL)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)

    s.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(0, 0, 0, 0))
    s.configure("TNotebook.Tab", background=PANEL, foreground=MUTED, padding=(14, 7),
                borderwidth=0, font=font(10), bordercolor=BG, lightcolor=PANEL, darkcolor=PANEL)
    s.map("TNotebook.Tab", background=[("selected", CARD)], foreground=[("selected", TEXT)],
          lightcolor=[("selected", CARD)], darkcolor=[("selected", CARD)], bordercolor=[("selected", CARD)])

    s.configure("Learn.TNotebook", background=BG, borderwidth=0)
    s.configure("Learn.TNotebook.Tab", background=PANEL, foreground=MUTED, padding=(7, 6),
                borderwidth=0, font=font(9), bordercolor=BG, lightcolor=PANEL, darkcolor=PANEL)
    s.map("Learn.TNotebook.Tab", background=[("selected", CARD)], foreground=[("selected", TEXT)],
          lightcolor=[("selected", CARD)], darkcolor=[("selected", CARD)], bordercolor=[("selected", CARD)])

    s.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TEXT,
                rowheight=26, borderwidth=0, font=font(10))
    s.configure("Treeview.Heading", background=CARD, foreground=TEXT, font=font(10, True),
                relief="flat", padding=5)
    s.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "white")])
    s.map("Treeview.Heading", background=[("active", CARD_HOVER)])

    for name in ("TScrollbar", "Vertical.TScrollbar"):
        s.configure(name, background=BORDER, troughcolor=PANEL, arrowcolor=MUTED, bordercolor=PANEL,
                    lightcolor=BORDER, darkcolor=BORDER, gripcount=0)
        s.map(name, background=[("active", "#3A5080"), ("!active", BORDER)],
              lightcolor=[("active", "#3A5080")], darkcolor=[("active", "#3A5080")])
    s.configure("Horizontal.TScale", background=BG, troughcolor=PANEL)
