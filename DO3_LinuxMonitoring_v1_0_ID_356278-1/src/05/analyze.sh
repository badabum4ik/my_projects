#!/bin/bash

source "$(dirname "${BASH_SOURCE[0]}")/helpers.sh"

run_analysis() {
    local dir="$1"

    # Засекаем время
    local start_time
    start_time=$(date +%s.%N)

    # 1. Общее число папок
    local total_folders
    total_folders=$(find "$dir" -type d 2>/dev/null | wc -l)
    echo "Total number of folders (including all nested ones) = $total_folders"

    # 2. Топ-5 папок по размеру
    echo "TOP 5 folders of maximum size arranged in descending order (path and size):"
    # Временный файл для данных (можно без него, но для надёжности)
    local tmpfile
    tmpfile=$(mktemp)
    # Находим все директории, для каждой считаем размер через du -sb (рекурсивный размер)
    find "$dir" -type d -exec du -sb {} + 2>/dev/null | sort -nr > "$tmpfile"
    head -5 "$tmpfile" | while IFS=$'\t' read -r size_bytes path; do
        formatted=$(format_size "$size_bytes")
        # Убираем возможный завершающий слеш, если он не нужен, но оставим как есть
        echo "$path, $formatted"
    done | awk '{print NR " - " $0}'
    rm -f "$tmpfile"

    # 3. Общее число файлов
    local total_files
    total_files=$(find "$dir" -type f 2>/dev/null | wc -l)
    echo "Total number of files = $total_files"

    # 4. Число файлов разных типов
    echo "Number of:"
    local conf_count txt_count exe_count log_count archive_count symlink_count

    conf_count=$(find "$dir" -type f -name "*.conf" 2>/dev/null | wc -l)
    echo "Configuration files (with the .conf extension) = $conf_count"

    txt_count=$(find "$dir" -type f -exec file --mime-type {} \; 2>/dev/null | grep -c ': text/')
    echo "Text files = $txt_count"

    exe_count=$(find "$dir" -type f -executable 2>/dev/null | wc -l)
    echo "Executable files = $exe_count"

    log_count=$(find "$dir" -type f -name "*.log" 2>/dev/null | wc -l)
    echo "Log files (with the extension .log) = $log_count"

    archive_count=$(find "$dir" -type f \( -name "*.tar" -o -name "*.gz" -o -name "*.bz2" -o -name "*.zip" -o -name "*.7z" -o -name "*.xz" -o -name "*.rar" \) 2>/dev/null | wc -l)
    echo "Archive files = $archive_count"

    symlink_count=$(find "$dir" -type l 2>/dev/null | wc -l)
    echo "Symbolic links = $symlink_count"

    # 5. Топ-10 файлов по размеру с типом
    echo "TOP 10 files of maximum size arranged in descending order (path, size and type):"
    local tmp_files
    tmp_files=$(mktemp)
    find "$dir" -type f -printf "%s %p\n" 2>/dev/null | sort -nr > "$tmp_files"
    head -10 "$tmp_files" | while IFS=' ' read -r size_bytes path; do
        # Определяем тип по расширению
        local ext ftype
        ext=$(echo "$path" | awk -F '.' '{print tolower($NF)}')
        case "$ext" in
            exe|msi|bat)        ftype="exe" ;;
            log)                ftype="log" ;;
            conf|cfg|config)    ftype="conf" ;;
            txt|md|sh|py|pl)    ftype="txt" ;;
            tar|gz|bz2|zip|7z|xz|rar|zst) ftype="archive" ;;
            *)                  ftype="$ext" ;;  # или "other"
        esac
        formatted=$(format_size "$size_bytes")
        echo "$path, $formatted, $ftype"
    done | awk '{print NR " - " $0}'
    rm -f "$tmp_files"

    # 6. Топ-10 исполняемых файлов с размером и MD5
    echo "TOP 10 executable files of the maximum size arranged in descending order (path, size and MD5 hash of file):"
    local tmp_exec
    tmp_exec=$(mktemp)
    find "$dir" -type f -executable -printf "%s %p\n" 2>/dev/null | sort -nr > "$tmp_exec"
    head -10 "$tmp_exec" | while IFS=' ' read -r size_bytes path; do
        local hash_val
        if [ -r "$path" ]; then
            hash_val=$(md5sum "$path" 2>/dev/null | awk '{print $1}')
        else
            hash_val="N/A"
        fi
        formatted=$(format_size "$size_bytes")
        echo "$path, $formatted, $hash_val"
    done | awk '{print NR " - " $0}'
    rm -f "$tmp_exec"

    # 7. Время выполнения
    local end_time
    end_time=$(date +%s.%N)
    local elapsed
    elapsed=$(awk -v start="$start_time" -v end="$end_time" 'BEGIN { printf "%.1f", end - start }')
    echo "Script execution time (in seconds) = $elapsed"
}