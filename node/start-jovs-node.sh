#!/usr/bin/env bash
set -euo pipefail
# Every JOVS node does all transports + verification in one symmetric command:
# HTTPS/HTTP static UI mirror + BitTorrent seed + Tor v3 onion + IPFS pin + OpenTimestamps + receipts verifier.
REPO_DIR="${JOVS_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
PORT="${JOVS_PORT:-8088}"

echo "[1/5] Running offline verifier (receipts.py)..."
python3 "$REPO_DIR/scripts/receipts.py"

echo "[2/5] Starting full static UI/UX + JSON/XML mirror on 127.0.0.1:$PORT ..."
python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$REPO_DIR/docs" >/tmp/jovs-http.log 2>&1 &
HTTP_PID=$!
trap 'kill $HTTP_PID 2>/dev/null || true' EXIT

echo "[3/5] Optional BitTorrent seed (if aria2c installed)..."
if command -v aria2c >/dev/null 2>&1 && [ -f "$REPO_DIR/docs/plumbing/jovs-vol1-issue1.torrent" ]; then
  aria2c --dir="$REPO_DIR/docs" --seed-ratio=0.0 --bt-enable-lpd=true "$REPO_DIR/docs/plumbing/jovs-vol1-issue1.torrent" >/tmp/jovs-bt.log 2>&1 &
  echo "  -> aria2c seeding started"
else
  echo "  -> skip (install aria2c to seed docs/plumbing/jovs-vol1-issue1.torrent)"
fi

echo "[4/5] Optional Tor v3 onion mirror (if tor installed)..."
if command -v tor >/dev/null 2>&1; then
  TOR_DIR="${JOVS_TOR_DIR:-$HOME/.jovs-tor}"
  mkdir -p "$TOR_DIR/hs"
  chmod 700 "$TOR_DIR" "$TOR_DIR/hs"
  cat > "$TOR_DIR/torrc" <<EOF
DataDirectory $TOR_DIR/data
HiddenServiceDir $TOR_DIR/hs
HiddenServicePort 80 127.0.0.1:$PORT
Log notice file $TOR_DIR/tor.log
EOF
  mkdir -p "$TOR_DIR/data" && chmod 700 "$TOR_DIR/data"
  tor -f "$TOR_DIR/torrc" >/tmp/jovs-tor.log 2>&1 &
  echo "  -> Tor v3 starting (hostname will appear in $TOR_DIR/hs/hostname)"
else
  echo "  -> skip (install tor to expose a v3 .onion mirror)"
fi

echo "[5/5] Optional IPFS + OpenTimestamps anchors..."
command -v ipfs >/dev/null 2>&1 && ipfs add -rQ "$REPO_DIR/docs" || echo "  -> ipfs not installed (skip CID pin)"
command -v ots >/dev/null 2>&1 && ots stamp "$REPO_DIR/docs/api/v1/release-chain.json" || echo "  -> ots not installed (skip Bitcoin OpenTimestamps anchor)"

echo "JOVS symmetric node running on http://127.0.0.1:$PORT (Ctrl+C to stop)"
wait $HTTP_PID
