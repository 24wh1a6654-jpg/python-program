import tkinter as tk
from collections import deque
from functools import lru_cache
import time
keyboard = []
ROWS, COLS = 0, 0
TEXT = "ACM-ICPC-WORLD-FINALS-2015"
pos_of = {}
jump_dists = {}
all_cells = []
def jump_bfs(start):
    sr, sc = start
    dist = [[-1] * COLS for _ in range(ROWS)]
    q = deque([(sr, sc)])
    dist[sr][sc] = 0
    while q:
        r, c = q.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            while 0 <= nr < ROWS and 0 <= nc < COLS and keyboard[nr][nc] == keyboard[r][c]:
                nr += dr
                nc += dc
            if 0 <= nr < ROWS and 0 <= nc < COLS and dist[nr][nc] == -1:
                dist[nr][nc] = dist[r][c] + 1
                q.append((nr, nc))
    return {(i, j): dist[i][j] for i in range(ROWS) for j in range(COLS)}

@lru_cache(maxsize=None)
def best(i, r, c):
    if i == len(TEXT):
        return 0
    ch = TEXT[i]
    min_cost = float('inf')
    for nr, nc in pos_of.get(ch, []):
        move_cost = jump_dists[(r, c)].get((nr, nc), -1)
        if move_cost != -1:
            min_cost = min(min_cost, move_cost + 1 + best(i + 1, nr, nc))
    return min_cost
def main():
    min_typing = best(0, 0, 0)
    last_char = TEXT[-1]
    enter_key = min(pos_of['*'])
    min_enter = float('inf')
    for pos in pos_of.get(last_char, []):
        d = jump_dists[pos].get(enter_key, -1)
        if d != -1:
            min_enter = min(min_enter, d)
    total = min_typing + min_enter
    return total
def rebuild_globals(grid_lines, rows, cols, new_text):
    global keyboard, ROWS, COLS, TEXT, pos_of, jump_dists, all_cells
    TEXT = new_text.strip().upper()
    if not TEXT.endswith('*'):
        TEXT += '*'
    ROWS, COLS = rows, cols
    keyboard = [list(line.upper()) for line in grid_lines]
    pos_of = {}
    for r in range(ROWS):
        for c in range(COLS):
            pos_of.setdefault(keyboard[r][c], []).append((r, c))
    all_cells = [(r, c) for r in range(ROWS) for c in range(COLS)]
    jump_dists = {cell: jump_bfs(cell) for cell in all_cells}
    best.cache_clear()
class VirtualKeyboardApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Virtual Keyboard Path Visualizer")
        self.grid_frame = tk.Frame(master); self.grid_frame.pack()
        self.controls_frame = tk.Frame(master); self.controls_frame.pack()
        tk.Label(self.controls_frame, text="Rows:", font=("Arial", 11)).grid(row=0, column=0)
        self.rows_entry = tk.Entry(self.controls_frame, width=5, font=("Arial", 11))
        self.rows_entry.insert(0, "5")
        self.rows_entry.grid(row=0, column=1, padx=5, pady=5)
        tk.Label(self.controls_frame, text="Cols:", font=("Arial", 11)).grid(row=1, column=0)
        self.cols_entry = tk.Entry(self.controls_frame, width=5, font=("Arial", 11))
        self.cols_entry.insert(0, "20")
        self.cols_entry.grid(row=1, column=1, padx=5, pady=5)
        tk.Label(self.controls_frame, text="Text:", font=("Arial", 11)).grid(row=2, column=0)
        self.text_entry = tk.Entry(self.controls_frame, width=25, font=("Arial", 11))
        self.text_entry.insert(0, "ACM-ICPC-WORLD-FINALS-2015")
        self.text_entry.grid(row=2, column=1, columnspan=5, padx=5, pady=5)
        self.load_button = tk.Button(self.controls_frame, text="Load Grid", font=("Arial", 11),command=self.load_grid)
        self.load_button.grid(row=6, column=0, padx=5, pady=5)
        self.solve_button = tk.Button(self.controls_frame, text="Solve", font=("Arial", 11),command=self.solve)
        self.solve_button.grid(row=6, column=2)
        self.canvas = tk.Canvas(master, width=1200, height=500, bg="white")
        self.canvas.pack()
        self.grid_data = []
    def load_grid(self):
        for w in self.grid_frame.winfo_children():
            w.destroy()
        self.grid_data = []
        try:
            r = int(self.rows_entry.get())
            c = int(self.cols_entry.get())
        except ValueError:
            return
        default = [
            list("12233445566778899000"),
            list("QQWWEERRTTYYUUIIOOPP"),
            list("-AASSDDFFGGHHJJKKLL*"),
            list("--ZZXXCCVVBBNNMM--"),
            list("--------------------")
        ]
        for i in range(r):
            row = []
            for j in range(c):
                e = tk.Entry(self.grid_frame, width=5, justify='center', font=("Arial", 12))
                e.grid(row=i, column=j, padx=2, pady=2)
                try:
                    e.insert(0, default[i][j])
                except IndexError:
                    e.insert(0, " ")
                e.bind("<Return>", self.focus_next_entry)
                row.append(e)
            self.grid_data.append(row)

    def focus_next_entry(self, event):
        widget = event.widget
        for i, row in enumerate(self.grid_data):
            if widget in row:
                j = row.index(widget)
                break
        else:
            return
        nj, ni = j + 1, i
        if nj >= len(self.grid_data[0]):
            nj = 0
            ni += 1
        if ni < len(self.grid_data):
            self.grid_data[ni][nj].focus_set()

    def get_grid_and_text(self):
        r = len(self.grid_data)
        if r == 0:
            return None, None, None, None
        c = len(self.grid_data[0])
        grid = [[self.grid_data[i][j].get().strip().upper() or "-" for j in range(c)] for i in range(r)]
        txt = self.text_entry.get().strip().upper()
        if not txt:
            return None, None, None, None
        if not txt.endswith('*'):
            txt += '*'
        return r, c, grid, txt

    def bfs_path(self, grid, start, target):
        r, c = len(grid), len(grid[0])
        vis = [[False] * c for _ in range(r)]
        prev = [[None] * c for _ in range(r)]
        q = deque([start])
        vis[start[0]][start[1]] = True
        while q:
            x, y = q.popleft()
            if grid[x][y] == target:
                path = []
                while (x, y) != start:
                    path.append((x, y))
                    x, y = prev[x][y]
                path.append(start)
                path.reverse()
                return path
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < r and 0 <= ny < c and not vis[nx][ny]:
                    vis[nx][ny] = True
                    prev[nx][ny] = (x, y)
                    q.append((nx, ny))
        return []

    def draw_path(self, path, total):
        self.canvas.delete("all")
        size = 48
        num_rows = len(self.grid_data)
        num_cols = len(self.grid_data[0]) if num_rows > 0 else 0
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        grid_width = num_cols * size
        grid_height = num_rows * size
        ox = (canvas_width - grid_width) // 2
        oy = (canvas_height - grid_height) // 2

        for i, row in enumerate(self.grid_data):
            for j, e in enumerate(row):
                ch = e.get().strip().upper() or " "
                x, y = j * size + ox, i * size + oy
                self.canvas.create_rectangle(x, y, x + size, y + size, fill='lightgrey')
                self.canvas.create_text(x + size // 2, y + size // 2, text=ch, font=("Arial", 11))

        for k in range(1, len(path)):
            self.master.update()
            time.sleep(0.02)
            x1 = path[k - 1][1] * size + ox + size // 2
            y1 = path[k - 1][0] * size + oy + size // 2
            x2 = path[k][1] * size + ox + size // 2
            y2 = path[k][0] * size + oy + size // 2
            self.canvas.create_line(x1, y1, x2, y2, arrow=tk.LAST, width=3, fill='red')

        bw, bh = 220, 60
        bx = canvas_width - bw - 20
        by = canvas_height - bh - 20
        self.canvas.create_rectangle(bx, by, bx + bw, by + bh, fill='lightblue', outline='black')
        self.canvas.create_text(bx + bw // 2, by + bh // 2,
                                text=f"Total Key Strokes: {total}",
                                font=("Arial", 11, "bold"))

    def solve(self):
        data = self.get_grid_and_text()
        if data[0] is None:
            return
        r, c, grid, text = data
        rebuild_globals([''.join(row) for row in grid], r, c, text)
        total = main()

        current = (0, 0)
        path = [current]
        for ch in text:
            sp = self.bfs_path(grid, current, ch)
            if not sp:
                return
            path.extend(sp[1:])
            current = sp[-1]
        self.draw_path(path, total)
if __name__ == "__main__":
    root = tk.Tk()
    app = VirtualKeyboardApp(root)
    root.mainloop()