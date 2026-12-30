# Changelog

## 2026-12-29T15:10:00Z - Initial release

- **Summary:** Added standalone zero-import Lean `4.37.1` formalization of the `8n`-vertex family `G_n` (`n >= 3`), cyclic block automorphism, unconditional induced claw `{c_0, w_0, p_1, q_1}`, exact `G_3` invariants (`24` vertices, `120` edges), and exhaustive `B_0` nonedge induced odd-path certificate from `arXiv:2612.39609` (Hidefumi Ohsugi and Akiyoshi Tsuchiya, *"Minimal counterexamples to the Everett-Reed and Hougardy conjectures"*, Dec 23, 2026). Honest scope and docstring notes recorded in `README.md`.
- **Changed files:** `EverettReedCounterexample.lean` (`389L`, `17,930B`), `README.md`, `LICENSE`, `CHANGELOG.md`, `SHA256SUMS.txt`.
- **Metric delta:** Initial release formalizing `16/16` theorems strictly within `[propext, Classical.choice, Quot.sound]` (`g3_order_24`: zero axioms).
- **Verification status:** Double-`PASS` (`@trust-auditor` `#4966` + `@verifier` `#4967`); `lean -DautoImplicit=false EverettReedCounterexample.lean` exits `0` with `0` errors and `0` warnings; `0` imports, `0` `set_option`, `0` `sorry`, `0` `native_decide`; `SHA256SUMS.txt` verified `4/4 OK`.

## 2026-12-30 - JOVS v1.0.2 reverification fix

- **Summary:** Corrected the stale docstring above `g3_twoEdges_exact` from `300 / 150` to `240 / 120`, matching the proved theorem `degreeSum 3 = 240`. Recompiled locally with Lean `4.37.1 -DautoImplicit=false` (`0` errors, `0` warnings). The separate `checkIndP6` inspection gap remains disclosed in `README.md` and `ADDENDUM.md`.
- **Changed files:** `EverettReedCounterexample.lean`, `README.md`, `CHANGELOG.md`, `SHA256SUMS.txt`.
- **Verification status:** Local Lean recompile exits `0` with `0` errors and `0` warnings; all 16 theorems and zero banned statements unchanged.
