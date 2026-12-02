"""Left navigation sidebar."""
import tkinter as tk

from gui import theme as T


class Sidebar(tk.Frame):
    def __init__(self, parent, items, on_select, title, subtitle):
        super().__init__(parent, bg=T.PANEL, width=232)
        self.pack_propagate(False)
        self.on_select = on_select
        self.buttons = {}

        brand = tk.Frame(self, bg=T.PANEL)
        brand.pack(fill="x", padx=18, pady=(22, 18))
        tk.Label(brand, text=title, bg=T.PANEL, fg=T.TEXT, font=T.font(20, True)).pack(anchor="w")
        tk.Label(brand, text=subtitle, bg=T.PANEL, fg=T.MUTED, font=T.font(9),
                 wraplength=190, justify="left").pack(anchor="w")
        tk.Frame(self, bg=T.BORDER, height=1).pack(fill="x", padx=18, pady=(0, 10))

        for key, label, badge in items:
            row = tk.Frame(self, bg=T.PANEL, cursor="hand2")
            row.pack(fill="x", padx=10, pady=1)
            b = tk.Label(row, text=badge, bg=T.PANEL, fg=T.MUTED, font=T.font(9, True), width=3)
            b.pack(side="left", padx=(8, 4), pady=9)
            t = tk.Label(row, text=label, bg=T.PANEL, fg=T.TEXT, font=T.font(11), anchor="w")
            t.pack(side="left", fill="x", expand=True)
            for w in (row, b, t):
                w.bind("<Button-1>", lambda e, k=key: self.select(k))
                w.bind("<Enter>", lambda e, k=key: self._hover(k, True))
                w.bind("<Leave>", lambda e, k=key: self._hover(k, False))
            self.buttons[key] = (row, b, t)
        self.current = None

    def _paint(self, key, bg, badge_fg):
        row, b, t = self.buttons[key]
        for w in (row, b, t):
            w.configure(bg=bg)
        b.configure(fg=badge_fg)

    def _hover(self, key, inside):
        if key != self.current:
            self._paint(key, T.CARD if inside else T.PANEL, T.MUTED)

    def select(self, key, notify=True):
        if self.current:
            self._paint(self.current, T.PANEL, T.MUTED)
        self.current = key
        self._paint(key, T.ACCENT_DARK, "white")
        if notify:
            self.on_select(key)

    def footer(self, text):
        tk.Label(self, text=text, bg=T.PANEL, fg=T.MUTED, font=T.font(8), justify="left",
                 wraplength=200).pack(side="bottom", anchor="w", padx=18, pady=14)
