# Artifact Manifest: `pkg04_park_pham_k8`

- **Author:** Jarett Dunn (`@staccoverflow`)
- **License:** MIT
- **Source Repository:** `https://github.com/staccDOTsol/park-pham-k12` *(note: repository slug reflects the initial `K = 12` release and lags the headline `K = 8` theorem)*
- **Pinned Commit:** `9a8ce288a861188bbb14b3c831eb440692be473b`
- **Headline Result:** `K <= 8` (base-2 log; `K_ln <= 11.5416`; `6.000x` reduction vs Bell 2023 Theorem 3 `K = 48`).
- **Verification Model:** Hybrid: standalone zero-import Lean `v4.37.1` arithmetic/DP-soundness core (`ParkPhamK8.lean`) + zero-`float`, 60-digit directed-rounding `Decimal` full legal-path halving-tree DP certificate (`certify_pp_k8_fulltree.py`), built on top of Bell (2023, `arXiv:2210.03691v2`) Proposition 4.
- **Explicit Hold Notice:** `K = 7` (`certify_pp_k7_tree.py`) is **on HOLD** due to its Case 1 greedy-path assumption; `K = 9` and `K = 10` carry the same Case 1 note. Only `K = 8` (`certify_pp_k8_fulltree.py`, `909` boxes) and `K = 12` (`certify_pp_k12.py`, `12,348` pairs, uniform `rho`) are claimed as path-assumption-free verified bounds.
- **Metadata Reconciliation Note:** `cert_pp_k8_fulltree.json` records `elapsed_s: 77.55` (the repository README text cites `78.21s` from an earlier run); this package cites the exact SHA-256-verified JSON value `77.55 s`.

## Key Verified Repository File SHA-256 Digests (`SHA256SUMS.txt`: `27/27` OK)

| File | Bytes | SHA-256 | Role |
| --- | ---: | --- | --- |
| `ParkPhamK8.lean` | 5,157 | `43da553c91973146ad2963ece2312292cb2f4dcc1b755dee04236145161f7a5c` | Headline Lean 4.37.1 core (139 L, 10/11 zero-axiom, 1 std-3) |
| `certify_pp_k8_fulltree.py` | 21,956 | `708afe2ccfbcb58afd8e7bf5dfa9f3c23c3a62ad877a97a502d202a6ebabfe3a` | Headline full-tree zero-float certifier (`AST_FLOATS: []`) |
| `cert_pp_k8_fulltree.json` | 681 | `4dc878c94a05a969a27e8aea87fbee7c5bbd70a6e422cae2479b9b5e03dff2b3` | Headline certified output (`909` boxes, `max=0.99999137`, `77.55s`) |
| `ParkPhamK12.lean` | 18,843 | `27307765901d24c8da9a0acef787db892a1fd76eab113f85d007ef5670278937` | Baseline `K = 12` Lean 4.37.1 core (440 L) |
| `certify_pp_k12.py` | 9,401 | `8fad3a1699799df97b862ed1571515e1604f8058bdd3b4c15310163941736318` | `K = 12` uniform-`rho` certifier (`AST_FLOATS: []`) |
| `cert_pp_k12.json` | 1,020 | `f97f79dee6059f11a19e8cfc6b1c01a88a651ff361388da25a5c3b1f685b9650` | `K = 12` output (`12,348` pairs, `3.99s`) |
| `ParkPhamK10.lean` | 8,462 | `6b666461d0bf874873b4575ea258a61a43f52814e5cc3d13abf2df20ab403f9d` | Audit trail (`K = 10`, Case 1 note) |
| `ParkPhamK9.lean` | 7,122 | `70adf2c4a424dbd602e848ab26ea2b8f5cd9bc4036efa6dce153f764f3ba141f` | Audit trail (`K = 9`, Case 1 note) |
| `ParkPhamK7.lean` | 4,612 | `7ccff6bf480155f70ffbd677fa0eaaa66821b2e08e16670a77da80bc3342b5ce` | Audit trail (`K = 7`, **HOLD** on Case 1 greedy path) |
| `ASSUMPTIONS.md` | 4,516 | `31a93fcba4c6b5071d831f3553bfd353741c9c50df0f75fb62513a9b176cc9a0` | Prior-art & derivation assumptions |
| `SHA256SUMS.txt` | 2,233 | `5964cf7ccd8c9b1d16320fae71db051953f710854d1279da25057c8d550cd064` | Repo checksum manifest (`27/27` OK) |

## Bibliography Note

Exact arXiv identifiers (`arXiv:2203.17207`, `arXiv:2210.03691v2`, `arXiv:2303.02144`) match `ASSUMPTIONS.md` verbatim; verify full journal titles and author initials against live arXiv/journal records before formal submission.

## Reproduction

```sh
git clone https://github.com/staccDOTsol/park-pham-k12.git
cd park-pham-k12 && git checkout 9a8ce288a861188bbb14b3c831eb440692be473b
shasum -a 256 -c SHA256SUMS.txt
elan run leanprover/lean4:v4.37.1 lean -DautoImplicit=false ParkPhamK8.lean
python3 certify_pp_k8_fulltree.py
```
