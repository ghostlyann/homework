"""Транслятор учебного конфигурационного языка (вариант 7) в XML."""

from cfg2xml.converter import convert
from cfg2xml.errors import ConfigError

__all__ = ["convert", "ConfigError"]
