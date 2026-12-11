#!/usr/bin/env bash

# http://192.168.64.3:8080/report.html
# http://192.168.64.3:8080/errors.html

set -euo pipefail

generate_reports() {
    local script_dir="$1"
    local log_dir="$script_dir/../04/logs"

    shopt -s nullglob
    local log_files=("$log_dir"/nginx_*.log)
    shopt -u nullglob

    goaccess "${log_files[@]}" --log-format=COMBINED -a -o "$script_dir/report.html"

    goaccess "${log_files[@]}" --log-format=COMBINED --ignore-status=200 --ignore-status=201 -a -o "$script_dir/errors.html"

    echo
    echo "Создано: report.html, errors.html"
    echo
}

main() {
    local script_dir
    script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

    generate_reports "$script_dir"

    python3 -m http.server 8080 --bind 0.0.0.0
}

main "$@"