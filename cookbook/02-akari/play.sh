#!/usr/bin/env bash
# Runs AKARI in this terminal: raw, non-blocking keys, and the terminal's size in COLUMNS/LINES.
# The terminal is put back as it was on exit, whatever happens.
set -u

here="$(cd "$(dirname "$0")" && pwd)"
bin="${AKARI_BIN:-}"
if [[ -z "$bin" ]]; then
  for candidate in "$here/akari" "$here/bazel-bin/app/akari" "$here/bazel-bin/app/akari_unproved"; do
    if [[ -x "$candidate" ]]; then bin="$candidate"; break; fi
  done
fi
if [[ -z "$bin" ]]; then
  echo "No akari binary found. Build it with: bazel build //app:akari_unproved" >&2
  exit 1
fi

saved="$(stty -g)"
restore() { stty "$saved"; printf '\033[0m\033[?25h'; }
trap restore EXIT INT TERM

read -r lines cols < <(stty size)
stty raw -echo min 0 time 0
COLUMNS="$cols" LINES="$lines" "$bin"
