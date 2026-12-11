#!/bin/bash

# Функция чтения конфигурационного файла.
# Файл ищется рядом со скриптом (в SCRIPT_DIR) под именем config.cfg.
# Результат: глобальные переменные cfg_... и cfg_..._default.
read_config() {
    # Определяем путь к конфигу (тот же каталог, что и у main.sh)
    local config_file="${SCRIPT_DIR}/config.cfg"

    # Значения по умолчанию
    cfg_bg_names=6    # black
    cfg_fg_names=1    # white
    cfg_bg_values=2   # red
    cfg_fg_values=4   # blue

    # Флаги "использовано по умолчанию" — изначально все 1 (да, по умолчанию)
    cfg_bg_names_default=1
    cfg_fg_names_default=1
    cfg_bg_values_default=1
    cfg_fg_values_default=1

    # Если файла нет, то просто выходим, оставляя значения по умолчанию
    if [ ! -f "$config_file" ]; then
        return
    fi

    # Читаем файл построчно
    while IFS='=' read -r key value; do
        # Удаляем возможные пробелы в начале и конце ключа и значения
        key=$(echo "$key" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
        value=$(echo "$value" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')

        # Пропускаем пустые строки и строки, начинающиеся с # (комментарии)
        if [ -z "$key" ] || [[ "$key" =~ ^# ]]; then
            continue
        fi

        # Проверяем, что значение является числом от 1 до 6
        if ! [[ "$value" =~ ^[1-6]$ ]]; then
            echo "Ошибка в конфигурационном файле: параметр '$key' имеет некорректное значение '$value'. Допустимы числа 1-6." >&2
            exit 1
        fi

        # Присваиваем соответствующей переменной и сбрасываем флаг default
        case "$key" in
            column1_background)
                cfg_bg_names="$value"
                cfg_bg_names_default=0
                ;;
            column1_font_color)
                cfg_fg_names="$value"
                cfg_fg_names_default=0
                ;;
            column2_background)
                cfg_bg_values="$value"
                cfg_bg_values_default=0
                ;;
            column2_font_color)
                cfg_fg_values="$value"
                cfg_fg_values_default=0
                ;;
            *)
                echo "Ошибка в конфигурационном файле: неизвестный параметр '$key'." >&2
                exit 1
                ;;
        esac
    done < "$config_file"
}