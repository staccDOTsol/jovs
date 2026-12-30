# Artifact Manifest: `pkg02_akp_poset_sat`

- **Author:** Jarett Dunn (`@staccoverflow`)
- **License:** MIT
- **Source Repository:** `https://github.com/staccDOTsol/akp-poset-saturation-lean`
- **Pinned Commit:** `dd987e161a42875f3112b3c7b02ed388349221d9`
- **Toolchain:** Lean `v4.37.1` (`elan run leanprover/lean4:v4.37.1 lean -DautoImplicit=false AkPSat.lean`)
- **Dependencies:** Zero imports (no Mathlib, no Std), zero `set_option`, zero `sorry`, zero `native_decide`, zero custom axioms.
- **Theorem Scope:** End-to-end Lean 4.37.1 proof of `n + 1 <= sat*(n, A_k * P)` and `n + 1 <= sat*(n, P * A_k)` for all finite posets `P` (including empty), all `k >= 2`, and all `n >= 1`.

## Verified Repository File SHA-256 Digests

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `AkPSat.lean` | 54,643 | `19f1a66c1dd3166307438ff866abe616088c2bdfc53d4cb085464ffed952977b` |
| `README.md` | 7,788 | `3ffdc6befa2f5586befe9e5b893976431acf633fb8ca634dd5e9691e3f048ffe` |
| `CHANGELOG.md` | 1,158 | `8cc0d21b7702ee1aa91a527acf55c9beac0bb859bce24416f76454feabf092e2` |
| `LICENSE` | 1,068 | `84111ea292edeb60bb1b12dfeedaac679668b24af25c7960bf588a9616248042` |
| `SHA256SUMS.txt` | 393 | `d1468bb8fb54d7b7d5e8967f6c8ce390dfffa52e642145469a56320d75c59478` |

## Upstream Repo Checksum Status

- `SHA256SUMS.txt`: `5/5` OK (`BAD=0`).
- `AkPSat.lean`: `1,088` lines, `46` theorems, `10/10` headline theorems strictly `[propext, Classical.choice, Quot.sound]`.
- Note on bibliography metadata: `arXiv:2509.10294v1` (Ivan and Jaffe, *Saturation for Sums of Posets and Antichains*, *European J. Combin.* 138, 104421), `arXiv:2507.08353` (Brownlie and Jaffe, *The Induced Saturation Number for $V_3$ is Linear*), `arXiv:2003.01621` (sole-author Maria-Romina Ivan, *Saturation for the Butterfly Poset*, *Mathematika* 66(3), 806 to 817, split cleanly from Ferrara et al. 2017, *Discrete Math.* 340(10), 2479 to 2487), and `arXiv:2402.08651` (Dingyuan Liu, *Induced saturation for complete bipartite posets*) are verified via live search; verify remaining initials/titles before formal journal submission.

## Reproduction

```sh
git clone https://github.com/staccDOTsol/akp-poset-saturation-lean.git
cd akp-poset-saturation-lean && git checkout dd987e161a42875f3112b3c7b02ed388349221d9
shasum -a 256 -c SHA256SUMS.txt
elan run leanprover/lean4:v4.37.1 lean -DautoImplicit=false AkPSat.lean
```
