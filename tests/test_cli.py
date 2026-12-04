"""Сквозные тесты командной строки."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from cfg2xml import convert
from cfg2xml.cli import EXIT_ERROR, EXIT_OK, main
from helpers import doc


class CliTests(unittest.TestCase):
    """Запуск main() с реальными файлами во временной папке."""

    def setUp(self):
        """Создаёт временную папку."""
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def invoke(self, text):
        """Запускает CLI на тексте; возвращает (код, вывод, stderr)."""
        source = self.dir / "in.cfg"
        target = self.dir / "out.xml"
        source.write_text(text, encoding="utf-8")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = main(["-i", str(source), "-o", str(target)])
        out = target.read_text(encoding="utf-8") if target.exists() \
            else None
        return code, out, err.getvalue()

    def test_success(self):
        """Успех: код 0, XML в файле, stderr пуст."""
        code, out, err = self.invoke("var n 1\n|n|")
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(err, "")
        self.assertEqual(
            out,
            doc('<constant name="n">', "  <number>1</number>",
                "</constant>", "<number>1</number>"),
        )

    def test_syntax_error(self):
        """Ошибка синтаксиса: код 1, сообщение, файла нет."""
        code, out, err = self.invoke("var x")
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("Синтаксическая ошибка", err)
        self.assertIsNone(out)

    def test_creates_output_folder(self):
        """Недостающие папки выходного пути создаются."""
        source = self.dir / "in.cfg"
        source.write_text("1", encoding="utf-8")
        target = self.dir / "new" / "deep" / "out.xml"
        code = main(["-i", str(source), "-o", str(target)])
        self.assertEqual(code, EXIT_OK)
        self.assertTrue(target.exists())

    def test_missing_input_file(self):
        """Нет входного файла: код 1 и сообщение."""
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = main(["-i", str(self.dir / "no.cfg"),
                         "-o", str(self.dir / "o.xml")])
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("Ошибка ввода-вывода", err.getvalue())

    def test_missing_arguments(self):
        """Без ключей argparse завершает работу с кодом 2."""
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as ctx:
                main([])
        self.assertEqual(ctx.exception.code, 2)


class ExamplesTests(unittest.TestCase):
    """Примеры из папки examples дают ожидаемый XML."""

    def test_examples(self):
        """examples/*.cfg транслируются в examples/*.xml."""
        folder = Path(__file__).resolve().parent.parent / "examples"
        for source in sorted(folder.glob("*.cfg")):
            with self.subTest(example=source.name):
                expected = source.with_suffix(".xml")
                self.assertEqual(
                    convert(source.read_text(encoding="utf-8")),
                    expected.read_text(encoding="utf-8"),
                )


if __name__ == "__main__":
    unittest.main()
