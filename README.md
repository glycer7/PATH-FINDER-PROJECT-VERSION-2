# Dynamic Pathfinding Agent
### AI2002 – Artificial Intelligence | Assignment 2 – Question 6
**National University of Computer & Emerging Sciences, Chiniot-Faisalabad Campus**

---

## What This Project Does

This is a **grid-based pathfinding visualizer** built with Python and Tkinter.  
It shows how two AI search algorithms (A* and Greedy BFS) find a path from a start point to a goal, and how the agent re-plans in real time when new obstacles appear while it is moving.

---

## Requirements

- Python 3.x (comes with Anaconda)
- Tkinter (built into Python — no installation needed)
- No external packages required

---

## How to Run

### Option 1 — Anaconda Prompt
```bash
python pathfinding_tkinter.py
```

### Option 2 — Any terminal / command prompt
```bash
cd path\to\project\folder
python pathfinding_tkinter.py
```

### Option 3 — From Anaconda Navigator
1. Open **Anaconda Navigator**
2. Launch **VS Code** or **Spyder**
3. Open `pathfinding_tkinter.py`
4. Press **Run**

> ⚠️ Do NOT run this in Jupyter Notebook — Tkinter requires a real window and will not work in a notebook cell.

---

## Features

| Feature | Description |
|---------|-------------|
| **A\* Search** | Finds the optimal (shortest) path using f(n) = g(n) + h(n) |
| **Greedy BFS** | Finds a fast (not always optimal) path using f(n) = h(n) |
| **Manhattan Heuristic** | Best for 4-directional grid movement |
| **Euclidean Heuristic** | Straight-line distance estimate |
| **Draw Walls** | Click and drag on grid to place walls |
| **Erase Walls** | Switch to Erase mode and drag over walls |
| **Set Start / Goal** | Move the S and G markers anywhere on the grid |
| **Random Maze** | Auto-generate a random maze with adjustable wall density |
| **Animation** | Watch nodes being explored step by step (yellow → blue → cyan path) |
| **Dynamic Obstacles** | New walls appear while agent moves; agent re-plans automatically |
| **Metrics Panel** | Shows nodes visited, path cost, time (ms), and re-plan count |

---

## How to Use the GUI

```
┌──────────────────────────────────────────────────────────────────────┐
│                         GRID (click to draw walls)                   │
│   S = Start (green)          G = Goal (red)                          │
│   Yellow = Frontier          Blue = Visited     Cyan = Path          │
│   Orange dot = Agent moving along path                               │
├────────┬──────────┬───────────┬──────────┬─────────┬────────┬────────┤
│Buttons │Algorithm │ Heuristic │Draw Mode │Density  │Metrics │Legend  │
└────────┴──────────┴───────────┴──────────┴─────────┴────────┴────────┘
```

**Step-by-step:**
1. Draw walls by clicking and dragging on the grid (Wall mode selected by default)
2. Optionally click **Random Maze** to auto-generate a maze
3. Select **Algorithm** (A* or Greedy BFS)
4. Select **Heuristic** (Manhattan or Euclidean)
5. Click **Run** — watch the search animate
6. Click **Clear Path** to run again on the same grid
7. Click **Reset Grid** to start fresh
8. Enable **Dynamic Obstacles** checkbox before clicking Run to see re-planning

---

## Colour Legend

| Colour | Meaning |
|--------|---------|
| 🟩 Green | Start position (S) |
| 🟥 Red | Goal position (G) |
| ⬛ Dark grey | Wall / obstacle |
| 🟡 Yellow | Frontier — nodes currently being considered |
| 🔵 Blue | Visited — nodes already expanded |
| 🔷 Cyan/Blue | Final path found |
| 🟠 Orange dot | Agent moving along the path |

---

## Project Files

```
📁 project folder/
│
├── pathfinding_tkinter.py   ← Main program (run this)
├── report.docx              ← Project report (PDF submitted separately)
└── README.md                ← This file
```

---

## Algorithm Notes

### A* Search
- Uses **f(n) = g(n) + h(n)**
- **g(n)** = actual cost from start to current node
- **h(n)** = heuristic estimate from current node to goal
- Guarantees **optimal path** with admissible heuristic
- Uses **expanded list** strategy (closed set)

### Greedy Best-First Search
- Uses **f(n) = h(n)** only
- Always expands the node that looks closest to the goal
- **Faster** but **not guaranteed optimal**
- Uses **strict visited list** to prevent infinite loops
- Can get trapped by U-shaped walls (classic Greedy failure mode)

---

## Known Limitations

- Diagonal movement is not supported (4-directional only)
- Very dense mazes (>55% walls) may have no valid path
- Dynamic obstacle mode works best with A* (Greedy may fail to re-plan in tight spaces)

---

## Submission Info

- **Student:** [ Your Name ]
- **ID:** [ Your ID ]  
- **Course:** AI2002 – Artificial Intelligence (Spring 2026)
- **Deadline:** Sunday, March 01, 2026 by 23:00
