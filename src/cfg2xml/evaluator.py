"""Вычисление констант на этапе трансляции."""

from cfg2xml.errors import ConfigError
from cfg2xml.nodes import Array, Declaration, Ref


def resolve_value(node, constants):
    """Рекурсивно подставляет значения констант вместо ссылок."""
    if isinstance(node, Ref):
        if node.name not in constants:
            raise ConfigError(
                f"Семантическая ошибка: константа «{node.name}» "
                "не объявлена"
            )
        return constants[node.name]
    if isinstance(node, Array):
        return Array(
            tuple(resolve_value(item, constants) for item in node.items)
        )
    return node


def evaluate(statements):
    """Вычисляет все ссылки; возвращает операторы без ``Ref``."""
    constants = {}
    result = []
    for statement in statements:
        if isinstance(statement, Declaration):
            value = resolve_value(statement.value, constants)
            constants[statement.name] = value
            result.append(Declaration(statement.name, value))
        else:
            result.append(resolve_value(statement, constants))
    return result
