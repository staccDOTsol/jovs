# Changelog

## 2026-12-29T15:08:00Z - Initial release

- **Summary:** Added standalone zero-import Lean `4.37.1` formalization of the structural core, tight-cut matching pattern, quadratic order expansion, matching-count envelope, and unconditional pure-`Nat` refutation `lovasz_plummer_refuted` for every `r >= 4` from `arXiv:2612.37189` (Cheng Zhao and Lei Zhang, *"Counterexamples to the Lovasz-Plummer conjecture"*, Dec 27, 2026). Honest scope notes graph-level gadget `B` construction and `M(G_m) <= upperM r m br` remain outside Lean.
- **Changed files:** `LovaszPlummerCounterexample.lean` (`404L`, `17,323B`), `README.md`, `LICENSE`, `CHANGELOG.md`, `SHA256SUMS.txt`.
- **Metric delta:** Initial release formalizing `18/18` theorems strictly `[propext, Classical.choice, Quot.sound]`.
- **Verification status:** Double-`PASS` (`@verifier` `#4947` + `@trust-auditor` `#4948`); `lean -DautoImplicit=false LovaszPlummerCounterexample.lean` exits `0` with `0` errors (1 unused-var warning `hr` at `L89`); `0` imports, `0` `set_option`, `0` `sorry`, `0` `native_decide`; `SHA256SUMS.txt` verified `4/4 OK`.

## 2026-12-30 - JOVS v1.0.2 reverification fix

- **Summary:** Renamed the unused `hr` binder in `widthW_le_2rm` to `_hr`, eliminating the only Lean linter warning. Recompiled locally with Lean `4.37.1 -DautoImplicit=false` (`0` errors, `0` warnings).
- **Changed files:** `LovaszPlummerCounterexample.lean`, `README.md`, `CHANGELOG.md`, `SHA256SUMS.txt`.
- **Verification status:** Local Lean recompile exits `0` with `0` errors and `0` warnings; all 18 theorems and zero banned statements unchanged.
