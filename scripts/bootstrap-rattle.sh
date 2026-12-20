#!/usr/bin/env bash
# Builds the Rattle toolchain (4 to 6 hours on 12+ cores, 32 GiB of RAM).
# Run it inside tmux:  tmux new -s bootstrap ~/bootstrap-rattle.sh
set -euo pipefail

# shellcheck disable=SC1091
source "$HOME/.cargo/env"

cd "$HOME/rattle/rattle"
(cd ../antt && rustup target add x86_64-unknown-linux-musl)

echo "Bootstrap started: $(date)" | tee "$HOME/bootstrap.log"
./bootstrap.sh 2>&1 | tee -a "$HOME/bootstrap.log"
echo "Bootstrap finished: $(date) -> $HOME/rattle/rattle/build/rattle" | tee -a "$HOME/bootstrap.log"
