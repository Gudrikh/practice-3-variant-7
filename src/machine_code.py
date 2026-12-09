"""Преобразование между командами УВМ и машинным кодом."""

from collections.abc import Iterator

from .isa import OPCODE_BITS, OPERATIONS_BY_CODE, Instruction

BYTE_ORDER = "little"


def encode(instruction: Instruction) -> bytes:
    """Упаковать поля команды в порядке от младших битов к старшим."""
    word = instruction.operation.opcode
    shift = OPCODE_BITS
    for field, value in zip(instruction.operation.fields, instruction.operands):
        word |= value << shift
        shift += field.width
    return word.to_bytes(instruction.operation.size, BYTE_ORDER)


def format_bytes(data: bytes) -> str:
    """Вывести байты в шестнадцатеричном формате методички."""
    return ", ".join(f"0x{byte:02X}" for byte in data)


def decode(program: bytes) -> Iterator[Instruction]:
    """Читать команды переменной длины из памяти программы."""
    position = 0
    while position < len(program):
        opcode = program[position] & ((1 << OPCODE_BITS) - 1)
        operation = OPERATIONS_BY_CODE.get(opcode)
        if operation is None:
            raise ValueError(f"неизвестный код {opcode} по адресу {position}")
        end = position + operation.size
        if end > len(program):
            raise ValueError(f"неполная команда по адресу {position}")
        word = int.from_bytes(program[position:end], BYTE_ORDER)
        position = end
        operands = []
        shift = OPCODE_BITS
        for field in operation.fields:
            operands.append((word >> shift) & ((1 << field.width) - 1))
            shift += field.width
        yield Instruction(operation, tuple(operands))
