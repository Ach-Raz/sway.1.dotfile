#!/usr/bin/env python3

import json
import re
import sys
from pathlib import Path


NOTES_DIR = Path.home() / "Documents" / "Notes"
TASK_PATTERN = re.compile(r"^\s*[-*+]\s+\[([ xX])\]\s+(.+?)\s*$")


def emit(text, tooltip):
    print(json.dumps({"text": text, "tooltip": tooltip}, ensure_ascii=False))


def main():
    pending = []
    completed = 0

    if NOTES_DIR.exists():
        for note_path in sorted(NOTES_DIR.rglob("*.md")):
            try:
                lines = note_path.read_text(encoding="utf-8").splitlines()
            except OSError as error:
                print(f"notes-status.py: cannot read {note_path}: {error}", file=sys.stderr)
                emit(" ⚠", f"Impossibile leggere la nota {note_path.name}")
                return

            note_name = note_path.relative_to(NOTES_DIR).as_posix()
            for line in lines:
                match = TASK_PATTERN.match(line)
                if not match:
                    continue
                task = match.group(2).strip()
                if not task:
                    continue
                if match.group(1).lower() == "x":
                    completed += 1
                else:
                    pending.append(f"□ {task}  ·  {note_name}")

    if pending:
        tooltip = f"DA FARE ({len(pending)})\n" + "\n".join(pending)
        emit(f" {len(pending)}", tooltip)
    elif completed:
        emit("", f"Tutte le attività sono completate ({completed}).")
    else:
        emit("", "Nessuna attività. Aggiungi una riga - [ ] attività nelle note.")


if __name__ == "__main__":
    main()
