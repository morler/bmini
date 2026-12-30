#!/usr/bin/env bash
# Requires tmux. Run with: bash tests/tty-newline.sh /path/to/bmini
set -euo pipefail

binary=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
tmp=$(mktemp -d)
export BMINI_TEST_BINARY="$binary" BMINI_TEST_TMP="$tmp"
export TMUX=
terminal() { tmux -u -S "$tmp/socket" "$@"; }
cleanup() {
    terminal kill-server 2>/dev/null || true
    rm -rf -- "$tmp"
}
trap cleanup EXIT

wait_for() {
    for ((i = 0; i < 100; i++)); do
        if "$@"; then return; fi
        sleep 0.05
    done
    printf 'Timed out: %s\n' "$*" >&2
    terminal capture-pane -p >&2
    return 1
}

screen_has() { terminal capture-pane -p | grep -E -- "$1" >/dev/null; }
row_is() { [[ $(terminal capture-pane -p | sed -n "$1p") == "$2" ]]; }
cursor_is() { [[ $(terminal list-panes -F '#{cursor_x},#{cursor_y}') == "$1" ]]; }

start() {
    local suffix=$1 redirect=$2
    terminal -f /dev/null new-session -d -x 40 -y 22 -c "$tmp" \
        "exec env -i PATH=\"\$PATH\" HOME=\"\$BMINI_TEST_TMP/home-$suffix\" MINI_NO_UPDATE_CHECK=1 MINI_API_KEY=test MINI_BASE_URL=http://127.0.0.1:1/v1 \"\$BMINI_TEST_BINARY\" $redirect"
    wait_for screen_has 'trust folder'
    terminal send-keys Down Enter
}

start terminal ''
wait_for screen_has 'thinking'
terminal send-keys C-l
terminal send-keys -l ABC
terminal send-keys M-Enter
terminal send-keys -l DEF
wait_for row_is 2 DEF
cursor_is 3,1

terminal send-keys C-c C-l
wait_for row_is 2 ''
terminal set-buffer $'ABC\nDEF'
terminal paste-buffer -p
wait_for row_is 2 DEF
cursor_is 3,1

terminal send-keys C-c C-l
wait_for row_is 2 ''
terminal send-keys -l 12345678901234567890123456789012345678
terminal send-keys M-Enter
terminal send-keys -l X
wait_for row_is 2 X
cursor_is 1,1

terminal send-keys C-c C-l
terminal send-keys -l /help
terminal send-keys Enter
wait_for screen_has '^/quit'
screen_has '^/help'
terminal kill-server

log=$tmp/help.stderr
start redirected '2>help.stderr'
wait_for grep -q thinking "$log"
terminal send-keys -l /help
terminal send-keys Enter
wait_for grep -q '^/quit' "$log"
grep -q $'^/help\tlist commands and notes$' "$log"
if grep -q $'\r' "$log"; then
    echo 'Redirected stderr must retain LF without CR' >&2
    exit 1
fi
printf 'TTY newline regression passed\n'
