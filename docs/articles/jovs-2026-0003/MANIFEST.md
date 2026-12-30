# Artifact Manifest: `pkg03_hypergrid_2d_exact`

- **Author:** Jarett Dunn (`@staccoverflow`)
- **License:** MIT (all four repositories)
- **Toolchain:** Lean `v4.37.1` (`lean -DautoImplicit=false <file>.lean`)
- **Dependencies:** Zero imports (no Mathlib, no Std), zero `set_option`, zero `sorry`, zero `native_decide`, zero custom axioms across all four files (`5,632` lines total, `194` theorems total; `HypergridN2Exact.lean` has `49` public + `3` private theorems).

## Verified Repositories and File SHA-256 Digests

| Repository | Pinned Commit | Primary Lean File | Bytes | File SHA-256 | Repo `SHA256SUMS.txt` |
| --- | --- | --- | ---: | --- | --- |
| `hypergrid-n2-exact-lean` | `a8dc3ac68bc4ef8b9c379b8c598cb135e4d8f457` | `HypergridN2Exact.lean` | 116,801 | `eadd5f7ec1f37009ae3d1c84351bb10f279e82f5aa28717943fcbc3f0bfa3ec1` | `5/5` OK (`2c8782274c6e`) |
| `hypergrid-d2-2d-exact-lean` | `19bfab1a86b520968cc0007e6c6045ff964da4b9` | `HypergridD2_2DExact.lean` | 59,773 | `27ed7150db6f757ddd24f08f1a6dff807fa3758e0191e80bc961b5aff0e7bf37` | `5/5` OK (`baa9684f2c03`) |
| `hypergrid-ak-2d-exact-lean` | `52c8d54bacdebf868a497fd11ee04754b4659478` | `HypergridAk2DExact.lean` | 64,180 | `fad05981042371b4cf24ec0f40bb4f798ffb047c808d4ebee95acb5e69552c11` | `5/5` OK (`40a0cea73cd8`) |
| `hypergrid-v2-2d-exact-lean` | `923d8bc5c85f9906a59b908d714d9395149e1f91` | `HypergridV2_2DExact.lean` | 51,814 | `e1a9a4d0e94ba75921ef403a550fe6427467e10f4f141b7ab2bf697f64b9c365` | `5/5` OK (`e8f03a0c9352`) |

### Supporting Files Verified (README / CHANGELOG / LICENSE)

- `hypergrid-n2-exact-lean`: `README.md` `78fb760f89de`, `CHANGELOG.md` `a728029b80b7`, `LICENSE` `84111ea292ed`
- `hypergrid-d2-2d-exact-lean`: `README.md` `dea680051d62`, `CHANGELOG.md` `c873f1c68a19`, `LICENSE` `84111ea292ed`
- `hypergrid-ak-2d-exact-lean`: `README.md` `f1e53cbb7c7b`, `CHANGELOG.md` `ac7fb0080fbc`, `LICENSE` `84111ea292ed`
- `hypergrid-v2-2d-exact-lean`: `README.md` `620ee88f0a8a`, `CHANGELOG.md` `66b3fd2b9831`, `LICENSE` `84111ea292ed`

## Checked Axiom Counts (per repository READMEs)

- `HypergridN2Exact.lean`: `11/11` headline checked (`isN2_gives_embedding`: `[propext]`; `10/11` `[propext, Classical.choice, Quot.sound]`).
- `HypergridD2_2DExact.lean`: `14/14` headline checked (all `[propext, Classical.choice, Quot.sound]`).
- `HypergridAk2DExact.lean`: `10/10` headline checked (`ak2Fam_nodup`: `[propext, Quot.sound]`; `9/10` `[propext, Classical.choice, Quot.sound]`).
- `HypergridV2_2DExact.lean`: `16/16` headline checked (all `[propext, Classical.choice, Quot.sound]`).
- Note on bibliography metadata: `arXiv:2604.12641` matches all four READMEs verbatim; full citations for `DI24` and `IJ24D2` should be confirmed against published records before formal journal submission.

## Reproduction

```sh
for pair in \
  "hypergrid-n2-exact-lean:a8dc3ac68bc4ef8b9c379b8c598cb135e4d8f457:HypergridN2Exact.lean" \
  "hypergrid-d2-2d-exact-lean:19bfab1a86b520968cc0007e6c6045ff964da4b9:HypergridD2_2DExact.lean" \
  "hypergrid-ak-2d-exact-lean:52c8d54bacdebf868a497fd11ee04754b4659478:HypergridAk2DExact.lean" \
  "hypergrid-v2-2d-exact-lean:923d8bc5c85f9906a59b908d714d9395149e1f91:HypergridV2_2DExact.lean"; do
  IFS=: read -r repo sha file <<< "$pair"
  git clone "https://github.com/staccDOTsol/$repo.git"
  (cd "$repo" && git checkout "$sha" && shasum -a 256 -c SHA256SUMS.txt && elan run leanprover/lean4:v4.37.1 lean -DautoImplicit=false "$file")
done
```
