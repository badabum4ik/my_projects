#!/usr/bin/env bash
set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"

usage() {
    cat <<'USAGE'
Использование: ./main.sh <способ>

  1  очистка по лог-файлу Part 2
  2  очистка по диапазону даты и времени
  3  очистка по маске имени
USAGE
}

[[ $# -eq 1 ]] || {
    usage >&2
    exit 1
}

if ((EUID != 0)); then
    printf '[WARN] Без root-прав часть объектов может быть недоступна для удаления.\n' >&2
fi

case "$1" in
    1)
        exec "$SCRIPT_DIR/clean_by_log.sh"
        ;;
    2)
        exec "$SCRIPT_DIR/clean_by_datetime.sh"
        ;;
    3)
        exec "$SCRIPT_DIR/clean_by_mask.sh"
        ;;
    *)
        usage >&2
        exit 1
        ;;
esac