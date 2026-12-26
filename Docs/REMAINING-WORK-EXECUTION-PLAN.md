# NWA Arabic — Remaining Work Execution Plan

**Target:** Among Us Steam App ID `945360`, Build ID `26576233`  
**Last reviewed:** 2026-12-27  
**Overall status:** In progress; not a game-ready release.

This plan separates work that can be completed in repository automation from work that requires verified target-build evidence or an actual game runtime. The current phase is English-first; Arabic localization/RTL is deferred and is not a blocker for English-only progress. A green CI run proves repository checks pass; it does not prove that the mod works inside Among Us.

Latest pinned FungleAPI source-contract check: [run 52012914204](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52012914204), commit `660151c178e0a0288fca4214563df16a703f7410` — **success**. This is a compile/source-contract check only, not an in-game load test.

## 1. Repository validation

Status: **automated checks passing**

- Localization catalogs and placeholder/Unicode validation.
- Semantic mapping structure and target inventory validation.
- Call-site evidence template validation.
- RTL fixture completeness.
- SVG artwork and cosmetic export-manifest validation.
- FungleAPI template safety checks.
- Python unit tests.

Latest confirmed validation run: GitHub Actions run `51993943237` for commit `89ecb967d5a1f7a001d4b5bf9ef4112e6b2a5604`, conclusion `success`. The preview-rendering tests now validate the generated PNG signature and exact 1024 × 1024 output dimensions in addition to checking that outputs stay in the requested output directory.

## 2. Translation mapping (deferred)

Status: **paused for the English-first phase; do not promote candidates automatically**

The mapping catalog contains 86 semantic entries. The current reviewed distribution is 26 `verified`, 35 `candidate`, and 25 `unverified`.

Next actions:
1. Capture exact English source strings from the target build, with provenance and SHA-256.
2. Record the exact UI context and StringNames call-site for each proposed mapping.
3. Review semantic equivalence against the Arabic catalog.
4. Promote only entries with accepted evidence; leave ambiguous entries as candidates or unverified.
5. Regenerate the partial LanguageAdder output and run all validators.

A matching enum identifier alone is not proof of the displayed source string or runtime coverage.

## 3. Arabic runtime and RTL (deferred)

Status: **not implemented/visually verified in target game; intentionally out of scope for the current English-first phase**

Required work:
1. Verify the exact target-build text component and patch point.
2. Select a shaping and bidirectional implementation compatible with the target runtime and licensing.
3. Build a small adapter against the verified API; keep it isolated from the translation catalog.
4. Test Arabic joining, mixed Arabic/Latin text, numbers, punctuation, placeholders, and fallback fonts.
5. Run the complete visual checklist in the target game at supported UI scales.
6. Record screenshots and test metadata before marking any visual test passed.

Static fixture validation does not prove Arabic shaping, bidirectional ordering, font coverage, or absence of clipping.

## 4. NWA outfit assets

Status: **four visual masters exist; no game-ready exports**

Available original source masters:
- Black Edition
- Reverse Edition
- Shadow Edition
- Gray Edition

All four must remain role-neutral. The current export manifest records each runtime PNG as not exported. Do not fill in dimensions, pixels-per-unit, pivots, atlas coordinates, animation references, or resource names by guesswork.

Required work:
1. Verify the exact framework release and compatibility with Build ID `26576233`.
2. Confirm supported cosmetic types and the exact sprite/animation contract from a matching working example.
3. Export transparent PNG assets only after those requirements are evidenced.
4. Record dimensions, alpha, pivot, animation layout, and SHA-256 for each export.
5. Compile the plugin against the verified API and package resources with deterministic names.
6. Verify registration, preview, in-game appearance, and multiplayer visibility.
7. Confirm every outfit appears the same for every player role.

The current `NWACosmetics.cs.template` is intentionally compile-blocked and must remain so until the missing API and asset settings are proven.

## 5. Release checklist

A release may be called ready only when all of the following are true:

- [ ] Target-build StringNames and call-site evidence accepted.
- [ ] Translation coverage reviewed and generated output validated.
- [ ] Arabic shaping and bidirectional behavior verified in game.
- [ ] Font glyph coverage and fallback verified.
- [ ] All four original outfit PNG exports have complete manifests.
- [ ] Framework and target-build compatibility proven.
- [ ] Plugin compiles and packages without placeholders.
- [ ] Cosmetic registration and preview verified in game.
- [ ] In-game and multiplayer appearance verified.
- [ ] No outfit or effect reveals a player's role.

## 6. Evidence boundary

The repository can automate source validation, mapping consistency, export metadata checks, compile probes, and unit tests. It cannot truthfully mark in-game rendering, target-build compatibility, or multiplayer behavior as passed without target-build runtime evidence. Do not distribute game binaries or proprietary Innersloth assets as part of this project.
