"""
Teaching text for every algorithm (shown in the 'Learn' tab).
The 'code' entries point at the REAL functions, so the source shown is the source that runs.
"""
from algorithms.tower_of_hanoi import hanoi
from algorithms.binary_tree import preorder, inorder, postorder, level_order
from algorithms.huffman import build_huffman_tree, generate_codes
from algorithms.dijkstra import dijkstra, shortest_path
from algorithms.prim import prim

CONTENT = {}

# ======================================================================

# ======================================================================
CONTENT["hanoi"] = {
    "Overview": """
# What it does
Moves n disks from rod A to rod C using rod B as a helper, obeying three rules: one disk at a time, only the top disk moves, never a larger disk on a smaller one.

# Why it is useful
It is the classic example of **recursion**: a big problem is solved by solving a smaller copy of itself. It also shows exponential growth.

# Data structure used
The **call stack** (each recursive call waits on the stack) and a Python list of Move objects for the result. The rods are lists in the display.

# The formula
Minimum moves = **2^n - 1**. For n = 3 that is 7, for n = 10 it is 1023.
""",
    "Steps": """
# Recursive idea: hanoi(n, source, target, spare)
- **Base case**: if n == 1, move that disk from source to target. Stop.
- **Recursive step**:
- 1) hanoi(n-1, source, spare, target): move the top n-1 disks out of the way onto the spare rod.
- 2) Move disk n (the largest) from source to target.
- 3) hanoi(n-1, spare, target, source): move the n-1 disks from the spare rod onto the target.

# Why it works
The biggest disk can only move when ALL smaller disks are on the spare rod. After it moves, the same job (moving n-1 disks) is repeated with the roles of the rods changed.
""",
    "Example": """
# Worked example: n = 3 (A -> C, spare B)
```
hanoi(3, A, C, B)
  hanoi(2, A, B, C)
    hanoi(1, A, C, B)  -> Move 1: disk 1  A -> C
    Move 2: disk 2  A -> B
    hanoi(1, C, B, A)  -> Move 3: disk 1  C -> B
  Move 4: disk 3  A -> C
  hanoi(2, B, C, A)
    hanoi(1, B, A, C)  -> Move 5: disk 1  B -> A
    Move 6: disk 2  B -> C
    hanoi(1, A, C, B)  -> Move 7: disk 1  A -> C
```
7 moves = 2^3 - 1. Run it in the visualiser and watch the Recursion Steps tab.
""",
    "Mistakes": """
# Common mistakes
- Missing base case: the recursion never stops (RecursionError).
- Swapping the rods in the recursive calls (spare and target in the wrong place).
- Moving the largest disk BEFORE the n-1 disks are out of the way.
- Hard-coding the list of moves: it only works for one value of n. This app generates moves by the real recursion.
- Expecting a fast result for large n: the problem itself needs exponential moves.
""",
    "code": [hanoi],
    "code_notes": """
# Important code sections
- if n == 1 : the base case. Without it the function calls itself forever.
- hanoi(n - 1, source, spare, target, ...) : first recursive call; the target and spare swap roles.
- moves.append(Move(...)) : the only place a disk is actually moved; the move number is len(moves) + 1.
- hanoi(n - 1, spare, target, source, ...) : second recursive call; the spare rod is now the source.
- events.append(Event(...)) : records the recursion trace shown in the Recursion Steps tab.
""",
}

# ======================================================================
CONTENT["tree"] = {
    "Overview": """
# What it does
A traversal visits every node of a tree exactly once in a defined order. The assignment tree has 31 nodes in 5 levels.

# Why it is useful
- Preorder: copy a tree, print a directory structure, prefix expressions.
- Inorder: gives sorted order in a binary SEARCH tree.
- Postorder: delete a tree, evaluate expressions (children before parent).
- Level-order: shortest hops from the root, network broadcast, scheduling.

# Data structures used
- Preorder / Inorder / Postorder: **recursion** (each call remembers the way back). These are depth-first.
- Level-order: a **queue** (collections.deque, first-in first-out). This is breadth-first.

# DFS vs BFS
Depth-first goes all the way down one branch before coming back. Breadth-first finishes each level before starting the next.
""",
    "Steps": """
# Preorder: Root, Left, Right
1) Visit the node. 2) Traverse the left subtree. 3) Traverse the right subtree.

# Inorder: Left, Root, Right
1) Traverse the left subtree. 2) Visit the node. 3) Traverse the right subtree.

# Postorder: Left, Right, Root
1) Traverse the left subtree. 2) Traverse the right subtree. 3) Visit the node.

# Level-order (queue)
1) Put the root in the queue. 2) While the queue is not empty: remove the front node, visit it, add its left then right child to the back.

Base case for the recursive ones: if the node is None, return.
""",
    "Example": """
# Worked example (top of the assignment tree: 1, 2, 3, 4, 5, 6, 7)
- Preorder starts: 1, 2, 4, 8, 16, 17, 9, 18, 19, 5 ...
  (go down the left side first, visiting each node on the way)
- Inorder starts: 16, 8, 17, 4, 18, 9, 19, 2 ...
  (the first node is the left-most leaf, 16)
- Postorder starts: 16, 17, 8, 18, 19, 9, 4 ...
  (a node comes only after both children)
- Level-order: 1, 2, 3, 4, 5, ... 31
  (queue: [1] -> visit 1, add 2,3 -> [2,3] -> visit 2, add 4,5 -> [3,4,5] ...)

Watch the 'Recursion path' (call stack) or 'Queue' line change in the Live Steps tab.
""",
    "Mistakes": """
# Common mistakes
- Forgetting the base case (if node is None: return).
- Mixing up the position of the 'visit' line, which is the ONLY difference between the three depth-first orders.
- Using a stack/recursion for level-order: it needs a QUEUE.
- Taking from the back of the queue instead of the front (use popleft()).
- Adding the right child before the left child, which reverses each level.
""",
    "code": [preorder, inorder, postorder, level_order],
    "code_notes": """
# Important code sections
- if node is None: return order : the base case that ends each recursion.
- order.append(node.value) : the visit. Its position (before, between or after the two recursive calls) defines preorder, inorder and postorder.
- deque([root]) / queue.popleft() / queue.append(child) : the FIFO queue used for level-order.
- trace.append(TraversalStep(...)) : records each visit so the screen shows exactly what the code did.
""",
}

