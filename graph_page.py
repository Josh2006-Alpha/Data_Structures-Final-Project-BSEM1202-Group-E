"""Graph pages: Dijkstra (shortest path) and Prim (minimum spanning tree) - kept separate."""
import math
import tkinter as tk
from tkinter import ttk

from algorithms.graph_data import get_figures, adjacency_matrix
from algorithms.dijkstra import dijkstra, shortest_path
from algorithms.prim import prim, is_valid_spanning_tree
from gui import theme as T
from gui.base_page import BasePage
from gui.widgets import LogBox, Player, StatusLabel, button, speed_scale, make_text
from visualizations.graph_view import GraphView

DONE = "#15803D"          # finished / in-tree vertex colour


def key(u, v):
    return frozenset((u, v))


class GraphPageBase(BasePage):
    """Shared controls: choose figure + start vertex, step / play / reset."""
    with_target = False

    def __init__(self, parent, title, subtitle, topic):
        super().__init__(parent, title, subtitle)
        self.figures = get_figures()
        self.graph = None
        self.steps = []
        self.speed = tk.DoubleVar(value=0.8)
        self._ready = False

        self.view = GraphView(self.left)
        self.view.pack(fill="both", expand=True)
        self.status = StatusLabel(self.left)
        self.status.pack(fill="x", pady=(6, 0), side="bottom")

        bar2 = tk.Frame(self.left, bg=T.BG)
        bar2.pack(fill="x", pady=(8, 0), side="bottom")
        bar = tk.Frame(self.left, bg=T.BG)
        bar.pack(fill="x", pady=(8, 0), side="bottom")
        self.fig_var = tk.StringVar(value=list(self.figures)[0])
        self.start_var = tk.StringVar(value="A")
        self.target_var = tk.StringVar()
        tk.Label(bar, text="Graph", bg=T.BG, fg=T.MUTED).pack(side="left")
        cb = ttk.Combobox(bar, textvariable=self.fig_var, values=list(self.figures), width=14, state="readonly")
        cb.pack(side="left", padx=(4, 10))
        cb.bind("<<ComboboxSelected>>", lambda e: self.change_graph())
        tk.Label(bar, text="Start", bg=T.BG, fg=T.MUTED).pack(side="left")
        self.start_cb = ttk.Combobox(bar, textvariable=self.start_var, width=3, state="readonly")
        self.start_cb.pack(side="left", padx=(4, 10))
        self.start_cb.bind("<<ComboboxSelected>>", lambda e: self.recompute())
        if self.with_target:
            tk.Label(bar, text="Target", bg=T.BG, fg=T.MUTED).pack(side="left")
            self.target_cb = ttk.Combobox(bar, textvariable=self.target_var, width=3, state="readonly")
            self.target_cb.pack(side="left", padx=(4, 10))
            self.target_cb.bind("<<ComboboxSelected>>", lambda e: self.target_changed())

        self.b_next = button(bar2, "Next Step", lambda: self.player.next(), accent=True)
        self.b_play = button(bar2, "Play", lambda: self.player.play())
        self.b_pause = button(bar2, "Pause", lambda: self.player.pause())
        self.b_final = button(bar2, "Show Result", lambda: self.player.jump_to_end())
        self.b_reset = button(bar2, "Reset", lambda: self.player.reset(), danger=True)
        for b in (self.b_next, self.b_play, self.b_pause, self.b_final, self.b_reset):
            b.pack(side="left", padx=3)
        speed_scale(bar2, self.speed).pack(side="left", padx=(8, 0))

        self.log = LogBox(self.right)
        self.add_tab("Live Steps", self.log)
        self.build_result_tab()
        frame, self.matrix_text = make_text(self.right, mono_font=True, size=9)
        self.add_tab("Adjacency Matrix", frame)
        self.add_learn_tab(topic)

        self.player = Player(self, self.show_step, self.show_reset, self.on_state, self.speed)
        self._ready = True
        self.change_graph()

    # ---- graph / parameters -------------------------------------------------
    def change_graph(self):
        self.graph = self.figures[self.fig_var.get()]
        verts = self.graph.vertices
        self.start_cb.configure(values=verts)
        self.start_var.set("A")
        if self.with_target:
            self.target_cb.configure(values=verts)
            self.target_var.set(verts[-1])
        self.view.set_graph(self.graph)
        self.fill_matrix()
        self.recompute()

    def recompute(self):
        """Run the real algorithm for the chosen graph / start vertex."""
        self.steps = self.run_algorithm(self.graph, self.start_var.get())
        self.player.load(len(self.steps))

    def target_changed(self):
        if self.player.index >= 0 and self.player.finished:
            self.show_step(self.player.index)

    def fill_matrix(self):
        vertices, m = adjacency_matrix(self.graph)
        lines = [f"Adjacency matrix - {self.graph.name}  (0 = no direct edge)", ""]
        lines.append("    " + "".join(f"{v:>4}" for v in vertices))
        for v, row in zip(vertices, m):
            lines.append(f"{v:>3} " + "".join(f"{x:>4}" for x in row))
        lines += ["", "Adjacency list (neighbour, weight):", ""]
        for v in vertices:
            lines.append(f"{v}: " + ", ".join(f"({n},{w})" for n, w in sorted(self.graph.adj[v])))
        t = self.matrix_text
        t.configure(state="normal")
        t.delete("1.0", "end")
        t.insert("end", "\n".join(lines))
        t.configure(state="disabled")

    def on_state(self, playing, finished):
        self.b_next.state(["disabled"] if (playing or finished) else ["!disabled"])
        self.b_play.state(["disabled"] if (playing or finished) else ["!disabled"])
        self.b_pause.state(["!disabled"] if playing else ["disabled"])
        self.b_final.state(["disabled"] if finished else ["!disabled"])

    # ---- subclass hooks -----------------------------------------------------
    def build_result_tab(self): ...
    def run_algorithm(self, graph, start): ...
    def show_reset(self): ...
    def show_step(self, i): ...


