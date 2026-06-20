from collections import deque

def create_grid(rows, cols):
    
    grid = []
    print(f"\nPlease enter {rows * cols} elements for your {rows}x{cols} keyboard grid:")
    for r in range(rows):
        row_elements = []
        for c in range(cols):
            element = input(f"Enter element for ({r},{c}): ").strip()
            '''if len(element) != 1:
                print("Warning: Please enter only a single character. Defaulting to '-'")
                element = '-' '''
            row_elements.append(element)
        grid.append(row_elements)
    return grid

def create_char_position_map(grid):
    char_map = {}
    for r in range(len(grid)):
        for c in range(len(grid[r])):
            char = grid[r][c]
            if char not in char_map:
                char_map[char] = []
            char_map[char].append((r, c))
    return char_map

def get_next_different_key_coords(current_r, current_c, grid, max_rows, max_cols, direction):
    """
    Calculates the destination coordinates and moves for the 'jump' action.
    Direction: 'up', 'down', 'left', 'right'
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

def bfs_shortest_path_with_jumps(start_coords, target_char, grid, char_map, max_rows, max_cols):
    """
    Finds the shortest path (in 'jump' moves) from a start coordinate
    to any square belonging to the target_char's key.

    Args:
        start_coords (tuple): (row, col) of the starting cursor position.
        target_char (str): The character whose key we want to reach.
        grid (list of lists): The keyboard grid.
        char_map (dict): Maps characters to their list of coordinates.
        max_rows (int): Number of rows in the grid.
        max_cols (int): Number of columns in the grid.

    Returns:
        tuple: (min_jumps, final_coords) - The minimum number of jumps (moves)
               and the (row, col) of the specific target square reached.
               Returns (float('inf'), None) if no path exists.
    """
    q = deque([(start_coords[0], start_coords[1], 0)]) # (row, col, current_jumps)
    visited = set([start_coords])

    # If the cursor is already on the target key, 0 moves are needed.
    # We must check if the current cell's character is the target character.
    if grid[start_coords[0]][start_coords[1]] == target_char:
        return 0, start_coords

    directions = ['up', 'down', 'left', 'right']

    while q:
        curr_r, curr_c, jumps = q.popleft()

        for direction in directions:
            next_coords = get_next_different_key_coords(curr_r, curr_c, grid, max_rows, max_cols, direction)
            
            if next_coords: # A jump was possible
                next_r, next_c = next_coords
                
                if next_coords not in visited:
                    visited.add(next_coords)
                    
                    # If the key at the next_coords is our target character's key
                    if grid[next_r][next_c] == target_char:
                        return jumps + 1, next_coords # Found the shortest path to target key

                    q.append((next_r, next_c, jumps + 1))
    
    return float('inf'), None # No path found

def calculate_total_strokes(text_to_type, keyboard_grid, char_map, grid_rows, grid_cols,
                            start_position=(0, 0), enter_key_char='*'):
    """
    Calculates the total minimum strokes to type a given text on the keyboard
    using the "skip to next different key" movement rule.
    """
    total_strokes = 0
    current_row, current_col = start_position

    # 1. Validate if the 'Enter' key exists on the keyboard
    if enter_key_char not in char_map:
        print(f"Error: The '{enter_key_char}' enter key was not found on the keyboard grid.")
        return -1

    # 2. Append the 'Enter' key to the typing sequence
    full_typing_sequence = text_to_type + enter_key_char

    for i, target_char in enumerate(full_typing_sequence):
        # 3. Check if the target character exists on the keyboard
        if target_char not in char_map:
            print(f"Error: Character '{target_char}' from the text was not found on the keyboard.")
            return -1

        # Use the modified BFS for jump movements
        # We need the grid itself to determine the 'current key' and 'next different key'
        movement_jumps, reached_coords = bfs_shortest_path_with_jumps(
            (current_row, current_col),
            target_char,
            keyboard_grid,
            char_map, # Pass char_map for potential target lookup (though grid is used for movement)
            grid_rows,
            grid_cols
        )

        if movement_jumps == float('inf'):
            print(f"Error: Character '{target_char}' is unreachable from ({current_row},{current_col}).")
            return -1

        # Add movement jumps + 1 for the 'select' button press
        strokes_for_char = movement_jumps + 1
        total_strokes += strokes_for_char

        # Update the cursor's current position to where the key was just selected
        current_row, current_col = reached_coords

    return total_strokes

# --- Main Program Execution ---
if __name__ == "__main__":
    try:
        rows_input = int(input("Enter number of rows for the keyboard grid: "))
        cols_input = int(input("Enter number of columns for the keyboard grid: "))

        if rows_input <= 0 or cols_input <= 0:
            print("Rows and columns must be positive integers.")
            exit()

        # Create the keyboard grid by user input
        keyboard_grid = create_grid(rows_input, cols_input)

        # Create the dictionary mapping characters to all their positions
        keyboard_layout_map = create_char_position_map(keyboard_grid)

        word_to_type = input("\nEnter the string to type: ")

        initial_cursor_position = (0, 0) # Cursor starts at (0,0) [cite: 12]
        enter_key_char = '*' # Assumed standard Enter key representation [cite: 18]

        final_strokes_count = calculate_total_strokes(
            word_to_type,
            keyboard_grid,
            keyboard_layout_map,
            rows_input,
            cols_input,
            start_position=initial_cursor_position,
            enter_key_char=enter_key_char
        )

        if final_strokes_count != -1:
            print(f"\nTotal minimal strokes: {final_strokes_count}")
        else:
            print("\nCalculation failed. Please check your input and keyboard layout.")

    except ValueError:
        print("Invalid input. Please enter integers for rows and columns.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

