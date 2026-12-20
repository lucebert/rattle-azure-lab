#!/usr/bin/env bash
# Launches Yokai Night in raw terminal mode and always restores the terminal.
# Rattle's std can read terminal settings (TCGETS) but not change them, so the
# shell does it.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bin="${YOKAI_BIN:-}"
if [[ -z "$bin" ]]; then
  for candidate in "$here/yokai-night" "$here/target/release/yokai-night"; do
    if [[ -x "$candidate" ]]; then bin="$candidate"; break; fi
  done
fi
if [[ -z "$bin" ]]; then
  echo "Build the game first (see README.md), or set YOKAI_BIN." >&2
  exit 1
fi

saved="$(stty -g)"
trap 'stty "$saved"; printf "\033[0m\033[?25h\033[?1049l"' EXIT
stty raw -echo
COLUMNS="$(tput cols)" LINES="$(tput lines)" "$bin"
