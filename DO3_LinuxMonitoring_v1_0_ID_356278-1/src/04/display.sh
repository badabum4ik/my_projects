#!/bin/bash

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
source "$SCRIPT_DIR/colors.sh"
source "$SCRIPT_DIR/sys_info.sh"

# Вывод раскрашенной системной информации.
# Использует глобальные переменные цветов и флаги default
display_colored_info() {
    local start_names
    local start_values
    start_names=$(colorize_start "$cfg_bg_names" "$cfg_fg_names")
    start_values=$(colorize_start "$cfg_bg_values" "$cfg_fg_values")
    local reset
    reset=$(color_reset)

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

# Вывод цветовой схемы (с отступом в одну пустую строку)
print_color_scheme() {
    echo ""   # пустая строка

    # Функция для форматирования одного параметра схемы
    print_scheme_line() {
        local label="$1"         # текст типа "Column 1 background"
        local value="$2"         # число (1-6)
        local is_default="$3"    # флаг: 1 если по умолчанию, 0 иначе
        local color_name
        color_name=$(get_color_name "$value")

        if [ "$is_default" -eq 1 ]; then
            echo "${label} = default (${color_name})"
        else
            echo "${label} = ${value} (${color_name})"
        fi
    }

    print_scheme_line "Column 1 background" "$cfg_bg_names" "$cfg_bg_names_default"
    print_scheme_line "Column 1 font color" "$cfg_fg_names" "$cfg_fg_names_default"
    print_scheme_line "Column 2 background" "$cfg_bg_values" "$cfg_bg_values_default"
    print_scheme_line "Column 2 font color" "$cfg_fg_values" "$cfg_fg_values_default"
}

