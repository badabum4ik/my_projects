#!/bin/bash

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
source "$SCRIPT_DIR/colors.sh"
source "$SCRIPT_DIR/sys_info.sh"

# Функция вывода цветной информации.
# Аргументы: фон_названий шрифт_названий фон_значений шрифт_значений
display_colored_info() {
    local bg_names="$1"
    local fg_names="$2"
    local bg_values="$3"
    local fg_values="$4"

    # Определяем цветовые последовательности для названий и значений
    local start_names
    local start_values
    start_names=$(colorize_start "$bg_names" "$fg_names")
    start_values=$(colorize_start "$bg_values" "$fg_values")

    # Сброс цвета в отдельную переменную для удобства
    local reset
    reset=$(color_reset)

    # Каждая строка собирается как: цвет_названий "ИМЯ = " цвет_значений "значение" сброс
    echo -e "${start_names}HOSTNAME = ${start_values}$(get_hostname)${reset}"
    echo -e "${start_names}TIMEZONE = ${start_values}$(get_timezone)${reset}"
    echo -e "${start_names}USER = ${start_values}$(get_user)${reset}"
    echo -e "${start_names}OS = ${start_values}$(get_os)${reset}"
    echo -e "${start_names}DATE = ${start_values}$(get_date)${reset}"
    echo -e "${start_names}UPTIME = ${start_values}$(get_uptime)${reset}"
    echo -e "${start_names}UPTIME_SEC = ${start_values}$(get_uptime_sec)${reset}"
    echo -e "${start_names}IP = ${start_values}$(get_ip)${reset}"
    echo -e "${start_names}MASK = ${start_values}$(get_mask)${reset}"
    echo -e "${start_names}GATEWAY = ${start_values}$(get_gateway)${reset}"
    echo -e "${start_names}RAM_TOTAL = ${start_values}$(get_ram_total)${reset}"
    echo -e "${start_names}RAM_USED = ${start_values}$(get_ram_used)${reset}"
    echo -e "${start_names}RAM_FREE = ${start_values}$(get_ram_free)${reset}"
    echo -e "${start_names}SPACE_ROOT = ${start_values}$(get_space_root_total)${reset}"
    echo -e "${start_names}SPACE_ROOT_USED = ${start_values}$(get_space_root_used)${reset}"
    echo -e "${start_names}SPACE_ROOT_FREE = ${start_values}$(get_space_root_free)${reset}"
}