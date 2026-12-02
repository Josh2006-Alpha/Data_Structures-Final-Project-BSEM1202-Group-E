"""
AlgoLab - Data Structures and Algorithm Visualizer
DCOMP320, Limkokwing University of Creative Technology, Sierra Leone.

Run:   python main.py            (optional:  python main.py --page hanoi)
"""
import sys
import tkinter as tk
from tkinter import messagebox

import project_info as P
from gui import theme as T


def build_pages():
    # Imported here so that theme.setup() has already picked the fonts.
    from gui.dashboard import Dashboard
    from gui.hanoi_page import HanoiPage
    from gui.tree_page import TreePage
    from gui.huffman_page import HuffmanPage
    from gui.graph_page import DijkstraPage, PrimPage
    from gui.about_page import AboutPage
    return {"dashboard": Dashboard, "hanoi": HanoiPage, "tree": TreePage,
            "huffman": HuffmanPage, "dijkstra": DijkstraPage, "prim": PrimPage,
            "about": AboutPage}


NAV = [("dashboard", "Dashboard", "\u25A0"), ("hanoi", "Tower of Hanoi", "01"),
       ("tree", "Tree Traversals", "02"), ("huffman", "Huffman Coding", "03"), ("dijkstra", "Dijkstra", "04"),
       ("prim", "Prim's MST", "05"), ("about", "About", "i")]


class App(tk.Tk):
    def __init__(self, start_page="dashboard"):
        super().__init__()
        self.title(f"{P.APP_NAME} \u2013 {P.APP_SUBTITLE}")
        T.setup(self)
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        w, h = min(1360, sw - 40), min(820, sh - 80)
        self.geometry(f"{w}x{h}+{max((sw - w) // 2, 0)}+{max((sh - h) // 3, 0)}")
        self.minsize(1080, 660)

        from gui.navigation import Sidebar
        self.factories = build_pages()
        self.pages, self.current = {}, None
        self.sidebar = Sidebar(self, NAV, self.show, P.APP_NAME, P.APP_SUBTITLE)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.footer(f"{P.COURSE}\n{P.UNIVERSITY}")
        self.content = tk.Frame(self, bg=T.BG)
        self.content.pack(side="left", fill="both", expand=True)
        self.show(start_page)

    def show(self, key):
        if key not in self.factories:
            key = "dashboard"
        if self.current is not None:
            self.current.pack_forget()
        if key not in self.pages:                         # build each page the first time it is opened
            if key == "dashboard":
                self.pages[key] = self.factories[key](self.content, self.show, P.APP_NAME, P.APP_SUBTITLE)
            else:
                self.pages[key] = self.factories[key](self.content)
        self.current = self.pages[key]
        self.current.pack(fill="both", expand=True)
        self.current.on_show() if hasattr(self.current, "on_show") else None
        self.sidebar.select(key, notify=False)

    def report_callback_exception(self, exc, val, tb):
        """Unexpected errors show a friendly message instead of silently failing."""
        import traceback
        traceback.print_exception(exc, val, tb)
        messagebox.showerror("Unexpected error", f"Something went wrong:\n{val}\n\nThe application is still running.")


def main():
    page = "dashboard"
    if "--page" in sys.argv:
        page = sys.argv[sys.argv.index("--page") + 1]
    try:
        app = App(page)
    except tk.TclError as err:
        print("Could not open a window (is a display available?):", err)
        sys.exit(1)
    app.mainloop()


if __name__ == "__main__":
    main()