# ======================================================================
CONTENT["huffman"] = {
    "Overview": """
# What it does
Builds the shortest possible binary codes for symbols so that frequent symbols get SHORT codes and rare symbols get LONG codes.

# Why it is useful
It is **lossless compression**: the original data can be rebuilt exactly. It is used inside ZIP, JPEG and MP3 formats.

# Why frequent symbols get shorter codes
The algorithm always merges the two LEAST frequent nodes first, so rare symbols end up deep in the tree (long codes) and frequent ones stay near the root (short codes).

# Prefix-free codes
No code is the beginning of another code, so a bit stream can be decoded without separators. This is guaranteed because symbols are only at the leaves.

# Data structure used
A **priority queue** (Python heapq, a min-heap) that always gives the node with the smallest frequency.
""",
    "Steps": """
# Algorithm
1) Create a leaf for every symbol and put all leaves in the priority queue.
2) While more than one node is in the queue:
- remove the two nodes with the smallest frequencies,
- create a parent whose frequency is their sum (first removed = left child, second = right child),
- put the parent back in the queue.
3) The last node is the root. Walk the tree: LEFT = 0, RIGHT = 1. The path to a leaf is its code.
4) Encoded length = sum of (frequency x code length).

# Tie-breaking rule used here
If two nodes have the same frequency, the one created earlier is taken first. (d and e both have 16, so d is merged before e.)
""",
    "Example": """
# Worked example: a=2, b=4, c=8, d=16, e=16
Queue: a:2, b:4, c:8, d:16, e:16
- Step 1: merge a:2 + b:4 -> 6.        Queue: 6, c:8, d:16, e:16
- Step 2: merge 6 + c:8 -> 14.         Queue: 14, d:16, e:16
- Step 3: merge 14 + d:16 -> 30.       Queue: e:16, 30
- Step 4: merge e:16 + 30 -> 46.       Queue: 46 (the root)

Codes: e = 0, d = 11, c = 101, a = 1000, b = 1001

Length = 16x1 + 16x2 + 8x3 + 2x4 + 4x4 = 16 + 32 + 24 + 8 + 16 = **96 bits**.
A fixed 3-bit code would need 46 x 3 = 138 bits, so Huffman saves 42 bits.
""",
    "Mistakes": """
# Common mistakes
- Forgetting to put the merged node BACK into the queue.
- Merging the two LARGEST nodes instead of the two smallest.
- Using inconsistent tie-breaking, so the same data gives different trees (the total length is still optimal, but your diagram must match your code).
- Writing codes by hand that are not prefix-free.
- Thinking the 0/1 side matters for length. Swapping 0 and 1 changes the codes but not the total length.
""",
    "code": [build_huffman_tree, generate_codes],
    "code_notes": """
# Important code sections
- heapq.heappush(heap, (freq, order, node)) : the tuple sorts by frequency first, then by creation order (the tie-break rule).
- heapq.heappop(heap) twice : takes the two smallest nodes.
- HuffmanNode(left.freq + right.freq, None, left, right, order) : the parent; its frequency is the sum.
- generate_codes : recursion that adds '0' going left and '1' going right; at a leaf the prefix is the code.
""",
}

