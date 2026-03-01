import tkinter as tk
from tkinter import ttk
import heapq, math, random, time


ROWS = 19
COLS = 51
CELL = 25
GRID_W = COLS * CELL   # 1275
GRID_H = ROWS * CELL   # 475

# colors
COLOR_EMPTY    = "white"
COLOR_WALL     = "#333333"
COLOR_START    = "green"
COLOR_GOAL     = "red"
COLOR_VISITED  = "#aec6ff"
COLOR_FRONTIER = "yellow"
COLOR_PATH     = "#0077ff"
COLOR_AGENT    = "orange"
COLOR_BG       = "#f0f0f0"


def manhattan(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])

def euclidean(a, b):
    return math.sqrt((a[0]-b[0])**2 + (a[1]-b[1])**2)

def get_neighbors(grid, r, c):
    result = []
    for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
        nr, nc = r+dr, c+dc
        if 0 <= nr < ROWS and 0 <= nc < COLS and grid[nr][nc] != 1:
            result.append((nr, nc))
    return result

def astar(grid, start, goal, hfunc):
    open_set = []
    heapq.heappush(open_set, (hfunc(start, goal), 0, start))
    came_from = {}
    g_score = {start: 0}
    closed = set()
    visited_list = []
    frontier_list = []

    while open_set:
        f, g, current = heapq.heappop(open_set)
        if current in closed:
            continue
        closed.add(current)
        visited_list.append(current)

        if current == goal:
            path = []
            node = current
            while node in came_from:
                path.append(node)
                node = came_from[node]
            path.append(start)
            path.reverse()
            return path, visited_list, frontier_list

        for nb in get_neighbors(grid, *current):
            if nb in closed:
                continue
            tg = g_score[current] + 1
            if tg < g_score.get(nb, float('inf')):
                came_from[nb] = current
                g_score[nb] = tg
                heapq.heappush(open_set, (tg + hfunc(nb, goal), tg, nb))
                frontier_list.append(nb)

    return None, visited_list, frontier_list

def gbfs(grid, start, goal, hfunc):
    open_set = [(hfunc(start, goal), start)]
    came_from = {}
    visited = {start}
    visited_list = []
    frontier_list = []

    while open_set:
        _, current = heapq.heappop(open_set)
        visited_list.append(current)

        if current == goal:
            path = []
            node = current
            while node in came_from:
                path.append(node)
                node = came_from[node]
            path.append(start)
            path.reverse()
            return path, visited_list, frontier_list

        for nb in get_neighbors(grid, *current):
            if nb not in visited:
                visited.add(nb)
                came_from[nb] = current
                heapq.heappush(open_set, (hfunc(nb, goal), nb))
                frontier_list.append(nb)

    return None, visited_list, frontier_list


