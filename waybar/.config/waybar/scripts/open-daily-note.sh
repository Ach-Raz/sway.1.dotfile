#!/usr/bin/env bash
set -euo pipefail

notes_dir="$HOME/Documents/Notes"
note="$notes_dir/$(date +%F).md"

mkdir -p "$notes_dir"
if [[ ! -e "$note" ]]; then
    printf '# Nota giornaliera - %s\n\n## Attività\n<!-- Usa - [ ] da fare e - [x] completata. -->\n\n## Appunti\n' "$(date +%F)" > "$note"
elif ! grep -q '^## Attività$' "$note"; then
    printf '\n## Attività\n<!-- Usa - [ ] da fare e - [x] completata. -->\n' >> "$note"
fi

exec zeditor "$note"
