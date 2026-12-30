# Artifact Manifest: `pkg05_robust_sunflower_c6`

- **Author:** Jarett Dunn (`@staccoverflow`)
- **License:** MIT
- **Source Repository:** `https://github.com/staccDOTsol/robust-sunflower-c6`
- **Pinned Commit:** `5714615c43e39d9318388e7aadc936ab76c5baef`
- **Headline Result:** `c <= 6` (`c_ln <= 8.6562`) for the `q`-spread threshold and `(gamma, eps)`-Robust Sunflower Lemma for all `k >= 1, gamma in (0, 1), eps in (0, 1)`.
- **Verification Model:** Hybrid: standalone zero-import Lean `v4.37.1` core (`RobustSunflowerC6.lean`, 10/11 zero-axiom, 1 std-3) + zero-`float`, 60-digit directed-rounding `Decimal` full halving-tree DP certificate (`certify_robust_sf_c6.py`, `841` boxes, zero greedy-path assumption), built on Bell (2023, `arXiv:2210.03691v2`) Proposition 4.
- **Metadata Reconciliation Note:** `cert_robust_sf_c6.json` records `elapsed_s: 262.23` (whereas `REPORT.md` mentions `215.57s` from an earlier run); this package cites the exact SHA-256-verified JSON value `262.23 s`.

## Verified Repository File SHA-256 Digests (`SHA256SUMS.txt`: `8/8` OK)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `RobustSunflowerC6.lean` | 5,689 | `ffe81d778f5df67a04db78eccb6245506d8f59b9c46eaf8e8694caf924e14c72` |
| `certify_robust_sf_c6.py` | 28,002 | `a6f3e26bc7c6e6d4d77b041607a9d079a8700f2ef17dc406c1ba6f7776f27e26` |
| `cert_robust_sf_c6.json` | 750 | `c2525106a648be2e163baa6ee9a43f61cd3a7f2643b46162a257eb0b3d4856c6` |
| `README.md` | 2,986 | `c5051549e54ca66754c6eb3f831bc1b2f373e921291b98b26b6aec25b46c7405` |
| `REPORT.md` | 4,594 | `034a79400991ded69a3a79ba55f96d86eb62bf384485175a4f342e7d729c5d37` |
| `CHANGELOG.md` | 1,121 | `838648f0c9111f015306bbd3dca6e8dcc284b21fc5f06ddccd02767d8b32eed0` |
| `LICENSE` | 1,071 | `4e2e157a5ec0f1975c8df9b371ae836ab732e1747d64b41c6f70fdae2c144227` |
| `SHA256SUMS.txt` | 659 | `e3393c7443b25bc8953cdedf274ddaccd84ed170ddd35837e77a94e128c60f34` |

## Reproduction

```sh
git clone https://github.com/staccDOTsol/robust-sunflower-c6.git
cd robust-sunflower-c6 && git checkout 5714615c43e39d9318388e7aadc936ab76c5baef
shasum -a 256 -c SHA256SUMS.txt
elan run leanprover/lean4:v4.37.1 lean -DautoImplicit=false RobustSunflowerC6.lean
python3 certify_robust_sf_c6.py
```
