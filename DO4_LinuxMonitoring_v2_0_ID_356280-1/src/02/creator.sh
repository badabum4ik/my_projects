#!/bin/bash

mapfile -t DIRECTORIES < <(
    find / \
        -type d \
        -writable \
        ! -path "*/bin/*" \
        ! -path "*/sbin/*" \
        2>/dev/null
)

if ((${#DIRECTORIES[@]} == 0)); then
    echo "Не найдено доступных директорий."
    exit 1
fi

check_free_space() {
    local free_space
    free_space=$(df -k / | awk 'NR==2 {print $4}')

    local min_space=1048576

    (( free_space > min_space ))
}

create_structure() {
    while check_free_space; do
        local current_path
        current_path="${DIRECTORIES[RANDOM % ${#DIRECTORIES[@]}]}"

        [[ -z "$current_path" ]] && continue

        local depth=$((RANDOM % 100 + 1))

        for ((folder = 0; folder < depth; folder++)); do

            check_free_space || return

            local folder_name
            folder_name=$(generate_folder_name "$FOLDER_LETTERS" "$folder")

            local folder_path="${current_path}/${folder_name}"

            mkdir -p "$folder_path" || break

            log_folder "$folder_path"

            local files_count=$((RANDOM % 100 + 1))

            create_files "$folder_path" "$files_count"

            current_path="$folder_path"
        done
    done

}

create_files() {
    local folder_path="$1"
    local files_count="$2"

    for ((file = 0; file < files_count; file++)); do

        check_free_space || return

        create_file "$folder_path" "$file"

    done
}

create_file() {

    local folder_path="$1"
    local file_index="$2"

    check_free_space || return

    local file_name
    file_name=$(generate_file_name "$FILE_PATTERN" "$file_index" "$file_index")

    local file_path="${folder_path}/${file_name}"

    local size_mb=${FILE_SIZE%Mb}

    if command -v fallocate >/dev/null 2>&1; then
        fallocate -l "${size_mb}M" "$file_path"

    elif truncate -s "${size_mb}M" "$file_path" 2>/dev/null; then
        :

    else
        dd if=/dev/zero of="$file_path" bs=1M count="$size_mb" status=none
    fi

    if [[ ! -f "$file_path" ]]; then
        echo "Ошибка: не удалось создать файл $file_path" >&2
        return
    fi

    log_file "$file_path" "$size_mb"

}
