import random


def generate_random_grid(cols, rows, wall_density=0.22):
    grid = [[0 for _ in range(cols)] for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if random.random() < wall_density:
                grid[r][c] = 1
    return grid


def is_solvable_from_here(grid, cols, rows, start_pos):
    """Checks if 100% of the grid can be painted starting from start_pos."""
    empty_tiles_count = sum(row.count(0) for row in grid)
    sx, sy = start_pos

    visited_stop_points = set([(sx, sy)])
    queue = [(sx, sy)]
    all_painted_tiles = set([(sx, sy)])

    while queue:
        cx, cy = queue.pop(0)
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            tx, ty = cx, cy
            # Slide logic
            while 0 <= tx + dx < cols and 0 <= ty + dy < rows and grid[ty + dy][tx + dx] == 0:
                tx += dx
                ty += dy
                all_painted_tiles.add((tx, ty))

            if (tx, ty) not in visited_stop_points:
                visited_stop_points.add((tx, ty))
                queue.append((tx, ty))

    return len(all_painted_tiles) == empty_tiles_count


def get_valid_level(cols, rows):
    """Guarantees the level is solvable from ANY empty tile."""
    while True:
        grid = generate_random_grid(cols, rows)
        empty_spots = [(c, r) for r in range(rows) for c in range(cols) if grid[r][c] == 0]

        if not empty_spots: continue

        # Check every single empty spot
        all_possible = True
        for spot in empty_spots:
            if not is_solvable_from_here(grid, cols, rows, spot):
                all_possible = False
                break  # Failed from this spot, try a new grid

        if all_possible:
            # Pick a random one of these valid spots to start the player
            return grid, random.choice(empty_spots)