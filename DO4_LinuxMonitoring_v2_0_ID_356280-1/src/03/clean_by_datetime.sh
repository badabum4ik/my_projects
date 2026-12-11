#!/usr/bin/env bash
set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"

# shellcheck source=common.sh
source "$SCRIPT_DIR/common.sh"

log_file=$(resolve_log_file)

log_info "Используется лог Part 2: $log_file"

load_log_records "$log_file"

printf 'Формат времени: DD.MM.YYYY HH:MM (локальное время системы).\n'

IFS= read -r -p 'Начало интервала: ' start_input \
    || die 'Не удалось прочитать начало интервала'

IFS= read -r -p 'Конец интервала:  ' end_input \
    || die 'Не удалось прочитать конец интервала'

start_epoch=$(parse_minute_to_epoch "$start_input") \
    || die "Некорректное начало интервала: $start_input"

end_minute_epoch=$(parse_minute_to_epoch "$end_input") \
    || die "Некорректный конец интервала: $end_input"

((start_epoch <= end_minute_epoch)) \
    || die 'Начало интервала позже конца'

# Конечная минута включается полностью:
# HH:MM:00 .. HH:MM:59.
end_epoch=$((end_minute_epoch + 59))

indices=()

for ((i = 0; i < ${#LOG_PATHS[@]}; i++)); do
    if record_epoch=$(parse_log_timestamp_to_epoch "${LOG_DATES[i]}"); then
        if ((record_epoch >= start_epoch &&
             record_epoch <= end_epoch)); then
            indices+=("$i")
        fi
    else
        log_warn \
            "Пропущена запись с некорректной датой: ${LOG_DATES[i]} | ${LOG_PATHS[i]}"
    fi
done

if ((${#indices[@]} == 0)); then
    log_info 'В заданном интервале в логе нет созданных объектов.'
    exit 0
fi

delete_indices indices