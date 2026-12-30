#!/usr/bin/env bash
set -euo pipefail
bin=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
h=$(mktemp -d)
trap 'rm -rf -- "$h"' EXIT
cd "$h"
mkdir -p .config/{mini,bmini}
printf 'MINI_PROVIDER=openrouter\n' >.config/mini/config
probe() {
    local status=0
    output=$(env -i PATH="$PATH" HOME="$h" "$@" "$bin" -p audit 2>&1 </dev/null) || status=$?
    [[ $status == 1 ]] || { printf '%s\n' "$output"; return 1; }
}
expect_provider() { [[ "$output" == *"no API key for $1:"* ]] || { printf '%s\n' "$output"; return 1; }; }
probe
expect_provider openrouter
printf 'BMINI_PROVIDER=opencode\n' >.config/bmini/config
probe
expect_provider opencode
probe MINI_PROVIDER=openrouter
expect_provider openrouter
probe BMINI_PROVIDER=opencode MINI_PROVIDER=openrouter
expect_provider opencode
printf '%s\n' 'bmini config and environment precedence passed'
