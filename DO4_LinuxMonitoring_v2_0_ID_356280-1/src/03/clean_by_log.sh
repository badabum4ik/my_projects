#!/usr/bin/env bash
set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"

# shellcheck source=common.sh
source "$SCRIPT_DIR/common.sh"

log_file=$(resolve_log_file)

log_info "Используется лог Part 2: $log_file"

load_log_records "$log_file"

indices=()

for ((i = 0; i < ${#LOG_PATHS[@]}; i++)); do
    indices+=("$i")
done

delete_indices indices