# ======================================================================
CONTENT["dijkstra"] = {
    "Overview": """
# What it does
Finds the cheapest (shortest) path from ONE start vertex to EVERY other vertex in a weighted graph with non-negative weights.

# Why it is useful
GPS and map routing, network packet routing (OSPF), delivery planning.

# Not the same as Prim
Dijkstra answers: "What is the cheapest route from A to each vertex?" Prim answers a different question: "What is the cheapest way to connect ALL vertices?" The results are different.

# Data structures used
- **Adjacency list**: for each vertex, its neighbours and weights.
- **Priority queue** (heapq): always gives the vertex with the smallest known distance.
- **dist** and **prev** dictionaries: best distance so far, and the vertex we came from.
""",
    "Steps": """
# Algorithm
1) Set dist[start] = 0 and dist[every other vertex] = infinity. Put (0, start) in the priority queue.
2) Remove the vertex u with the smallest distance. If it was already finished, skip it. Otherwise mark it finished: its distance is now final.
3) **Relax** each unfinished neighbour v of u: if dist[u] + weight(u, v) < dist[v], set dist[v] to the smaller value, set prev[v] = u and push (dist[v], v).
4) Repeat steps 2 and 3 until the queue is empty.
5) Rebuild a path by following prev[] backwards from the target to the start, then reversing it.

# How a vertex is selected
Always the unfinished vertex with the smallest distance. That is why a priority queue is used.
""",
    "Example": """
# Worked example: Figure 1 from A
- Start: dist[A] = 0.
- Take A (0): relax A-D: 0+4 = 4, so dist[D] = 4.
- Take D (4): B = 12, F = 10, G = 7, H = 13, K = 10.
- Take G (7): F becomes 7+1 = 8 (better than 10). K: 7+4 = 11 is not better than 10.
- Take F (8), then K (10), B (12), H (13) ...
- H (13): E = 13+4 = 17, I = 16.
- E (17): J = 17+2 = 19.   J (19): L = 19+1 = 20.

**Shortest path A to L: A -> D -> H -> E -> J -> L, total cost 4 + 9 + 4 + 2 + 1 = 20.**
""",
    "Mistakes": """
# Common mistakes
- Confusing Dijkstra with Prim (total of the path vs total of the tree).
- Updating dist[v] with the edge weight alone instead of dist[u] + weight.
- Not skipping outdated queue entries (a vertex pushed twice with different distances).
- Forgetting prev[], so only distances (no paths) are known.
- Using a plain list and searching for the minimum each time: it works but is slower.
""",
    "code": [dijkstra, shortest_path],
    "code_notes": """
# Important code sections
- dist = {v: math.inf ...} : every vertex starts "unreachable", the start gets 0.
- heapq.heappop(queue) : returns the (distance, vertex) with the smallest distance.
- if u in visited: continue : ignores outdated entries left in the heap.
- if candidate < old : the RELAXATION test; only a strictly better route changes dist and prev.
- shortest_path : follows prev[] from the target back to the start, then reverses the list.
""",
}

# ======================================================================
CONTENT["prim"] = {
    "Overview": """
# What it does
Finds a **minimum spanning tree (MST)**: a set of V - 1 edges that connects all V vertices with the smallest possible total weight and no cycles.

# Why it is useful
Laying cables, pipes or roads with minimum cost; network design; clustering.

# Not the same as Dijkstra
Prim minimises the TOTAL weight of the connecting tree. It says nothing about the shortest route between two particular vertices.

# Data structures used
- **Adjacency list** for the graph.
- **Priority queue** (heapq) of candidate edges that leave the tree.
- A **set** of vertices already in the tree (used to detect cycles).
""",
    "Steps": """
# Algorithm
1) Choose a start vertex and put it in the tree. Add all its edges to the priority queue.
2) Remove the cheapest edge (u, v) from the queue.
3) If v is already in the tree, REJECT the edge (it would create a cycle).
4) Otherwise ACCEPT it: add the edge to the MST and v to the tree, then add v's edges to the queue.
5) Stop when the tree has all V vertices (V - 1 edges).

# Why there are no cycles
An edge is accepted only if it brings a NEW vertex into the tree.
""",
    "Example": """
# Worked example: Figure 1 from A
Accepted edges in order: A-D 4, D-G 3, G-F 1, G-K 4, K-H 6, H-I 3, H-E 4, E-J 2, J-L 1, E-C 5, C-B 2.

Total = 4 + 3 + 1 + 4 + 6 + 3 + 4 + 2 + 1 + 5 + 2 = **35**, using 11 edges = V - 1 (12 vertices).

Rejected examples: after D, G and F are in the tree, the edge F-D (6) is rejected because both ends are already in the tree.

Figure 2 from A gives a total of **42** using 9 edges (10 vertices).
""",
    "Mistakes": """
# Common mistakes
- Picking the cheapest edge in the WHOLE graph instead of the cheapest edge leaving the tree.
- Accepting an edge between two vertices that are already in the tree (a cycle).
- Confusing the MST total with a shortest-path distance.
- Stopping too early or too late: the MST must have exactly V - 1 edges for a connected graph.
- Using Prim on a disconnected graph and expecting a spanning tree.
""",
    "code": [prim],
    "code_notes": """
# Important code sections
- queue = [(w, start, v) ...] ; heapq.heapify : candidate edges sorted by weight.
- w, u, v = heapq.heappop(queue) : the cheapest edge currently available.
- if v in in_tree : the cycle check. The edge is rejected.
- in_tree.add(v) ; mst.append((u, v, w)) : the edge is accepted.
- for x, wx in graph.adj[v] : the new vertex contributes its own edges to the queue.
""",
}

# Dijkstra/Prim "Code" tab uses code_notes; the other tabs are plain text.
