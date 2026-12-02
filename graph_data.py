"""
graph_data.py - The two weighted undirected graphs from the assignment.

The graph is stored as an ADJACENCY LIST:
    { "A": [("D", 4)], "D": [("A", 4), ("B", 8), ...], ... }
"""

# FIGURE 1 - vertices A to L  (vertex, vertex, weight)
FIGURE_1_EDGES = [
    ("A", "D", 4), ("B", "D", 8), ("B", "C", 2), ("C", "E", 5), ("C", "J", 10),
    ("D", "F", 6), ("D", "G", 3), ("D", "H", 9), ("D", "K", 6), ("F", "G", 1),
    ("F", "K", 7), ("G", "K", 4), ("H", "K", 6), ("H", "E", 4), ("H", "I", 3),
    ("E", "I", 9), ("E", "J", 2), ("I", "J", 7), ("J", "L", 1),
]

# FIGURE 2 - vertices A to J
FIGURE_2_EDGES = [
    ("A", "B", 2), ("A", "D", 15), ("A", "I", 9), ("B", "C", 3), ("B", "D", 5),
    ("B", "E", 17), ("D", "E", 4), ("D", "G", 6), ("E", "C", 12), ("E", "F", 13),
    ("E", "G", 11), ("E", "H", 7), ("C", "F", 18), ("F", "H", 14), ("G", "H", 19),
    ("G", "I", 8), ("G", "J", 1), ("H", "J", 16), ("I", "J", 1),
]


class Graph:
    """Weighted undirected graph (adjacency list)."""

    def __init__(self, edges, name="Graph"):
        self.name = name
        self.edges = []
        self.adj = {}
        for u, v, w in edges:
            self.add_edge(u, v, w)

    def add_edge(self, u, v, w):
        if isinstance(w, bool) or not isinstance(w, (int, float)) or w < 0:
            raise ValueError(f"Edge {u}-{v}: weight must be a non-negative number.")
        self.adj.setdefault(u, []).append((v, w))      # undirected: store both ways
        self.adj.setdefault(v, []).append((u, w))
        self.edges.append((u, v, w))

    @property
    def vertices(self):
        return sorted(self.adj)

    def weight(self, u, v):
        for neighbour, w in self.adj.get(u, []):
            if neighbour == v:
                return w
        return None


def adjacency_matrix(graph):
    """Return (vertices, matrix). matrix[i][j] = weight, or 0 if there is no edge."""
    vertices = graph.vertices
    index = {v: i for i, v in enumerate(vertices)}
    matrix = [[0] * len(vertices) for _ in vertices]
    for u, v, w in graph.edges:
        matrix[index[u]][index[v]] = w
        matrix[index[v]][index[u]] = w
    return vertices, matrix


def get_figures():
    return {
        "Figure 1 (A-L)": Graph(FIGURE_1_EDGES, "Figure 1"),
        "Figure 2 (A-J)": Graph(FIGURE_2_EDGES, "Figure 2"),
    }
