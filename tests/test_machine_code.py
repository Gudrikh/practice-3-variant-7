"""Проверка машинного кода по четырём примерам методички."""

from unittest import TestCase

from src.assembler import parse_program
from src.machine_code import encode
from test_assembler import PROGRAMS

REFERENCE_BYTES = (
    bytes.fromhex("30 2A 39 00"),
    bytes.fromhex("67 52 0A 15 00"),
    bytes.fromhex("40 22 00 51 00"),
    bytes.fromhex("FA 28 1D 2A"),
)


class MachineCodeTests(TestCase):
    """Точное сравнение байтов каждой инструкции."""

    def test_reference_bytes(self):
        source = (PROGRAMS / "specification.yaml").read_text(encoding="utf-8")
        self.assertEqual(
            tuple(encode(item) for item in parse_program(source)),
            REFERENCE_BYTES,
        )
