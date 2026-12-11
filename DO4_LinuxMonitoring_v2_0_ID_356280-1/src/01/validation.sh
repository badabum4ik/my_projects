#!/bin/bash

check_arguments() {
    check_path "$1"
    check_folder_count "$2"
    check_folder_letters "$3"
    check_files_count "$4"
    check_file_pattern "$5"
    check_size "$6"
}

check_path() {
    local path="$1"

    if [[ ! "$path" =~ ^/ ]] || [[ ! -d "$path" ]]; then
        echo "Ошибка: параметр 1 должен быть существующей директорией с абсолютным путем"
        ((errors++))
    fi
}

check_folder_count() {
    local count="$1"

    if [[ ! "$count" =~ ^[0-9]+$ ]] || ((count <= 0)); then
        echo "Ошибка: параметр 2 должен быть положительным числом"
        ((errors++))
    fi
}

check_folder_letters() {
    local letters="$1"

    if [[ ! "$letters" =~ ^[a-zA-Z]+$ ]] || ((${#letters} > 7)); then
        echo "Ошибка: в параметре 3 должны быть только буквы (не больше 7)"
        ((errors++))
    fi
}

check_files_count() {
    local count="$1"

    if [[ ! "$count" =~ ^[0-9]+$ ]] || ((count <= 0)); then
        echo "Ошибка: параметр 4 должен быть положительным числом"
        ((errors++))
    fi
}

check_file_pattern() {
    local pattern="$1"
    local dots
    local name_letters ext_letters

    dots=$(grep -o '\.' <<< "$pattern" | wc -l | tr -d ' ')
    IFS='.' read -r name_letters ext_letters <<< "$pattern"

    if [[ -z "$name_letters" || -z "$ext_letters" ]] \
        || ((${#name_letters} > 7)) || ((${#ext_letters} > 3)) \
        || [[ ! "$name_letters" =~ ^[a-zA-Z]+$ ]] \
        || [[ ! "$ext_letters" =~ ^[a-zA-Z]+$ ]] \
        || ((dots != 1)); then
        echo "Ошибка: параметр 5 должен быть формата letters.ext, буквы латинские (макс 7 для имени, макс 3 для расширения)"
        ((errors++))
    fi
}

check_size() {
    local size="$1"

    if [[ ! "$size" =~ ^[0-9]+kb$ ]]; then
        echo "Ошибка: параметр 6 должен быть в формате числоkb"
        ((errors++))
        return
    fi

    local number=${size%kb}

    if ((number <= 0)); then
        echo "Ошибка: параметр 6 должен быть положительным числом"
        ((errors++))
    elif ((number > 100)); then
        echo "Ошибка: параметр 6: размер файла не может быть больше 100kb"
        ((errors++))
    fi
}
