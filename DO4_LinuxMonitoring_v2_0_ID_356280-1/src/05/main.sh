#!/usr/bin/env bash

# Защита от ошибок - скрипт мгновенно завершит работу
set -euo pipefail

# Проверка наличия утилит
check_dependencies() {
    local command_name

    for command_name in awk sort tee; do
        if ! command -v "$command_name" >/dev/null 2>&1; then
            echo "Ошибка: команда '$command_name' не найдена." >&2
            exit 1
        fi
    done
}

main() {

    if (( $# != 1 )); then
        echo "Ошибка: требуется ровно один параметр." >&2
        echo "Использование: ./main.sh <1|2|3|4>" >&2
        exit 1
    fi

    local param="$1"
    if [[ ! "$param" =~ ^[1-4]$ ]]; then
        echo "Ошибка: параметр должен быть числом от 1 до 4." >&2
        echo "Использование: ./main.sh <1|2|3|4>" >&2
        exit 1
    fi

    local script_dir
    script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

    local log_dir="$script_dir/../04/logs"
    local parser_file="$script_dir/parser.sh"
    local output_file="$script_dir/monitoring_${param}.txt"

    source "$parser_file"

    check_dependencies

    if [[ ! -d "$log_dir" ]]; then
        echo "Ошибка: каталог с логами не найден: $log_dir" >&2
        exit 1
    fi

    # nullglob нужен, чтобы при отсутствии файлов
    # шаблон nginx_*.log не воспринимался как имя файла
    shopt -s nullglob # вкл опцию nullglob
    local log_files=("$log_dir"/nginx_*.log)
    shopt -u nullglob # выкл опцию nullglob

    if (( ${#log_files[@]} != 5 )); then
        echo "Ошибка: ожидалось 5 файлов nginx_*.log, найдено: ${#log_files[@]}." >&2
        exit 1
    fi

    local file
    for file in "${log_files[@]}"; do
        if [[ ! -f "$file" || ! -r "$file" ]]; then
            echo "Ошибка: файл недоступен для чтения: $file" >&2
            exit 1
        fi
    done

    run_parser "$param" "${log_files[@]}" | tee "$output_file"
}

main "$@"