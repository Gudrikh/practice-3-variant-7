"""Чтение YAML и трансляция команд УВМ."""

import argparse
from pathlib import Path

import yaml

from .isa import OPERATIONS, Field, Instruction
from .machine_code import encode, format_bytes


def parse_operand(field: Field, value: object) -> int:
    """Проверить тип и диапазон поля."""
    if type(value) is not int or not 0 <= value < (1 << field.width):
        limit = (1 << field.width) - 1
        raise ValueError(
            f"поле {field.name} должно быть целым числом 0..{limit}"
        )
    return value


def parse_instruction(entry: object) -> Instruction:
    """Преобразовать один узел YAML в команду УВМ."""
    if not isinstance(entry, dict) or len(entry) != 1:
        raise ValueError("ожидается словарь с одной командой")
    name, arguments = next(iter(entry.items()))
    if name not in OPERATIONS:
        raise ValueError(f"неизвестная команда {name!r}")
    operation = OPERATIONS[name]
    names = tuple(field.name for field in operation.fields)
    if not isinstance(arguments, dict) or arguments.keys() != set(names):
        raise ValueError(f"{name} ожидает поля {', '.join(names)}")
    operands = tuple(
        parse_operand(field, arguments[field.name])
        for field in operation.fields
    )
    return Instruction(operation, operands)


def parse_program(source: str) -> list[Instruction]:
    """Разобрать YAML-список команд, указывая номер ошибочной команды."""
    entries = yaml.safe_load(source)
    if not isinstance(entries, list):
        raise ValueError("программа должна быть YAML-списком команд")
    program = []
    for index, entry in enumerate(entries, start=1):
        try:
            program.append(parse_instruction(entry))
        except ValueError as error:
            raise ValueError(f"команда {index}: {error}") from error
    return program


def main() -> None:
    """Запустить CLI ассемблера."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 7")
    parser.add_argument("source", type=Path, help="исходная программа YAML")
    parser.add_argument("output", type=Path, help="путь к выходному файлу")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--test", action="store_true", help="напечатать байты каждой команды",
    )
    mode.add_argument(
        "--test-ir", action="store_true", help="напечатать поля каждой команды",
    )
    args = parser.parse_args()
    try:
        program = parse_program(args.source.read_text(encoding="utf-8"))
        encoded = [encode(instruction) for instruction in program]
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(b"".join(encoded))
    except (OSError, ValueError, yaml.YAMLError) as error:
        parser.exit(1, f"Ошибка ассемблера: {error}\n")
    if args.test_ir:
        for instruction in program:
            print(instruction.format_fields())
    if args.test:
        for data in encoded:
            print(format_bytes(data))
    print(f"Ассемблировано команд: {len(program)}")


if __name__ == "__main__":
    main()
