# Every Node Does All: Symmetric JOVS Node

One command runs every transport and verification role together (zero privileged hub):

```sh
./node/start-jovs-node.sh
```

- **HTTP/HTTPS mirror:** full static UI/UX + JATS 1.3 XML + JSON APIs (`docs/`)
- **BitTorrent v1 seed:** `docs/plumbing/jovs-vol1-issue1.torrent` via `aria2c` (when installed)
- **Tor v3 `.onion` mirror:** local `HiddenServicePort 80` via `tor` (when installed; real address written to `~/.jovs-tor/hs/hostname`, never faked)
- **IPFS CID pin:** `ipfs add -rQ docs/` (when installed)
- **OpenTimestamps anchor:** `ots stamp docs/api/v1/release-chain.json` (when installed; free Bitcoin proof of the append-only chain root)
- **Verifier:** runs `scripts/receipts.py` on boot before serving
