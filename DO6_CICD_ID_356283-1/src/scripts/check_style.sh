#!/usr/bin/env bash
set -euo pipefail

echo "Checking code style"
clang-format-18 --version

if clang-format-18 \
    --style=file \
    --dry-run \
    --Werror \
    --verbose \
    src/code-samples/main.c; then
    echo "PASS: code style"
else
    echo "FAIL: code style"
    exit 1
fi