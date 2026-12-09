"""Проверка языка ассемблера по контрольным примерам варианта 7."""

from pathlib import Path
from unittest import TestCase

from src.assembler import parse_program

PROGRAMS = Path(__file__).parent / "programs"


class AssemblerTests(TestCase):
    """Проверки полей команд и ошибочных исходных данных."""

    def test_reference_fields(self):
        source = (PROGRAMS / "specification.yaml").read_text(encoding="utf-8")
        fields = [item.format_fields() for item in parse_program(source)]
        self.assertEqual(fields, [
            "A=16, B=81, C=914",
            "A=7, B=19, C=37, D=673",
            "A=0, B=274, C=16, D=10",
            "A=26, B=327, C=29, D=84",
        ])

    def test_invalid_operands(self):
        examples = (
            "- LOAD: {reg: 128, value: 1}",
            "- LOAD: {reg: 2, value: -1}",
            "- LOAD: {reg: 2, value: true}",
            "- LOAD: {reg: 2, value: 524288}",
            "- READ: {base: 1, dest: 2, offset: 32768}",
            "- GT: {dest: 2048, ptr: 0, rhs: 1}",
            "- WRITE: {offset: 0, src: 1}",
            "- WRONG: {reg: 1}",
        )
        for source in examples:
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_program(source)
