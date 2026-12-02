"""
binary_tree.py - The 31-node binary tree from the assignment and its four traversals.

Depth-first (DFS), implemented with RECURSION (each call remembers where to go back):
    Preorder   : Root, Left, Right
    Inorder    : Left, Root, Right
    Postorder  : Left, Right, Root
Breadth-first (BFS), implemented with a QUEUE (collections.deque):
    Level-order: level by level, left to right
"""
from collections import deque
from dataclasses import dataclass, field

# The EXACT tree supplied by the lecturer: parent -> (left child, right child)
ASSIGNMENT_CHILDREN = {
    1: (2, 3),
    2: (4, 5),     3: (6, 7),
    4: (8, 9),     5: (10, 11),   6: (12, 13),   7: (14, 15),
    8: (16, 17),   9: (18, 19),   10: (20, 21),  11: (22, 23),
    12: (24, 25),  13: (26, 27),  14: (28, 29),  15: (30, 31),
}


class TreeNode:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


def build_tree(children=ASSIGNMENT_CHILDREN, root_value=1):
    """Build the tree from a parent -> (left, right) dictionary; return the root."""
    nodes = {root_value: TreeNode(root_value)}
    for parent, (left, right) in children.items():
        nodes.setdefault(parent, TreeNode(parent))
        nodes[parent].left = nodes.setdefault(left, TreeNode(left))
        nodes[parent].right = nodes.setdefault(right, TreeNode(right))
    return nodes[root_value]


def build_assignment_tree():
    return build_tree()


@dataclass
class TraversalStep:
    """One visit, recorded for the step-by-step display."""
    value: int
    message: str
    container_name: str                       # "Recursion path" or "Queue"
    container: list = field(default_factory=list)


# ----------------------------------------------------------------------
# Depth-first traversals (recursive)
# ----------------------------------------------------------------------
def preorder(node, order=None, trace=None, path=()):
    """Root -> Left -> Right"""
    if order is None:
        order = []
    if node is None:                                   # base case
        return order
    path = path + (node.value,)                        # the recursion path so far
    order.append(node.value)                           # 1) visit ROOT first
    if trace is not None:
        trace.append(TraversalStep(node.value,
            f"Visit {node.value} FIRST (root before its subtrees), then go left, then right.",
            "Recursion path", list(path)))
    preorder(node.left, order, trace, path)            # 2) whole LEFT subtree
    preorder(node.right, order, trace, path)           # 3) whole RIGHT subtree
    return order


def inorder(node, order=None, trace=None, path=()):
    """Left -> Root -> Right"""
    if order is None:
        order = []
    if node is None:
        return order
    path = path + (node.value,)
    inorder(node.left, order, trace, path)             # 1) whole LEFT subtree
    order.append(node.value)                           # 2) visit ROOT in the middle
    if trace is not None:
        trace.append(TraversalStep(node.value,
            f"Left subtree of {node.value} is finished, so visit {node.value} now, then go right.",
            "Recursion path", list(path)))
    inorder(node.right, order, trace, path)            # 3) whole RIGHT subtree
    return order


def postorder(node, order=None, trace=None, path=()):
    """Left -> Right -> Root"""
    if order is None:
        order = []
    if node is None:
        return order
    path = path + (node.value,)
    postorder(node.left, order, trace, path)           # 1) whole LEFT subtree
    postorder(node.right, order, trace, path)          # 2) whole RIGHT subtree
    order.append(node.value)                           # 3) visit ROOT last
    if trace is not None:
        trace.append(TraversalStep(node.value,
            f"Both subtrees of {node.value} are finished, so visit {node.value} LAST.",
            "Recursion path", list(path)))
    return order


# ----------------------------------------------------------------------
# Breadth-first traversal (queue)
# ----------------------------------------------------------------------
def level_order(root, trace=None):
    """Level by level using a FIFO queue."""
    order = []
    if root is None:
        return order
    queue = deque([root])                              # start with the root
    while queue:
        node = queue.popleft()                         # take from the FRONT
        order.append(node.value)                       # visit it
        added = []
        for child in (node.left, node.right):          # add children at the BACK
            if child is not None:
                queue.append(child)
                added.append(child.value)
        if trace is not None:
            kids = ", ".join(map(str, added)) if added else "none (leaf)"
            trace.append(TraversalStep(node.value,
                f"Dequeue {node.value} and visit it. Enqueue its children: {kids}.",
                "Queue (front -> back)", [n.value for n in queue]))
    return order


TRAVERSALS = {
    "Preorder": preorder,
    "Inorder": inorder,
    "Postorder": postorder,
    "Level-order": level_order,
}

DESCRIPTIONS = {
    "Preorder": "Root, Left, Right",
    "Inorder": "Left, Root, Right",
    "Postorder": "Left, Right, Root",
    "Level-order": "Level by level (queue)",
}


def run_traversal(name, root=None):
    """Run one traversal; return (order, steps)."""
    if name not in TRAVERSALS:
        raise ValueError(f"Unknown traversal '{name}'.")
    if root is None:
        root = build_assignment_tree()
    steps = []
    order = TRAVERSALS[name](root, trace=steps)
    return order, steps


def count_nodes(node):
    return 0 if node is None else 1 + count_nodes(node.left) + count_nodes(node.right)


def main():
    root = build_assignment_tree()
    print("Nodes:", count_nodes(root))
    for name, func in TRAVERSALS.items():
        print(f"{name:12}:", func(root))


if __name__ == "__main__":
    main()
