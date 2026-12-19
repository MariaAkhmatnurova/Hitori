import argparse
import sys
import os
from board import parse, render
from solver import Solver
from generator import generate, grid_to_text


def same_file(a, b):
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def read_interactive():
    print("Введите поле (числа через пробел). Пустая строка - конец ввода:")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip():
            lines.append(line)
        elif lines:
            break
    return "\n".join(lines)


def process(text, args, out):
    if args.resume:
        solver = Solver.from_checkpoint(args.checkpoint)
        grid = solver.grid
    else:
        grid = parse(text)
        solver = Solver(grid, args.diagonal)
    limit = None if args.all else args.max_solutions
    solutions = solver.solve(limit, checkpoint=args.checkpoint, resume=args.resume)
    if not solutions:
        print("Решений нет", file=out)
        return 2
    print(f"Найдено решений: {len(solutions)}", file=out)
    print(file=out)
    for i, sol in enumerate(solutions, 1):
        print(f"Решение {i}:\n{render(grid, sol)}\n", file=out)
    return 0


def run_generate(args):
    try:
        grid, state = generate(args.generate)
    except (ValueError, RuntimeError) as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return 1

    out = sys.stdout
    if args.output:
        try:
            out = open(args.output, "w", encoding="utf-8")
        except OSError as e:
            print(f"Ошибка: {e}", file=sys.stderr)
            return 1
    try:
        print("Задача:", file=out)
        print(grid_to_text(grid), file=out)
        print(file=out)
        print("Решение:", file=out)
        print(render(grid, state), file=out)
    finally:
        if out is not sys.stdout:
            out.close()
    return 0


def build_parser():
    p = argparse.ArgumentParser(
        prog="python -m hitori",
        description="Решатель Hitori. Без файлов читает stdin "
                    "Код возврата: 0 - решения есть, 1 - ошибка, 2 - решений нет")
    p.add_argument("files", nargs="*", help="файлы с полями (пакетный режим)")
    g = p.add_mutually_exclusive_group()
    g.add_argument("-n", "--max-solutions", type=int, default=1,
                   help="сколько решений искать (по умолчанию 1)")
    g.add_argument("-a", "--all", action="store_true",
                   help="найти все решения")
    p.add_argument("--diagonal", action="store_true",
                   help="доп. правило: диагональные соседи (белые) различны")
    p.add_argument("-o", "--output", help="записать результат в файл")
    p.add_argument("--resume", action="store_true",
                   help="продолжить поиск из сохранения")
    p.add_argument("--checkpoint", default="checkpoint.json",
                   help="файл сохранения (по умолчанию checkpoint.json)")
    p.add_argument("-g", "--generate", type=int, metavar="N",
                   help="сгенерировать поле N x N и вывести задачу с решением")
    p.add_argument("--debug", action="store_true",
                   help="отладочный режим: показывать Traceback при сбоях")
    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.generate is not None:
        if args.files or args.resume or args.diagonal or args.all or args.max_solutions != 1:
            parser.error("--generate нельзя сочетать с файлами, --resume, --diagonal, -n и -a")
        try:
            return run_generate(args)
        except KeyboardInterrupt:
            print("Прервано пользователем", file=sys.stderr)
            return 130
        except Exception as e:
            if args.debug:
                raise
            print(f"Внутренняя ошибка: {e}. Запустите с --debug для подробностей", file=sys.stderr)
            return 1

    if args.resume and args.files:
        parser.error("--resume не требует входных файлов")
    if args.max_solutions < 1:
        parser.error("-n должно быть >= 1")
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 10000))

    if args.output:
        for src in args.files:
            if same_file(src, args.output):
                print(f"Ошибка: выходной файл {args.output} совпадает "
                      f"с входным {src}", file=sys.stderr)
                return 1

    out = sys.stdout
    if args.output:
        try:
            out = open(args.output, "w", encoding="utf-8")
        except OSError as e:
            print(f"Ошибка: {e}", file=sys.stderr)
            return 1
    failed = nosol = False
    sources = [None] if args.resume else (args.files or [None])
    try:
        for src in sources:
            try:
                if args.resume:
                    text = ""
                elif src is None:
                    text = read_interactive()
                else:
                    with open(src, encoding="utf-8") as f:
                        text = f.read()
                if len(sources) > 1:
                    print(f"== {src} ==", file=out)
                if process(text, args, out) == 2:
                    nosol = True
            except (OSError, ValueError) as e:
                print(f"Ошибка ({src or 'stdin'}): {e}", file=sys.stderr)
                failed = True
            except Exception as e:
                if args.debug:
                    raise
                print(f"Внутренняя ошибка ({src or 'stdin'}): {e}. "
                      f"Запустите с --debug для подробностей.",
                      file=sys.stderr)
                failed = True
    except KeyboardInterrupt:
        print("Прервано пользователем", file=sys.stderr)
        return 130
    finally:
        if out is not sys.stdout:
            out.close()
    return 1 if failed else (2 if nosol else 0)


if __name__ == "__main__":
    sys.exit(main())