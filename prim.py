"""
prim.py - Prim's MINIMUM SPANNING TREE algorithm (heapq).

Problem solved: connect ALL vertices using V-1 edges with the smallest total
weight and no cycles.  (This is NOT the shortest-path problem - see dijkstra.py.)

Idea
    - Start with one vertex in the tree.
    - Keep a priority queue of edges that leave the tree.
    - Repeatedly take the CHEAPEST edge:
          if it reaches a vertex already in the tree -> it would make a cycle, reject it;
          otherwise add the edge and the new vertex to the tree.
"""
import heapq
from dataclasses import dataclass


@dataclass
class PrimStep:
    kind: str          # "start", "accept", "reject"
    edge: tuple        # (u, v, weight) examined, or None
    message: str
    tree_vertices: list
    mst_edges: list    # accepted edges so far
    total: float
    candidates: list   # edges currently waiting in the queue (weight, u, v)


@dataclass
class PrimResult:
    start: str
    mst_edges: list
    total: float
    steps: list
    spans_graph: bool


def prim(graph, start):
    if start not in graph.adj:
        raise ValueError(f"Start vertex '{start}' is not in the graph.")

    in_tree = {start}
    mst, total = [], 0
    queue = [(w, start, v) for v, w in graph.adj[start]]     # edges leaving the tree
    heapq.heapify(queue)
    steps = []

    def snap(kind, edge, message):
        waiting = sorted(e for e in queue if e[2] not in in_tree)
        steps.append(PrimStep(kind, edge, message, sorted(in_tree), list(mst), total, waiting))

    snap("start", None, f"Start the tree at {start}. Put every edge leaving {start} in the queue.")

    while queue and len(in_tree) < len(graph.adj):
        w, u, v = heapq.heappop(queue)                       # cheapest edge
        if v in in_tree:                                     # would create a cycle
            snap("reject", (u, v, w), f"Edge {u}-{v} ({w}) rejected: {v} is already in the "
                                      f"tree, so it would form a cycle.")
            continue
        in_tree.add(v)                                       # accept the edge
        mst.append((u, v, w))
        total += w
        for x, wx in graph.adj[v]:                           # new edges leaving the tree
            if x not in in_tree:
                heapq.heappush(queue, (wx, v, x))
        snap("accept", (u, v, w), f"Edge {u}-{v} ({w}) is the cheapest edge leaving the tree. "
                                  f"Add it, and add {v} to the tree. Total = {total}.")
    return PrimResult(start, mst, total, steps, len(in_tree) == len(graph.adj))


def is_valid_spanning_tree(graph, edges):
    """Check: V-1 edges, no cycle (union-find), and every vertex connected."""
    if len(edges) != len(graph.adj) - 1:
        return False
    parent = {v: v for v in graph.adj}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for u, v, _ in edges:
        ru, rv = find(u), find(v)
        if ru == rv:                                         # same set -> cycle
            return False
        parent[ru] = rv
    return len({find(v) for v in graph.adj}) == 1


def main():
    from algorithms.graph_data import get_figures
    for name, graph in get_figures().items():
        result = prim(graph, "A")
        print(name, "- MST weight:", result.total, "- edges:", len(result.mst_edges))
        for u, v, w in result.mst_edges:
            print(f"  {u}-{v}: {w}")


if __name__ == "__main__":
    main()
