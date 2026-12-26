# Custom Arabic Language Backend Assessment

**Review date:** 2026-12-26  
**Target:** Among Us Steam App ID 945360 / Build ID 26576233  
**Candidate:** ModLaboratory/LanguageAdder v1.4.4  
**Status:** Stronger localization candidate for evaluation; not integrated or target-build verified.

## Why this candidate matters

The inspected LanguageAdder source implements a custom-language layer without requiring a new value in the game's `SupportedLangs` enum:

- It creates custom language entries and adds buttons to the game's language menu.
- It uses an existing vanilla language as the base language, then replaces translated strings through the game's `TranslationController.GetString` path.
- Its translation JSON is keyed by the game's `StringNames` member names.
- It can replace selected hard-coded `TMP_Text.text` values through exact or regex rules.
- It includes a helper to generate an example translation file from the current game's `StringNames` values.

This is a more relevant route for a custom Arabic language than trying to add `ar` to FungleAPI's `LanguageCodes` map. It does not prove that Arabic glyph shaping or right-to-left layout works.

## Important compatibility distinction

The LanguageAdder README for release v1.4.4 says Steam Among Us versions from v19.0 (identified there as v2026.9.29) use 64-bit builds and provides an x64 package. The NWA target is Steam Build ID `26576233`; the reviewed release notes do not name that exact Build ID. Therefore:

- Architecture/release-family alignment is promising.
- Exact Build 26576233 compatibility remains unverified.
- Do not infer compatibility solely from the v19.0 / 2026.9.29 note.

## NWA catalog gap

The current NWA source catalog `Localization/ar/strings.json` uses semantic IDs such as `menu.play`, `lobby.create`, and `game.tasks`. LanguageAdder expects actual game `StringNames` member names, for example the names emitted by its own F1 example generator.

These are different key spaces. The current 78-key catalog must remain the canonical translation draft, but it cannot be dropped directly into LanguageAdder as-is. A mapping file must connect each NWA semantic ID to a verified target-build `StringNames` identifier. Unknown or unmatched entries must be reported, not guessed.

## Arabic and RTL status

The inspected LanguageAdder source replaces strings through `TranslationController.GetString` and intercepts assignments to `TMP_Text.text`. The reviewed code does not demonstrate:

- Arabic shaping / joining of contextual letter forms.
- Bidirectional reordering for mixed Arabic and Latin text.
- An Arabic-capable TextMeshPro font asset.
- Right-to-left alignment, navigation order, or mirroring of UI layouts.

Consequently, loading Arabic UTF-8 text is not enough to claim usable Arabic rendering. A dedicated RTL/font proof-of-concept is a release gate.

## License and dependency

The LanguageAdder repository includes the GNU GPL v3 license. Do not copy its source into NWA Arabic or bundle a modified derivative without reviewing the license obligations. A separately installed dependency and a standalone NWA translation-data pack are distinct packaging options, but the exact distribution model still needs review.

## Generator safety gates

The NWA translation generator now refuses to emit a LanguageAdder pack unless the mapping file explicitly targets Steam App ID `945360` / Build ID `26576233`. Any populated semantic mapping must also carry `review_status: "verified"`; merely entering a plausible identifier is not enough. The identifier must exist in the supplied inventory, and duplicate identifiers are rejected. Unit tests cover a mismatched target build and a populated-but-unreviewed mapping.

These checks prevent accidental use of an inventory or mapping from another build. They do not prove the supplied inventory's provenance by themselves; the person supplying it must still verify that it was generated from the exact target build before reviewing mappings.

## Recommended NWA path

1. Keep FungleAPI as the candidate for custom NWA skins; do not use its current built-in translation map as the Arabic solution.
2. Evaluate LanguageAdder as an optional custom-language backend, without copying its code.
3. Generate the real `StringNames` inventory from the exact target game build using the tool's documented example-generation workflow, or obtain a version-matched public inventory.
4. Build a reviewed mapping from NWA semantic IDs to actual `StringNames` names. Preserve every source translation and flag unmapped entries.
5. Prove Arabic shaping, RTL ordering, mixed Arabic/English placeholders, punctuation, and fallback behavior with a small isolated sample before migrating all strings.
6. Confirm Build ID `26576233` compatibility and the applicable BepInEx architecture/version before producing any plugin or install package.

## Sources reviewed

- LanguageAdder repository: https://github.com/ModLaboratory/LanguageAdder
- LanguageAdder release v1.4.4: https://github.com/ModLaboratory/LanguageAdder/releases/tag/v1.4.4
- LanguageAdder `LanguageManager.cs`: https://github.com/ModLaboratory/LanguageAdder/blob/main/sources/LanguageManager.cs
- LanguageAdder `Patch.cs`: https://github.com/ModLaboratory/LanguageAdder/blob/main/sources/Patch.cs
- LanguageAdder license: https://github.com/ModLaboratory/LanguageAdder/blob/main/LICENSE.txt
- FungleAPI translation integration assessment: `Docs/ARABIC-LOCALIZATION-INTEGRATION.md`

## Current decision

LanguageAdder is the leading candidate to evaluate for custom language selection and string replacement. It is **not** yet an approved dependency, an NWA integration, proof of Arabic RTL support, or confirmation of compatibility with Build ID `26576233`.
