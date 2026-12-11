#!/bin/bash

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
source "$SCRIPT_DIR/display.sh"

# Вызываем функцию вывода и заодно сохраняем вывод в переменную
output=$(display_info)

# Печатаем на экран
echo "$output"
echo    # пустая строка для читаемости

# Предложить сохранить в файл
read -p "Сохранить данные в файл? (Y/N) " answer

case "$answer" in
    [Yy] )  # если пользователь ввёл Y или y
        # Формируем имя файла: DD_MM_YY_HH_MM_SS.status
        filename=$(date "+%d_%m_%y_%H_%M_%S.status")
        echo "$output" > "$filename"
        echo "Данные сохранены в файл $filename"
        ;;
    * )     # все остальные ответы
        echo "Данные не сохранены."
        ;;
esac