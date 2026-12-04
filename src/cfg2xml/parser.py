"""Синтаксический разбор текста с понятными сообщениями об ошибках."""

import pyparsing as pp

from cfg2xml.errors import ConfigError
from cfg2xml.grammar import build_grammar

SNIPPET_LEN = 20
_GRAMMAR = build_grammar()


def _describe(error):
    """Формирует русскоязычное сообщение о синтаксической ошибке."""
    rest = error.line[error.col - 1:error.col - 1 + SNIPPET_LEN]
    near = rest.strip()
    if near:
        reason = f"неожиданный текст «{near}»"
    else:
        reason = "неожиданный конец ввода или строки"
    return (
        f"Синтаксическая ошибка: строка {error.lineno}, "
        f"столбец {error.col}: {reason}"
    )


def parse(text):
    """Разбирает текст программы и возвращает список операторов."""
    try:
        return list(_GRAMMAR.parse_string(text, parse_all=True))
    except pp.ParseBaseException as error:
        raise ConfigError(_describe(error)) from None
