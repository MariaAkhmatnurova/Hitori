import os
import random
import tempfile
from board import BLACK, MAX_SIZE, WHITE
from solver import Solver


def latin_square(n, rng):
    rows, cols, syms = list(range(n)), list(range(n)), list(range(1, n + 1))
    for lst in (rows, cols, syms):
        rng.shuffle(lst)
    return [[syms[(rows[r] + cols[c]) % n] for c in range(n)] for r in range(n)]


def place_blacks(helper, count, rng):
    n = helper.h
    state = [[WHITE] * n for _ in range(n)]
    cells = [(r, c) for r in range(n) for c in range(n)]
    rng.shuffle(cells)
    placed = 0
    for r, c in cells:
        if placed >= count:
            break
        if any(state[nr][nc] == BLACK for nr, nc in helper.neighb[r][c]):
            continue
        state[r][c] = BLACK
        if helper.connectivity_ok(state):
            placed += 1
        else:
            state[r][c] = WHITE
    return state


def build_grid(square, state, rng):
    n = len(square)
    grid = [row[:] for row in square]
    for r in range(n):
        for c in range(n):
            if state[r][c] != BLACK:
                continue
            options = [square[r][cc] for cc in range(n) if state[r][cc] == WHITE]
            options += [square[rr][c] for rr in range(n) if state[rr][c] == WHITE]
            if not options:
                return None
            grid[r][c] = rng.choice(options)
    return grid


def is_unique(grid, solution):
    with tempfile.TemporaryDirectory() as tmp:
        found = Solver(grid).solve(limit=2, checkpoint=os.path.join(tmp, "cp.json"))
    return len(found) == 1 and found[0] == solution


def generate(n, max_tries=500):
    if not 2 <= n <= MAX_SIZE:
        raise ValueError(f"Размер должен быть от 2 до {MAX_SIZE}")
    rng = random.Random()
    for _ in range(max_tries):
        count = rng.randint(1, max(1, int(n * n * 0.35)))
        square = latin_square(n, rng)
        state = place_blacks(Solver(square), count, rng)
        if not any(BLACK in row for row in state):
            continue
        grid = build_grid(square, state, rng)
        if grid is None or not is_unique(grid, state):
            continue
        return grid, state
    raise RuntimeError("Не удалось сгенерировать поле, попробуйте ещё раз")


def grid_to_text(grid):
    return "\n".join(" ".join(map(str, row)) for row in grid)