class App:
    def __init__(self, root):
        self.root = root
        root.title("Pathfinding Visualizer - AI2002 Assignment 2")
        root.configure(bg=COLOR_BG)
        root.resizable(False, False)

        self.grid       = [[0]*COLS for _ in range(ROWS)]
        self.start      = (1, 1)
        self.goal       = (ROWS-2, COLS-2)
        self.algo       = tk.StringVar(value="A* Search")
        self.heuristic  = tk.StringVar(value="Manhattan")
        self.draw_mode  = tk.StringVar(value="Wall")
        self.dynamic_on = tk.BooleanVar(value=False)
        self.density    = tk.IntVar(value=30)

        self.path      = []
        self.visited   = []
        self.frontier  = []
        self.anim_step = 0
        self.agent_pos = 0
        self.animating = False
        self.anim_job  = None
        self.replans   = 0
        self.painting  = None

        self.var_nodes   = tk.StringVar(value="0")
        self.var_cost    = tk.StringVar(value="0")
        self.var_time    = tk.StringVar(value="0 ms")
        self.var_status  = tk.StringVar(value="Click grid to draw walls, then press Run")
        self.var_replans = tk.StringVar(value="0")

        self._build_ui()
        self._redraw()

    def _build_ui(self):
        # ── title bar ──
        title_bar = tk.Frame(self.root, bg=COLOR_BG)
        title_bar.pack(fill="x", padx=10, pady=(6, 2))
        tk.Label(title_bar, text="Pathfinding Visualizer",
                 font=("Arial", 13, "bold"), bg=COLOR_BG).pack(side="left")
        tk.Label(title_bar, text="AI2002 - Assignment 2  |  Draw walls then click Run",
                 font=("Arial", 9), bg=COLOR_BG, fg="gray").pack(side="left", padx=12)

        # ── canvas ──
        canvas_frame = tk.Frame(self.root, bd=2, relief="sunken")
        canvas_frame.pack(padx=3)
        self.canvas = tk.Canvas(canvas_frame, width=GRID_W, height=GRID_H,
                                bg="white", cursor="crosshair", highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<ButtonPress-1>",   self._mouse_press)
        self.canvas.bind("<B1-Motion>",       self._mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", lambda e: setattr(self, "painting", None))

        # ── bottom control strip ──
        bottom = tk.Frame(self.root, bg=COLOR_BG, bd=1, relief="groove")
        bottom.pack(fill="x", padx=3, pady=4)

        def vsep(parent):
            tk.Frame(parent, bg="#cccccc", width=1).pack(side="left", fill="y", padx=6, pady=4)

        # -- Buttons --
        btn_col = tk.Frame(bottom, bg=COLOR_BG)
        btn_col.pack(side="left", padx=(8,0), pady=4)
        for txt, col, cmd in [("  Run  ",      "green",   self._run),
                               ("Clear Path",   "#2255cc", self._clear),
                               ("Reset Grid",   "#cc4400", self._reset),
                               ("Random Maze",  "#884400", self._random_maze)]:
            tk.Button(btn_col, text=txt, command=cmd,
                      font=("Arial", 9, "bold"), bg=col, fg="white",
                      relief="raised", padx=4, pady=2).pack(side="left", padx=3)

        vsep(bottom)

        # -- Algorithm --
        algo_col = tk.Frame(bottom, bg=COLOR_BG)
        algo_col.pack(side="left", pady=4)
        tk.Label(algo_col, text="Algorithm:", font=("Arial", 9, "bold"), bg=COLOR_BG).pack(anchor="w")
        for a in ["A* Search", "Greedy BFS"]:
            tk.Radiobutton(algo_col, text=a, variable=self.algo, value=a,
                           font=("Arial", 9), bg=COLOR_BG).pack(anchor="w")

        vsep(bottom)

        # -- Heuristic --
        heur_col = tk.Frame(bottom, bg=COLOR_BG)
        heur_col.pack(side="left", pady=4)
        tk.Label(heur_col, text="Heuristic:", font=("Arial", 9, "bold"), bg=COLOR_BG).pack(anchor="w")
        for h in ["Manhattan", "Euclidean"]:
            tk.Radiobutton(heur_col, text=h, variable=self.heuristic, value=h,
                           font=("Arial", 9), bg=COLOR_BG).pack(anchor="w")

        vsep(bottom)

        # -- Draw Mode --
        draw_col = tk.Frame(bottom, bg=COLOR_BG)
        draw_col.pack(side="left", pady=4)
        tk.Label(draw_col, text="Draw Mode:", font=("Arial", 9, "bold"), bg=COLOR_BG).pack(anchor="w")
        for m in ["Wall", "Erase", "Set Start", "Set Goal"]:
            tk.Radiobutton(draw_col, text=m, variable=self.draw_mode, value=m,
                           font=("Arial", 9), bg=COLOR_BG).pack(anchor="w")

        vsep(bottom)

        # -- Wall Density + Dynamic --
        opt_col = tk.Frame(bottom, bg=COLOR_BG)
        opt_col.pack(side="left", pady=4)
        tk.Label(opt_col, text="Wall Density:", font=("Arial", 9, "bold"), bg=COLOR_BG).pack(anchor="w")
        density_row = tk.Frame(opt_col, bg=COLOR_BG)
        density_row.pack(anchor="w")
        tk.Scale(density_row, from_=10, to=60, orient="horizontal",
                 variable=self.density, length=110,
                 font=("Arial", 8), bg=COLOR_BG, bd=1,
                 showvalue=True).pack(side="left")
        tk.Label(density_row, text="%", font=("Arial", 9), bg=COLOR_BG).pack(side="left")
        tk.Checkbutton(opt_col, text="Dynamic Obstacles",
                       variable=self.dynamic_on,
                       font=("Arial", 9), bg=COLOR_BG).pack(anchor="w", pady=(4,0))

        vsep(bottom)

        # -- Metrics --
        met_col = tk.Frame(bottom, bg=COLOR_BG)
        met_col.pack(side="left", pady=4)
        tk.Label(met_col, text="Metrics:", font=("Arial", 9, "bold"), bg=COLOR_BG).pack(anchor="w")
        metrics_box = tk.Frame(met_col, bg="white", relief="sunken", bd=1, padx=4, pady=2)
        metrics_box.pack(anchor="w")
        for label, var in [("Nodes:", self.var_nodes), ("Cost:", self.var_cost),
                           ("Time:",  self.var_time),  ("Re-plans:", self.var_replans)]:
            r = tk.Frame(metrics_box, bg="white")
            r.pack(anchor="w")
            tk.Label(r, text=label, font=("Arial", 8), bg="white", width=8, anchor="w").pack(side="left")
            tk.Label(r, textvariable=var, font=("Arial", 8, "bold"),
                     bg="white", fg="blue").pack(side="left")

        vsep(bottom)

        # -- Status --
        stat_col = tk.Frame(bottom, bg=COLOR_BG)
        stat_col.pack(side="left", pady=4, fill="x", expand=True)
        tk.Label(stat_col, text="Status:", font=("Arial", 9, "bold"), bg=COLOR_BG).pack(anchor="w")
        tk.Label(stat_col, textvariable=self.var_status,
                 font=("Arial", 9), bg="white", fg="#333",
                 wraplength=220, justify="left",
                 relief="sunken", bd=1, padx=6, pady=4).pack(anchor="w", fill="x")

        vsep(bottom)

        # -- Legend --
        leg_col = tk.Frame(bottom, bg=COLOR_BG)
        leg_col.pack(side="left", pady=4, padx=(0,8))
        tk.Label(leg_col, text="Legend:", font=("Arial", 9, "bold"), bg=COLOR_BG).pack(anchor="w")
        legend_grid = tk.Frame(leg_col, bg=COLOR_BG)
        legend_grid.pack()
        items = [(COLOR_START,"Start"),(COLOR_GOAL,"Goal"),(COLOR_WALL,"Wall"),
                 (COLOR_VISITED,"Visited"),(COLOR_FRONTIER,"Frontier"),
                 (COLOR_PATH,"Path"),(COLOR_AGENT,"Agent")]
        for i, (col, name) in enumerate(items):
            row = tk.Frame(legend_grid, bg=COLOR_BG)
            # 2 columns in the legend
            row.grid(row=i%4, column=i//4, sticky="w", padx=2)
            tk.Label(row, bg=col, width=2, relief="solid", bd=1).pack(side="left", padx=(0,3))
            tk.Label(row, text=name, font=("Arial", 8), bg=COLOR_BG).pack(side="left")

    def _redraw(self):
        self.canvas.delete("all")
        vis_set   = set(self.visited[:self.anim_step])
        front_set = set(self.frontier[:self.anim_step])
        path_set  = set(self.path[:self.agent_pos+1]) if self.path else set()

        for r in range(ROWS):
            for c in range(COLS):
                x1, y1 = c*CELL, r*CELL
                x2, y2 = x1+CELL, y1+CELL
                cell = (r, c)

                if cell == self.start:       color = COLOR_START
                elif cell == self.goal:      color = COLOR_GOAL
                elif self.grid[r][c] == 1:   color = COLOR_WALL
                elif cell in path_set:       color = COLOR_PATH
                elif cell in vis_set:        color = COLOR_VISITED
                elif cell in front_set:      color = COLOR_FRONTIER
                else:                        color = COLOR_EMPTY

                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#cccccc")

        if self.path and self.agent_pos < len(self.path):
            ar, ac = self.path[self.agent_pos]
            x = ac*CELL + CELL//2
            y = ar*CELL + CELL//2
            r = CELL//2 - 4
            self.canvas.create_oval(x-r, y-r, x+r, y+r,
                                    fill=COLOR_AGENT, outline="darkorange", width=2)

        sr, sc = self.start
        gr, gc = self.goal
        self.canvas.create_text(sc*CELL+CELL//2, sr*CELL+CELL//2,
                                text="S", font=("Arial", 9, "bold"), fill="white")
        self.canvas.create_text(gc*CELL+CELL//2, gr*CELL+CELL//2,
                                text="G", font=("Arial", 9, "bold"), fill="white")

    def _get_cell(self, event):
        c, r = event.x // CELL, event.y // CELL
        if 0 <= r < ROWS and 0 <= c < COLS:
            return (r, c)
        return None

    def _mouse_press(self, event):
        cell = self._get_cell(event)
        if not cell:
            return
        r, c = cell
        mode = self.draw_mode.get()
        if mode == "Set Start":
            self.start = cell; self.grid[r][c] = 0; self._clear(); self.draw_mode.set("Wall")
        elif mode == "Set Goal":
            self.goal = cell;  self.grid[r][c] = 0; self._clear(); self.draw_mode.set("Wall")
        elif mode == "Erase":
            if cell not in (self.start, self.goal):
                self.grid[r][c] = 0; self._redraw()
        elif mode == "Wall":
            if cell not in (self.start, self.goal):
                self.painting = 1 - self.grid[r][c]
                self.grid[r][c] = self.painting; self._redraw()

    def _mouse_drag(self, event):
        cell = self._get_cell(event)
        if not cell or cell in (self.start, self.goal):
            return
        r, c = cell
        if self.draw_mode.get() == "Wall" and self.painting is not None:
            self.grid[r][c] = self.painting; self._redraw()
        elif self.draw_mode.get() == "Erase":
            self.grid[r][c] = 0; self._redraw()

    def _clear(self):
        if self.anim_job:
            self.root.after_cancel(self.anim_job); self.anim_job = None
        self.path=[]; self.visited=[]; self.frontier=[]
        self.anim_step=0; self.agent_pos=0; self.animating=False; self.replans=0
        self.var_status.set("Click grid to draw walls, then press Run")
        self.var_nodes.set("0"); self.var_cost.set("0")
        self.var_time.set("0 ms"); self.var_replans.set("0")
        self._redraw()

    def _reset(self):
        self.grid = [[0]*COLS for _ in range(ROWS)]; self._clear()

    def _random_maze(self):
        d = self.density.get() / 100
        self.grid = [[0]*COLS for _ in range(ROWS)]
        for r in range(ROWS):
            for c in range(COLS):
                if (r,c) not in (self.start, self.goal) and random.random() < d:
                    self.grid[r][c] = 1
        self._clear()

    def _run(self):
        self._clear()
        self.var_status.set("Running..."); self.root.update()
        hfunc = manhattan if self.heuristic.get() == "Manhattan" else euclidean
        t0 = time.time()
        if self.algo.get() == "A* Search":
            path, vis, front = astar(self.grid, self.start, self.goal, hfunc)
        else:
            path, vis, front = gbfs(self.grid, self.start, self.goal, hfunc)
        ms = round((time.time()-t0)*1000, 2)

        if not path:
            self.var_status.set("No path found! Try removing some walls.")
            self.var_nodes.set(str(len(vis))); self.var_time.set(f"{ms} ms")
            self.visited=vis; self.frontier=front; self.anim_step=len(vis)
            self._redraw(); return

        self.path=path; self.visited=vis; self.frontier=front
        self.var_nodes.set(str(len(vis))); self.var_cost.set(str(len(path)-1))
        self.var_time.set(f"{ms} ms")
        self.var_status.set(f"Found path! Cost={len(path)-1}, Nodes={len(vis)}")
        self.animating=True; self._animate()

    def _animate(self):
        if not self.animating:
            return
        if self.anim_step < len(self.visited):
            self.anim_step = min(self.anim_step+5, len(self.visited))
            self._redraw()
            self.anim_job = self.root.after(20, self._animate)
        elif self.agent_pos < len(self.path)-1:
            self.agent_pos += 1
            self._redraw()
            if self.dynamic_on.get() and random.random() < 0.07:
                self._spawn_obstacle()
            self.anim_job = self.root.after(80, self._animate)
        else:
            self.animating = False
            self.var_status.set(f"Done! Cost={len(self.path)-1}, Re-plans={self.replans}")

    def _spawn_obstacle(self):
        future = set(self.path[self.agent_pos:])
        candidates = [(r,c) for r in range(ROWS) for c in range(COLS)
                      if self.grid[r][c]==0 and (r,c) not in future
                      and (r,c)!=self.start and (r,c)!=self.goal]
        if not candidates:
            return
        r, c = random.choice(candidates[:50])
        self.grid[r][c] = 1
        if any(self.grid[p[0]][p[1]]==1 for p in self.path[self.agent_pos:]):
            self._replan()

    def _replan(self):
        if self.anim_job:
            self.root.after_cancel(self.anim_job); self.anim_job=None
        cur = self.path[self.agent_pos]
        hfunc = manhattan if self.heuristic.get()=="Manhattan" else euclidean
        if self.algo.get()=="A* Search":
            path, vis, front = astar(self.grid, cur, self.goal, hfunc)
        else:
            path, vis, front = gbfs(self.grid, cur, self.goal, hfunc)
        self.replans += 1; self.var_replans.set(str(self.replans))
        if path:
            self.path=path; self.agent_pos=0
            self.visited=vis; self.frontier=front; self.anim_step=len(vis)
            self.var_cost.set(str(len(path)-1))
            self.var_status.set(f"Obstacle! Re-planned. Cost={len(path)-1}")
            self.animating=True
            self.anim_job=self.root.after(80, self._animate)
        else:
            self.animating=False
            self.var_status.set("Re-planning failed! No path exists.")
            self._redraw()


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()