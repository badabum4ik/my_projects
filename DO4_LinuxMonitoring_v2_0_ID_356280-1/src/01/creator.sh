#!/bin/bash

check_free_space() {
    local free_space
    free_space=$(df -k / | awk 'NR==2 {print $4}')

    local min_space=1048576

    if ((free_space < min_space)); then
        echo "Свободного места осталось меньше 1 ГБ."
        exit 1
    fi
}

create_structure() {
    local current_path="$TARGET_PATH"

    for ((folder = 0; folder < FOLDER_COUNT; folder++)); do
        check_free_space

        local folder_name
        folder_name=$(generate_folder_name "$FOLDER_LETTERS" "$folder")
        local folder_path="${current_path}/${folder_name}"

        mkdir -p "$folder_path" || {
            echo "Ошибка: не удалось создать директорию $folder_path" >&2
            exit 1
        }

        log_folder "$folder_path"
        create_files "$folder_path"

        current_path="$folder_path"
    done
}

create_files() {
    local folder_path="$1"

    for ((file = 0; file < FILES_COUNT; file++)); do
        create_file "$folder_path" "$file"
    done
}

create_file() {
    local folder_path="$1"
    local file_index="$2"

    check_free_space
 
    local file_name

    file_name=$(generate_file_name "$FILE_PATTERN" "$file_index" "$file_index")

    local file_path="${folder_path}/${file_name}"
    local size_kb=${FILE_SIZE%kb}

    if command -v fallocate >/dev/null 2>&1; then
        fallocate -l "${size_kb}K" "$file_path"
    elif truncate -s "${size_kb}K" "$file_path" 2>/dev/null; then
        :
    else
        dd if=/dev/zero of="$file_path" bs=1024 count="$size_kb" status=none 2>/dev/null
    fi

    if [[ ! -f "$file_path" ]]; then
        echo "Ошибка: не удалось создать файл $file_path" >&2
        exit 1
    fi

    log_file "$file_path" "$size_kb"
}
