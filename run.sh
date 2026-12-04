#!/usr/bin/env bash
# Запуск: ./run.sh -i input.cfg -o output.xml
cd "$(dirname "$0")" || exit 1
PYTHONPATH=src exec python3 -m cfg2xml "$@"
