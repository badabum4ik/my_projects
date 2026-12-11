#!/usr/bin/env bash

random_between() {
    local min="$1"
    local max="$2"
    local span=$((max - min + 1))

    # Объединяем два значения RANDOM,
    # чтобы получить диапазон больше стандартных 0-32767
    local random_value=$(((RANDOM << 15) | RANDOM))

    RAND_RESULT=$((min + random_value % span))
}


# Генерирует корректный публичный IPv4
# Исключаются специальные диапазоны
generate_public_ip() {
    local a
    local b
    local c
    local d

    while true; do

        random_between 1 223
        a="$RAND_RESULT"

        random_between 0 255
        b="$RAND_RESULT"

        random_between 0 255
        c="$RAND_RESULT"

        # Не используем network/broadcast-подобные окончания
        random_between 1 254
        d="$RAND_RESULT"


        # 10.0.0.0/8 — private network
        (( a == 10 )) && continue

        # 100.64.0.0/10 — Shared Address Space / CGNAT
        if (( a == 100 && b >= 64 && b <= 127 )); then
            continue
        fi

        # 127.0.0.0/8 — loopback
        (( a == 127 )) && continue

        # 169.254.0.0/16 — link-local
        if (( a == 169 && b == 254 )); then
            continue
        fi

        # 172.16.0.0/12 — private network
        if (( a == 172 && b >= 16 && b <= 31 )); then
            continue
        fi

        # 192.0.0.0/24 — special-purpose
        if (( a == 192 && b == 0 && c == 0 )); then
            continue
        fi

        # 192.0.2.0/24 — TEST-NET-1
        if (( a == 192 && b == 0 && c == 2 )); then
            continue
        fi

        # 192.31.196.0/24 — special-purpose
        if (( a == 192 && b == 31 && c == 196 )); then
            continue
        fi

        # 192.52.193.0/24 — special-purpose
        if (( a == 192 && b == 52 && c == 193 )); then
            continue
        fi

        # 192.88.99.0/24 — deprecated 6to4 relay anycast
        if (( a == 192 && b == 88 && c == 99 )); then
            continue
        fi

        # 192.168.0.0/16 — private network
        if (( a == 192 && b == 168 )); then
            continue
        fi

        # 192.175.48.0/24 — special-purpose
        if (( a == 192 && b == 175 && c == 48 )); then
            continue
        fi

        # 198.18.0.0/15 — network benchmarking
        if (( a == 198 && (b == 18 || b == 19) )); then
            continue
        fi

        # 198.51.100.0/24 — TEST-NET-2
        if (( a == 198 && b == 51 && c == 100 )); then
            continue
        fi

        # 203.0.113.0/24 — TEST-NET-3
        if (( a == 203 && b == 0 && c == 113 )); then
            continue
        fi

        # Первый октет ограничен значением 223,
        # поэтому multicast 224.0.0.0/4 и
        # reserved 240.0.0.0/4 автоматически исключены.

        GENERATED_IP="${a}.${b}.${c}.${d}"
        return 0
    done
}


# Генерирует один nginx-log за один день
generate_log_for_day() {
    local log_date="$1"
    local output_file="$2"

    local record_count
    local date_prefix
    local timezone_offset

    local seconds
    local hour
    local minute
    local second
    local time_local

    local ip
    local method
    local url
    local http_version
    local status
    local body_bytes
    local referer
    local user_agent


    # От 100 до 1000 записей за день.
    random_between "$MIN_RECORDS" "$MAX_RECORDS"
    record_count="$RAND_RESULT"


    # Например:
    # 05/Aug/2026
    date_prefix="$(date -d "$log_date" '+%d/%b/%Y')"

    # Используем timezone самой Ubuntu.
    # Например +0300 или +0000.
    timezone_offset="$(date -d "$log_date 12:00:00" '+%z')"

    # Очищаем/создаём файл
    : > "$output_file"

    # shuf выбирает уникальные секунды суток
    # 0      = 00:00:00
    # 86399  = 23:59:59
    while IFS= read -r seconds; do

        hour=$((seconds / 3600))
        minute=$(((seconds % 3600) / 60))
        second=$((seconds % 60))

        printf -v time_local '%02d:%02d:%02d' \
            "$hour" \
            "$minute" \
            "$second"

        generate_public_ip
        ip="$GENERATED_IP"

        # HTTP method
        method="${METHODS[RANDOM % ${#METHODS[@]}]}"

        url="${URLS[RANDOM % ${#URLS[@]}]}"

        http_version="${HTTP_VERSIONS[RANDOM % ${#HTTP_VERSIONS[@]}]}"

        # HTTP response status
        status="${STATUS_CODES[RANDOM % ${#STATUS_CODES[@]}]}"

        referer="${REFERERS[RANDOM % ${#REFERERS[@]}]}"

        user_agent="${USER_AGENTS[RANDOM % ${#USER_AGENTS[@]}]}"

        random_between "$MIN_BODY_BYTES" "$MAX_BODY_BYTES"
        body_bytes="$RAND_RESULT"


        # nginx combined log format:
        #
        # remote_addr - remote_user [time_local]
        # "request" status body_bytes_sent
        # "http_referer" "http_user_agent"
        printf '%s - - [%s:%s %s] "%s %s %s" %s %s "%s" "%s"\n' \
            "$ip" \
            "$date_prefix" \
            "$time_local" \
            "$timezone_offset" \
            "$method" \
            "$url" \
            "$http_version" \
            "$status" \
            "$body_bytes" \
            "$referer" \
            "$user_agent" \
            >> "$output_file"

    done < <(
        shuf -i 0-86399 -n "$record_count" |
        sort -n
    )
}