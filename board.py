UNK, BLACK, WHITE = 0, 1, 2
MAX_SIZE = 30


def parse(text):
    rows = []
    for n, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        parts = line.split() if (" " in line or "\t" in line) else list(line)
        try:
            row = [int(p) for p in parts]
        except ValueError:
            raise ValueError(f"Строка {n}: ожидались целые числа, получено {line}")
        if any(v < 1 for v in row):
            raise ValueError(f"Строка {n}: числа должны быть положительными")
        rows.append(row)
    if not rows:
        raise ValueError("Пустое поле")
    width = len(rows[0])
    for i, row in enumerate(rows, 1):
        if len(row) != width:
            raise ValueError(
                f"Поле не прямоугольное: в {i}-й строке {len(row)} чисел, ожидалось {width}")
    if len(rows) > MAX_SIZE or width > MAX_SIZE:
        raise ValueError(f"Слишком большое поле (максимум {MAX_SIZE}x{MAX_SIZE})")
    return rows


def render(grid, state, mark="#"):
    lines = []
    for r, row in enumerate(grid):
        cells = []
        for c, v in enumerate(row):
            cells.append(mark if state[r][c] == BLACK else str(v))
        lines.append(" ".join(cells))
    return "\n".join(lines)
