# Arabic Localization Integration Assessment

**Review date:** 2026-12-26  
**Target:** Among Us Steam App ID 945360 / Build ID 26576233  
**Framework candidate:** FungleAPI  
**Status:** Integration design only; no in-game Arabic support claimed.

## Findings from the inspected FungleAPI source

The reviewed revision is `95402669e0d7068b195b8e6c882bc39100d7289f`.

1. `Translation/TranslationManager.cs` exposes a `LanguageCodes` dictionary. The inspected map includes English, Spanish, Portuguese, Korean, Russian, Dutch, Filipino, French, German, Italian, Japanese, Chinese variants and Irish, but has no `ar` entry.
2. `TranslateFromJsonFolder` reads embedded JSON resources, looks for a root-level `language` property, maps it through `LanguageCodes`, and then looks up each translator property by its root-level property name.
3. The NWA source file `Localization/ar/strings.json` currently uses project metadata and a nested `strings` object. That structure is useful as the project's source catalog, but it is **not directly compatible** with the inspected FungleAPI loader's expected flat translator-property layout.
4. `Translator.AddTranslation` stores text under a `SupportedLangs` enum key. `Translator.GetString` compares those keys with the game's current `languageID`, then returns the default text if no matching entry exists.

## 2026-12-26 target-package metadata result

A follow-up metadata probe now includes the target package's `SupportedLangs` enum:

- Workflow: https://github.com/i7amzah/NWA_ARABIC/actions/runs/51981167666
- Commit inspected: `a1ee491febd26f070a9bff525a931e0aacc15878`
- Package: `AmongUs.GameLibs.Steam 2026.9.29`
- Generated interop: `1.4.6-ci.426`
- Result: the enum contains exactly these named entries in the inspected metadata: `English`, `Latam`, `Brazilian`, `Portuguese`, `Korean`, `Russian`, `Dutch`, `Filipino`, `French`, `German`, `Italian`, `Japanese`, `Spanish`, `SChinese`, `TChinese`, and `Irish`. There is no `Arabic` member.

This is direct evidence that the inspected package-generated target API does not expose a built-in Arabic enum member. It does not prove the exact installed Steam depot bytes are identical to this package. The built-in FungleAPI language-registration route therefore remains blocked for this target package; do not invent an enum value or cast an unused integer.

## Consequence

Adding only `"ar"` to a JSON file will not activate Arabic in this FungleAPI revision. Two independent integration requirements remain:

- A valid Arabic language identifier must exist in the game's `SupportedLangs` enum and be selectable/current in the target game build, or a separately verified localization mechanism must be used.
- The NWA catalog must be converted/embedded in the exact resource shape expected by the selected loader, with stable translator identifiers matching code.

The inspected FungleAPI source does not, by itself, establish that the target game's enum contains Arabic. Do not cast an arbitrary integer to `SupportedLangs`, invent an enum member, or patch the game's language controller without build-specific evidence.

## Recommended implementation sequence

1. Inspect the exact target-build reference assembly and confirm whether `SupportedLangs` contains an Arabic value and whether the game's language selector can represent it.
2. If Arabic is supported by the target game, add a small adapter that maps the project's stable NWA keys to `Translator` instances and loads an embedded JSON file with the expected root-level structure.
3. If Arabic is not supported, stop the built-in FungleAPI route. Research a separate, reversible text-rendering/localization patch only after identifying the actual UI text pipeline and RTL shaping requirements for the target build.
4. Preserve the current `Localization/ar/strings.json` as the canonical source catalog; generate any framework-specific resource file from it rather than maintaining duplicate translations by hand.
5. Validate placeholder parity, missing keys, UTF-8, Arabic shaping/RTL, fallback behavior, and multiplayer consistency before calling the feature complete.

## Release gates

- No Arabic language enum value or target-build evidence: no runtime registration.
- No verified text-rendering/RTL path: no claim of readable Arabic UI.
- No matching resource schema and embedded-resource test: no claim that FungleAPI loads the catalog.
- No target-build test: no claim of Build 26576233 compatibility.

## Source references

- FungleAPI `TranslationManager.cs`: https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Translation/TranslationManager.cs
- FungleAPI `Translator.cs`: https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Translation/Translator.cs
- NWA Arabic source catalog: `Localization/ar/strings.json`
