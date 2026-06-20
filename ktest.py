import tkinter as tk
from tkinter import messagebox,filedialog
from collections import deque, defaultdict
import time
import json

class VirtualKeyboardApp:
    def _init_(self, master):
        self.master = master
        self.master.title("Virtual Keyboard Path Visualizer")

        self.grid_frame = tk.Frame(master)
        self.grid_frame.pack()

        self.controls_frame = tk.Frame(master)
        self.controls_frame.pack()

        self.rows_entry = tk.Entry(self.controls_frame, width=5,font=("Arial",11))
        self.rows_entry.insert(0, "4")
        self.rows_entry.grid(row=0, column=1,padx=5,pady=5)
        tk.Label(self.controls_frame, text="Rows:",font=("Arial",11)).grid(row=0, column=0)

        self.cols_entry = tk.Entry(self.controls_frame, width=5,font=("Arial",11))
        self.cols_entry.insert(0, "7")
        self.cols_entry.grid(row=1, column=1,padx=5,pady=5)
        tk.Label(self.controls_frame, text="Cols:",font=("Arial",11)).grid(row=1, column=0)

        self.load_button = tk.Button(self.controls_frame, text="Load Grid",font=("Arial",11), command=self.load_grid)
        self.load_button.grid(row=6, column=0,padx=5,pady=5)

        self.text_entry = tk.Entry(self.controls_frame, width=15,font=("Arial",11))
        self.text_entry.insert(0, "CONTEST")
        self.text_entry.grid(row=2, column=1, columnspan=5,padx=5,pady=5)
        tk.Label(self.controls_frame,text="Text:",font=("Arial",11)).grid(row=2, column=0)

        self.solve_button = tk.Button(self.controls_frame, text="Solve",font=("Arial",11), command=self.solve)
        self.solve_button.grid(row=6, column=2)

        self.result_label = tk.Label(self.controls_frame, text="",font=("Arial",11))
        self.result_label.grid(row=2, column=0, columnspan=2)

        self.canvas = tk.Canvas(master, width=800, height=580, bg='white')
        self.canvas.pack()

        self.grid_data = []

    def load_grid(self):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        self.grid_data = []
        try:
            r, c = int(self.rows_entry.get()), int(self.cols_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid grid size")
            return

        for i in range(r):
            row = []
            for j in range(c):
                e = tk.Entry(self.grid_frame, width=5, justify='center',font=("Arial,14"))
                e.grid(row=i, column=j,padx=2,pady=2)
                e.insert(0, " ")
                row.append(e)
            self.grid_data.append(row)

    def get_grid_and_text(self):
        r, c = len(self.grid_data), len(self.grid_data[0])
        grid = [[self.grid_data[i][j].get().strip().upper() for j in range(c)] for i in range(r)]
        text = self.text_entry.get().strip().upper()
        if not text:
            messagebox.showerror("Error", "Enter a word to solve")
            return None, None, None, None
        if text[-1] != '*':
            text += '*'
        return r, c, grid, text

    def draw_path(self, path,total_strokes):
        self.canvas.delete("all")
        size = 70
        offset_x,offset_y=80,80
        for i, row in enumerate(self.grid_data):
            for j, e in enumerate(row):
                ch = e.get().strip().upper()
                x, y = j * size +offset_x, i * size +offset_y
                self.canvas.create_rectangle(x, y, x+size, y+size, fill='lightgrey')
                self.canvas.create_text(x+size//2, y+size//2, text=ch,font=("Arial",11))

        for i in range(1, len(path)):
            self.master.update()
            time.sleep(0.2)
            x1, y1 = path[i-1][1] * size + offset_x+size//2, path[i-1][0] * size + offset_y+size//2
            x2, y2 = path[i][1] * size + offset_x+size//2, path[i][0] * size + offset_y+size//2
        
            self.canvas.create_line(x1, y1, x2, y2, arrow=tk.LAST, width=5, fill='red')
        
        box_width,box_height=220,60
        box_x=self.canvas.winfo_width()-box_width-20
        box_y=self.canvas.winfo_height()-box_height-20
        self.canvas.create_rectangle(box_x,box_y,box_x+box_width,box_y+box_height,fill='lightblue',outline='black')
        self.canvas.create_text(box_x+box_width//2,box_y+box_height//2,text=f"Total Key Strokes:{total_strokes}",font=("Arial",11,"bold"))

    def bfs_path(self, grid, start, target_char):
        r, c = len(grid), len(grid[0])
        visited = [[False]*c for _ in range(r)]
        prev = [[None]*c for _ in range(r)]
        q = deque([start])
        visited[start[0]][start[1]] = True

        while q:
            x, y = q.popleft()
            if grid[x][y] == target_char:
                path = []
                while (x, y) != start:
                    path.append((x, y))
                    x, y = prev[x][y]
                path.append(start)
                path.reverse()
                return path

            for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < r and 0 <= ny < c and not visited[nx][ny]:
                    visited[nx][ny] = True
                    prev[nx][ny] = (x, y)
                    q.append((nx, ny))
        return []

    def solve(self):
        r, c, grid, text = self.get_grid_and_text()
        if grid is None:
            return

        current = (0, 0)
        path = [current]
        total_strokes=0
        
      

        for ch in text:
            sub_path = self.bfs_path(grid, current, ch)
            if not sub_path:
                messagebox.showerror("Error", f"Character '{ch}' not found in grid")
                return
            

            move_steps=len(sub_path)-1
            total_strokes+=move_steps+1
            path.extend(sub_path[1:])
            current = sub_path[-1]
           

        self.draw_path(path,total_strokes)
        

if __name__ == '__main__':
    root = tk.Tk()
    app = VirtualKeyboardApp(root)
    root.mainloop()