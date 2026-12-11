#!/bin/bash

check_arguments() {
    check_folder_letters "$1"
    check_file_pattern "$2"
    check_size "$3"
}

check_folder_letters() {
    local letters="$1"

    if [[ ! "$letters" =~ ^[a-zA-Z]+$ ]] || ((${#letters} > 7)); then
        echo "Ошибка: в параметре 1 должны быть только буквы (не больше 7)"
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
        echo "Ошибка: параметр 2 должен быть формата letters.ext, буквы латинские (макс 7 для имени, макс 3 для расширения)"
        ((errors++))
    fi
}

check_size() {
    local size="$1"

    if [[ ! "$size" =~ ^[0-9]+Mb$ ]]; then
        echo "Ошибка: параметр 3 должен быть в формате числоMb"
        ((errors++))
        return
    fi

    local number=${size%Mb}

    if ((number <= 0)); then
        echo "Ошибка: параметр 3 должен быть положительным числом"
        ((errors++))
    elif ((number > 100)); then
        echo "Ошибка: параметр 3: размер файла не может быть больше 100Mb"
        ((errors++))
    fi
}
