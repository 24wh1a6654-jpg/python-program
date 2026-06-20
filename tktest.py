import tkinter as tk
from tkinter import messagebox, ttk
from collections import deque
import time # For animation delay

class KeyboardApp:
    def __init__(self, master):
        self.master = master
        master.title("Keyboard Stroke Calculator")
        master.geometry("800x700") # Set initial window size
        master.resizable(True, True) # Allow resizing

        # --- Variables to store keyboard data and state ---
        self.rows = 0
        self.cols = 0
        self.keyboard_grid = [] # Stores the actual characters (e.g., [['a', 'b'], ['c', 'd']])
        self.char_map = {} # Maps char -> [(r, c), ...]
        self.grid_entry_widgets = [] # Tkinter Entry widgets for initial grid input
        self.keyboard_buttons = [] # Tkinter Button widgets for the visualized keyboard
        self.current_cursor_pos = (0, 0) # (row, col)

        # --- Styling ---
        self.master.style = ttk.Style()
        self.master.style.theme_use('clam') # Use a modern theme
        self.master.style.configure('TFrame', background='#e0e0e0')
        self.master.style.configure('TButton', font=('Inter', 12), padding=10, background='#4CAF50', foreground='white')
        self.master.style.map('TButton', background=[('active', '#45a049')])
        self.master.style.configure('Accent.TButton', background='#2196F3', foreground='white')
        self.master.style.map('Accent.TButton', background=[('active', '#1976D2')])
        self.master.style.configure('TLabel', font=('Inter', 12), background='#e0e0e0')
        self.master.style.configure('TEntry', font=('Inter', 12), padding=5)
        self.master.style.configure('Key.TButton', font=('Inter', 14, 'bold'), width=5, height=2, relief='raised', background='#f0f0f0', foreground='#333333', borderwidth=2, relief="groove")
        self.master.style.map('Key.TButton', background=[('active', '#e0e0e0')], foreground=[('active', '#000000')])

        # --- Frames for layout ---
        self.input_frame = ttk.Frame(master, padding="20")
        self.input_frame.pack(side=tk.TOP, fill=tk.X, expand=False, pady=10)

        self.grid_input_frame = ttk.Frame(master, padding="10")
        self.grid_input_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.keyboard_display_frame = ttk.Frame(master, padding="10")
        self.keyboard_display_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.output_frame = ttk.Frame(master, padding="20")
        self.output_frame.pack(side=tk.BOTTOM, fill=tk.X, expand=False, pady=10)

        self.create_input_widgets()
        self.create_typing_widgets()

    def create_input_widgets(self):
        """Creates widgets for grid dimension input."""
        ttk.Label(self.input_frame, text="Enter Keyboard Dimensions:", font=('Inter', 14, 'bold')).pack(pady=(0, 10))

        row_col_frame = ttk.Frame(self.input_frame)
        row_col_frame.pack(pady=5)

        ttk.Label(row_col_frame, text="Rows:").grid(row=0, column=0, padx=5, pady=5)
        self.rows_entry = ttk.Entry(row_col_frame, width=5)
        self.rows_entry.grid(row=0, column=1, padx=5, pady=5)
        self.rows_entry.insert(0, "3") # Default value

        ttk.Label(row_col_frame, text="Cols:").grid(row=0, column=2, padx=5, pady=5)
        self.cols_entry = ttk.Entry(row_col_frame, width=5)
        self.cols_entry.grid(row=0, column=3, padx=5, pady=5)
        self.cols_entry.insert(0, "3") # Default value

        self.create_grid_btn = ttk.Button(self.input_frame, text="Create Grid", command=self.create_grid_gui, style='Accent.TButton')
        self.create_grid_btn.pack(pady=10)

        self.grid_instruction_label = ttk.Label(self.grid_input_frame, text="", font=('Inter', 12, 'italic'))
        self.grid_instruction_label.pack(pady=(0, 10))

        # Initially disable typing widgets
        self.set_typing_widgets_state('disabled')

    def create_grid_gui(self):
        """
        Generates the Tkinter Entry grid for user to input keyboard characters.
        """
        try:
            self.rows = int(self.rows_entry.get())
            self.cols = int(self.cols_entry.get())

            if self.rows <= 0 or self.cols <= 0:
                messagebox.showerror("Invalid Input", "Rows and columns must be positive integers.")
                return

            # Clear previous input grid if it exists
            for widget in self.grid_input_frame.winfo_children():
                widget.destroy()
            self.grid_entry_widgets = []

            self.grid_instruction_label.config(text=f"Please enter {self.rows * self.cols} characters for your {self.rows}x{self.cols} keyboard grid:")
            self.grid_instruction_label.pack(pady=(0, 10))

            grid_container = ttk.Frame(self.grid_input_frame)
            grid_container.pack(pady=10)

            for r in range(self.rows):
                row_entries = []
                for c in range(self.cols):
                    entry = ttk.Entry(grid_container, width=3, justify='center', font=('Inter', 14))
                    entry.grid(row=r, column=c, padx=2, pady=2)
                    row_entries.append(entry)
                self.grid_entry_widgets.append(row_entries)

            self.confirm_grid_btn = ttk.Button(self.grid_input_frame, text="Confirm Keyboard Layout", command=self.confirm_grid_data, style='Accent.TButton')
            self.confirm_grid_btn.pack(pady=10)

            # Hide initial input widgets
            self.rows_entry.config(state='disabled')
            self.cols_entry.config(state='disabled')
            self.create_grid_btn.config(state='disabled')
            self.set_typing_widgets_state('disabled') # Ensure they are disabled until confirmed

        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid integers for rows and columns.")

    def confirm_grid_data(self):
        """
        Reads data from the Entry widgets and populates self.keyboard_grid.
        Then visualizes the keyboard with buttons.
        """
        self.keyboard_grid = []
        for r in range(self.rows):
            row_chars = []
            for c in range(self.cols):
                char = self.grid_entry_widgets[r][c].get().strip()
                if not char:
                    messagebox.showerror("Missing Character", f"Please enter a character for cell ({r},{c}).")
                    return
                # Take only the first character if more are entered
                row_chars.append(char[0])
            self.keyboard_grid.append(row_chars)

        # Create character position map
        self.char_map = self.create_char_position_map(self.keyboard_grid)

        # Validate Enter key existence early
        self.enter_key_char = '*' # Default Enter key representation
        if self.enter_key_char not in self.char_map:
            messagebox.showerror("Keyboard Error", f"The '{self.enter_key_char}' enter key was not found on your keyboard grid. Please include it.")
            self.set_typing_widgets_state('disabled')
            return

        # Hide the grid entry widgets
        for widget in self.grid_input_frame.winfo_children():
            widget.destroy()
        self.grid_instruction_label.config(text="") # Clear instruction

        # Display the actual keyboard buttons
        self.display_keyboard_buttons()

        # Enable typing widgets
        self.set_typing_widgets_state('normal')

        # Reset button states
        self.rows_entry.config(state='normal')
        self.cols_entry.config(state='normal')
        self.create_grid_btn.config(state='normal')
        self.confirm_grid_btn.destroy() # Remove the confirm button
        self.grid_instruction_label.destroy() # Remove the instruction label

        messagebox.showinfo("Keyboard Ready", "Keyboard layout confirmed. You can now type your text.")

    def display_keyboard_buttons(self):
        """Displays the keyboard as a grid of Tkinter Buttons."""
        for widget in self.keyboard_display_frame.winfo_children():
            widget.destroy()
        self.keyboard_buttons = []

        # Use a nested frame for the actual grid to center it
        grid_container = ttk.Frame(self.keyboard_display_frame)
        grid_container.pack(expand=True) # Center the grid

        for r in range(self.rows):
            row_buttons = []
            for c in range(self.cols):
                char = self.keyboard_grid[r][c]
                button = ttk.Button(grid_container, text=char, style='Key.TButton')
                button.grid(row=r, column=c, padx=3, pady=3)
                row_buttons.append(button)
            self.keyboard_buttons.append(row_buttons)

        self._highlight_key(self.current_cursor_pos[0], self.current_cursor_pos[1], '#FFD700') # Start position yellow

    def create_typing_widgets(self):
        """Creates widgets for text input and calculation."""
        ttk.Label(self.output_frame, text="Text to Type:", font=('Inter', 14, 'bold')).pack(pady=(0, 5))
        self.text_to_type_entry = ttk.Entry(self.output_frame, width=50)
        self.text_to_type_entry.pack(pady=5)

        self.calculate_btn = ttk.Button(self.output_frame, text="Calculate Strokes & Animate", command=self.start_calculation_animation, style='Accent.TButton')
        self.calculate_btn.pack(pady=10)

        self.total_strokes_display = ttk.Label(self.output_frame, text="Total Strokes: 0", font=('Inter', 16, 'bold'))
        self.total_strokes_display.pack(pady=10)

    def set_typing_widgets_state(self, state):
        """Enables/disables typing related widgets."""
        self.text_to_type_entry.config(state=state)
        self.calculate_btn.config(state=state)

    def create_char_position_map(self, grid):
        """Maps characters to their (row, col) positions."""
        char_map = {}
        for r in range(len(grid)):
            for c in range(len(grid[r])):
                char = grid[r][c]
                if char not in char_map:
                    char_map[char] = []
                char_map[char].append((r, c))
        return char_map

    def get_next_different_key_coords(self, current_r, current_c, grid, max_rows, max_cols, direction):
        """
        Calculates the destination coordinates for the 'jump' action.
        Finds the first key in 'direction' that has a different character.
        Returns: (next_r, next_c) if a jump is possible, else None
        """
        current_key_char = grid[current_r][current_c]

        if direction == 'up':
            for r_check in range(current_r - 1, -1, -1):
                if grid[r_check][current_c] != current_key_char:
                    return (r_check, current_c)
        elif direction == 'down':
            for r_check in range(current_r + 1, max_rows):
                if grid[r_check][current_c] != current_key_char:
                    return (r_check, current_c)
        elif direction == 'left':
            for c_check in range(current_c - 1, -1, -1):
                if grid[current_r][c_check] != current_key_char:
                    return (current_r, c_check)
        elif direction == 'right':
            for c_check in range(current_c + 1, max_cols):
                if grid[current_r][c_check] != current_key_char:
                    return (current_r, c_check)
        return None # No different key found in that direction

    def bfs_shortest_path_with_jumps(self, start_coords, target_char, grid, max_rows, max_cols):
        """
        Finds the shortest path (in 'jump' moves) from a start coordinate
        to any square belonging to the target_char's key. Returns the path steps for visualization.
        Returns: (min_jumps, final_coords, path_steps_list)
        """
        # (row, col, current_jumps, path_list)
        q = deque([(start_coords[0], start_coords[1], 0, [start_coords])])
        visited = set([start_coords])

        if grid[start_coords[0]][start_coords[1]] == target_char:
            return 0, start_coords, [start_coords] # Already on target, path is just starting point

        directions = ['up', 'down', 'left', 'right']

        while q:
            curr_r, curr_c, jumps, path_so_far = q.popleft()

            for direction in directions:
                next_coords = self.get_next_different_key_coords(curr_r, curr_c, grid, max_rows, max_cols, direction)

                if next_coords: # A jump was possible
                    next_r, next_c = next_coords

                    if next_coords not in visited:
                        visited.add(next_coords)
                        new_path_so_far = path_so_far + [next_coords]

                        if grid[next_r][next_c] == target_char:
                            return jumps + 1, next_coords, new_path_so_far # Found the shortest path to target key

                        q.append((next_r, next_c, jumps + 1, new_path_so_far))

        return float('inf'), None, [] # No path found

    def _reset_key_colors(self):
        """Resets all keyboard buttons to their default appearance."""
        for r in range(self.rows):
            for c in range(self.cols):
                self.keyboard_buttons[r][c].config(style='Key.TButton')

    def _highlight_key(self, r, c, color='#4CAF50'): # Default to green
        """Highlights a specific key on the keyboard."""
        if 0 <= r < self.rows and 0 <= c < self.cols:
            self.keyboard_buttons[r][c].config(background=color)
            self.master.update_idletasks() # Force GUI update

    def start_calculation_animation(self):
        """
        Initiates the calculation and animation process for the entire text.
        """
        text_to_type = self.text_to_type_entry.get().strip()
        if not text_to_type:
            messagebox.showinfo("Input", "Please enter text to type.")
            return

        # Disable input while animating
        self.set_typing_widgets_state('disabled')
        self.rows_entry.config(state='disabled')
        self.cols_entry.config(state='disabled')
        self.create_grid_btn.config(state='disabled')

        # Reset cursor position for a new typing sequence
        self._reset_key_colors()
        self.current_cursor_pos = (0, 0)
        self._highlight_key(self.current_cursor_pos[0], self.current_cursor_pos[1], '#FFD700') # Highlight start in yellow

        # Append Enter key to the typing sequence
        self.full_typing_sequence = text_to_type + self.enter_key_char
        self.total_strokes = 0
        self.char_index_to_process = 0
        self.total_strokes_display.config(text="Calculating...")

        self.master.after(500, self._process_next_char_animated) # Start the animation loop

    def _process_next_char_animated(self):
        """
        Processes and animates the typing of the next character in the sequence.
        This function is called recursively with a delay for animation.
        """
        if self.char_index_to_process >= len(self.full_typing_sequence):
            # All characters processed
            self.total_strokes_display.config(text=f"Total Minimal Strokes: {self.total_strokes}")
            messagebox.showinfo("Calculation Complete", f"Finished typing. Total strokes: {self.total_strokes}")
            # Re-enable input
            self.set_typing_widgets_state('normal')
            self.rows_entry.config(state='normal')
            self.cols_entry.config(state='normal')
            self.create_grid_btn.config(state='normal')
            self._reset_key_colors()
            return

        target_char = self.full_typing_sequence[self.char_index_to_process]

        # Check if the target character exists on the keyboard
        if target_char not in self.char_map:
            messagebox.showerror("Keyboard Error", f"Character '{target_char}' from the text was not found on the keyboard.")
            self.total_strokes_display.config(text="Error!")
            self.set_typing_widgets_state('normal')
            self.rows_entry.config(state='normal')
            self.cols_entry.config(state='normal')
            self.create_grid_btn.config(state='normal')
            return

        # Perform BFS for the current target character
        movement_jumps, reached_coords, path_steps = self.bfs_shortest_path_with_jumps(
            self.current_cursor_pos,
            target_char,
            self.keyboard_grid,
            self.rows,
            self.cols
        )

        if movement_jumps == float('inf'):
            messagebox.showerror("Path Error", f"Character '{target_char}' is unreachable from {self.current_cursor_pos}.")
            self.total_strokes_display.config(text="Error!")
            self.set_typing_widgets_state('normal')
            self.rows_entry.config(state='normal')
            self.cols_entry.config(state='normal')
            self.create_grid_btn.config(state='normal')
            return

        # Animate the path
        self._animate_path_steps(path_steps, 0, target_char, movement_jumps, reached_coords)

    def _animate_path_steps(self, path_steps, step_index, target_char, movement_jumps, final_reached_coords):
        """
        Animates a single step of the path, then schedules the next step.
        """
        if step_index >= len(path_steps):
            # Path animation complete for this character
            strokes_for_char = movement_jumps + 1 # +1 for the 'select' press
            self.total_strokes += strokes_for_char
            self.total_strokes_display.config(text=f"Total Minimal Strokes: {self.total_strokes} (Processing '{target_char}')")

            # Final highlight of the selected key (briefly green)
            self._highlight_key(final_reached_coords[0], final_reached_coords[1], '#28A745') # Green for selected
            self.master.after(200, lambda: self._highlight_key(final_reached_coords[0], final_reached_coords[1], '#00BFFF')) # Revert to blue (cursor)

            # Update cursor position for the next character
            self.current_cursor_pos = final_reached_coords

            self.char_index_to_process += 1
            self.master.after(500, self._process_next_char_animated) # Process next character after a short pause
            return

        # Reset colors for the current step
        self._reset_key_colors()

        # Highlight the current cursor position in the path
        r, c = path_steps[step_index]
        self._highlight_key(r, c, '#00BFFF') # Blue for cursor movement

        # Highlight the final target key in orange, even during movement
        if self.keyboard_grid[r][c] != target_char: # Only if not already on the target key
            # Find any one of the target char positions to highlight, for user guidance
            target_r, target_c = self.char_map[target_char][0] # Just pick the first one
            self.keyboard_buttons[target_r][target_c].config(background='#FFA500') # Orange for target key

        # Schedule the next step in the animation
        self.master.after(300, lambda: self._animate_path_steps(path_steps, step_index + 1, target_char, movement_jumps, final_reached_coords))

if __name__ == "__main__":
    root = tk.Tk()
    app = KeyboardApp(root)
    root.mainloop()
