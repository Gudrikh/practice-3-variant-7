"""CLI для запуска машинного кода и записи дампа памяти."""

import argparse
import json
from pathlib import Path

from .vm import VirtualMachine


def main() -> None:
    """Выполнить бинарную программу и записать диапазон памяти в JSON."""
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ, вариант 7")
    parser.add_argument("program", type=Path, help="файл машинного кода")
    parser.add_argument("dump", type=Path, help="выходной JSON-файл")
    parser.add_argument("start", type=int, help="первый адрес включительно")
    parser.add_argument("end", type=int, help="последний адрес включительно")
    args = parser.parse_args()
    try:
        machine = VirtualMachine()
        machine.run(args.program.read_bytes())
        dump = machine.dump(args.start, args.end)
        args.dump.parent.mkdir(parents=True, exist_ok=True)
        content = json.dumps(dump, indent=2) + "\n"
        args.dump.write_text(content, encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка интерпретатора: {error}\n")


if __name__ == "__main__":
    main()
