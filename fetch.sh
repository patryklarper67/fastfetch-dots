#!/bin/sh
# Collect system information before starting Python so Fastfetch sees the shell.
set -eu
root=$(dirname "$(readlink -f "$0")")
if ! command -v fastfetch >/dev/null 2>&1; then
    echo 'Install Fastfetch first: sudo pacman -S --needed fastfetch' >&2
    exit 127
fi
panel=$(fastfetch --config "$root/config.jsonc" --pipe false)
exec python3 "$root/render.py" "$@" <<EOF
$panel
EOF