# ======================================================================
class DijkstraPage(GraphPageBase):
    with_target = True

    def __init__(self, parent):
        super().__init__(parent, "Dijkstra's Algorithm  (Shortest Path)",
                         "Cheapest route from the start vertex to every other vertex. Uses an adjacency "
                         "list and a priority queue (heapq). Highlighted green = shortest path to the target.",
                         "dijkstra")

    def build_result_tab(self):
        box = tk.Frame(self.right, bg=T.PANEL)
        cols = ("v", "d", "p", "s", "path")
        self.table = ttk.Treeview(box, columns=cols, show="headings")
        for c, t, w in (("v", "Vertex", 55), ("d", "Distance", 70), ("p", "Previous", 65),
                        ("s", "Status", 75), ("path", "Shortest path", 170)):
            self.table.heading(c, text=t)
            self.table.column(c, width=w, anchor="center")
        self.table.pack(fill="both", expand=True)
        self.add_tab("Distance Table", box)

    def run_algorithm(self, graph, start):
        self.result = dijkstra(graph, start)            # <- the REAL algorithm
        return self.result.steps

    def _fill_table(self, dist, prev, visited, final=False):
        for item in self.table.get_children():
            self.table.delete(item)
        for v in self.graph.vertices:
            d = dist[v]
            path = ""
            if final:
                p = shortest_path(prev, self.start_var.get(), v)
                path = " \u2192 ".join(p) if p else "unreachable"
            self.table.insert("", "end", values=(
                v, "\u221e" if d == math.inf else d, prev[v] or "-",
                "Final" if v in visited else ("Tentative" if d != math.inf else "-"), path))

    def show_reset(self):
        start = self.start_var.get()
        dist = {v: (0 if v == start else math.inf) for v in self.graph.vertices}
        prev = {v: None for v in self.graph.vertices}
        self.view.render(node_fill={start: T.AMBER}, node_note={start: "0"})
        self._fill_table(dist, prev, set())
        self.log.clear()
        self.log.add(f"Dijkstra on {self.graph.name} from {start}.", "accent")
        self.log.add("Press Next Step or Play. Each step shows one selection or one relaxation.", "muted")
        self.status.show("Ready. Distances start at infinity (except the start vertex).", "info")

    def show_step(self, i):
        st = self.steps[i]
        last = i == len(self.steps) - 1
        fill, note, ecol, ewid, edash = {}, {}, {}, {}, {}
        for v in self.graph.vertices:
            if v in st.visited:
                fill[v] = DONE
            if st.dist[v] != math.inf:
                note[v] = str(st.dist[v])
        for v, p in st.prev.items():                     # tree of best-known routes so far
            if p:
                ecol[key(p, v)], ewid[key(p, v)] = T.TEAL, 3
        fill[st.vertex] = T.AMBER
        if st.neighbour:
            fill.setdefault(st.neighbour, T.ACCENT_DARK)
            k = key(st.vertex, st.neighbour)
            if st.kind == "relax":
                ecol[k], ewid[k] = T.GREEN, 6
            else:
                ecol[k], ewid[k], edash[k] = T.RED, 4, (6, 4)
        banner = ""
        if last:
            start, target = self.start_var.get(), self.target_var.get()
            path = shortest_path(st.prev, start, target)
            fill = {v: (DONE if v in st.visited else T.CARD) for v in self.graph.vertices}
            ecol, ewid, edash = {}, {}, {}
            for v, p in st.prev.items():
                if p:
                    ecol[key(p, v)], ewid[key(p, v)] = "#2B6B5E", 3
            if path:
                for a, b in zip(path, path[1:]):
                    ecol[key(a, b)], ewid[key(a, b)] = T.GREEN, 7
                for v in path:
                    fill[v] = T.GREEN
                banner = f"Shortest path {start} \u2192 {target}: {' \u2192 '.join(path)}   cost {st.dist[target]}"
            else:
                banner = f"{target} is not reachable from {start}"
        self.view.render(fill, None, note, ecol, ewid, edash, banner)
        self._fill_table(st.dist, st.prev, st.visited, final=last)
        tag = {"start": "accent", "select": "warn", "relax": "ok", "keep": "muted"}[st.kind]
        self.log.add(f"Step {i + 1}/{len(self.steps)}", "bold")
        self.log.add("  " + st.message, tag)
        if st.kind == "select" and st.queue:
            self.log.add("  Queue: " + ", ".join(f"{v}({d})" for d, v in st.queue), "muted")
        if last:
            self.log.add("Algorithm finished. Distances from " + self.start_var.get() + ":", "head")
            for v in self.graph.vertices:
                p = shortest_path(st.prev, self.start_var.get(), v)
                self.log.add(f"  {v}: {st.dist[v]:>3}   {' \u2192 '.join(p) if p else 'unreachable'}", "ok")
            self.status.show(banner, "ok")
        else:
            self.status.show(st.message, "info")


