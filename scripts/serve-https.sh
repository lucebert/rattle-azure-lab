#!/usr/bin/env bash
# Publishes the game's web terminal on a DNS name over HTTPS, with Caddy in front of ttyd.
# Caddy gets and renews a Let's Encrypt certificate by itself, redirects HTTP to HTTPS and
# passes the websocket through. ttyd keeps listening on its own port, which the NSG leaves
# closed to the world.
# Needs, in Terraform: dns_label set and public_web = true (ports 80 and 443 open).
# Run on the VM:  ~/serve-https.sh <fqdn> [ttyd-port]
#   e.g.          ~/serve-https.sh akari.swedencentral.cloudapp.azure.com
set -euo pipefail

fqdn="${1:?usage: serve-https.sh <fqdn> [ttyd-port]}"
port="${2:-7681}"

sudo apt-get update -qq
sudo apt-get install -y -qq caddy >/dev/null

sudo tee /etc/caddy/Caddyfile >/dev/null <<CADDY
$fqdn {
	reverse_proxy 127.0.0.1:$port
	header {
		Strict-Transport-Security "max-age=31536000"
		X-Content-Type-Options nosniff
		Referrer-Policy no-referrer
	}
}
CADDY

sudo systemctl enable caddy >/dev/null
sudo systemctl reload caddy || sudo systemctl restart caddy
echo "Serving https://$fqdn -> 127.0.0.1:$port"
