from collections import deque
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
                    elif not self.conf[r][c]:
                        s[r][c] = WHITE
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

    def is_valid(self, s):
        for r in range(self.h):
            for c in range(self.w):
                st = s[r][c]
                if st == UNK:
                    return False
                if st == BLACK:
                    if not self.conf[r][c]:
                        return False
                    if any(s[rr][cc] == BLACK for rr, cc in self.neighb[r][c]):
                        return False
                elif any(s[rr][cc] == WHITE for rr, cc in self.conf[r][c]):
                    return False
        return self.connectivity_ok(s)

    def search(self, s, limit, out):
        if not self.propagate(s) or not self.connectivity_ok(s):
            return
        cell = next(((r, c) for r in range(self.h) for c in range(self.w)
                     if s[r][c] == UNK), None)
        if cell is None:
            if self.is_valid(s):
                out.append([row[:] for row in s])
            return
        r, c = cell
        for value in (BLACK, WHITE):
            if limit is not None and len(out) >= limit:
                return
            nxt = [row[:] for row in s]
            nxt[r][c] = value
            self.search(nxt, limit, out)

    def solve(self, limit=1):
        out = []
        try:
            self.search([[UNK] * self.w for _ in range(self.h)], limit, out)
        except RecursionError:
            raise ValueError("Слишком глубокий перебор: поле слишком сложное")
        return out