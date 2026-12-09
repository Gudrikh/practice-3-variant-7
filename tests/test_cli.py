"""Проверка CLI ассемблера и интерпретатора."""

import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from test_assembler import PROGRAMS


class CliTests(TestCase):
    """Проверки вывода тестового режима и файла дампа."""

    def run_module(self, module, *args):
        return subprocess.run(
            [sys.executable, "-m", module, *args],
            cwd=PROGRAMS.parent.parent,
            check=True,
            capture_output=True,
            encoding="utf-8",
        ).stdout

    def test_reference_output(self):
        with TemporaryDirectory() as directory:
            binary = Path(directory) / "program.bin"
            source = PROGRAMS / "specification.yaml"
            fields = self.run_module(
                "src.assembler", source, binary, "--test-ir",
            )
            data = self.run_module("src.assembler", source, binary, "--test")
            self.assertIn("A=26, B=327, C=29, D=84", fields)
            self.assertIn("0xFA, 0x28, 0x1D, 0x2A", data)
            self.assertIn("Ассемблировано команд: 4", data)
            self.assertEqual(len(binary.read_bytes()), 18)

    def test_json_dump(self):
        with TemporaryDirectory() as directory:
            binary = Path(directory) / "program.bin"
            dump = Path(directory) / "dump.json"
            source = PROGRAMS / "vector_1.yaml"
            self.run_module("src.assembler", source, binary)
            self.run_module("src.interpreter", binary, dump, "200", "205")
            self.assertEqual(json.loads(dump.read_text(encoding="utf-8")), {
                "200": 0, "201": 0, "202": 1, "203": 0, "204": 1, "205": 0,
            })
