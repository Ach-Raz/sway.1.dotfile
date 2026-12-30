#!/usr/bin/env python3
import json
import subprocess
import sys
import time
from pathlib import Path


APP_ID = "study-quick-notes"
NOTES_FILE = Path.home() / ".local/share/quick-notes.md"


def sway_tree():
    result = subprocess.run(
        ["swaymsg", "-t", "get_tree"],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


def find_window(node):
    if node.get("app_id") == APP_ID:
        return node
    for child in node.get("nodes", []) + node.get("floating_nodes", []):
        found = find_window(child)
        if found:
            return found
    return None


def sway_command(command):
    result = subprocess.run(
        ["swaymsg", command],
        check=True,
        capture_output=True,
        text=True,
    )
    replies = json.loads(result.stdout)
    if any(not reply.get("success", False) for reply in replies):
        raise RuntimeError(f"Sway command failed: {command}: {result.stdout.strip()}")


def toggle_existing(window):
    if window.get("visible"):
        sway_command(f'[app_id="{APP_ID}"] move scratchpad')
    else:
        sway_command(f'[app_id="{APP_ID}"] scratchpad show')


def main():
    window = find_window(sway_tree())
    if window:
        toggle_existing(window)
        return

    NOTES_FILE.parent.mkdir(parents=True, exist_ok=True)
    NOTES_FILE.touch(exist_ok=True)
    subprocess.Popen(
        [
            "foot",
            f"--app-id={APP_ID}",
            "--title=Quick Notes",
            "--window-size-chars=88x28",
            "nano",
            str(NOTES_FILE),
        ],
        start_new_session=True,
    )

    for _ in range(50):
        window = find_window(sway_tree())
        if window:
            sway_command(f'[app_id="{APP_ID}"] scratchpad show')
            return
        time.sleep(0.1)

    print("Quick Notes window did not appear in Sway.", file=sys.stderr)
    raise SystemExit(1)


if __name__ == "__main__":
    main()
