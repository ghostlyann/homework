"""Узлы синтаксического дерева учебного конфигурационного языка."""

from dataclasses import dataclass
from typing import Tuple, Union


@dataclass(frozen=True)
class Number:
    """Число; хранится в исходной текстовой записи."""

    text: str


@dataclass(frozen=True)
class String:
    """Строка без ограничителей ``[[`` и ``]]``."""

    text: str


@dataclass(frozen=True)
class Array:
    """Массив значений."""

    items: Tuple["Value", ...]


@dataclass(frozen=True)
class Ref:
    """Вычисление константы на этапе трансляции: ``|имя|``."""

    name: str


@dataclass(frozen=True)
class Declaration:
    """Объявление константы: ``var имя значение``."""

    name: str
    value: "Value"


Value = Union[Number, String, Array, Ref]
Statement = Union[Declaration, Value]
