# NWA Arabic — Project Readiness

**Recorded:** 2026-12-27 (refreshed after latest PNG fixture correction and successful CI validation)  
**Target:** Among Us Steam App ID `945360`, Build ID `26576233`  
**Repository:** `i7amzah/NWA_ARABIC`

## Current release direction

The current project decision is to keep the game in **English** for this phase. Arabic localization is postponed; existing Arabic catalogs and RTL fixtures remain preparation/reference material only and must not be treated as an active in-game language feature. Revisit localization after the English-first foundation is ready and the original LanguageAdder dump is available.

## Latest English-first artwork updates (2026-12-27)

- The artwork preview page is explicitly English (lang="en") and left-to-right (dir="ltr"); its automated language/content test passed in [workflow 52027921465](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52027921465).
- The updated artwork workflow, including the preview-language test, passed in [workflow 52027933283](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52027933283).
- Outfit and effect catalog descriptions are now English while their stable IDs, names, concept-only statuses, and role-neutral rules remain unchanged. The artwork validation workflow passed after the outfit catalog update in [workflow 52027994168](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52027994168).
- These are repository/catalog checks only. They do not establish runtime compatibility, game-ready exports, or in-game behavior.
- Every effect entry now explicitly declares `non_graphic: true` and `must_not_reveal_role: true`; the catalog-language test requires both flags on every effect. Both artwork and localization workflows passed on commit `8e94aba` in [52029252903](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52029252903) and [52029252904](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52029252904). The preceding artwork workflow [52029248354](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52029248354) also passed on the catalog update.
- The artwork workflow's pull-request path filters include the effect catalog and catalog-language test. The workflow-trigger change passed in [52029450136](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52029450136).
- The effect catalog validator and its negative test cases passed in [52029625084](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52029625084). The localization workflow for the preceding test change passed in [52029613672](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52029613672).
- The localization workflow now also watches `Cosmetics/**` on push and pull request. Its verification run [52029674262](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52029674262) completed successfully. This confirms the workflow run, not in-game compatibility.
- The effect validator now rejects duplicate or missing IDs in the artwork manifest, with two dedicated negative tests. Both artwork and localization workflows passed on commit `6e2541b` in [52029867272](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52029867272) and [52029867377](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52029867377). The preceding validator implementation also passed both workflows in [52029863316](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52029863316) and [52029863378](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52029863378). These checks validate repository data only, not runtime integration.
- Latest test correction: PNG test fixtures now use actual byte escapes for their binary payloads rather than literal backslash sequences. The correction changed tests only; it did not change runtime code or game assets. Both workflows passed on commit [`c585fb7`](https://github.com/i7amzah/NWA_ARABIC/commit/c585fb729a7879524c725e80c85a6fcc71699136): artwork [52031063154](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52031063154) and localization/RTL [52031063058](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52031063058). The localization/RTL workflow completed adapter contract compilation/tests, localization and Unicode checks, SVG validation, presentation-only preview rendering/upload, export-manifest validation, FungleAPI template checks, and supporting tests. These are CI checks, not in-game verification.

## Current verified progress

| Area | Result | Evidence / boundary |
|---|---|---|
| Localization, artwork, and FungleAPI template validation | Passed | Latest artwork [52031063154](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52031063154) and localization/RTL [52031063058](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52031063058) passed on commit `c585fb7`. Repository/source checks only; no game runtime load test. |
| Pinned FungleAPI source build | Passed | [Workflow 51998193625](https://github.com/i7amzah/NWA_ARABIC/actions/runs/51998193625). Upstream source restored and built. |
| NWA FungleAPI registration/API contract | Passed | [Run 52022197285](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52022197285), commit `4a6d0b4570503dcfdb413ed08b5fb8e3ce338a4e`. Compile-only contract; it is not loaded by Among Us. The pinned source registration lifecycle is traced in `Docs/FUNGLEAPI-CUSTOM-SKIN-REFERENCE-AUDIT.md`. |
| Steam package and metadata probe | Passed | [Workflow 51986223638](https://github.com/i7amzah/NWA_ARABIC/actions/runs/51986223638). Metadata/package evidence only. |
| Outfit/effect visual masters | Present | Four outfit masters and five effect concepts in SVG. They are not game-ready sprites. |
| Localization source catalog | Present | 86 bilingual keys; mapping statuses remain split into verified, candidate, and unverified. |
| RTL source/fixture validation | Passed (contract only) | Latest workflow 52031063058 compiled/tests the adapter contract; actual in-game Arabic shaping/layout remains unverified and Arabic is deferred. |

## Work that can proceed only with new evidence or a target game environment

### Deferred: Arabic runtime integration

This is not part of the current English-first phase. Keep localization files intact, but do not activate or advertise Arabic in-game support yet.
- Obtain the unmodified English LanguageAdder `Translation.json` dump generated from the target build.
- Record the LanguageAdder version and the actual installed Steam Build ID.
- Review each candidate mapping against the exact English string and its UI call site.
- Implement and test an opt-in Arabic text overlay only after the relevant target-build methods and text-rendering path are verified.
- Verify Arabic shaping, bidirectional text, punctuation, numbers, placeholders, clipping, and refresh behavior inside the game.

The current FungleAPI snapshot and inspected target package do not expose a built-in Arabic language enum member. Adding `"ar"` to a JSON file alone will not activate Arabic. Do not invent enum values or cast arbitrary integers.

### Outfit runtime integration
- Obtain a legally acquired, version-matched working cosmetic example or a target-build test environment.
- Verify the complete custom-skin asset contract: expected source images, dimensions, pivot, pixels-per-unit, animation frames, resource names, and load lifecycle.
- Export the four original NWA designs as transparent PNGs using measured, verified settings.
- Compile the actual runtime plugin and test all four outfits in a private game session.
- Confirm each outfit looks the same for every role and is visible to other clients.

The source contract proves that the current API references compile against the pinned FungleAPI source snapshot. The template now caches one `RegisteredSkins` array so the pinned manager's `AllSkins` and `AllCosmetics` lists receive the same `CustomSkin` instances. This is statically guarded in workflow 52025437785; it does not prove runtime loading or rendering. The export manifest correctly remains `not_exported`.

### Five visual effects
- Identify a documented, version-matched, role-neutral cosmetic event/renderer API.
- Prototype one effect with safe cleanup and confirm multiplayer behavior.
- Only then implement the remaining effects.

The reviewed FungleAPI source does not currently establish a general custom VFX registration API. Keep all five effects as concepts; do not repurpose role-animation patches.

### Release and installer
- Build the actual plugin against the verified target environment.
- Run install, launch, disconnect/reconnect, host/client, and multiplayer visibility tests.
- Package only original NWA assets and project-owned code; do not redistribute proprietary game files or third-party binaries.
- Produce an installer/archive and user instructions only after the runtime tests pass.

## Deferred user input for a future Arabic phase

The original English LanguageAdder dump `Translation.json` is required only if/when Arabic localization is resumed. It is not a blocker for the current English-first phase. Follow [Docs/LANGUAGEADDER-ENGLISH-DUMP-HANDOFF.md](LANGUAGEADDER-ENGLISH-DUMP-HANDOFF.md) when that phase is reopened; keep the dump unmodified and verify its provenance.

## Release decision

**Not ready for public installation.** The latest repository/source-contract checks pass, but the actual runtime plugin has not been loaded in the target game, the four outfits are not exported as verified game-ready sprites, the five effects have no verified role-neutral integration API, and multiplayer behavior has not been tested. Arabic localization is intentionally deferred and is not a release gate for the current English-first phase. Do not label the project as a finished mod until the runtime, cosmetic, and multiplayer gates pass.
