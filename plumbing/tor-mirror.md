# Mirroring JOVS on Tor v3 & BitTorrent

Every JOVS node is a complete, static, relative-path UI/UX mirror (`1,627,652` bytes total, `114` files). Zero database, zero vendor lock-in.

## 1. BitTorrent (live WebSeeded bundle)
- Torrent file: `docs/plumbing/jovs-vol1-issue1.torrent`
- InfoHash (v1): `775ec51a072344590e146b3c87b878b9caef350d`
- Torrent SHA-256: `efcd882085f90a5c04c3db9e2f81868152b6e8a9813fea672e505f23bed28d17`
- WebSeeds: `https://staccdotsol.github.io/jovs/` and `https://jovs-portal.jarettrsdunn.workers.dev/`

```sh
aria2c --seed-time=0 https://staccdotsol.github.io/jovs/plumbing/jovs-vol1-issue1.torrent
```

## 2. Tor v3 Onion Service (self-host in 30 seconds)
No fake `.onion` is claimed here. To run a real onion mirror of `docs/`:

```sh
git clone --depth 1 https://github.com/staccDOTsol/jovs.git /srv/jovs
python3 -m http.server 8088 --bind 127.0.0.1 --directory /srv/jovs/docs
```

Add to `/etc/tor/torrc`:

```text
HiddenServiceDir /var/lib/tor/jovs_mirror/
HiddenServicePort 80 127.0.0.1:8088
```

Reload Tor (`systemctl reload tor`) and read your live v3 address from `/var/lib/tor/jovs_mirror/hostname`, then submit a PR adding it to `docs/api/v1/mirrors.json`.
