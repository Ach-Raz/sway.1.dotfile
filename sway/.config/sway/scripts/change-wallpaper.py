#!/usr/bin/env python3
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
import subprocess
import sys
import uuid
from pathlib import Path


WALLPAPER_DIR = Path.home() / "Downloads"
CURRENT_WALLPAPER = Path.home() / ".config/sway/current-wallpaper"
THUMBNAIL_CACHE = Path(
    os.environ.get("XDG_CACHE_HOME", str(Path.home() / ".cache"))
) / "sway-wallpaper-picker"
THUMBNAIL_SIZE = 88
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
ROFI_GRID_THEME = """
window {
    width: 720px;
    border: 1px solid;
    border-color: #c5a059;
    border-radius: 12px;
    background-color: #101010;
}
mainbox {
    spacing: 10px;
    padding: 14px;
}
inputbar {
    border: 1px solid;
    border-color: #8c6b31;
    border-radius: 8px;
    background-color: #15130f;
}
listview {
    columns: 4;
    lines: 4;
    spacing: 8px;
}
element {
    orientation: vertical;
    children: ["element-icon", "element-text"];
    spacing: 6px;
    padding: 8px;
    border-radius: 8px;
}
element normal.normal {
    background-color: transparent;
    text-color: #f4efe6;
}
element-icon {
    size: 88px;
    horizontal-align: 0.5;
}
element-text {
    width: 10em;
    horizontal-align: 0.5;
    text-color: #f4efe6;
}
element selected.normal {
    border: 1px solid;
    border-color: #c5a059;
    background-color: #211b11;
}
"""


def generate_thumbnail(image):
    stat = image.stat()
    fingerprint = f"{image.resolve()}:{stat.st_mtime_ns}:{stat.st_size}:{THUMBNAIL_SIZE}"
    thumbnail_name = f"{hashlib.sha256(fingerprint.encode()).hexdigest()}.png"
    thumbnail = THUMBNAIL_CACHE / thumbnail_name
    if thumbnail.is_file() and thumbnail.stat().st_size:
        return thumbnail

    temporary = thumbnail.with_name(f".{thumbnail.stem}-{uuid.uuid4().hex}.png")
    try:
        subprocess.run(
            [
                "glycin-thumbnailer",
                "--input",
                image.resolve().as_uri(),
                "--output",
                str(temporary),
                "--size",
                str(THUMBNAIL_SIZE),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        os.replace(temporary, thumbnail)
    except subprocess.CalledProcessError as error:
        details = error.stderr.strip() or error.stdout.strip()
        print(f"Could not preview {image.name}: {details}", file=sys.stderr)
        return None
    finally:
        temporary.unlink(missing_ok=True)
    return thumbnail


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
    THUMBNAIL_CACHE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as workers:
        thumbnails = list(workers.map(generate_thumbnail, images))

    labels = {}
    entries = []
    for image, thumbnail in zip(images, thumbnails):
        label = f"{image.name}{' [current]' if image.resolve() == current else ''}"
        labels[label] = image
        icon = str(thumbnail) if thumbnail else "image-x-generic"
        entries.append(f"{label}\0icon\x1f{icon}\n")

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
            ROFI_GRID_THEME,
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
