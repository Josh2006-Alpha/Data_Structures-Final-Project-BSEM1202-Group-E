"""About page: project details, marking scheme, technologies."""
import tkinter as tk

import project_info as P
from gui import theme as T
from gui.base_page import BasePage
from gui.widgets import card


class AboutPage(BasePage):
    def __init__(self, parent):
        super().__init__(parent, "About AlgoLab", "Project information and how this application meets the assignment.",
                         right_width=420)
        self.right.destroy()
        self.left.grid_configure(columnspan=2, padx=0)
        info = card(self.left)
        info.pack(fill="x")
        rows = [("Application", f"{P.APP_NAME} - {P.APP_SUBTITLE}"), ("Course", P.COURSE),
                ("University", P.UNIVERSITY), ("Department", P.DEPARTMENT), ("Project", P.PROJECT),
                ("Examiner", P.EXAMINER), ("Semester", P.SEMESTER),
                ("Group members", ", ".join(P.GROUP_MEMBERS) or "(add names in project_info.py)")]
        for i, (k, v) in enumerate(rows):
            tk.Label(info, text=k, bg=T.CARD, fg=T.MUTED, font=T.font(10, True), width=14, anchor="w").grid(
                row=i, column=0, padx=(14, 6), pady=4, sticky="w")
            tk.Label(info, text=v, bg=T.CARD, fg=T.TEXT, font=T.font(10), anchor="w").grid(
                row=i, column=1, pady=4, sticky="w")

        marks = card(self.left)
        marks.pack(fill="x", pady=(12, 0))
        tk.Label(marks, text="Assessment criteria (100 marks, 30% of the module)", bg=T.CARD, fg=T.TEAL,
                 font=T.font(11, True)).pack(anchor="w", padx=14, pady=(10, 4))
        covered = {"Binary Trees": "Tree Traversals page",
                   "Graph": "Dijkstra and Prim pages", "Recursion": "Tower of Hanoi page",
                   "Documentation and GitHub": "README, docs/ and report",
                   "Individual Presentation": "Presentation guide in docs/"}
        for name, m in P.MARKS:
            r = tk.Frame(marks, bg=T.CARD)
            r.pack(fill="x", padx=14, pady=1)
            tk.Label(r, text=f"{name}", bg=T.CARD, fg=T.TEXT, width=26, anchor="w").pack(side="left")
            tk.Label(r, text=f"{m} marks", bg=T.CARD, fg=T.AMBER, width=10, anchor="w").pack(side="left")
            tk.Label(r, text=covered[name], bg=T.CARD, fg=T.MUTED).pack(side="left")
        tk.Frame(marks, bg=T.CARD, height=8).pack()

        tech = card(self.left)
        tech.pack(fill="x", pady=(12, 0))
        tk.Label(tech, text="Technologies", bg=T.CARD, fg=T.TEAL, font=T.font(11, True)).pack(anchor="w", padx=14, pady=(10, 4))
        tk.Label(tech, justify="left", anchor="w", bg=T.CARD, fg=T.TEXT, wraplength=900, text=(
            "Python 3 (standard library only)  |  Tkinter / ttk for the interface  |  heapq for priority queues  |  "
            "collections.deque for the queue  |  unittest for automated tests.\n"
            "Works offline. The algorithm modules in algorithms/ contain no GUI code and can be run and tested on their own.")
            ).pack(anchor="w", padx=14, pady=(0, 12))
