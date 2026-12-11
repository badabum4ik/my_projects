#!/bin/bash

get_font_code() {
    local color="$1"
    case "$color" in
        1) echo 37 ;;  # white
        2) echo 31 ;;  # red
        3) echo 32 ;;  # green
        4) echo 34 ;;  # blue
        5) echo 35 ;;  # purple
        6) echo 30 ;;  # black
        *) echo 37 ;;
    esac
}

get_bg_code() {
    local color="$1"
    case "$color" in
        1) echo 47 ;;  # white
        2) echo 41 ;;  # red
        3) echo 42 ;;  # green
        4) echo 44 ;;  # blue
        5) echo 45 ;;  # purple
        6) echo 40 ;;  # black
        *) echo 47 ;;
    esac
}

colorize_start() {
    local bg="$1"
    local fg="$2"
    local bg_code
    local fg_code
    bg_code=$(get_bg_code "$bg")
    fg_code=$(get_font_code "$fg")
    echo -en "\e[${bg_code};${fg_code}m"
}   # -e - включить интерпретацию escape-символов (чтобы \e превратился в символ с кодом 27)
    # -n – не выводить перевод строки в конце (чтобы следующий текст приклеился сразу).

color_reset() {
    echo -en "\e[0m"
}   # \e[0m сбрасывает все цвета. Без -n после сброса добавился бы лишний перевод строки, 
    # который нам не нужен, потому что мы вставляем сброс внутри строки

get_color_name() {
    local num="$1"
    case "$num" in
        1) echo "white" ;;
        2) echo "red" ;;
        3) echo "green" ;;
        4) echo "blue" ;;
        5) echo "purple" ;;
        6) echo "black" ;;
        *) echo "unknown" ;;
    esac
}