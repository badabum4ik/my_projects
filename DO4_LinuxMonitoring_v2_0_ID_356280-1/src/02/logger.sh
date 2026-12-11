#!/bin/bash

LOG_FILE="$(dirname "$0")/log_$(date +'%d.%m.%Y_%H-%M-%S').log"

init_log() {
    : > "$LOG_FILE"
}

get_creation_time() {
    local path="$1"

    if stat --version >/dev/null 2>&1; then
        date -d "@$(stat -c '%Y' "$path")" "+%d.%m.%Y %H:%M:%S"
    else
        stat -f "%Sm" -t "%d.%m.%Y %H:%M:%S" "$path"
    fi
}

log_folder() {
    local path="$1"

    echo "${path} | $(get_creation_time "$path")" >> "$LOG_FILE"
}

log_file() {
    local path="$1"
    local size="$2"

    echo "${path} | $(get_creation_time "$path") | ${size} MB" >> "$LOG_FILE"
}
