#!/usr/bin/env bash
set -euo pipefail

wait_for_tcp() {
    local host="$1" port="$2" deadline=$((SECONDS + 120))
    until (exec 3<>"/dev/tcp/$host/$port") 2>/dev/null; do
        if (( SECONDS >= deadline )); then
            printf 'Timed out waiting for %s:%s\n' "$host" "$port" >&2
            return 1
        fi
        sleep 1
    done
}

if [[ -n "${POSTGRES_HOST:-}" ]]; then
    wait_for_tcp "$POSTGRES_HOST" "${POSTGRES_PORT:-5432}"
fi
if [[ -n "${RABBIT_MQ_HOST:-}" ]]; then
    wait_for_tcp "$RABBIT_MQ_HOST" "${RABBIT_MQ_PORT:-5672}"
fi
exec java -jar /app/app.jar
