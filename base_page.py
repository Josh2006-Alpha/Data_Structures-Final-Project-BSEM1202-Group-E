"""BasePage: header + drawing area on the left + tabbed side panel on the right."""
import tkinter as tk
from tkinter import ttk

from gui import theme as T
from gui.explain import ExplanationPanel


class BasePage(tk.Frame):
    def __init__(self, parent, title, subtitle, right_width=450):
        super().__init__(parent, bg=T.BG)
        head = tk.Frame(self, bg=T.BG)
        head.pack(fill="x", padx=22, pady=(16, 8))
        tk.Label(head, text=title, bg=T.BG, fg=T.TEXT, font=T.font(20, True)).pack(anchor="w")
        tk.Label(head, text=subtitle, bg=T.BG, fg=T.MUTED, font=T.font(10), wraplength=1000,
                 justify="left").pack(anchor="w", pady=(2, 0))

        body = tk.Frame(self, bg=T.BG)
        body.pack(fill="both", expand=True, padx=22, pady=(4, 16))
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=0, minsize=right_width)
        body.rowconfigure(0, weight=1)

        self.left = tk.Frame(body, bg=T.BG)
        self.left.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        self.right = ttk.Notebook(body, width=right_width)
        self.right.grid(row=0, column=1, sticky="nsew")

    def add_tab(self, name, widget):
        self.right.add(widget, text=name)

    def add_learn_tab(self, topic):
        self.add_tab("Learn", ExplanationPanel(self.right, topic))

    def on_show(self):
        """Called by the main window each time this page is displayed."""
