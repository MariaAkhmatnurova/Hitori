import pytest
from board import render
from solver import Solver


def solved(grid, **kwargs):
    return sorted(render(grid, s) for s in Solver(grid, **kwargs).solve(None))


@pytest.mark.parametrize("grid, expected", [
    pytest.param([[1, 1, 2]], ["# 1 #", "# 1 2"], id="одно-решение"),
    pytest.param([[1, 1, 2], [2, 3, 1]],
                 ["# 1 #\n2 3 1", "# 1 2\n2 3 #",
                  "# 1 2\n2 3 1", "1 # 2\n2 3 1"], id="четыре-решения"),
    pytest.param([[2, 2], [1, 2]], ["2 #\n1 2"], id="вынужденная-клетка"),
    pytest.param([[1, 2], [3, 4]],
                 ["# 2\n3 4", "1 #\n3 4", "1 2\n# 4", "1 2\n3 #", "1 2\n3 4"],
                 id="все-числа-разные"),
    pytest.param([[5]], ["5"], id="одна-клетка"),
    pytest.param([[1, 1], [1, 1]], [], id="нет-решений"),
])
def test_known_solutions(grid, expected):
    assert solved(grid) == expected


@pytest.mark.parametrize("grid, diagonal, count", [
    ([[3, 1, 2], [2, 2, 3], [1, 3, 2]], False, 5),
    ([[3, 1, 2], [3, 2, 1], [2, 3, 2]], False, 7),
    ([[3, 1, 2], [3, 2, 1], [2, 3, 2]], True, 0),
])
def test_solution_count(grid, diagonal, count):
    assert len(Solver(grid, diagonal=diagonal).solve(None)) == count