"""Тесты успешной трансляции всех конструкций языка."""

import unittest

from cfg2xml import convert
from helpers import doc


class NumberTests(unittest.TestCase):
    """Числа: целые, дробные, с порядком, со знаком."""

    def test_numbers(self):
        """Каждая форма записи числа сохраняется как есть."""
        for text in ["0", "42", "-7", "3.14", "-2.5", "3.", ".5",
                     "-.5", "1e3", "2.5E-3", "-4e+2", ".5e1"]:
            with self.subTest(number=text):
                self.assertEqual(
                    convert(text), doc(f"<number>{text}</number>")
                )


class StringTests(unittest.TestCase):
    """Строки в двойных квадратных скобках."""

    def test_simple_string(self):
        """Обычная строка."""
        self.assertEqual(
            convert("[[Привет мир]]"), doc("<string>Привет мир</string>")
        )

    def test_empty_string(self):
        """Пустая строка."""
        self.assertEqual(convert("[[]]"), doc("<string />"))

    def test_xml_escaping(self):
        """Спецсимволы XML экранируются."""
        self.assertEqual(
            convert("[[a<b&c>d]]"),
            doc("<string>a&lt;b&amp;c&gt;d</string>"),
        )

    def test_single_bracket_inside(self):
        """Одиночная скобка внутри строки допустима."""
        self.assertEqual(
            convert("[[a]b]]"), doc("<string>a]b</string>")
        )

    def test_comment_marker_inside_string(self):
        """Маркеры комментария внутри строки остаются текстом."""
        self.assertEqual(
            convert("[[=begin x =end]]"),
            doc("<string>=begin x =end</string>"),
        )


class ArrayTests(unittest.TestCase):
    """Массивы, включая пустые и вложенные."""

    def test_empty_array(self):
        """Пустой массив."""
        self.assertEqual(convert("#( )"), doc("<array />"))

    def test_flat_array(self):
        """Массив из чисел и строки."""
        self.assertEqual(
            convert("#( 1 2.5 [[s]] )"),
            doc("<array>", "  <number>1</number>",
                "  <number>2.5</number>", "  <string>s</string>",
                "</array>"),
        )

    def test_nested_array(self):
        """Вложенные массивы."""
        self.assertEqual(
            convert("#( #( 1 ) #( ) )"),
            doc("<array>", "  <array>", "    <number>1</number>",
                "  </array>", "  <array />", "</array>"),
        )

    def test_multiline_array(self):
        """Элементы могут быть на разных строках."""
        self.assertEqual(
            convert("#(\n 1\n 2\n)"),
            doc("<array>", "  <number>1</number>",
                "  <number>2</number>", "</array>"),
        )


class CommentTests(unittest.TestCase):
    """Многострочные комментарии =begin ... =end."""

    def test_comment_only(self):
        """Файл из одного комментария даёт пустой <config />."""
        self.assertEqual(convert("=begin\nтекст\n=end\n"), doc())

    def test_comment_between_statements(self):
        """Комментарий между операторами игнорируется."""
        self.assertEqual(
            convert("1\n=begin\nx\ny\n=end\n2"),
            doc("<number>1</number>", "<number>2</number>"),
        )

    def test_comment_inside_array(self):
        """Комментарий внутри массива игнорируется."""
        self.assertEqual(
            convert("#( 1 =begin пропуск =end 2 )"),
            doc("<array>", "  <number>1</number>",
                "  <number>2</number>", "</array>"),
        )


class ConstantTests(unittest.TestCase):
    """Объявление и вычисление констант."""

    def test_declaration(self):
        """Объявление выводится как <constant name=...>."""
        self.assertEqual(
            convert("var port 8080"),
            doc('<constant name="port">', "  <number>8080</number>",
                "</constant>"),
        )

    def test_reference_top_level(self):
        """Ссылка на верхнем уровне заменяется значением."""
        self.assertEqual(
            convert("var a 5\n|a|"),
            doc('<constant name="a">', "  <number>5</number>",
                "</constant>", "<number>5</number>"),
        )

    def test_reference_in_array(self):
        """Ссылка внутри массива заменяется значением."""
        self.assertEqual(
            convert("var s [[x]]\n#( |s| 1 )"),
            doc('<constant name="s">', "  <string>x</string>",
                "</constant>", "<array>", "  <string>x</string>",
                "  <number>1</number>", "</array>"),
        )

    def test_reference_in_declaration(self):
        """Константу можно определить через другую константу."""
        self.assertEqual(
            convert("var a 1\nvar b #( |a| |a| )"),
            doc('<constant name="a">', "  <number>1</number>",
                "</constant>", '<constant name="b">', "  <array>",
                "    <number>1</number>", "    <number>1</number>",
                "  </array>", "</constant>"),
        )

    def test_redeclaration(self):
        """Повторное объявление переопределяет значение."""
        out = convert("var a 1\nvar a 2\n|a|")
        self.assertTrue(out.rstrip().endswith(
            "<number>2</number>\n</config>"))

    def test_names(self):
        """Допустимые имена: буквы, цифры, подчёркивание."""
        for name in ["a", "_x", "Abc_9", "var1", "variable"]:
            with self.subTest(name=name):
                out = convert(f"var {name} 1\n|{name}|")
                self.assertIn(f'<constant name="{name}">', out)

    def test_name_var_allowed(self):
        """Слово var допустимо как имя константы."""
        out = convert("var var 1\n|var|")
        self.assertIn('<constant name="var">', out)


class ProgramTests(unittest.TestCase):
    """Программа целиком."""

    def test_empty_input(self):
        """Пустой ввод."""
        self.assertEqual(convert(""), doc())

    def test_unicode(self):
        """Кириллица в строках."""
        self.assertEqual(
            convert("[[Блины]]"), doc("<string>Блины</string>")
        )


if __name__ == "__main__":
    unittest.main()
