#!/usr/bin/env bash
# Serves a cookbook game in the browser with ttyd, as a systemd service.
# Run on the VM:  ~/serve-game.sh [game-dir] [port]
set -euo pipefail

game_dir="${1:-$HOME/01-yokai-night}"
port="${2:-7681}"

sudo apt-get install -y -qq ttyd >/dev/null
# The Ubuntu package starts its own ttyd on port 7681: turn it off.
sudo systemctl disable --now ttyd.service >/dev/null 2>&1 || true

sudo tee /etc/systemd/system/yokai-web.service >/dev/null <<UNIT
[Unit]
Description=Cookbook game web terminal (ttyd)
After=network-online.target

[Service]
User=$USER
WorkingDirectory=$game_dir
Environment=TERM=xterm-256color
ExecStart=/usr/bin/ttyd --port $port --writable --max-clients 4 \\
  -t titleFixed=Yokai-Night -t fontSize=16 -t disableLeaveAlert=true \\
  -t 'theme={"background":"#06060e"}' \\
  $game_dir/play.sh
Restart=always

[Install]
WantedBy=multi-user.target
UNIT

sudo systemctl daemon-reload
sudo systemctl enable --now yokai-web.service
sudo systemctl restart yokai-web.service
echo "Serving $game_dir on port $port"
