#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

source "$SCRIPT_DIR/logger.sh"
source "$SCRIPT_DIR/validation.sh"
source "$SCRIPT_DIR/generator.sh"
source "$SCRIPT_DIR/creator.sh"

if [[ $# -ne 6 ]]; then
    echo "Ошибка: необходимо передать 6 параметров"
    exit 1
fi

TARGET_PATH="$1"
FOLDER_COUNT="$2"
FOLDER_LETTERS="$3"
FILES_COUNT="$4"
FILE_PATTERN="$5"
FILE_SIZE="$6"
errors=0

check_arguments \
    "$TARGET_PATH" \
    "$FOLDER_COUNT" \
    "$FOLDER_LETTERS" \
    "$FILES_COUNT" \
    "$FILE_PATTERN" \
    "$FILE_SIZE"

if ((errors > 0)); then
    exit 1
fi

init_log
create_structure
