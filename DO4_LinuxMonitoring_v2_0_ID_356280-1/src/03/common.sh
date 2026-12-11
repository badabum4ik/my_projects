#!/usr/bin/env bash

COMMON_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
PART2_DIR="${PART2_DIR:-$COMMON_DIR/../02}"

LOG_PATHS=()
LOG_DATES=()
LOADED_LOG_FILE=''

log_info() {
    printf '[INFO] %s\n' "$*"
}

log_warn() {
    printf '[WARN] %s\n' "$*" >&2
}

die() {
    printf '[ERROR] %s\n' "$*" >&2
    exit 1
}

trim() {
    local value="${1-}"

    value="${value#"${value%%[![:space:]]*}"}"
    value="${value%"${value##*[![:space:]]}"}"

    printf '%s' "$value"
}

resolve_log_file() {
    if [[ -n "${PART2_LOG:-}" ]]; then
        [[ -r "$PART2_LOG" ]] \
            || die "Лог недоступен: $PART2_LOG"

        printf '%s\n' "$PART2_LOG"
        return
    fi

    [[ -d "$PART2_DIR" ]] \
        || die "Каталог Part 2 не найден: $PART2_DIR"

    local file
    local mtime
    local newest=''
    local newest_mtime=0

    while IFS= read -r -d '' file; do
        grep -Eq \
            '^[[:space:]]*/.*\|[[:space:]]*[0-9]{2}\.[0-9]{2}\.[0-9]{4}[[:space:]]+[0-9]{2}:[0-9]{2}:[0-9]{2}' \
            "$file" 2>/dev/null || continue

        mtime=$(stat -c '%Y' -- "$file" 2>/dev/null || printf '0')

        if ((mtime > newest_mtime)); then
            newest="$file"
            newest_mtime=$mtime
        fi
    done < <(
        find "$PART2_DIR" \
            -maxdepth 2 \
            -type f \
            -readable \
            -print0 2>/dev/null
    )

    [[ -n "$newest" ]] \
        || die "В $PART2_DIR не найден лог Part 2"

    printf '%s\n' "$newest"
}

load_log_records() {
    local log_file="$1"
    local raw_path
    local raw_date
    local rest
    local path
    local timestamp

    [[ -r "$log_file" ]] \
        || die "Лог недоступен: $log_file"

    LOG_PATHS=()
    LOG_DATES=()
    LOADED_LOG_FILE="$log_file"

    while IFS='|' read -r raw_path raw_date rest; do
        path=$(trim "${raw_path-}")
        timestamp=$(trim "${raw_date-}")

        # Служебные строки не начинаются с абсолютного пути.
        [[ "$path" == /* ]] || continue

        [[ "$timestamp" =~ ^[0-9]{2}\.[0-9]{2}\.[0-9]{4}[[:space:]][0-9]{2}:[0-9]{2}:[0-9]{2}$ ]] \
            || continue

        LOG_PATHS+=("$path")
        LOG_DATES+=("$timestamp")
    done < "$log_file"

    ((${#LOG_PATHS[@]} > 0)) \
        || die "В логе нет корректных записей: $log_file"
}

_parse_datetime() {
    local input="$1"
    local with_seconds="$2"
    local seconds='00'

    if [[ "$with_seconds" == yes ]]; then
        [[ "$input" =~ ^([0-9]{2})\.([0-9]{2})\.([0-9]{4})[[:space:]]([0-9]{2}):([0-9]{2}):([0-9]{2})$ ]] \
            || return 1

        seconds=${BASH_REMATCH[6]}
    else
        [[ "$input" =~ ^([0-9]{2})\.([0-9]{2})\.([0-9]{4})[[:space:]]([0-9]{2}):([0-9]{2})$ ]] \
            || return 1
    fi

    date -d \
        "${BASH_REMATCH[3]}-${BASH_REMATCH[2]}-${BASH_REMATCH[1]} ${BASH_REMATCH[4]}:${BASH_REMATCH[5]}:$seconds" \
        '+%s' 2>/dev/null
}

parse_minute_to_epoch() {
    _parse_datetime "$1" no
}

parse_log_timestamp_to_epoch() {
    _parse_datetime "$1" yes
}

compact_letter_sequence() {
    local input="$1"
    local result=''
    local previous=''
    local current
    local i

    for ((i = 0; i < ${#input}; i++)); do
        current=${input:i:1}

        if [[ "$current" != "$previous" ]]; then
            result+="$current"
        fi

        previous="$current"
    done

    printf '%s\n' "$result"
}

is_protected_path() {
    local path="$1"

    case "$path" in
        /|\
        /bin|/bin/*|\
        /sbin|/sbin/*|\
        /usr/bin|/usr/bin/*|\
        /usr/sbin|/usr/sbin/*)
            return 0
            ;;
    esac

    [[ "$path" == "$LOADED_LOG_FILE" ]]
}

delete_indices() {
    local array_name="$1"
    local -n selected_indices="$array_name"

    local -a files=()
    local -a directories=()

    local index
    local path

    for index in "${selected_indices[@]}"; do
        path=${LOG_PATHS[index]}

        if is_protected_path "$path"; then
            log_warn "Защищённый путь пропущен: $path"
        elif [[ -d "$path" && ! -L "$path" ]]; then
            directories+=("$path")
        else
            files+=("$path")
        fi
    done

    # Сначала удаляются файлы.
    for path in "${files[@]}"; do
        [[ -e "$path" || -L "$path" ]] || continue

        if rm -f -- "$path"; then
            log_info "Удалён файл: $path"
        else
            log_warn "Не удалось удалить: $path"
        fi
    done

    # Вложенные каталоги должны удаляться раньше родительских.
    if ((${#directories[@]} > 0)); then
        mapfile -t directories < <(
            printf '%s\n' "${directories[@]}" |
                awk '{print length, $0}' |
                sort -rn |
                cut -d' ' -f2-
        )
    fi

    for path in "${directories[@]}"; do
        [[ -d "$path" ]] || continue

        if rmdir -- "$path"; then
            log_info "Удалён каталог: $path"
        else
            log_warn "Каталог не пуст или недоступен: $path"
        fi
    done
}