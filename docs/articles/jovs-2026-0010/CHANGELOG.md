# Changelog

All notable changes to this repository are documented in this file.

## 2026-12-29

- Initial release of `ViterboEqCounterexamples.lean` (`285` lines, `13,406` bytes, SHA256 `65c3557104d4dc8f38aa44f5d7938f334d3a26926af5de76bac4dfc6d4f61cc0`): standalone zero-import Lean `4.37.1` formalization of Pythagorean rotation orthogonality, `10^{-14}` `sqrt(5)` / `phi` integer brackets, HKO `sys(Pi x Pi') > 1`, certified Appendix A quartic sign changes for Examples 1 and 5, and Tables `tab:normals` / `tab:systolic directions` combinatorial certificates from arXiv:2612.42572v1.
- Added `.github/FUNDING.yml` (`github: [staccDOTsol]`), line-1 GitHub Sponsors link in `README.md`, MIT `LICENSE`, `CHANGELOG.md`, and `SHA256SUMS.txt`.

## 2026-12-30 - JOVS v1.0.2 reverification fix

- **Summary:** Renamed `all6_combinatorial_certificates` to `five_example_combinatorial_certificates` so the theorem name matches the five encoded examples (Examples 1, 2, 3, 4 and 6). Clarified that Example 5 shares the tables of Example 1 and is not separately encoded. Updated `README.md` and the article metadata headline to match. Recompiled locally with Lean `4.37.1 -DautoImplicit=false` (`0` errors, `0` warnings).
- **Changed files:** `ViterboEqCounterexamples.lean`, `README.md`, `CHANGELOG.md`, `SHA256SUMS.txt`.
- **Verification status:** Local Lean recompile exits `0` with `0` errors and `0` warnings; all 15 theorems and zero banned statements unchanged.
