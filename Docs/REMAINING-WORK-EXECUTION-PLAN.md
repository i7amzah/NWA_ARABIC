# NWA Arabic — Remaining Work Execution Plan

**Target:** Among Us Steam App ID `945360`, Build ID `26576233`  
**Last reviewed:** 2026-12-27  
**Overall status:** In progress; not a game-ready release.

This plan separates work that can be completed in repository automation from work that requires verified target-build evidence or an actual game runtime. The current phase is English-first; Arabic localization/RTL is deferred and is not a blocker for English-only progress. A green CI run proves repository checks pass; it does not prove that the mod works inside Among Us.

Latest pinned FungleAPI source-contract check: [run 52022197285](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52022197285), commit `4a6d0b4570503dcfdb413ed08b5fb8e3ce338a4e` — **success**. This is a compile/source-contract check only, not an in-game load test.

Latest completed repository validation on commit [`c585fb7`](https://github.com/i7amzah/NWA_ARABIC/commit/c585fb729a7879524c725e80c85a6fcc71699136): artwork workflow [run 52031063154](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52031063154) — **success**; localization/RTL workflow [run 52031063058](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52031063058) — **success**. The latter completed RTL adapter contract compilation/tests, localization and Unicode checks, SVG validation, presentation-only outfit preview rendering/upload, export-manifest validation, FungleAPI template checks, semantic mapping checks, and supporting test suites. The latest test-only correction fixed PNG fixture byte escapes; it did not change runtime code or mark any asset as game-ready. The subsequent source-audit documentation update on commit [`44c10d2`](https://github.com/i7amzah/NWA_ARABIC/commit/44c10d25bfd7e93a2d95a6fda36266542cd2c499) records the pinned FungleAPI lazy sprite-loading behavior: `LateSprite` is deferred, returns the default before the game is running, can still return null after a load failure, and resolves an exact embedded-resource name using a caller-supplied PPU. Its repository validation workflow [run 52031586268](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52031586268) completed with **success** on that commit. This remains source/documentation validation only. Earlier expanded artwork and transparency checks remain recorded in [run 52027117738](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52027117738), [run 52027554258](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52027554258), and [run 52027554385](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52027554385). Package-only metadata inspection was previously verified in [run 51986223638](https://github.com/i7amzah/NWA_ARABIC/actions/runs/51986223638), with 121 assemblies scanned and metadata-only output.

## 1. Repository validation

Status: **automated checks passing on the latest completed runs**

- Localization catalogs and placeholder/Unicode validation.
- Semantic mapping structure and target inventory validation.
- Call-site evidence template validation.
- RTL fixture completeness and compile-only adapter contract tests.
- SVG artwork and cosmetic export-manifest validation.
- Presentation-only outfit preview rendering.
- FungleAPI template safety checks.
- Python unit tests.

Latest completed runs: artwork [52031063154](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52031063154) and localization/RTL [52031063058](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52031063058), both on commit `c585fb729a7879524c725e80c85a6fcc71699136`, conclusion **success**. Preview-rendering validation is repository automation only; the previews are not game-ready sprites and do not prove in-game rendering.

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
1. Verify the exact framework release and identity of its game references against Build ID `26576233`. The `2026.9.29` package label matches a third-party manifest's game-version label for this build, but this does not prove exact depot assembly identity or runtime compatibility.

   Package metadata inspection and compile-only property checks are complete. An external public-branch cross-check on 2026-12-27 still lists Steam App ID `945360` public Build ID `26576233`, updated 2026-12-02 ([SteamDB depots](https://steamdb.info/app/945360/depots/)); SteamRaw also records depot `945361` public manifest `689509847792777216` ([SteamRaw update history](https://steamraw.com/app/945360/)). This confirms the selected public branch/build identifier, not the contents of the depot files or byte-for-byte identity of the `AmongUs.GameLibs.Steam` package assemblies. The remaining gap is independent verification against the actual target Steam depot and runtime.
2. Confirm supported cosmetic types and the exact sprite/animation contract from a matching working example. The pinned FungleAPI registration lifecycle is traced in `Docs/FUNGLEAPI-CUSTOM-SKIN-REFERENCE-AUDIT.md`. A complete, non-truncated tree listing of the pinned upstream repository contains the API implementation but no separate working sample project/plugin demonstrating configured `CustomSkin` objects. Additional ecosystem checks found that TheOldUs has a `ModCosmetics` subclass demonstrating custom colors only, while FungleAPI-Example demonstrates a basic plugin and asset loading without cosmetics; neither configures `CustomSkin`. The inspected TownOfTrailay-FungleAPI and Crewmeleon repository trees likewise exposed plugin files but no skin implementation paths. Public GitHub searches have not surfaced an independent third-party sample using this pinned FungleAPI `CustomSkin` API. These bounded findings are recorded in `Docs/FUNGLEAPI-CUSTOM-SKIN-REFERENCE-AUDIT.md`; they do not prove no other example exists. The source trace also revealed an object-identity requirement: `CosmeticManager.Add` reads the `Skins` property multiple times to populate `AllSkins` and `AllCosmetics`. The template now returns one instance-owned cached `RegisteredSkins` array so both lists retain the same four `CustomSkin` instances; its protected setter updates the same backing field. The validator checks the stable-array and accessor-consistency pattern in successful workflow 52025437785. This static safeguard still does not supply the missing working sprite callback or target-build asset contract.
3. Export transparent PNG assets only after those requirements are evidenced.
4. Record dimensions, alpha, pivot, animation layout, and SHA-256 for each export.
5. Compile the plugin against the verified API and package resources with deterministic names.
6. Verify registration, preview, in-game appearance, and multiplayer visibility.
7. Confirm every outfit appears the same for every player role.

The current `NWACosmetics.cs.template` is intentionally compile-blocked and must remain so until the missing API and asset settings are proven.

The pinned FungleAPI startup path also processes the registered `LateAsset` getter queue during main-menu startup and then clears that queue. The four sprite wrappers are therefore kept as static fields created during the normal cosmetics type-registration path. A future implementation must not create new wrappers after that queue has been cleared, and must explicitly check each resolved sprite for null; successful startup alone is not evidence that every embedded image loaded. These timing and failure constraints are documented in `Examples/FungleAPI/README.md` and `Docs/FUNGLEAPI-CUSTOM-SKIN-CONTRACT.md`.

## 5. English-first release checklist

Arabic translation and RTL are explicitly deferred, so they are not gates for the current English-only release. The English-first build may be called ready only when all of the following are true:

- [ ] The selected framework release and target-build compatibility are proven.
- [ ] All four original outfit PNG exports have complete, evidence-backed manifests.
- [ ] Required embedded resources and names match the plugin assembly.
- [ ] The runtime plugin compiles and packages without placeholders or compile guards.
- [ ] Cosmetic registration and selection previews are verified in the target game.
- [ ] Each outfit is visually checked in-game for clipping, scale, transparency, and animation behavior.
- [ ] The same outfit appearance is confirmed for every player role.
- [ ] Host/client and multiplayer visibility behavior are verified.
- [ ] Missing assets, disconnects, scene changes, and round resets fail safely.
- [ ] No outfit or effect reveals a player's role.
- [ ] Distribution package contains only NWA-owned assets and code, with required notices and installation instructions.

### Deferred Arabic phase checklist

When Arabic localization is explicitly resumed, add a separate release gate for verified StringNames/call sites, reviewed translation coverage, Arabic shaping and bidirectional rendering, font coverage, mixed-script punctuation/numbers/placeholders, and in-game clipping/refresh tests.

## 6. Evidence boundary

The repository can automate source validation, mapping consistency, export metadata checks, compile probes, and unit tests. It cannot truthfully mark in-game rendering, target-build compatibility, or multiplayer behavior as passed without target-build runtime evidence. Do not distribute game binaries or proprietary Innersloth assets as part of this project.


## Latest validation confirmation (2026-12-27)

The documentation update on commit `6293847c0f56939f4a8b67318e141fb58d6842bd` was validated by workflow [52032456924](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52032456924), which completed with **success**. All 16 validation steps completed successfully, including the RTL adapter contract compile/tests, localization and Unicode validation, SVG validation, presentation-only outfit preview rendering/upload, cosmetic export-manifest validation, FungleAPI starter-template checks, semantic mapping checks, RTL fixture coverage, StringNames evidence-template checks, and safe LanguageAdder generator tests. This confirms repository automation only; it does not establish target-game runtime compatibility or game-ready assets.


The follow-up documentation commit `e08a31d6ed89a2ae5d8c22b523842641141cec0d` was also validated by workflow [52033208317](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52033208317), conclusion **success**. All 16 validation steps passed again. The run produced the `nwa-outfit-presentation-previews` artifact; these are review previews only, not runtime-ready game sprites.

The follow-up validation run [52033462036](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52033462036) on commit `fd0f0a3d165e6219b19f85829d552258e19d0510` completed with **success** on 2026-12-27. All 16 validation steps passed, including the RTL adapter contract, localization/Unicode checks, SVG artwork, presentation-only outfit previews, PNG export-manifest validation, FungleAPI template checks, semantic mapping, RTL fixtures, StringNames evidence, and safe LanguageAdder tests. This is repository validation only; it does not establish game-ready sprites, target-game runtime compatibility, or multiplayer behavior.

## Outfit preview visual review (2026-12-27)

The `nwa-outfit-presentation-previews` artifact from workflow [52033462036](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52033462036) was downloaded and inspected. It contains four presentation-only PNGs mapped to Black Edition (`NWA_OUTFIT_001`), Reverse Edition (`NWA_OUTFIT_002`), Shadow Edition (`NWA_OUTFIT_003`), and Gray Edition (`NWA_OUTFIT_004`). Each preview is 1024 × 1024, 8-bit RGBA, with transparent pixels; the visible character bounds are fully inside the preview canvas. The 1024 × 1024 size is only the preview renderer target and is not evidence of the required in-game texture dimensions, PPU, pivot, atlas, or animation layout. The four designs remain `not_exported` for runtime use.

The NWA Crown wordmark was converted from font-dependent SVG text to vector paths, and artwork validation was extended to reject font-dependent text in effect masters. The artwork workflow [52033971460](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52033971460) completed with **success** on commit `74ed04c5be1b2070172cdefa5c1a0fe5e8d06e36`; its 16 steps passed, including artwork-manifest validation, SVG and role-neutral checks, PNG export safeguards, transparency tests, preview rendering, and effect catalog safeguards. This validates source artwork and repository checks only, not runtime effect registration.
