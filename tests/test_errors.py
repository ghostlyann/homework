"""Тесты синтаксических и семантических ошибок."""

import unittest

from cfg2xml import ConfigError, convert

SYNTAX = "Синтаксическая ошибка"
SEMANTIC = "Семантическая ошибка"


class SyntaxErrorTests(unittest.TestCase):
    """Некорректный синтаксис приводит к ConfigError с позицией."""

    def check(self, text, line, column):
        """Проверяет, что ошибка указывает на строку и столбец."""
        with self.assertRaises(ConfigError) as ctx:
            convert(text)
        message = str(ctx.exception)
        self.assertIn(SYNTAX, message)
        self.assertIn(f"строка {line}, столбец {column}", message)

    def test_declaration_without_value(self):
        """var без значения."""
        self.check("var x", 1, 6)

    def test_declaration_without_name(self):
        """Имя начинается с цифры."""
        self.check("var 1x 5", 1, 5)

    def test_unclosed_array(self):
        """Массив без закрывающей скобки."""
        self.check("#( 1 2", 1, 7)

    def test_bad_token_in_array(self):
        """Недопустимый символ внутри массива."""
        self.check("#( 1 @ )", 1, 6)

    def test_unclosed_string(self):
        """Строка без закрывающих скобок."""
        self.check("[[не закрыта", 1, 1)

    def test_unclosed_comment(self):
        """Комментарий без =end."""
        self.check("=begin текст\nvar x 1", 1, 1)

    def test_bare_name(self):
        """Имя без var не является значением."""
        self.check("abc", 1, 1)

    def test_error_on_second_line(self):
        """Номер строки считается корректно."""
        self.check("var a 1\nvar b", 2, 6)

    def test_garbage_after_value(self):
        """Лишние символы после значения."""
        self.check("var x 1 @", 1, 9)

    def test_unclosed_reference(self):
        """Ссылка без закрывающей черты."""
        self.check("var a 1\n|a", 2, 1)


class SemanticErrorTests(unittest.TestCase):
    """Обращение к необъявленной константе."""

    def test_undefined_reference(self):
        """Ссылка на неизвестное имя."""
        with self.assertRaises(ConfigError) as ctx:
            convert("|nope|")
        self.assertIn(SEMANTIC, str(ctx.exception))
        self.assertIn("nope", str(ctx.exception))

    def test_use_before_declaration(self):
        """Константа используется до объявления."""
        with self.assertRaises(ConfigError):
            convert("|a|\nvar a 1")

    def test_self_reference(self):
        """Константа не может ссылаться на саму себя."""
        with self.assertRaises(ConfigError):
            convert("var a |a|")


if __name__ == "__main__":
    unittest.main()
