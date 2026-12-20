#!/usr/bin/env bash
# Builds the proved game and installs it as ./akari, the binary play.sh runs.
# There is no unproved build: if a proof fails, nothing is installed.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here"
bazel build //app:akari
install -m 755 bazel-bin/app/akari "$here/akari.new"
mv -f "$here/akari.new" "$here/akari"
echo "Installed the proved build as $here/akari"
