"""Полный конвейер: разбор, вычисление констант, вывод XML."""

from cfg2xml.evaluator import evaluate
from cfg2xml.parser import parse
from cfg2xml.xml_writer import to_xml


def convert(text):
    """Переводит текст на учебном языке в текст XML."""
    return to_xml(evaluate(parse(text)))
