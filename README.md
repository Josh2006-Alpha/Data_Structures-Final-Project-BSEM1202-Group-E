# AlgoLab – Data Structures and Algorithm Visualizer

**DCOMP320 – Data Structures and Algorithms · Group Final Project (30%)**
Limkokwing University of Creative Technology, Sierra Leone · Examiner: Amandus Benjamin Coker

AlgoLab is an interactive desktop application that runs the algorithms from the assignment, draws what they
do step by step, and explains the logic and source code so that every group member can present
and defend the work.

## Objectives
- Implement the assignment problems in Python: **Tower of Hanoi (recursion)**, **binary tree traversals**,
  **Huffman coding**, **Dijkstra's algorithm** (plus **Prim's algorithm**) on the two supplied graphs.
- Show every algorithm visually and step by step, driven by the real algorithm output (nothing is hard-coded).
- Keep the algorithm code separate from the GUI, easy to read, independently runnable and unit-tested.

## Features
| Module | What you can do |
|---|---|
| Tower of Hanoi | Choose 1–10 disks; Start, Pause, Resume, Next Move, Reset; recursion trace, move history, 2^n − 1 formula |
| Tree Traversals | The exact 31-node tree; preorder, inorder, postorder (recursion) and level-order (queue); Next Step / Play / Pause / Reset |
| Huffman Coding | Priority-queue merging for a=2, b=4, c=8, d=16, e=16; tree, code table, **96-bit** result, encode/decode |
| Dijkstra | Figure 1 or 2; relaxation steps, distance table, highlighted shortest path (A→L = 20 on Figure 1), adjacency matrix |
| Prim | Figure 1 or 2, any start vertex; accepted/rejected edges, MST weight, V−1 and no-cycle verification |
| Learn tab (every page) | What/why, data structure, steps, **real source code**, notes, worked example, common mistakes |

## Technologies
Python 3 (standard library only) · Tkinter/ttk · `heapq` (priority queues) · `collections.deque` (queue) · `unittest`.
Works offline. No third-party packages are required.

## Installation
1. Install **Python 3.8+** from python.org (Windows/macOS include Tkinter).
   On Ubuntu/Debian: `sudo apt install python3-tk`.
2. Download or clone this repository and open a terminal in the project folder.

## How to run
```
python main.py
```
(Use `python3 main.py` on macOS/Linux.) To open a page directly: `python main.py --page hanoi`
(pages: dashboard, hanoi, tree, huffman, dijkstra, prim, about).

Every algorithm can also run without the GUI:
```
python -m algorithms.tower_of_hanoi 3
python -m algorithms.binary_tree
python -m algorithms.huffman
python -m algorithms.dijkstra
python -m algorithms.prim
```

## Testing
```
python -m unittest discover -s tests -t .
```
47 automated tests check: exactly 2^n − 1 Hanoi moves and rule-following for every move;
all four traversals on the supplied tree (also against independent iterative versions); Huffman codes are
prefix-free and the length is 96 bits; Dijkstra distances against an independent Bellman-Ford check on both
graphs from every start vertex; Prim gives V−1 edges, no cycles and the same weight as Kruskal.

## Project structure
```
algolab/
├── main.py                  start the application
├── project_info.py          course details and GROUP_MEMBERS list (edit this)
├── requirements.txt
├── algorithms/              pure Python algorithms (no GUI code)
│   ├── tower_of_hanoi.py  binary_tree.py  huffman.py
│   └── graph_data.py  dijkstra.py  prim.py
├── visualizations/          Tkinter canvas drawings of each structure
├── gui/                     pages, navigation, theme, explanation panel and teaching text
├── tests/                   unittest files (one per algorithm)
├── tools/make_report_figures.py   optional: regenerates report diagrams (needs matplotlib)
└── docs/                    project_documentation.md, PRESENTATION_GUIDE.md, report, screenshots, figures
```

## Algorithm descriptions
- **Tower of Hanoi** – recursive: move n−1 disks aside, move the largest disk, move n−1 disks on top., which needs 2^n − 1 moves.
- **Traversals** – preorder (Root, Left, Right), inorder (Left, Root, Right), postorder (Left, Right, Root) by recursion;
  level-order with a `deque` queue.
- **Huffman** – repeatedly merge the two lowest-frequency nodes from a min-heap; left = 0, right = 1. Tie rule: the
  earlier-created node goes first.
- **Dijkstra** – shortest paths from one start vertex using an adjacency list and a priority queue.
- **Prim** – minimum spanning tree: repeatedly add the cheapest edge leaving the tree and reject cycle edges.

## Screenshots
See `docs/screenshots/` (dashboard, Hanoi, four traversals, Huffman, Dijkstra, Prim, source-code and test-run screenshots).

## Documentation
- `docs/project_documentation.md` – architecture, design decisions, requirement checklist.
- `docs/PRESENTATION_GUIDE.md` (also `.docx`) – how to present, demo script, speaker notes and likely questions.
- `docs/AlgoLab_Report_DCOMP320.docx` – hard-copy report (Tahoma 10, 1.15 spacing, justified).

## Contributors
Add your group's names in `project_info.py` (`GROUP_MEMBERS`) and list them here:

| Name | Student ID | Module presented |
|---|---|---|
| | | |
| | | |
| | | |
| | | |
| | | |

> Remember to add the lecturer (Amandus Benjamin Coker) as a collaborator on the GitHub repository.
