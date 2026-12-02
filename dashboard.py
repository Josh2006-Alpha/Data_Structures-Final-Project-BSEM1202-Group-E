"""Dashboard: overview cards for every module."""
import tkinter as tk

from gui import theme as T

MODULES = [
    ("hanoi", "01", "Tower of Hanoi",
     "Real recursion generates every move. Animated disks, move history, 2^n - 1 formula."),
    ("tree", "02", "Tree Traversals",
     "Preorder, inorder, postorder and level-order on the 31-node assignment tree."),
    ("huffman", "03", "Huffman Coding",
     "Priority-queue merging, the Huffman tree, binary codes and the 96-bit result."),
    ("dijkstra", "04", "Dijkstra",
     "Shortest paths from A on both graphs, with relaxation steps and the distance table."),
    ("prim", "05", "Prim's MST",
     "Minimum spanning tree on both graphs with cycle rejection and V-1 verification."),
]


class Dashboard(tk.Frame):
    def __init__(self, parent, on_open, app_name, subtitle):
        super().__init__(parent, bg=T.BG)
        head = tk.Frame(self, bg=T.BG)
        head.pack(fill="x", padx=26, pady=(20, 6))
        tk.Label(head, text=f"{app_name}  \u2013  {subtitle}", bg=T.BG, fg=T.TEXT, font=T.font(22, True)).pack(anchor="w")
        tk.Label(head, bg=T.BG, fg=T.MUTED, font=T.font(11), justify="left", wraplength=980, text=(
            "An interactive teaching tool for DCOMP320. Every module runs the real Python algorithm, draws "
            "what it does step by step, and explains the logic and code.")).pack(anchor="w", pady=(4, 0))

        grid = tk.Frame(self, bg=T.BG)
        grid.pack(fill="x", padx=26, pady=12)
        for c in range(3):
            grid.columnconfigure(c, weight=1, uniform="cards")
        for i, (key, num, name, desc) in enumerate(MODULES):
            self._card(grid, key, num, name, desc, on_open).grid(row=i // 3, column=i % 3, sticky="nsew",
                                                               padx=6, pady=6)

        bottom = tk.Frame(self, bg=T.BG)
        bottom.pack(fill="both", expand=True, padx=26, pady=(4, 16))
        bottom.columnconfigure(0, weight=3, uniform="b")
        bottom.columnconfigure(1, weight=2, uniform="b")
        self._panel(bottom, 0, "Project overview and purpose", (
            "This application upgrades the group's data structures and algorithms project into one "
            "desktop program. It shows how recursion solves the Tower of Hanoi, how a "
            "binary tree is traversed, how Huffman coding compresses data, and how Dijkstra and Prim "
            "solve two different graph problems.\n\n"
            "Each page has a live step-by-step log and a Learn tab with the explanation, real source code, "
            "worked example and common mistakes."))
        self._panel(bottom, 1, "Technologies used", (
            "\u2022  Python 3 (standard library only)\n\u2022  Tkinter / ttk graphical interface\n"
            "\u2022  heapq - priority queues\n\u2022  collections.deque - queue\n"
            "\u2022  unittest - automated tests\n\u2022  No internet connection needed"))

    def _card(self, parent, key, num, name, desc, on_open):
        f = tk.Frame(parent, bg=T.CARD, highlightbackground=T.BORDER, highlightthickness=1, cursor="hand2")
        top = tk.Frame(f, bg=T.CARD)
        top.pack(fill="x", padx=14, pady=(12, 2))
        tk.Label(top, text=num, bg=T.ACCENT_DARK, fg="white", font=T.font(10, True), width=3).pack(side="left")
        tk.Label(top, text=name, bg=T.CARD, fg=T.TEXT, font=T.font(13, True)).pack(side="left", padx=10)
        tk.Label(f, text=desc, bg=T.CARD, fg=T.MUTED, font=T.font(10), wraplength=300, justify="left",
                 anchor="w").pack(fill="x", padx=14, pady=(2, 6))
        tk.Label(f, text="Open module  \u2192", bg=T.CARD, fg=T.TEAL, font=T.font(10, True),
                 anchor="w").pack(fill="x", padx=14, pady=(0, 12))
        def paint(color):
            for w in [f] + list(f.winfo_children()):
                if isinstance(w, tk.Label) and w.cget("bg") in (T.CARD, T.CARD_HOVER):
                    w.configure(bg=color)
            top.configure(bg=color)
            f.configure(bg=color)
            for w in top.winfo_children():
                if w.cget("bg") in (T.CARD, T.CARD_HOVER):
                    w.configure(bg=color)
        for w in [f, top] + list(f.winfo_children()) + list(top.winfo_children()):
            w.bind("<Button-1>", lambda e, k=key: on_open(k))
            w.bind("<Enter>", lambda e: paint(T.CARD_HOVER))
            w.bind("<Leave>", lambda e: paint(T.CARD))
        return f

    def _panel(self, parent, col, title, body):
        f = tk.Frame(parent, bg=T.CARD, highlightbackground=T.BORDER, highlightthickness=1)
        f.grid(row=0, column=col, sticky="nsew", padx=6)
        tk.Label(f, text=title, bg=T.CARD, fg=T.TEAL, font=T.font(12, True)).pack(anchor="w", padx=14, pady=(12, 4))
        tk.Label(f, text=body, bg=T.CARD, fg=T.TEXT, font=T.font(10), justify="left", anchor="nw",
                 wraplength=(520 if col == 0 else 340)).pack(fill="both", expand=True, padx=14, pady=(0, 12))
