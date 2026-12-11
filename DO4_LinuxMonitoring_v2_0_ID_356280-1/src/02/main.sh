#!/bin/bash

START_TIME=$(date +"%F %T")
START_SEC=$(date +%s)

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

source "$SCRIPT_DIR/logger.sh"
source "$SCRIPT_DIR/validation.sh"
source "$SCRIPT_DIR/generator.sh"
source "$SCRIPT_DIR/creator.sh"

if [[ $# -ne 3 ]]; then
    echo "Ошибка: необходимо передать 3 параметра"
    exit 1
fi

FOLDER_LETTERS="$1"
FILE_PATTERN="$2"
FILE_SIZE="$3"
errors=0

check_arguments \
    "$FOLDER_LETTERS" \
    "$FILE_PATTERN" \
    "$FILE_SIZE"

if ((errors > 0)); then
    exit 1
fi

init_log
create_structure

END_TIME=$(date +"%F %T")
END_SEC=$(date +%s)

ELAPSED=$((END_SEC - START_SEC))

echo "Start time : $START_TIME"
echo "End time   : $END_TIME"
echo "Duration   : ${ELAPSED} sec"

{
    echo
    echo "Start time : $START_TIME"
    echo "End time   : $END_TIME"
    echo "Duration   : ${ELAPSED} sec"
} >> "$LOG_FILE"