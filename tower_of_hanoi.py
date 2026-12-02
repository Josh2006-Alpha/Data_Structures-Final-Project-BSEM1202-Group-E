"""
tower_of_hanoi.py - Tower of Hanoi solved with REAL recursion.

Rules
    1. Move only one disk at a time.
    2. Only the top disk of a rod can be moved.
    3. A larger disk may never be placed on a smaller disk.

Recursive idea (to move n disks from SOURCE to TARGET using SPARE):
    Base case : n == 1  -> move that disk straight to TARGET.
    Otherwise : 1) move the top n-1 disks  SOURCE -> SPARE   (recursive call)
                2) move the biggest disk   SOURCE -> TARGET
                3) move the n-1 disks      SPARE  -> TARGET  (recursive call)

Total moves = 2^n - 1.
"""
from dataclasses import dataclass

MAX_DISKS = 10          # the GUI limit (2^10 - 1 = 1023 moves)


@dataclass(frozen=True)
class Move:
    number: int         # 1, 2, 3 ...
    disk: int           # 1 = smallest disk
    source: str
    target: str

    def __str__(self):
        return f"Move {self.number}: disk {self.disk} from {self.source} to {self.target}"


@dataclass(frozen=True)
class Event:
    """One line of the recursion trace (used by the explanation panel)."""
    kind: str           # "call", "base" or "move"
    depth: int          # how deep in the recursion we are
    text: str
    move: Move = None   # filled only when kind == "move"


def validate_disks(n):
    """Return n as an int or raise ValueError with a friendly message."""
    try:
        if isinstance(n, bool):
            raise ValueError
        if isinstance(n, str):
            n = n.strip()
        n = int(n)
    except (ValueError, TypeError):
        raise ValueError("Number of disks must be a whole number, e.g. 3.")
    if n < 1:
        raise ValueError("Number of disks must be at least 1.")
    if n > MAX_DISKS:
        raise ValueError(f"Number of disks must be at most {MAX_DISKS}.")
    return n


def hanoi(n, source="A", target="C", spare="B", moves=None, events=None, depth=0):
    """
    Solve Tower of Hanoi recursively.
    Returns the list of Move objects.  `events` (optional list) receives a
    trace of every recursive call, base case and move.
    """
    if moves is None:
        moves = []
    if events is None:
        events = []

    events.append(Event("call", depth,
                        f"hanoi(n={n}, {source} -> {target}, spare {spare})"))

    if n == 1:                                        # ---- BASE CASE ----
        move = Move(len(moves) + 1, 1, source, target)
        moves.append(move)
        events.append(Event("base", depth, f"Base case n=1: move disk 1 {source} -> {target}"))
        events.append(Event("move", depth, str(move), move))
        return moves

    # 1) move n-1 disks out of the way
    hanoi(n - 1, source, spare, target, moves, events, depth + 1)
    # 2) move the largest disk
    move = Move(len(moves) + 1, n, source, target)
    moves.append(move)
    events.append(Event("move", depth, str(move), move))
    # 3) put the n-1 disks back on top of it
    hanoi(n - 1, spare, target, source, moves, events, depth + 1)
    return moves


def solve(n):
    """Validate n, run the recursion, return (moves, events)."""
    n = validate_disks(n)
    events = []
    moves = hanoi(n, "A", "C", "B", [], events)
    return moves, events


def initial_pegs(n):
    """Starting position: all disks on A, biggest at the bottom."""
    return {"A": list(range(n, 0, -1)), "B": [], "C": []}


def apply_move(pegs, move):
    """Apply one move to `pegs`, enforcing the three rules. Returns pegs."""
    source, target = pegs[move.source], pegs[move.target]
    if not source:
        raise ValueError(f"{move}: source rod is empty.")
    if source[-1] != move.disk:
        raise ValueError(f"{move}: disk {move.disk} is not on top of rod {move.source}.")
    if target and target[-1] < move.disk:
        raise ValueError(f"{move}: a larger disk cannot go on a smaller disk.")
    target.append(source.pop())
    return pegs


def validate_solution(n, moves):
    """Replay all moves; return final pegs. Raises ValueError if a rule breaks."""
    pegs = initial_pegs(n)
    for move in moves:
        apply_move(pegs, move)
    return pegs


def main():
    import sys
    n = int(sys.argv[1]) if len(sys.argv) > 1 else int(input("Number of disks: "))
    moves, _ = solve(n)
    for move in moves:
        print(move)
    print(f"Total moves: {len(moves)}  (2^{n} - 1 = {2 ** n - 1})")


if __name__ == "__main__":
    main()
