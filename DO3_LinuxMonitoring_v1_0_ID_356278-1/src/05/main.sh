#!/bin/bash

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
source "$SCRIPT_DIR/helpers.sh"
source "$SCRIPT_DIR/analyze.sh"

# Проверка входных данных (функция сама завершит скрипт при ошибке)
validate_input "$@"

# Если дошли сюда, параметр корректен, запускаем анализ
run_analysis "$1"