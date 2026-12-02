"""
ExplanationPanel - the educational "Learn" tab shown on every algorithm page.
Tabs: Overview, Steps, Code, Example, Mistakes.
The Code tab shows the REAL source of the algorithm functions (via inspect),
so what students read is exactly what runs.
"""
import inspect
import re
import tkinter as tk
from tkinter import ttk

from gui import theme as T
from gui.content import CONTENT
from gui.widgets import make_text

TAB_ORDER = ["Overview", "Steps", "Code", "Example", "Mistakes"]


def render_markup(text_widget, markup):
    """
    Tiny markup:  '# Heading', '- bullet', '```' fenced code, **bold**, plain paragraphs.
    """
    text_widget.configure(state="normal")
    text_widget.delete("1.0", "end")
    in_code = False
    for line in markup.strip("\n").split("\n"):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            text_widget.insert("end", line + "\n", "code")
        elif line.startswith("# "):
            text_widget.insert("end", line[2:] + "\n", "head")
        elif line.startswith("- "):
            _inline(text_widget, "  \u2022  " + line[2:] + "\n")
        elif line.strip() == "":
            text_widget.insert("end", "\n")
        else:
            _inline(text_widget, line + "\n")
    text_widget.configure(state="disabled")


def _inline(text_widget, line):
    for part in re.split(r"(\*\*.+?\*\*)", line):
        if part.startswith("**") and part.endswith("**"):
            text_widget.insert("end", part[2:-2], "bold")
        else:
            text_widget.insert("end", part)


def source_of(obj):
    return inspect.getsource(obj).rstrip()


class ExplanationPanel(ttk.Frame):
    def __init__(self, parent, topic):
        super().__init__(parent)
        data = CONTENT[topic]
        nb = ttk.Notebook(self, style="Learn.TNotebook")
        nb.pack(fill="both", expand=True)
        for name in TAB_ORDER:
            frame, text = make_text(nb, mono_font=False, size=10)
            if name == "Code":
                markup = "# Python code that runs in this module\n"
                for obj in data["code"]:
                    markup += "```\n" + source_of(obj) + "\n```\n\n"
                markup += data["code_notes"]
            else:
                markup = data[name]
            render_markup(text, markup)
            nb.add(frame, text=name)
