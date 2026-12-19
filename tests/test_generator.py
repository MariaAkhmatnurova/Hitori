import random
import pytest
import generator
from board import BLACK, MAX_SIZE
from generator import build_grid, generate, grid_to_text, latin_square, place_blacks
from solver import Solver

RealRandom = random.Random


@pytest.fixture
def seeded(monkeypatch):
    def use(seed):
        monkeypatch.setattr(generator.random, "Random", lambda: RealRandom(seed))
    return use


def count_black(state):
    return sum(row.count(BLACK) for row in state)


@pytest.mark.parametrize("n", [2, 5, 8])
def test_latin_square(n):
    sq = latin_square(n, RealRandom(1))
    expected = set(range(1, n + 1))
    assert all(set(row) == expected for row in sq)
    assert all({sq[r][c] for r in range(n)} == expected for c in range(n))
    assert sq == latin_square(n, RealRandom(1))


@pytest.mark.parametrize("seed", range(5))
def test_place_blacks_respects_rules(seed):
    sq = latin_square(6, RealRandom(seed))
    helper = Solver(sq)
    state = place_blacks(helper, 9, RealRandom(seed))
    assert 0 < count_black(state) <= 9
    for r in range(6):
        for c in range(6):
            if state[r][c] == BLACK:
                assert all(state[nr][nc] != BLACK for nr, nc in helper.neighb[r][c])
    assert helper.connectivity_ok(state)


def test_place_blacks_count_limits():
    sq = latin_square(6, RealRandom(0))
    assert count_black(place_blacks(Solver(sq), 3, RealRandom(0))) == 3
    assert count_black(place_blacks(Solver(sq), 0, RealRandom(0))) == 0


def test_build_grid_returns_none_without_white_cells():
    assert build_grid([[1]], [[BLACK]], RealRandom(0)) is None


@pytest.mark.parametrize("n", [2, 4, 6, 8])
@pytest.mark.parametrize("seed", [0, 1])
def test_generate_gives_unique_puzzle_with_known_solution(n, seed, seeded, tmp_path):
    seeded(seed)
    grid, state = generate(n)
    assert len(grid) == n and all(len(row) == n for row in grid)
    assert 1 <= count_black(state) <= max(1, int(n * n * 0.35))
    found = Solver(grid).solve(limit=None, checkpoint=str(tmp_path / "cp.json"))
    assert found == [state]


@pytest.mark.parametrize("n", [0, 1, MAX_SIZE + 1])
def test_generate_rejects_bad_size(n):
    with pytest.raises(ValueError):
        generate(n)


def test_generate_retries_until_unique(monkeypatch, seeded):
    seeded(0)
    answers = iter([False, False, True])
    monkeypatch.setattr(generator, "is_unique", lambda g, s: next(answers))
    assert generate(5) is not None


def test_generate_raises_when_attempts_run_out(monkeypatch):
    monkeypatch.setattr(generator, "is_unique", lambda g, s: False)
    with pytest.raises(RuntimeError):
        generate(4, max_tries=5)
    with pytest.raises(RuntimeError):
        generate(4, max_tries=0)


def test_grid_to_text():
    assert grid_to_text([[1, 2], [3, 4]]) == "1 2\n3 4"