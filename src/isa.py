"""Форматы команд УВМ варианта 7."""

from dataclasses import dataclass

OPCODE_BITS = 5
REGISTER_BITS = 7
CONSTANT_BITS = 19
OFFSET_BITS = 15
DIRECT_ADDRESS_BITS = 11

LOAD, READ, WRITE, GT = 16, 7, 0, 26


@dataclass(frozen=True)
class Field:
    """Имя операнда в YAML и ширина соответствующего поля."""

    name: str
    width: int


@dataclass(frozen=True)
class Operation:
    """Код операции, размер команды в байтах и поля B, C, D."""

    opcode: int
    size: int
    fields: tuple[Field, ...]


OPERATIONS = {
    "LOAD": Operation(LOAD, 4, (
        Field("reg", REGISTER_BITS), Field("value", CONSTANT_BITS),
    )),
    "READ": Operation(READ, 5, (
        Field("base", REGISTER_BITS), Field("dest", REGISTER_BITS),
        Field("offset", OFFSET_BITS),
    )),
    "WRITE": Operation(WRITE, 5, (
        Field("offset", OFFSET_BITS), Field("src", REGISTER_BITS),
        Field("base", REGISTER_BITS),
    )),
    "GT": Operation(GT, 4, (
        Field("dest", DIRECT_ADDRESS_BITS), Field("ptr", REGISTER_BITS),
        Field("rhs", REGISTER_BITS),
    )),
}
OPERATIONS_BY_CODE = {item.opcode: item for item in OPERATIONS.values()}


@dataclass(frozen=True)
class Instruction:
    """Внутреннее представление команды."""

    operation: Operation
    operands: tuple[int, ...]

    def format_fields(self) -> str:
        """Вернуть поля A–D в формате контрольных примеров."""
        values = (self.operation.opcode, *self.operands)
        return ", ".join(
            f"{name}={value}" for name, value in zip("ABCD", values)
        )
