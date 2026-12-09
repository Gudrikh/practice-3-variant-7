"""Кодирование команд УВМ в машинный код."""

from .isa import OPCODE_BITS, Instruction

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
