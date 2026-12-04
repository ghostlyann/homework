"""Построение XML-документа по вычисленному дереву."""

import xml.etree.ElementTree as ET

from cfg2xml.nodes import Array, Declaration, Number

XML_HEADER = '<?xml version="1.0" encoding="UTF-8"?>\n'
ROOT_TAG = "config"
INDENT = "  "


def node_to_element(node):
    """Преобразует узел дерева в элемент XML."""
    if isinstance(node, Declaration):
        element = ET.Element("constant", {"name": node.name})
        element.append(node_to_element(node.value))
        return element
    if isinstance(node, Array):
        element = ET.Element("array")
        element.extend(node_to_element(item) for item in node.items)
        return element
    tag = "number" if isinstance(node, Number) else "string"
    element = ET.Element(tag)
    element.text = node.text
    return element


def to_xml(statements):
    """Возвращает текст XML-документа для списка операторов."""
    root = ET.Element(ROOT_TAG)
    root.extend(node_to_element(item) for item in statements)
    ET.indent(root, space=INDENT)
    body = ET.tostring(root, encoding="unicode")
    return XML_HEADER + body + "\n"
