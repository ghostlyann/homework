"""Грамматика учебного языка, описанная средствами pyparsing."""

import pyparsing as pp

from cfg2xml.nodes import Array, Declaration, Number, Ref, String

NUMBER_RE = r"-?(\d+\.\d*|\.\d+|\d+)([eE][-+]?\d+)?"
NAME_RE = r"[_a-zA-Z][_a-zA-Z0-9]*"
STRING_RE = r"\[\[[\s\S]*?\]\]"
COMMENT_RE = r"=begin[\s\S]*?=end"
STRING_OPEN = "[["
STRING_CLOSE = "]]"
REF_DELIM = "|"
ARRAY_OPEN = "#("
ARRAY_CLOSE = ")"
KEYWORD_VAR = "var"


def _to_string(tokens):
    """Превращает токен ``[[текст]]`` в узел String."""
    raw = tokens[0]
    return String(raw[len(STRING_OPEN):-len(STRING_CLOSE)])


def _to_ref(tokens):
    """Превращает токен ``|имя|`` в узел Ref."""
    return Ref(tokens[0].strip(REF_DELIM))


def _to_array(tokens):
    """Собирает узел Array из сгруппированных элементов."""
    return Array(tuple(tokens[0]))


def _to_declaration(tokens):
    """Собирает узел Declaration из имени и значения."""
    return Declaration(tokens[0], tokens[1])


def _build_value():
    """Строит правило для значений: число, строка, массив, ссылка."""
    value = pp.Forward()
    number = pp.Regex(NUMBER_RE).set_parse_action(
        lambda t: Number(t[0])
    )
    string = pp.Regex(STRING_RE).set_parse_action(_to_string)
    ref = pp.Regex(
        r"\|" + NAME_RE + r"\|"
    ).set_parse_action(_to_ref)
    array = (
        pp.Suppress(ARRAY_OPEN)
        - pp.Group(pp.ZeroOrMore(value))
        - pp.Suppress(ARRAY_CLOSE)
    ).set_parse_action(_to_array)
    value <<= number | string | array | ref
    return value


def build_grammar():
    """Возвращает корневое правило программы на учебном языке."""
    value = _build_value()
    name = pp.Regex(NAME_RE)
    declaration = (
        pp.Suppress(pp.Keyword(KEYWORD_VAR)) - name - value
    ).set_parse_action(_to_declaration)
    program = pp.ZeroOrMore(declaration | value) + pp.StringEnd()
    program.ignore(pp.Regex(COMMENT_RE))
    return program
