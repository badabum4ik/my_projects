#!/usr/bin/env bash
set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"

# shellcheck source=common.sh
source "$SCRIPT_DIR/common.sh"

log_file=$(resolve_log_file)

log_info "Используется лог Part 2: $log_file"

load_log_records "$log_file"

declare -a suggestions=()
declare -A suggestion_seen=()

# Формируем подсказки из имён файлов и папок в логе.
for path in "${LOG_PATHS[@]}"; do
    # Убираем завершающий / у каталогов.
    path=${path%/}
    base=${path##*/}

    if [[ "$base" =~ ^([A-Za-z]{5,})_([0-9]{6})(\.[A-Za-z]{1,3})?$ ]]; then
        letters=$(compact_letter_sequence "${BASH_REMATCH[1]}")
        suggestion="${letters}_${BASH_REMATCH[2]}"

        if [[ -z "${suggestion_seen[$suggestion]+x}" ]]; then
            suggestion_seen["$suggestion"]=1
            suggestions+=("$suggestion")
        fi
    fi
done

if ((${#suggestions[@]} > 0)); then
    printf 'Подходящие маски, найденные по логу Part 2:\n'

    limit=${#suggestions[@]}

    if ((limit > 10)); then
        limit=10
    fi

    for ((i = 0; i < limit; i++)); do
        printf '  %s\n' "${suggestions[i]}"
    done

    default_mask=${suggestions[0]}

    printf 'Введите маску вида az_DDMMYY [%s]: ' "$default_mask"
else
    default_mask=''

    printf 'Введите маску вида az_DDMMYY: '
fi

IFS= read -r mask \
    || die 'Не удалось прочитать маску'

mask=${mask:-$default_mask}

[[ -n "$mask" ]] \
    || die 'Маска не задана'

[[ "$mask" =~ ^([A-Za-z]{1,7})_([0-9]{6})$ ]] \
    || die \
        'Маска должна иметь вид: от 1 до 7 букв, _, дата DDMMYY; пример: az_050826'

mask_letters=${BASH_REMATCH[1]}
mask_date=${BASH_REMATCH[2]}

# Например, маска az_050826 превращается в:
# ^a+z+_050826(\.[A-Za-z]{1,3})?$
name_regex='^'

for ((i = 0; i < ${#mask_letters}; i++)); do
    name_regex+="${mask_letters:i:1}+"
done

name_regex+="_${mask_date}(\\.[A-Za-z]{1,3})?$"

declare -A selected=()
declare -a matched_directories=()

# Сначала ищем объекты, имена которых совпали с маской.
for ((i = 0; i < ${#LOG_PATHS[@]}; i++)); do
    normalized_path=${LOG_PATHS[i]%/}
    base=${normalized_path##*/}

    if [[ "$base" =~ $name_regex ]]; then
        selected["$i"]=1

        # Если совпала папка, позже добавим всё её содержимое.
        if [[ -d "$normalized_path" ]]; then
            matched_directories+=("$normalized_path")
        fi
    fi
done

# Добавляем файлы и вложенные папки из совпавших каталогов.
#
# Это нужно, потому что папка и файлы внутри неё могут иметь
# разные маски. Иначе rmdir не сможет удалить непустую папку.
for directory in "${matched_directories[@]}"; do
    for ((i = 0; i < ${#LOG_PATHS[@]}; i++)); do
        normalized_path=${LOG_PATHS[i]%/}

        if [[ "$normalized_path" == "$directory/"* ]]; then
            selected["$i"]=1
        fi
    done
done

indices=()

# Переносим найденные индексы в обычный массив,
# сохраняя порядок записей из лога.
for ((i = 0; i < ${#LOG_PATHS[@]}; i++)); do
    if [[ -n "${selected[$i]+x}" ]]; then
        indices+=("$i")
    fi
done

if ((${#indices[@]} == 0)); then
    log_info "По маске $mask в логе совпадений нет."
    exit 0
fi

log_info "Найдено объектов для удаления: ${#indices[@]}"

delete_indices indices