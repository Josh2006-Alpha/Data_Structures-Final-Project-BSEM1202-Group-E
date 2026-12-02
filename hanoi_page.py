"""Tower of Hanoi page: recursion, animation, Start / Pause / Resume / Next Move / Reset."""
import tkinter as tk
from tkinter import ttk

from algorithms.tower_of_hanoi import (solve, validate_disks, initial_pegs, apply_move, MAX_DISKS)
from gui import theme as T
from gui.base_page import BasePage
from gui.widgets import LogBox, StatusLabel, button, speed_scale
from visualizations.hanoi_view import HanoiView


class HanoiPage(BasePage):
    def __init__(self, parent):
        super().__init__(parent, "Tower of Hanoi  (Recursion)",
                         "Move all disks from rod A to rod C. One disk at a time, only the top disk, "
                         "never a larger disk on a smaller one. The moves are produced by a real recursive function.")
        self.moves, self.events = [], []
        self.pegs = initial_pegs(3)
        self.n = 3
        self.index = 0                 # number of moves already made
        self.shown_events = 0
        self.auto = False              # auto-play running
        self.animating = False
        self.speed = tk.DoubleVar(value=1.0)

        self.view = HanoiView(self.left)
        self.view.pack(fill="both", expand=True)

        stats = tk.Frame(self.left, bg=T.BG)
        stats.pack(fill="x", pady=(8, 0))
        self.counter = tk.Label(stats, text="", bg=T.BG, fg=T.TEXT, font=T.font(12, True))
        self.counter.pack(side="left")
        speed_scale(stats, self.speed).pack(side="left", padx=(18, 0))
        self.formula = tk.Label(stats, text="", bg=T.BG, fg=T.AMBER, font=T.font(11, True))
        self.formula.pack(side="right")

        row = tk.Frame(self.left, bg=T.BG)
        row.pack(fill="x", pady=(8, 0))
        tk.Label(row, text="Disks (1-%d)" % MAX_DISKS, bg=T.BG, fg=T.MUTED).pack(side="left")
        self.disks = tk.StringVar(value="3")
        self.spin = ttk.Spinbox(row, from_=1, to=MAX_DISKS, width=4, textvariable=self.disks,
                                command=self.reset)
        self.spin.pack(side="left", padx=(6, 12))
        self.spin.bind("<Return>", lambda e: self.reset())
        self.b_start = button(row, "Start", self.start, accent=True)
        self.b_pause = button(row, "Pause", self.pause)
        self.b_resume = button(row, "Resume", self.resume)
        self.b_next = button(row, "Next Move", self.next_move)
        self.b_reset = button(row, "Reset", self.reset, danger=True)
        for b in (self.b_start, self.b_pause, self.b_resume, self.b_next, self.b_reset):
            b.pack(side="left", padx=3)
        self.status = StatusLabel(self.left)
        self.status.pack(fill="x", pady=(6, 0))

        self.log = LogBox(self.right, mono_font=True)
        self.add_tab("Recursion Steps", self.log)
        hist = tk.Frame(self.right, bg=T.PANEL)
        self.tree = ttk.Treeview(hist, columns=("no", "disk", "src", "dst"), show="headings")
        for col, text, w in (("no", "Move", 60), ("disk", "Disk", 60), ("src", "From", 70), ("dst", "To", 70)):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=w, anchor="center")
        bar = ttk.Scrollbar(hist, command=self.tree.yview)
        self.tree.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)
        self.add_tab("Move History", hist)
        self.add_learn_tab("hanoi")
        self.reset()

    # ------------------------------------------------------------------
    def _read_n(self):
        try:
            return validate_disks(self.disks.get())
        except ValueError as err:
            self.status.show(str(err), "err")
            return None

    def _update_buttons(self):
        busy = self.animating
        finished = bool(self.moves) and self.index >= len(self.moves)
        self.b_start.state(["disabled"] if (self.auto or busy or finished) else ["!disabled"])
        self.b_pause.state(["!disabled"] if self.auto else ["disabled"])
        self.b_resume.state(["!disabled"] if (not self.auto and not busy and self.moves and not finished
                                             and self.index > 0) else ["disabled"])
        self.b_next.state(["disabled"] if (self.auto or busy or finished) else ["!disabled"])

    def _update_labels(self):
        total = len(self.moves) if self.moves else 2 ** self.n - 1
        self.counter.configure(text=f"Move {self.index} of {total}")
        self.formula.configure(text=f"Total moves = 2^{self.n} - 1 = {2 ** self.n - 1}")

    def _load(self):
        """Run the recursion for the chosen n (only when needed)."""
        n = self._read_n()
        if n is None:
            return False
        if not self.moves or n != self.n:
            self.n = n
            self.moves, self.events = solve(n)       # <- REAL recursion runs here
            self.pegs = initial_pegs(n)
            self.index = 0
            self.shown_events = 0
        return True

    def reset(self):
        self.auto = False
        self.animating = False
        n = self._read_n()
        if n is None:
            return
        self.n = n
        self.moves, self.events = [], []
        self.pegs = initial_pegs(n)
        self.index = 0
        self.shown_events = 0
        self.view.set_state(n, self.pegs)
        self.log.clear()
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.log.add("Press Start or Next Move. The recursion trace appears here.", "muted")
        self.status.show(f"Ready: {n} disk(s) on rod A. The solution needs {2 ** n - 1} moves.", "info")
        self._update_labels()
        self._update_buttons()

    # ---- controls -----------------------------------------------------
    def start(self):
        if self.animating:
            return
        if self.index >= len(self.moves) and self.moves:
            self.reset()
        if not self._load():
            return
        self.log.clear()
        self.auto = True
        self.status.show("Running...", "info")
        self._update_buttons()
        self._step()

    def pause(self):
        self.auto = False
        self.status.show("Paused. Press Resume to continue or Next Move for one move.", "info")
        self._update_buttons()

    def resume(self):
        if not self.moves or self.index >= len(self.moves):
            return
        self.auto = True
        self.status.show("Running...", "info")
        self._update_buttons()
        if not self.animating:
            self._step()

    def next_move(self):
        if self.animating or self.auto:
            return
        if not self._load():
            return
        if self.index >= len(self.moves):
            self.status.show("All moves are done. Press Reset to try again.", "ok")
            return
        self._step()

    def _step(self):
        """Perform ONE move: show the recursion trace, animate the disk, update the state."""
        if self.animating or self.index >= len(self.moves):
            return
        move = self.moves[self.index]
        if self.index == 0:
            self.log.clear()
        self._show_trace_until(move)
        self.animating = True
        self.view.speed = max(0.4, min(1.6, self.speed.get()))
        self._update_buttons()

        def done():
            self.animating = False
            apply_move(self.pegs, move)               # checks the three rules
            self.index += 1
            self._add_history(move)
            self._update_labels()
            if self.index >= len(self.moves):
                self.auto = False
                self.status.show(f"Solved in {len(self.moves)} moves = 2^{self.n} - 1. "
                                 f"All disks are on rod C.", "ok")
            elif self.auto:
                delay = int(self.speed.get() * 250)
                self.after(delay, self._step_if_auto)
            else:
                self.status.show(f"Move {move.number}: disk {move.disk} from {move.source} to {move.target}.", "info")
            self._update_buttons()
        self.view.animate_move(move, done)

    def _step_if_auto(self):
        if self.auto and not self.animating:
            self._step()

    def _add_history(self, move):
        self.tree.insert("", "end", values=(move.number, move.disk, move.source, move.target))
        self.tree.yview_moveto(1)

    def _show_trace_until(self, move):
        """Append the recursion events up to (and including) this move to the log."""
        while self.shown_events < len(self.events):
            ev = self.events[self.shown_events]
            self.shown_events += 1
            pad = "  " * ev.depth
            if ev.kind == "call":
                self.log.add(f"{pad}{ev.text}", "muted")
            elif ev.kind == "base":
                self.log.add(f"{pad}  BASE CASE reached (n = 1)", "warn")
            else:
                self.log.add(f"{pad}  {ev.text}", "ok")
                if ev.move is move:
                    break
