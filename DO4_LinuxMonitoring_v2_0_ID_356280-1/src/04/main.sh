#!/usr/bin/env bash

set -euo pipefail

# Нужен английский формат месяца для nginx:
# Aug, Sep, Oct и тд
export LC_ALL=C

usage() {
    echo "Использование: ./main.sh" >&2
    echo "Скрипт не принимает аргументы." >&2
}

main() {
    local script_dir
    local output_dir
    local days_ago
    local log_date
    local file_date
    local log_file

    if (( $# != 0 )); then
        echo "Ошибка: скрипт не принимает аргументы." >&2
        usage
        exit 1
    fi

    script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

    source "$script_dir/config.sh"
    source "$script_dir/generator.sh"

    output_dir="$script_dir/logs"

    mkdir -p "$output_dir"

    if [[ ! -w "$output_dir" ]]; then
        echo "Ошибка: нет прав на запись в каталог $output_dir" >&2
        exit 1
    fi

    # Удаляем логи предыдущего запуска
    rm -f -- "$output_dir"/nginx_*.log

    # Генерируем пять полностью завершённых дней
    for days_ago in 5 4 3 2 1; do

        log_date="$(date -d "$days_ago days ago" '+%Y-%m-%d')"
        file_date="$(date -d "$log_date" '+%d-%m-%y')"

        log_file="$output_dir/nginx_${file_date}.log"

        generate_log_for_day "$log_date" "$log_file"

        echo "Создан: $log_file ($(wc -l < "$log_file") записей)"
    done
}

main "$@"