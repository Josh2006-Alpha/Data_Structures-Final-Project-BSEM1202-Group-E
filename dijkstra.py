"""
dijkstra.py - Dijkstra's SHORTEST-PATH algorithm (adjacency list + heapq).

Problem solved: the cheapest route from ONE start vertex to every other vertex.
(This is NOT the minimum spanning tree problem - that is prim.py.)

Idea
    - dist[v] = best known distance from the start to v (starts at infinity).
    - Repeatedly take the unvisited vertex with the SMALLEST distance
      (the priority queue gives it to us), then try to improve ("relax")
      the distance of each of its neighbours:
            if dist[u] + weight(u, v) < dist[v]:  update dist[v] and prev[v]
    - prev[] lets us rebuild the path by walking backwards.
Works only when all weights are non-negative.
"""
import heapq
import math
from dataclasses import dataclass


@dataclass
class DijkstraStep:
    kind: str            # "start", "select", "relax", "keep"
    vertex: str          # vertex being processed
    neighbour: str       # neighbour examined (relax / keep)
    weight: float
    old: float           # old distance of the neighbour
    new: float           # candidate distance
    message: str
    dist: dict           # snapshot of all distances
    prev: dict           # snapshot of predecessors
    visited: set         # snapshot of finished vertices
    queue: list          # snapshot of the priority queue [(dist, vertex)]


@dataclass
class DijkstraResult:
    start: str
    dist: dict
    prev: dict
    steps: list


def _fmt(d):
    return "inf" if d == math.inf else str(d)


def dijkstra(graph, start):
    if start not in graph.adj:
        raise ValueError(f"Start vertex '{start}' is not in the graph.")

    dist = {v: math.inf for v in graph.vertices}
    prev = {v: None for v in graph.vertices}
    dist[start] = 0
    visited = set()
    queue = [(0, start)]                       # priority queue of (distance, vertex)
    steps = []

    def snap(kind, vertex, message, neighbour=None, weight=None, old=None, new=None):
        live = sorted((d, v) for d, v in queue if v not in visited and d == dist[v])
        steps.append(DijkstraStep(kind, vertex, neighbour, weight, old, new, message,
                                  dict(dist), dict(prev), set(visited), live))

    snap("start", start, f"Set dist[{start}] = 0 and every other distance to infinity. "
                         f"Push ({start}, 0) on the priority queue.")

    while queue:
        d, u = heapq.heappop(queue)            # vertex with the smallest distance
        if u in visited:                       # outdated queue entry - skip it
            continue
        visited.add(u)
        snap("select", u, f"Take {u} from the queue: smallest distance {_fmt(d)}. "
                          f"Its distance is now final.")
        for v, w in graph.adj[u]:
            if v in visited:
                continue
            candidate = d + w
            old = dist[v]
            if candidate < old:                # RELAXATION: found a shorter way
                dist[v] = candidate
                prev[v] = u
                heapq.heappush(queue, (candidate, v))
                snap("relax", u, f"Relax {u}-{v}: {_fmt(d)} + {w} = {candidate} < {_fmt(old)}, "
                                 f"so dist[{v}] = {candidate} (via {u}).", v, w, old, candidate)
            else:
                snap("keep", u, f"Check {u}-{v}: {_fmt(d)} + {w} = {candidate} is not "
                                f"better than {_fmt(old)}. Keep it.", v, w, old, candidate)
    return DijkstraResult(start, dist, prev, steps)


def shortest_path(prev, start, target):
    """Walk the predecessor links backwards. Returns [start,...,target] or None."""
    if target not in prev:
        raise ValueError(f"Vertex '{target}' is not in the graph.")
    path, node = [], target
    while node is not None:
        path.append(node)
        node = prev[node]
    path.reverse()
    return path if path[0] == start else None


def main():
    from algorithms.graph_data import get_figures
    for name, graph in get_figures().items():
        result = dijkstra(graph, "A")
        print(name)
        for v in graph.vertices:
            path = shortest_path(result.prev, "A", v)
            print(f"  A -> {v}: {result.dist[v]:>3}  via {' -> '.join(path)}")


if __name__ == "__main__":
    main()
