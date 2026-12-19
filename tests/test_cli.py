import io
import sys
import pytest
import hitori

SOLVABLE = "3 1 2\n2 2 3\n1 3 2"
NO_SOLUTION = "1 1\n1 1"
DIAGONAL = "3 1 2\n3 2 1\n2 3 2"


def make_file(tmp_path, text, name="field.txt"):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return str(path)


def run(capsys, *argv):
    try:
        code = hitori.main(list(argv))
    except SystemExit as e:
        code = e.code
    out, err = capsys.readouterr()
    return code, out, err


@pytest.mark.parametrize("args, found", [([], 1), (["-n", "2"], 2), (["-a"], 5)])
def test_solution_count(tmp_path, capsys, args, found):
    code, out, _ = run(capsys, make_file(tmp_path, SOLVABLE), *args)
    assert code == 0
    assert f"Найдено решений: {found}" in out


def test_no_solution(tmp_path, capsys):
    code, out, _ = run(capsys, make_file(tmp_path,NO_SOLUTION))
    assert code == 2 and "Решений нет" in out


def test_diagonal_flag(tmp_path, capsys):
    path = make_file(tmp_path, DIAGONAL)
    assert run(capsys, path, "-a")[0] == 0
    assert run(capsys, path, "--diagonal")[0] == 2


@pytest.mark.parametrize("content", ["", "1 2\n3", "1 x\n2 3"])
def test_bad_field(tmp_path, capsys, content):
    code, _, err = run(capsys, make_file(tmp_path, content))
    assert code == 1 and "Ошибка" in err


def test_bad_arguments(tmp_path, capsys):
    assert run(capsys, make_file(tmp_path, SOLVABLE), "-n", "0")[0] == 2


def test_batch_with_output_file(tmp_path, capsys):
    target = tmp_path / "result.txt"
    code, out, _ = run(capsys,
                       make_file(tmp_path, SOLVABLE, "a.txt"),
                       make_file(tmp_path, NO_SOLUTION, "b.txt"),
                       "-o", str(target))
    assert code == 2
    assert out == ""
    text = target.read_text(encoding="utf-8")
    assert "Решение 1" in text and "Решений нет" in text


def test_reads_stdin(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO("\n1 2\n2 1\n\n"))
    code, out, _ = run(capsys)
    assert code == 0 and "Решение 1" in out


def split_generated(text):
    task = text.split("Задача:\n")[1].split("\n\nРешение:")[0]
    solution = text.split("Решение:\n")[1].strip()
    return task, solution


def test_generate_prints_task_and_solution(capsys):
    code, out, _ = run(capsys, "-g", "4")
    task, solution = split_generated(out)
    assert code == 0
    assert len(task.splitlines()) == 4 and len(solution.splitlines()) == 4
    assert "#" in solution and "#" not in task


def test_generate_writes_to_output_file(tmp_path, capsys):
    target = tmp_path / "gen.txt"
    code, out, _ = run(capsys, "-g", "4", "-o", str(target))
    assert code == 0 and out == ""
    text = target.read_text(encoding="utf-8")
    assert "Задача:" in text and "Решение:" in text


@pytest.mark.parametrize("extra", [["field.txt"], ["--resume"], ["--diagonal"],
                                   ["-a"], ["-n", "2"]])
def test_generate_conflicts_with_other_options(capsys, extra):
    code, _, err = run(capsys, "-g", "4", *extra)
    assert code == 2 and "--generate" in err


@pytest.mark.parametrize("size", ["1", "0", "99"])
def test_generate_bad_size(capsys, size):
    code, _, err = run(capsys, "-g", size)
    assert code == 1 and "Ошибка" in err