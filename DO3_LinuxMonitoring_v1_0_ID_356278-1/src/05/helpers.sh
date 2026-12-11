#!/bin/bash

validate_input() {
    if [ $# -ne 1 ]; then
        echo "Ошибка: скрипт принимает ровно один параметр - путь к директории."
        echo "Пример: $0 /var/log/"
        exit 1
    fi

    local dir="$1"

    if [[ "$dir" != */ ]]; then
        echo "Ошибка: путь должен заканчиваться знаком '/'."
        echo "Пример: /var/log/ или ./logs/"
        exit 1
    fi

    if [ ! -d "$dir" ]; then
        echo "Ошибка: '$dir' не существует или не является директорией."
        exit 1
    fi
}

format_size() {
    local bytes="$1"
    local kb=1024
    local mb=$((1024 * kb))
    local gb=$((1024 * mb))

    if [ "$bytes" -ge "$gb" ]; then
        local val=$(( (bytes + gb/2) / gb ))
        echo "${val} GB"
    elif [ "$bytes" -ge "$mb" ]; then
        local val=$(( (bytes + mb/2) / mb ))
        echo "${val} MB"
    elif [ "$bytes" -ge "$kb" ]; then
        local val=$(( (bytes + kb/2) / kb ))
        echo "${val} KB"
    else
        echo "${bytes} B"
    fi
}