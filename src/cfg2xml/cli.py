"""Интерфейс командной строки."""

import argparse
import sys
from pathlib import Path

from cfg2xml.converter import convert
from cfg2xml.errors import ConfigError

EXIT_OK = 0
EXIT_ERROR = 1
ENCODING = "utf-8"


def build_arg_parser():
    """Создаёт разбор аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="cfg2xml",
        description="Перевод учебного конфигурационного языка в XML.",
    )
    parser.add_argument(
        "-i", "--input", required=True,
        help="путь к входному файлу с конфигурацией",
    )
    parser.add_argument(
        "-o", "--output", required=True,
        help="путь к выходному XML-файлу",
    )
    return parser


def run(input_path, output_path):
    """Читает вход, транслирует и записывает результат в файл."""
    text = Path(input_path).read_text(encoding=ENCODING)
    xml_text = convert(text)
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(xml_text, encoding=ENCODING)


def main(argv=None):
    """Точка входа; возвращает код завершения процесса."""
    args = build_arg_parser().parse_args(argv)
    try:
        run(args.input, args.output)
    except ConfigError as error:
        print(error, file=sys.stderr)
        return EXIT_ERROR
    except OSError as error:
        print(f"Ошибка ввода-вывода: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK
