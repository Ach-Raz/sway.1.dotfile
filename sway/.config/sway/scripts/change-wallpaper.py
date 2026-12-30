#!/usr/bin/env python3
import json
import os
import subprocess
import sys
import uuid
from pathlib import Path


WALLPAPER_DIR = Path.home() / "Downloads"
CURRENT_WALLPAPER = Path.home() / ".config/sway/current-wallpaper"
IMAGE_SUFFIXES = {
    ".avif",
    ".bmp",
    ".gif",
    ".heic",
    ".jpeg",
    ".jpg",
    ".png",
    ".svg",
    ".tif",
    ".tiff",
    ".webp",
}


def choose_wallpaper():
    images = sorted(
        path
        for path in WALLPAPER_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
    )
    if not images:
        print(f"No supported images found in {WALLPAPER_DIR}.", file=sys.stderr)
        raise SystemExit(1)

    current = CURRENT_WALLPAPER.resolve()
    labels = {}
    entries = []
    for image in images:
        label = f"{image.name}{' [current]' if image.resolve() == current else ''}"
        labels[label] = image
        entries.append(f"{label}\0icon\x1fthumbnail://{image}\n")

    result = subprocess.run(
        [
            "rofi",
            "-dmenu",
            "-i",
            "-show-icons",
            "-p",
            "Wallpaper",
            "-format",
            "{s}",
            "-theme-str",
            "element-icon { size: 6em; }",
        ],
        input="".join(entries),
        capture_output=True,
        text=True,
    )
    if result.returncode == 1:
        return None
    if result.returncode:
        raise RuntimeError(f"Rofi failed: {result.stderr.strip()}")

    label = result.stdout.strip()
    if label not in labels:
        raise RuntimeError(f"Rofi returned an unknown wallpaper choice: {label!r}")
    return labels[label]


def set_wallpaper(image):
    temporary_link = CURRENT_WALLPAPER.with_name(
        f".current-wallpaper-{uuid.uuid4().hex}"
    )
    try:
        temporary_link.symlink_to(image.resolve())
        os.replace(temporary_link, CURRENT_WALLPAPER)
    finally:
        temporary_link.unlink(missing_ok=True)

    result = subprocess.run(
        ["swaymsg", "output", "*", "bg", str(CURRENT_WALLPAPER), "fill"],
        check=True,
        capture_output=True,
        text=True,
    )
    replies = json.loads(result.stdout)
    if any(not reply.get("success", False) for reply in replies):
        raise RuntimeError(f"Sway could not set the wallpaper: {result.stdout.strip()}")


if __name__ == "__main__":
    selected = choose_wallpaper()
    if selected:
        set_wallpaper(selected)
