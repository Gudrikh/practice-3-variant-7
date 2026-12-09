"""Интеграционные проверки программ УВМ."""

from unittest import TestCase

from src.assembler import parse_program
from src.machine_code import encode
from src.vm import MAX_ADDRESS, VirtualMachine
from test_assembler import PROGRAMS


def run_example(filename: str) -> VirtualMachine:
    """Ассемблировать и выполнить тестовую программу на чистой машине."""
    source = (PROGRAMS / filename).read_text(encoding="utf-8")
    binary = b"".join(encode(item) for item in parse_program(source))
    machine = VirtualMachine()
    machine.run(binary)
    return machine


class VirtualMachineTests(TestCase):
    """Проверки памяти и выполнения машинных команд."""

    def test_copy(self):
        machine = run_example("copy.yaml")
        self.assertEqual(list(machine.dump(100, 103).values()), [12, 0, 99, 5])
        self.assertEqual(list(machine.dump(200, 203).values()), [12, 0, 99, 5])

    def test_memory_range(self):
        machine = VirtualMachine()
        edge = machine.dump(MAX_ADDRESS, MAX_ADDRESS)
        self.assertEqual(edge, {MAX_ADDRESS: 0})
        for start, end in ((-1, 0), (2, 1), (0, MAX_ADDRESS + 1)):
            with self.subTest(start=start, end=end), self.assertRaises(
                ValueError
            ):
                machine.dump(start, end)

    def test_invalid_machine_code(self):
        for program in (b"\x1f", b"\x10\x00"):
            with self.subTest(program=program), self.assertRaises(ValueError):
                VirtualMachine().run(program)

    def test_greater_than(self):
        machine = run_example("compare.yaml")
        self.assertEqual(machine.dump(100, 100), {100: 90})
        self.assertEqual(machine.dump(300, 302), {300: 1, 301: 0, 302: 0})
