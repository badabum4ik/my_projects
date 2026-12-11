#!/usr/bin/env bash
set -euo pipefail

trap 'echo "FAIL: deployment failed at line $LINENO" >&2' ERR

: "${DEPLOY_HOST:?DEPLOY_HOST is required}"

artifact="src/build/DO"
target="deploy@${DEPLOY_HOST}"
key="/home/gitlab-runner/.ssh/do6_deploy"

ssh_options=(
    -i "$key"
    -o IdentitiesOnly=yes
    -o BatchMode=yes
    -o StrictHostKeyChecking=yes
    -o ConnectTimeout=10
    -o ServerAliveInterval=10
    -o ServerAliveCountMax=3
)

if [[ ! -s "$artifact" || ! -x "$artifact" ]]; then
    echo "FAIL: artifact is missing, empty or not executable: $artifact"
    exit 1
fi

if [[ ! -r "$key" ]]; then
    echo "FAIL: SSH private key is not readable: $key"
    exit 1
fi

echo "Uploading artifact to ${DEPLOY_HOST}"

scp "${ssh_options[@]}" "$artifact" "${target}:/home/deploy/incoming/DO"

echo "Installing application"

ssh "${ssh_options[@]}" "$target" 'sudo -n /usr/bin/install -o root -g root -m 0755 /home/deploy/incoming/DO /usr/local/bin/DO'

echo "Checking installed file"

local_hash="$(sha256sum "$artifact")"
local_hash="${local_hash%% *}"

remote_hash="$(
    ssh "${ssh_options[@]}" "$target" 'sha256sum /usr/local/bin/DO'
)"
remote_hash="${remote_hash%% *}"

if [[ "$local_hash" != "$remote_hash" ]]; then
    echo "FAIL: checksum mismatch"
    exit 1
fi

echo "Running smoke test"

output="$(
    ssh "${ssh_options[@]}" "$target" '/usr/local/bin/DO health'
)"

if [[ "$output" != "status=ok" ]]; then
    echo "FAIL: unexpected application output: $output"
    exit 1
fi

echo "PASS: deployment completed"