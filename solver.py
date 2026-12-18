import json
from collections import deque
import os
from board import BLACK, UNK, WHITE

ORTHO = ((1, 0), (-1, 0), (0, 1), (0, -1))
DIAG = ((1, 1), (1, -1), (-1, 1), (-1, -1))


class Solver:
    def __init__(self, grid, diagonal=False):
        self.grid = grid
        self.h, self.w = len(grid), len(grid[0])
        self.diagonal = diagonal
        self.neighb = [[self.around(r, c, ORTHO) for c in range(self.w)]
                       for r in range(self.h)]
        self.conf = [[self.conflicts(r, c) for c in range(self.w)]
                     for r in range(self.h)]

    def around(self, r, c, dirs):
        return [(r + dr, c + dc) for dr, dc in dirs
                if 0 <= r + dr < self.h and 0 <= c + dc < self.w]

    def conflicts(self, r, c):
        v = self.grid[r][c]
        cells = [(r, cc) for cc in range(self.w)
                 if cc != c and self.grid[r][cc] == v]
        cells += [(rr, c) for rr in range(self.h)
                  if rr != r and self.grid[rr][c] == v]
        if self.diagonal:
            cells += [(rr, cc) for rr, cc in self.around(r, c, DIAG)
                      if self.grid[rr][cc] == v]
        return cells

    def propagate(self, s):
        changed = True
        while changed:
            changed = False
            for r in range(self.h):
                for c in range(self.w):
                    st = s[r][c]
                    if st == WHITE:
                        for rr, cc in self.conf[r][c]:
                            if s[rr][cc] == WHITE:
                                return False
                            if s[rr][cc] == UNK:
                                s[rr][cc] = BLACK
                                changed = True
                    elif st == BLACK:
                        for rr, cc in self.neighb[r][c]:
                            if s[rr][cc] == BLACK:
                                return False
                            if s[rr][cc] == UNK:
                                s[rr][cc] = WHITE
                                changed = True
        return True

    def connectivity_ok(self, s):
        seen = set()
        forced = total = 0
        for r in range(self.h):
            for c in range(self.w):
                if s[r][c] == BLACK or (r, c) in seen:
                    continue
                size, has_white = 0, False
                seen.add((r, c))
                queue = deque([(r, c)])
                while queue:
                    cr, cc = queue.popleft()
                    size += 1
                    has_white = has_white or s[cr][cc] == WHITE
                    for n in self.neighb[cr][cc]:
                        if n not in seen and s[n[0]][n[1]] != BLACK:
                            seen.add(n)
                            queue.append(n)
                total += size
                if has_white or size >= 2:
                    forced += 1
        return total > 0 and forced <= 1

    @classmethod
    def from_checkpoint(cls, filename):
        try:
            with open(filename, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            raise ValueError(f"Не удалось загрузить сохранение: {e}")

        solver = cls(data["grid"], data["diagonal"])
        solver.stack = data["stack"]
        solver.solutions = data["solutions"]
        return solver

    def save_checkpoint(self, filename):
        data = {
            "grid": self.grid,
            "diagonal": self.diagonal,
            "stack": self.stack,
            "solutions": self.solutions
        }

        temp = filename + ".tmp"
        with open(temp, "w", encoding="utf-8") as f:
            json.dump(data, f)
        os.replace(temp, filename)


    def solve(self, limit=1, checkpoint="checkpoint.json", resume=False):
        if resume:
            if not hasattr(self, "stack"):
                raise ValueError("Состояние поиска не загружено")
        else:
            self.stack = [[[UNK] * self.w for _ in range(self.h)]]
            self.solutions = []

        self.save_checkpoint(checkpoint)
        while self.stack:
            if limit is not None and len(self.solutions) >= limit:
                break

            s = [row[:] for row in self.stack[-1]]
            new_stack = self.stack[:-1]
            new_solutions = self.solutions[:]
            if self.propagate(s) and self.connectivity_ok(s):
                cell = next(((r, c) for r in range(self.h) for c in range(self.w)
                     if s[r][c] == UNK), None)
                if cell is None:
                    new_solutions.append([row[:] for row in s])
                else:
                    r, c = cell
                    for value in (WHITE, BLACK):
                        nxt = [row[:] for row in s]
                        nxt[r][c] = value
                        new_stack.append(nxt)

            self.stack, self.solutions = new_stack, new_solutions
            self.save_checkpoint(checkpoint)

        if not self.stack or (limit is not None and len(self.solutions) >= limit):
            if os.path.exists(checkpoint):
                os.remove(checkpoint)

        return self.solutions