"""Binary tree traversal page."""
import tkinter as tk
from tkinter import ttk

from algorithms.binary_tree import (build_assignment_tree, run_traversal, TRAVERSALS, DESCRIPTIONS)
from gui import theme as T
from gui.base_page import BasePage
from gui.widgets import LogBox, Player, StatusLabel, button, speed_scale, make_text
from gui.explain import render_markup
from visualizations.tree_view import TreeView

COMPARE = """
# Depth-first (recursive) vs breadth-first (queue)
- **Preorder, Inorder, Postorder** are DEPTH-FIRST. They go deep into one branch before returning. They use RECURSION; each call remembers the way back.
- **Level-order** is BREADTH-FIRST. It visits every node on one level before the next level. It uses a QUEUE (first-in, first-out).

# Results on the assignment tree (computed live by the code)
"""


class TreePage(BasePage):
    def __init__(self, parent):
        super().__init__(parent, "Binary Tree Traversals",
                         "The 31-node tree from the assignment. Choose a traversal, then step through it "
                         "or press Play. Visited nodes light up in visiting order.")
        self.root = build_assignment_tree()
        self.order, self.steps = [], []
        self.method = tk.StringVar(value="Preorder")
        self.speed = tk.DoubleVar(value=0.7)

        self.view = TreeView(self.left, self.root)
        self.view.pack(fill="both", expand=True)

        self.seq = tk.Label(self.left, text="", bg=T.BG, fg=T.GREEN, font=T.mono(10, True),
                            anchor="w", justify="left", wraplength=760)
        self.seq.pack(fill="x", pady=(8, 0))
        self.struct = tk.Label(self.left, text="", bg=T.BG, fg=T.TEAL, font=T.mono(10),
                               anchor="w", justify="left", wraplength=760)
        self.struct.pack(fill="x")

        row = tk.Frame(self.left, bg=T.BG)
        row.pack(fill="x", pady=(8, 0))
        self.method_buttons = {}
        for name in TRAVERSALS:
            b = button(row, name, lambda n=name: self.select(n))
            b.pack(side="left", padx=3)
            self.method_buttons[name] = b
        row2 = tk.Frame(self.left, bg=T.BG)
        row2.pack(fill="x", pady=(6, 0))
        self.b_next = button(row2, "Next Step", lambda: self.player.next(), accent=True)
        self.b_play = button(row2, "Play", lambda: self.player.play())
        self.b_pause = button(row2, "Pause", lambda: self.player.pause())
        self.b_reset = button(row2, "Reset", lambda: self.player.reset(), danger=True)
        for b in (self.b_next, self.b_play, self.b_pause, self.b_reset):
            b.pack(side="left", padx=3)
        speed_scale(row2, self.speed).pack(side="left", padx=(8, 0))
        self.status = StatusLabel(self.left)
        self.status.pack(fill="x", pady=(6, 0))

        self.log = LogBox(self.right, mono_font=False)
        self.add_tab("Live Steps", self.log)
        frame, text = make_text(self.right)
        self.add_tab("DFS vs BFS", frame)
        self._fill_compare(text)
        self.add_learn_tab("tree")

        self.player = Player(self, self.show_step, self.show_reset, self.on_state, self.speed)
        self.select("Preorder")

    def _fill_compare(self, text):
        render_markup(text, COMPARE)
        text.configure(state="normal")
        for name, func in TRAVERSALS.items():
            order = func(self.root)
            kind = "queue, BFS" if name == "Level-order" else "recursion, DFS"
            text.insert("end", f"\n{name}  ({DESCRIPTIONS[name]}; {kind})\n", "bold")
            text.insert("end", " ".join(map(str, order)) + "\n", "code")
        text.configure(state="disabled")

    def select(self, name):
        self.method.set(name)
        self.order, self.steps = run_traversal(name, self.root)   # <- the REAL algorithm runs here
        for n, b in self.method_buttons.items():
            b.configure(style="Accent.TButton" if n == name else "TButton")
        self.player.load(len(self.steps))
        self.log.clear()
        self.log.add(f"{name}: {DESCRIPTIONS[name]}", "accent")
        self.status.show(f"{name} selected. Press Next Step or Play.", "info")

    def show_reset(self):
        self.view.render([], None, ())
        self.seq.configure(text="Sequence: (empty)")
        self.struct.configure(text="")
        self.log.clear()
        self.log.add(f"{self.method.get()}: {DESCRIPTIONS[self.method.get()]}", "accent")

    def show_step(self, i):
        step = self.steps[i]
        visited = [s.value for s in self.steps[:i + 1]]
        path = step.container if step.container_name == "Recursion path" else ()
        self.view.render(visited, step.value, path)
        self.seq.configure(text="Sequence: " + " \u2192 ".join(map(str, visited)))
        self.struct.configure(text=f"{step.container_name}: " + (" \u2192 ".join(map(str, step.container)) or "(empty)"))
        self.log.add(f"Step {i + 1}/{len(self.steps)}:", "bold", newline=False)
        self.log.add(f"  {step.message}")
        if i == len(self.steps) - 1:
            self.status.show(f"{self.method.get()} complete: all {len(self.steps)} nodes visited.", "ok")
            self.log.add("Traversal complete.", "ok")
        else:
            self.status.show(f"Visited {step.value}  ({i + 1} of {len(self.steps)})", "info")

    def on_state(self, playing, finished):
        self.b_next.state(["disabled"] if (playing or finished) else ["!disabled"])
        self.b_play.state(["disabled"] if (playing or finished) else ["!disabled"])
        self.b_pause.state(["!disabled"] if playing else ["disabled"])
