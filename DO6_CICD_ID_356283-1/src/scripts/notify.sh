#!/usr/bin/env bash
set -euo pipefail

job="${CI_JOB_NAME:-unknown}"
status="${CI_JOB_STATUS:-unknown}"

case "${job}:${status}" in
  build_app:failed|code_style:failed|integration_tests:failed)
    ci="ошибка в задании ${job}"
    cd="не запускался"
    ;;

  integration_tests:success)
    ci="успешно"
    cd="ожидает ручного запуска"
    ;;

  deploy_app:success)
    ci="успешно"
    cd="успешно"
    ;;

  deploy_app:failed)
    ci="успешно"
    cd="ошибка в задании deploy_app"
    ;;

  *)
    echo "No notification needed for ${job}: ${status}"
    exit 0
    ;;
esac

: "${TELEGRAM_BOT_TOKEN:?TELEGRAM_BOT_TOKEN is required}"
: "${TELEGRAM_CHAT_ID:?TELEGRAM_CHAT_ID is required}"

message="$(
  printf '%s\n' \
    "DO6 CI/CD" \
    "" \
    "Проект: ${CI_PROJECT_PATH}" \
    "Ветка: ${CI_COMMIT_REF_NAME}" \
    "Коммит: ${CI_COMMIT_SHORT_SHA}" \
    "" \
    "CI: ${ci}" \
    "CD: ${cd}" \
    "" \
    "Pipeline: ${CI_PIPELINE_URL}" \
    "Job: ${CI_JOB_URL}"
)"

response="$(
  curl --fail --silent --show-error \
    --connect-timeout 10 \
    --max-time 20 \
    --request POST \
    "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
    --data-urlencode "chat_id=${TELEGRAM_CHAT_ID}" \
    --data-urlencode "text=${message}"
)"

if printf '%s' "$response" | jq -e '.ok == true' > /dev/null; then
  echo "PASS: Telegram notification sent"
else
  echo "FAIL: Telegram did not confirm message delivery" >&2
  exit 1
fi