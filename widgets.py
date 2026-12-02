"""Small reusable widgets: log box, status label, card, step Player."""
import tkinter as tk
from tkinter import ttk

from gui import theme as T


def make_text(parent, mono_font=False, size=10, **kw):
    """Read-only dark Text widget with a scrollbar. Returns (frame, text)."""
    frame = tk.Frame(parent, bg=T.PANEL)
    text = tk.Text(frame, bg=T.PANEL, fg=T.TEXT, relief="flat", wrap="word", padx=12, pady=10,
                   font=T.mono(size) if mono_font else T.font(size), insertbackground=T.TEXT,
                   highlightthickness=0, borderwidth=0, spacing1=2, spacing3=2, cursor="arrow", **kw)
    bar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
    xbar = ttk.Scrollbar(frame, orient="horizontal", command=text.xview)
    text.configure(yscrollcommand=bar.set, xscrollcommand=xbar.set)
    bar.pack(side="right", fill="y")
    xbar.pack(side="bottom", fill="x")
    text.pack(side="left", fill="both", expand=True)
    for tag, color in (("ok", T.GREEN), ("warn", T.AMBER), ("err", T.RED), ("muted", T.MUTED),
                       ("accent", T.TEAL), ("purple", T.PURPLE)):
        text.tag_configure(tag, foreground=color)
    text.tag_configure("head", foreground=T.TEAL, font=T.font(size + 2, True), spacing1=8)
    text.tag_configure("bold", font=T.font(size, True))
    text.tag_configure("code", font=T.mono(size - 1), background="#0A1424", foreground="#C9D6F0",
                       lmargin1=10, lmargin2=10, rmargin=10, wrap="none")
    text.tag_configure("current", background="#1D3A6B")
    text.configure(state="disabled")
    return frame, text


class LogBox(tk.Frame):
    """Scrolling read-only log used for the live step-by-step explanation."""

    def __init__(self, parent, mono_font=False):
        super().__init__(parent, bg=T.PANEL)
        self.frame, self.text = make_text(self, mono_font=mono_font)
        self.frame.pack(fill="both", expand=True)

    def add(self, line, tag=None, newline=True):
        self.text.configure(state="normal")
        self.text.insert("end", line + ("\n" if newline else ""), tag or ())
        self.text.configure(state="disabled")
        self.text.see("end")

    def clear(self):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.configure(state="disabled")


class StatusLabel(tk.Label):
    """One-line message: kind is 'ok', 'err', 'info' or 'warn'."""
    COLORS = {"ok": T.GREEN, "err": T.RED, "info": T.MUTED, "warn": T.AMBER}

    def __init__(self, parent, **kw):
        super().__init__(parent, bg=T.BG, fg=T.MUTED, font=T.font(10), anchor="w",
                         justify="left", wraplength=640, **kw)

    def show(self, message, kind="info"):
        self.configure(text=message, fg=self.COLORS.get(kind, T.MUTED))


def card(parent, **kw):
    return tk.Frame(parent, bg=T.CARD, highlightbackground=T.BORDER, highlightthickness=1, **kw)


def button(parent, text, command, accent=False, danger=False, width=None):
    style = "Accent.TButton" if accent else ("Danger.TButton" if danger else "TButton")
    return ttk.Button(parent, text=text, command=command, style=style, width=width)


def speed_scale(parent, variable):
    """Slider for the animation delay (seconds between steps)."""
    box = tk.Frame(parent, bg=T.BG)
    tk.Label(box, text="Speed", bg=T.BG, fg=T.MUTED, font=T.font(9)).pack(side="left", padx=(8, 4))
    ttk.Scale(box, from_=2.0, to=0.2, variable=variable, length=110).pack(side="left")
    return box


class Player:
    """
    Step controller shared by the pages.
    The algorithm has ALREADY produced a list of steps; Player just walks through
    them (Next / Play / Pause / Reset) and tells the page which step to draw.
    """

    def __init__(self, widget, on_show, on_reset, on_state=None, delay_var=None):
        self.widget = widget
        self.on_show = on_show          # called with the step index to display
        self.on_reset = on_reset        # called to draw the "before any step" view
        self.on_state = on_state        # called when playing / finished changes
        self.delay_var = delay_var
        self.total = 0
        self.index = -1
        self.playing = False
        self._job = None

    def load(self, total):
        self.stop()
        self.total = total
        self.index = -1
        self.on_reset()
        self._notify()

    @property
    def finished(self):
        return self.index >= self.total - 1

    def next(self):
        if self.total and not self.finished:
            self.index += 1
            self.on_show(self.index)
        self._notify()
        return not self.finished

    def play(self):
        if self.finished or not self.total:
            return
        self.playing = True
        self._notify()
        self._tick()

    def _tick(self):
        if not self.playing:
            return
        if not self.next():
            self.playing = False
            self._notify()
            return
        delay = int((self.delay_var.get() if self.delay_var else 0.8) * 1000)
        self._job = self.widget.after(delay, self._tick)

    def pause(self):
        self.stop()
        self._notify()

    def stop(self):
        self.playing = False
        if self._job is not None:
            self.widget.after_cancel(self._job)
            self._job = None

    def reset(self):
        self.stop()
        self.index = -1
        self.on_reset()
        self._notify()

    def jump_to_end(self):
        self.stop()
        while self.total and not self.finished:      # show every remaining step (keeps the log complete)
            self.index += 1
            self.on_show(self.index)
        self._notify()

    def _notify(self):
        if self.on_state:
            self.on_state(self.playing, self.finished)
