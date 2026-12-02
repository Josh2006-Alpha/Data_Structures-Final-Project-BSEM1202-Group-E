"""
huffman.py - Huffman coding with a priority queue (heapq).

Algorithm
    1. Put every symbol in a min-priority queue, ordered by frequency.
    2. Repeat until one node is left:
         - remove the TWO nodes with the lowest frequencies,
         - join them under a new parent whose frequency is their sum,
         - put the parent back in the queue.
    3. Read the codes from the tree: LEFT branch = 0, RIGHT branch = 1.

Tie-breaking rule (so results are always the same):
    when frequencies are equal, the node that was CREATED EARLIER comes first.
    The first node removed becomes the LEFT child, the second the RIGHT child.
"""
import heapq
import math
from dataclasses import dataclass

# EXACT frequencies from the assignment
ASSIGNMENT_FREQUENCIES = {"a": 2, "b": 4, "c": 8, "d": 16, "e": 16}


class HuffmanNode:
    def __init__(self, freq, symbol=None, left=None, right=None, order=0):
        self.freq = freq
        self.symbol = symbol          # only leaves have a symbol
        self.left = left
        self.right = right
        self.order = order            # creation number, used to break ties

    def is_leaf(self):
        return self.left is None and self.right is None

    def label(self):
        return f"{self.symbol}:{self.freq}" if self.is_leaf() else str(self.freq)


@dataclass
class MergeStep:
    number: int
    left: HuffmanNode
    right: HuffmanNode
    parent: HuffmanNode
    queue_before: list      # labels of the queue before the merge
    queue_after: list       # labels of the queue after the merge
    forest: list            # root nodes that exist after the merge (for drawing)


def validate_frequencies(frequencies):
    if not frequencies:
        raise ValueError("Frequency table is empty.")
    for symbol, freq in frequencies.items():
        if not isinstance(symbol, str) or len(symbol) != 1:
            raise ValueError(f"Symbol {symbol!r} must be a single character.")
        if isinstance(freq, bool) or not isinstance(freq, int) or freq <= 0:
            raise ValueError(f"Frequency of '{symbol}' must be a positive whole number.")


def _labels(heap):
    return [node.label() for _, _, node in sorted(heap)]


def build_huffman_tree(frequencies=None):
    """Return (root, initial_forest, steps)."""
    if frequencies is None:
        frequencies = ASSIGNMENT_FREQUENCIES
    validate_frequencies(frequencies)

    heap, order = [], 0
    for symbol, freq in frequencies.items():           # step 1: leaves into the queue
        node = HuffmanNode(freq, symbol, order=order)
        heapq.heappush(heap, (freq, order, node))
        order += 1
    initial_forest = [n for _, _, n in sorted(heap)]

    steps = []
    while len(heap) > 1:                               # step 2: merge two smallest
        before = _labels(heap)
        _, _, left = heapq.heappop(heap)               # smallest  -> left  (0)
        _, _, right = heapq.heappop(heap)              # 2nd smallest -> right (1)
        parent = HuffmanNode(left.freq + right.freq, None, left, right, order)
        heapq.heappush(heap, (parent.freq, order, parent))
        order += 1
        steps.append(MergeStep(len(steps) + 1, left, right, parent, before,
                               _labels(heap), [n for _, _, n in sorted(heap)]))
    return heap[0][2], initial_forest, steps


def generate_codes(node, prefix="", codes=None):
    """Walk the tree: left adds '0', right adds '1'. Returns {symbol: code}."""
    if codes is None:
        codes = {}
    if node.is_leaf():
        codes[node.symbol] = prefix or "0"             # one-symbol alphabet gets "0"
        return codes
    generate_codes(node.left, prefix + "0", codes)
    generate_codes(node.right, prefix + "1", codes)
    return codes


def encoded_length(frequencies, codes):
    """Return (total_bits, rows) where rows = (symbol, freq, code, length, bits)."""
    rows, total = [], 0
    for symbol in sorted(frequencies):
        freq, code = frequencies[symbol], codes[symbol]
        bits = freq * len(code)
        total += bits
        rows.append((symbol, freq, code, len(code), bits))
    return total, rows


def fixed_length_bits(frequencies):
    """Bits needed if every symbol used the same code length."""
    k = len(frequencies)
    per_symbol = max(1, math.ceil(math.log2(k)))
    return per_symbol, per_symbol * sum(frequencies.values())


def is_prefix_free(codes):
    """True if no code is the start of another code."""
    values = list(codes.values())
    for i, a in enumerate(values):
        for j, b in enumerate(values):
            if i != j and b.startswith(a):
                return False
    return True


def encode(text, codes):
    try:
        return "".join(codes[ch] for ch in text)
    except KeyError as err:
        raise ValueError(f"Symbol {err.args[0]!r} is not in the code table.")


def decode(bits, root):
    """Follow the bits down the tree; at a leaf output the symbol and restart."""
    if any(b not in "01" for b in bits):
        raise ValueError("Bit string may contain only 0 and 1.")
    if root.is_leaf():
        return root.symbol * len(bits)
    out, node = [], root
    for b in bits:
        node = node.left if b == "0" else node.right
        if node.is_leaf():
            out.append(node.symbol)
            node = root
    if node is not root:
        raise ValueError("Bit string ends in the middle of a code.")
    return "".join(out)


def main():
    root, _, steps = build_huffman_tree()
    for s in steps:
        print(f"Step {s.number}: merge {s.left.label()} + {s.right.label()} -> {s.parent.freq}")
    codes = generate_codes(root)
    total, rows = encoded_length(ASSIGNMENT_FREQUENCIES, codes)
    for symbol, freq, code, length, bits in rows:
        print(f"{symbol}: freq={freq:2} code={code:5} length={length} bits={bits}")
    print("Encoded length:", total, "bits")


if __name__ == "__main__":
    main()
