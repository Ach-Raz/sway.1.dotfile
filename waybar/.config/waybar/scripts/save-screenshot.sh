#!/usr/bin/env bash
set -euo pipefail

screenshot_dir="$HOME/Pictures/Screenshots"

if ! command -v grim >/dev/null 2>&1; then
    notify-send --app-name=Waybar --icon=dialog-warning -u critical \
        "Screenshot unavailable" "Install grim to capture the screen."
    exit 127
fi

mkdir -p "$screenshot_dir"
file="$screenshot_dir/screenshot_$(date +'%Y-%m-%d_%H-%M-%S_%N').png"

if grim "$file"; then
    notify-send --app-name=Waybar --icon=camera-photo -t 3000 \
        "Screenshot saved" "$file"
else
    notify-send --app-name=Waybar --icon=dialog-error -u critical \
        "Screenshot failed" "grim could not capture the screen."
    exit 1
fi
