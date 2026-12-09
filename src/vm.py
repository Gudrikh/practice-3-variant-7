"""Регистры, память данных и цикл выполнения УВМ."""

from .isa import (
    CONSTANT_BITS, GT, LOAD, OFFSET_BITS, READ, REGISTER_BITS, WRITE,
    Instruction,
)
from .machine_code import decode

REGISTER_COUNT = 1 << REGISTER_BITS
MAX_ADDRESS = ((1 << CONSTANT_BITS) - 1) + ((1 << OFFSET_BITS) - 1)


class VirtualMachine:
    """Хранить регистры и память данных отдельно от машинного кода."""

    def __init__(self) -> None:
        self.registers = [0] * REGISTER_COUNT
        self.memory: dict[int, int] = {}

    def execute(self, instruction: Instruction) -> None:
        """Выполнить одну декодированную команду."""
        opcode = instruction.operation.opcode
        if opcode == LOAD:
            reg, value = instruction.operands
            self.registers[reg] = value
        elif opcode == READ:
            base, dest, offset = instruction.operands
            address = self.registers[base] + offset
            self.registers[dest] = self.memory.get(address, 0)
        elif opcode == WRITE:
            offset, src, base = instruction.operands
            address = self.registers[base] + offset
            self.memory[address] = self.registers[src]
        elif opcode == GT:
            dest, ptr, rhs = instruction.operands
            left = self.memory.get(self.registers[ptr], 0)
            self.memory[dest] = int(left > self.registers[rhs])
        else:
            raise ValueError(f"неизвестный код операции {opcode}")

    def run(self, program: bytes) -> None:
        """Декодировать и выполнить команды по порядку."""
        for instruction in decode(program):
            self.execute(instruction)

    def dump(self, start: int, end: int) -> dict[int, int]:
        """Собрать значения всех ячеек диапазона, включая границы."""
        if not 0 <= start <= end <= MAX_ADDRESS:
            raise ValueError(
                f"ожидается диапазон 0 <= начало <= конец <= {MAX_ADDRESS}"
            )
        return {
            address: self.memory.get(address, 0)
            for address in range(start, end + 1)
        }
