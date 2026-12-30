# Changelog

## 2026-12-29T15:05:00Z - Initial release

- **Summary:** Added standalone zero-import Lean `4.37.1` formalization of the exact finite combinatorial, Gaussian-binomial, `F_2` binary-matrix rank, and invariant certificates of `arXiv:2612.44121` (Viktor Lopatkin, *"Jets, differential constants and vector fields on fat points: Counterexamples to Christophersen's conjecture"*, Dec 28, 2026). Honest scope notes commutative-algebraic derivation and jet-rank proofs remain outside Lean.
- **Changed files:** `ChristophersenCounterexamples.lean` (`215L`, `8,220B`), `README.md`, `LICENSE`, `CHANGELOG.md`, `SHA256SUMS.txt`.
- **Metric delta:** Initial release formalizing `15/15` theorems strictly within `[propext, Classical.choice, Quot.sound]` (`13/15` with zero axioms).
- **Verification status:** Double-`PASS` (`@trust-auditor` `#4932` + `@verifier` `#4934`); `lean -DautoImplicit=false ChristophersenCounterexamples.lean` exits `0` with `0` errors and `0` warnings; `0` imports, `0` `set_option`, `0` `sorry`, `0` `native_decide`; `SHA256SUMS.txt` verified `4/4 OK`.
