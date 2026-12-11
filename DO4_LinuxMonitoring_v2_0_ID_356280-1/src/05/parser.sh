#!/usr/bin/env bash

# В nginx combined log format код ответа находится
# в девятом поле строки ($9).
#
# $1 = IP
# $6 = метод запроса
# $7 = URL
# $9 = код ответа

parse_sorted_by_status() {

    # awk получает код ответа из $9 и временно добавляет его
    # в начало строки
    #
    # sort сортирует записи по числовому значению кода
    #
    # Второй awk удаляет временно добавленный код,
    # оставляя исходную строку лога
    awk '{
        status = $9
        print status "\t" $0
    }' "$@" |
        sort -s -t $'\t' -k1,1n |
        awk '{
            sub(/^[^\t]*\t/, "")
            print
        }'
}

parse_unique_ips() {

    # IP находится в первом поле
    #
    # массив seen запоминает уже встречавшиеся IP
    # порядок первого появления сохраняется
    awk '
        !seen[$1]++ {
            print $1
        }
    ' "$@"
}

parse_error_requests() {

    awk '
        $9 ~ /^[45][0-9][0-9]$/ {
            print
        }
    ' "$@"
}

parse_unique_error_ips() {

    awk '
        $9 ~ /^[45][0-9][0-9]$/ && !seen[$1]++ {
            print $1
        }
    ' "$@"
}

run_parser() {

    local mode="$1"
    shift

    case "$mode" in

        1)
            parse_sorted_by_status "$@"
            ;;

        2)
            parse_unique_ips "$@"
            ;;

        3)
            parse_error_requests "$@"
            ;;

        4)
            parse_unique_error_ips "$@"
            ;;

    esac
}