# ======================================================================
class PrimPage(GraphPageBase):
    def __init__(self, parent):
        super().__init__(parent, "Prim's Algorithm  (Minimum Spanning Tree)",
                         "Connects ALL vertices with V-1 edges of minimum total weight and no cycles. "
                         "Green edges are in the tree, dashed amber edges wait in the priority queue.",
                         "prim")

    def build_result_tab(self):
        box = tk.Frame(self.right, bg=T.PANEL)
        self.table = ttk.Treeview(box, columns=("n", "e", "w", "t"), show="headings", height=13)
        for c, t, w in (("n", "No.", 50), ("e", "Edge", 90), ("w", "Weight", 80), ("t", "Running total", 110)):
            self.table.heading(c, text=t)
            self.table.column(c, width=w, anchor="center")
        self.table.pack(fill="both", expand=True)
        self.verify = tk.Label(box, text="", bg=T.PANEL, fg=T.MUTED, font=T.font(10), justify="left",
                               anchor="w", wraplength=400)
        self.verify.pack(fill="x", padx=10, pady=8)
        self.add_tab("MST Edges", box)

    def run_algorithm(self, graph, start):
        self.result = prim(graph, start)                # <- the REAL algorithm
        return self.result.steps

    def _fill_edges(self, edges, total_so_far=None):
        for item in self.table.get_children():
            self.table.delete(item)
        run = 0
        for n, (u, v, w) in enumerate(edges, 1):
            run += w
            self.table.insert("", "end", values=(n, f"{u} - {v}", w, run))

    def show_reset(self):
        start = self.start_var.get()
        self.view.render(node_fill={start: DONE})
        self._fill_edges([])
        self.verify.configure(text="", fg=T.MUTED)
        self.log.clear()
        self.log.add(f"Prim on {self.graph.name}, starting at {start}.", "accent")
        self.log.add("Press Next Step or Play.", "muted")
        self.status.show("Ready. The tree contains only the start vertex.", "info")

    def show_step(self, i):
        st = self.steps[i]
        last = i == len(self.steps) - 1
        fill = {v: DONE for v in st.tree_vertices}
        ecol, ewid, edash = {}, {}, {}
        for w, u, v in st.candidates:                    # frontier
            ecol[key(u, v)], ewid[key(u, v)], edash[key(u, v)] = T.AMBER, 2, (4, 3)
        for u, v, w in st.mst_edges:                     # accepted edges
            ecol[key(u, v)], ewid[key(u, v)] = T.GREEN, 6
            edash.pop(key(u, v), None)
        if st.edge and st.kind == "reject":
            u, v, w = st.edge
            ecol[key(u, v)], ewid[key(u, v)], edash[key(u, v)] = T.RED, 5, (6, 4)
            fill[v] = DONE
        if st.edge and st.kind == "accept":
            fill[st.edge[1]] = T.AMBER
        banner = f"Tree weight so far: {st.total}" if not last else f"MST total weight = {st.total}"
        self.view.render(fill, None, None, ecol, ewid, edash, banner)
        self._fill_edges(st.mst_edges)
        tag = {"start": "accent", "accept": "ok", "reject": "err"}[st.kind]
        self.log.add(f"Step {i + 1}/{len(self.steps)}", "bold")
        self.log.add("  " + st.message, tag)
        if st.candidates and st.kind != "reject":
            cands = ", ".join(f"{u}-{v}({w})" for w, u, v in st.candidates[:6])
            self.log.add("  Queue (cheapest first): " + cands + (" ..." if len(st.candidates) > 6 else ""), "muted")
        if last:
            ok = is_valid_spanning_tree(self.graph, st.mst_edges)
            need = len(self.graph.vertices) - 1
            msg = (f"Edges: {len(st.mst_edges)} = V - 1 = {need}  \u2713\nNo cycles: {'\u2713' if ok else 'FAILED'}\n"
                   f"Total MST weight: {st.total}")
            self.verify.configure(text=msg, fg=T.GREEN if ok else T.RED)
            self.log.add("Algorithm finished", "head")
            self.log.add(msg.replace("\n", "   "), "ok")
            self.status.show(f"MST complete: {len(st.mst_edges)} edges, total weight {st.total}.", "ok")
        else:
            self.status.show(st.message, "info")
