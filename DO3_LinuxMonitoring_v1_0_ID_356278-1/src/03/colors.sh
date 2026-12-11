#!/bin/bash

# Сопоставление номера цвета (1-6) с ANSI-кодом текста
get_font_code() {
    local color="$1"
    case "$color" in
        1) echo 37 ;;  # white
        2) echo 31 ;;  # red
        3) echo 32 ;;  # green
        4) echo 34 ;;  # blue
        5) echo 35 ;;  # purple
        6) echo 30 ;;  # black
        *) echo 37 ;;  # на всякий случай, но мы проверяем в main.sh
    esac
}

# Сопоставление номера цвета (1-6) с ANSI-кодом фона
get_bg_code() {
    local color="$1"
    case "$color" in
        1) echo 47 ;;  # white
        2) echo 41 ;;  # red
        3) echo 42 ;;  # green
        4) echo 44 ;;  # blue
        5) echo 45 ;;  # purple
        6) echo 40 ;;  # black
        *) echo 47 ;;  # запасной вариант
    esac
}

# Функция, возвращающая раскрашивающую escape-последовательность
# Аргументы: фон, шрифт (оба — числа 1-6)
# Формат вывода: \e[<фон>;<шрифт>m
colorize_start() {
    local bg="$1"
    local fg="$2"
    local bg_code
    local fg_code
    bg_code=$(get_bg_code "$bg")
    fg_code=$(get_font_code "$fg")
    echo -en "\e[${bg_code};${fg_code}m"
}

# Функция сброса цвета
color_reset() {
    echo -en "\e[0m"
}