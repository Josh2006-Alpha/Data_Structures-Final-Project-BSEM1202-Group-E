"""Huffman coding page."""
import tkinter as tk
from tkinter import ttk

from algorithms.huffman import (build_huffman_tree, generate_codes, encoded_length, fixed_length_bits,
                                is_prefix_free, encode, decode, ASSIGNMENT_FREQUENCIES)
from gui import theme as T
from gui.base_page import BasePage
from gui.widgets import LogBox, Player, StatusLabel, button, speed_scale, make_text
from visualizations.huffman_view import HuffmanView

NOTES = """
# Key ideas
- **Lossless compression**: the original data can be rebuilt exactly from the encoded bits.
- **Prefix-free**: no code is the start of another code, so decoding needs no separators.
- **Priority queue**: always gives the two nodes with the smallest frequencies.
- **Frequent = short**: rare symbols are merged first, so they end up deeper (longer codes).
"""


class HuffmanPage(BasePage):
    def __init__(self, parent):
        super().__init__(parent, "Huffman Coding",
                         "Frequencies from the assignment: a = 2, b = 4, c = 8, d = 16, e = 16. "
                         "A priority queue repeatedly merges the two lowest-frequency nodes.")
        self.freqs = dict(ASSIGNMENT_FREQUENCIES)
        self.root, self.leaves, self.steps = build_huffman_tree(self.freqs)   # REAL algorithm
        self.codes = generate_codes(self.root)
        self.total, self.rows = encoded_length(self.freqs, self.codes)
        self.speed = tk.DoubleVar(value=1.2)

        self.view = HuffmanView(self.left)
        self.view.pack(fill="both", expand=True)
        self.queue_label = tk.Label(self.left, text="", bg=T.BG, fg=T.TEAL, font=T.mono(11, True),
                                    anchor="w", wraplength=760, justify="left")
        self.queue_label.pack(fill="x", pady=(8, 0))
        self.result_label = tk.Label(self.left, text="", bg=T.BG, fg=T.GREEN, font=T.mono(11, True),
                                     anchor="w", wraplength=760, justify="left")
        self.result_label.pack(fill="x")

        row = tk.Frame(self.left, bg=T.BG)
        row.pack(fill="x", pady=(8, 0))
        self.b_next = button(row, "Next Step", lambda: self.player.next(), accent=True)
        self.b_play = button(row, "Play", lambda: self.player.play())
        self.b_pause = button(row, "Pause", lambda: self.player.pause())
        self.b_final = button(row, "Show Final Result", lambda: self.player.jump_to_end())
        self.b_reset = button(row, "Reset", lambda: self.player.reset(), danger=True)
        for b in (self.b_next, self.b_play, self.b_pause, self.b_final, self.b_reset):
            b.pack(side="left", padx=3)
        speed_scale(row, self.speed).pack(side="left", padx=(8, 0))

        row2 = tk.Frame(self.left, bg=T.BG)
        row2.pack(fill="x", pady=(8, 0))
        tk.Label(row2, text="Encode / decode (symbols a-e or bits):", bg=T.BG, fg=T.MUTED).pack(side="left")
        self.msg = tk.StringVar(value="abcde")
        ttk.Entry(row2, textvariable=self.msg, width=18).pack(side="left", padx=6)
        button(row2, "Encode", self.do_encode).pack(side="left", padx=3)
        button(row2, "Decode", self.do_decode).pack(side="left", padx=3)
        self.status = StatusLabel(self.left)
        self.status.pack(fill="x", pady=(6, 0))

        self.log = LogBox(self.right)
        self.add_tab("Live Steps", self.log)
        self.add_tab("Tables", self._build_tables())
        self.add_learn_tab("huffman")

        self.player = Player(self, self.show_step, self.show_reset, self.on_state, self.speed)
        self.player.load(len(self.steps))

    def _build_tables(self):
        box = tk.Frame(self.right, bg=T.PANEL)
        tk.Label(box, text="Frequency table", bg=T.PANEL, fg=T.TEAL, font=T.font(11, True)).pack(anchor="w", padx=10, pady=(10, 2))
        self.freq_tree = ttk.Treeview(box, columns=("s", "f"), show="headings", height=5)
        for c, t in (("s", "Symbol"), ("f", "Frequency")):
            self.freq_tree.heading(c, text=t)
            self.freq_tree.column(c, width=120, anchor="center")
        self.freq_tree.pack(fill="x", padx=10)
        for s, f in sorted(self.freqs.items()):
            self.freq_tree.insert("", "end", values=(s, f))
        tk.Label(box, text="Huffman codes", bg=T.PANEL, fg=T.TEAL, font=T.font(11, True)).pack(anchor="w", padx=10, pady=(12, 2))
        self.code_tree = ttk.Treeview(box, columns=("s", "f", "c", "l", "b"), show="headings", height=5)
        for c, t, w in (("s", "Symbol", 60), ("f", "Freq", 50), ("c", "Code", 70), ("l", "Length", 60), ("b", "Freq x Length", 100)):
            self.code_tree.heading(c, text=t)
            self.code_tree.column(c, width=w, anchor="center")
        self.code_tree.pack(fill="x", padx=10)
        self.calc = tk.Label(box, text="Run the algorithm to the last step to see the codes.",
                             bg=T.PANEL, fg=T.MUTED, font=T.mono(10), justify="left", wraplength=400, anchor="w")
        self.calc.pack(fill="x", padx=10, pady=10)
        return box

    # ---- stepping ------------------------------------------------------
    def show_reset(self):
        self.view.render(self.leaves)
        self.queue_label.configure(text="Priority queue: " + ", ".join(n.label() for n in self.leaves))
        self.result_label.configure(text="")
        self.log.clear()
        self.log.add("Start: every symbol is a leaf in the priority queue (lowest frequency first).", "accent")
        self.log.add("Queue: " + ", ".join(n.label() for n in self.leaves), "muted")
        self._clear_codes()
        self.status.show("Press Next Step or Play.", "info")

    def show_step(self, i):
        s = self.steps[i]
        last = i == len(self.steps) - 1
        self.view.render(s.forest, highlight=s.parent, codes=self.codes if last else None)
        self.queue_label.configure(text="Priority queue: " + ", ".join(s.queue_after))
        self.log.add(f"Step {s.number}", "head")
        self.log.add(f"Remove the two smallest: {s.left.label()} and {s.right.label()}.")
        self.log.add(f"Merge: {s.left.freq} + {s.right.freq} = {s.parent.freq}. "
                     f"{s.left.label()} is the LEFT child (0), {s.right.label()} the RIGHT child (1).")
        self.log.add("Queue now: " + ", ".join(s.queue_after), "muted")
        self.status.show(f"Merged into a node of frequency {s.parent.freq}.", "info")
        if last:
            self._show_final()

    def _show_final(self):
        self.log.add("Tree complete", "head")
        for sym, f, code, ln, bits in self.rows:
            self.log.add(f"  {sym}: {code:<5} ({f} x {ln} = {bits} bits)", "ok")
        calc = " + ".join(f"{f}x{ln}" for _, f, _, ln, _ in self.rows)
        self.log.add(f"Encoded length = {calc} = {self.total} bits", "ok")
        self._fill_codes()
        self.result_label.configure(text=f"Encoded length = {self.total} bits")
        self.status.show(f"Done. Huffman coding needs {self.total} bits.", "ok")

    def _clear_codes(self):
        for item in self.code_tree.get_children():
            self.code_tree.delete(item)
        self.calc.configure(text="Run the algorithm to the last step to see the codes.", fg=T.MUTED)

    def _fill_codes(self):
        self._clear_codes()
        for row in self.rows:
            self.code_tree.insert("", "end", values=row)
        per, fixed = fixed_length_bits(self.freqs)
        terms = " + ".join(f"{f}x{ln}" for _, f, _, ln, _ in self.rows)
        self.calc.configure(fg=T.TEXT, text=(
            f"Weighted length:\n{terms}\n= {self.total} bits\n\n"
            f"Fixed {per}-bit code: {sum(self.freqs.values())} x {per} = {fixed} bits\n"
            f"Saved: {fixed - self.total} bits ({100 * (fixed - self.total) / fixed:.1f}%)\n"
            f"Prefix-free: {'yes' if is_prefix_free(self.codes) else 'NO'}"))

    def on_state(self, playing, finished):
        self.b_next.state(["disabled"] if (playing or finished) else ["!disabled"])
        self.b_play.state(["disabled"] if (playing or finished) else ["!disabled"])
        self.b_pause.state(["!disabled"] if playing else ["disabled"])
        self.b_final.state(["disabled"] if finished else ["!disabled"])

    # ---- encode / decode ---------------------------------------------------
    def do_encode(self):
        text = self.msg.get().strip()
        if not text:
            self.status.show("Type some symbols (a-e) to encode.", "err")
            return
        try:
            bits = encode(text, self.codes)
        except ValueError as err:
            self.status.show(str(err), "err")
            return
        self.status.show(f"'{text}' \u2192 {bits}  ({len(bits)} bits instead of {len(text) * 3} with 3-bit codes)", "ok")

    def do_decode(self):
        bits = self.msg.get().strip()
        if not bits:
            self.status.show("Type a bit string (0s and 1s) to decode.", "err")
            return
        try:
            text = decode(bits, self.root)
        except ValueError as err:
            self.status.show(str(err), "err")
            return
        self.status.show(f"{bits} \u2192 '{text}'", "ok")
