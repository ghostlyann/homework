"""Вспомогательные функции для тестов."""

HEADER = '<?xml version="1.0" encoding="UTF-8"?>\n'


def doc(*lines):
    """Собирает ожидаемый XML-документ из строк внутри <config>."""
    body = "".join(f"  {line}\n" for line in lines)
    if not lines:
        return HEADER + "<config />\n"
    return HEADER + "<config>\n" + body + "</config>\n"
