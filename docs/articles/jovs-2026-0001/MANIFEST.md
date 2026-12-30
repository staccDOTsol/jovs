# Artifact Manifest: `pkg01_n_poset_sat_n3`

- **Author:** Jarett Dunn (`@staccoverflow`)
- **License:** MIT
- **Source Repository:** `https://github.com/staccDOTsol/n-poset-saturation-n3-lean`
- **Pinned Commit:** `37b72028d7a45b25086a7c95d0c4953e400ad455`
- **Toolchain:** Lean `v4.37.1` (`elan run leanprover/lean4:v4.37.1 lean -DautoImplicit=false NSatN3.lean`)
- **Dependencies:** Zero imports (no Mathlib, no Std), zero `set_option`, zero `sorry`, zero `native_decide`, zero custom axioms.
- **Theorem Scope:** End-to-end Lean 4.37.1 formalization of `n + 3 <= sat*(n, N)` for all `n >= 3`. Upper bound `2n` (Ferrara et al., 2017) is prior art and not formalized here.

## Verified Repository File SHA-256 Digests

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `NSatN3.lean` | 228,192 | `00dc6650a6de7252be5f5e735cd790c1ac15d21fdb8c6b554c876fe215dde7eb` |
| `README.md` | 6,429 | `52f73c7a53f9736f599bff81553959537e6f1ca0d89e220fd9b291a3d17b9669` |
| `CHANGELOG.md` | 1,157 | `7279cf2e6b6aa4a66c86d424df3f299f0bb287ba34a9accc758f4bac151762c6` |
| `LICENSE` | 1,068 | `84111ea292edeb60bb1b12dfeedaac679668b24af25c7960bf588a9616248042` |
| `SHA256SUMS.txt` | 393 | `a79a130718a54bcb7e9a825a3d073c133ca5e72e6d9d5e387ad1d1ccb2524823` |

## Upstream Repo Checksum Status

- `SHA256SUMS.txt`: `5/5` OK (`BAD=0`).
- `NSatN3.lean`: `4,543` lines, `178` theorems, `8/8` headline and Section 10 theorems strictly `[propext, Classical.choice, Quot.sound]` per upstream verification.
- Note on bibliography metadata: exact arXiv identifiers (`arXiv:1701.03010`, `arXiv:2003.01621`, `arXiv:2207.03974`, `arXiv:2511.08965v2`) match the repository README; full paper titles in `references.bib` should be confirmed against live arXiv records before formal journal submission.

## Reproduction

```sh
git clone https://github.com/staccDOTsol/n-poset-saturation-n3-lean.git
cd n-poset-saturation-n3-lean && git checkout 37b72028d7a45b25086a7c95d0c4953e400ad455
shasum -a 256 -c SHA256SUMS.txt
elan run leanprover/lean4:v4.37.1 lean -DautoImplicit=false NSatN3.lean
```
