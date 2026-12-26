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

## 2026-12-26 target-build localization pipeline metadata

A second target-package metadata inspection completed successfully:

- Workflow: https://github.com/i7amzah/NWA_ARABIC/actions/runs/51983520054
- Commit inspected: `ac5affcffb13837657af1e0f6675e9e5e2d6dc5e`
- Package: `AmongUs.GameLibs.Steam 2026.9.29`
- Generated interop: `1.4.6-ci.426`

The inspected `Assembly-CSharp.dll` metadata exposes these relevant contracts:

- `TranslationController.GetString(StringNames, Il2CppReferenceArray<Object>)`
- `TranslationController.GetString(String, String, Il2CppReferenceArray<Object>)`
- `TranslationController.GetStringWithDefault(StringNames, String, Il2CppReferenceArray<Object>)`
- `TranslationController.ActiveTexts`, a list of `ITranslatedText`
- `ITranslatedText.ResetText()`
- `TextTranslatorTMP.TargetText`, `defaultStr`, `OnTranslate`, and `ResetText()`
- `LanguageUnit.AllStrings`, `languageID`, and `GetString(String, ...)`
- `LanguageSettingsData.CurrentLanguage` remains typed as `SupportedLangs`.

This confirms a centralized game text-lookup API and an active translated-text refresh contract in the inspected package metadata. It does **not** prove that patching those methods is safe or complete, nor that all visible UI strings use this path.

### Candidate route when the built-in Arabic enum is absent

Investigate a separate opt-in Arabic overlay that leaves the game's selected `SupportedLangs` value unchanged and intercepts only verified text lookup calls. The overlay would:

1. Keep `Localization/ar/strings.json` as the canonical NWA catalog.
2. Map stable game text identifiers to Arabic entries in a generated mapping file.
3. Preserve the original lookup result whenever no Arabic mapping exists.
4. Refresh registered translated UI elements through the verified `ITranslatedText.ResetText()` contract when the overlay is toggled or a screen is rebuilt.
5. Keep formatting arguments/placeholders intact and avoid translating player-provided names or chat content.

This remains a **candidate design**, not an implemented patch. Before implementation, compile-check the exact overloads and IL2CPP interop types, inspect how `StringNames` values are represented, determine whether all relevant screens use `TranslationController.GetString`, and validate Arabic shaping/RTL rendering. The target metadata alone cannot establish those runtime behaviors.

### Verified StringNames identifiers (2026-12-26)

A target-package metadata scan completed successfully:

- Workflow: https://github.com/i7amzah/NWA_ARABIC/actions/runs/51985415192
- Commit inspected: `2ae7e0c3df435521e1205ad7693372b945c6a41d`
- Result: the inspected `StringNames` enum exposes the following exact identifiers among the requested menu/settings/lobby terms:
  - `CreateGameButton`, `FindGameButton`, `AvailableGamesLabel`
  - `SettingsGeneral`, `SettingsControls`, `SettingsSound`, `SettingsGraphics`, `SettingsData`, `SettingsLanguage`, `SettingsApply`, `SettingsOn`, `SettingsOff`
  - `GameSettings`, `GameRecommendedSettings`, `GameCustomSettings`, `GameMapName`, `GameNumImpostors`, `GameNumMeetings`, `GameDiscussTime`, `GameVotingTime`, `GamePlayerSpeed`, `GameEmergencyCooldown`
  - `MatchMapName`, `MatchImpostors`, `MatchMaxPlayers`
  - `LeaveGame`, `ReturnToGame`, `LocalHelp`, `OnlineHelp`
  - `Crewmate`, `Impostor`, `GhostImpostor`, `ImpostorsRemainS`, `ImpostorsRemainP`

The scan also printed the exact integer constants associated with these names. Those values are diagnostic metadata only; implementation should refer to the named enum members, not hard-code numeric constants. This is a filtered subset, not a complete localization inventory, and does not establish the displayed English source strings or where each identifier is used.

### Compile-only localization API contract probe

The exact target-package localization API contract now compiles successfully:

- Workflow: https://github.com/i7amzah/NWA_ARABIC/actions/runs/51985812411
- Commit: `6ce72686f777edd37e14af95c822e649625fa2b8`
- Result: package restore, compile of the Steam package probe (including `LocalizationApiCompileProbe.cs`), and metadata inspection all succeeded.

The compile-only probe checks the exact signatures for the three `TranslationController.GetString` / `GetStringWithDefault` overloads, `LanguageUnit.GetString`, `TextTranslatorTMP.ResetText()`, and the IL2CPP `List<ITranslatedText>` return type of `TranslationController.ActiveTexts`.

This is compile-time compatibility evidence only. The workflow explicitly does not test game runtime compatibility; it does not apply Harmony patches, verify that every screen uses these methods, or validate Arabic glyph shaping and RTL layout.

### Initial Arabic mapping data

The canonical Arabic catalog has been extended with labels needed by the first confirmed UI identifier subset. The canonical semantic mapping file now connects source catalog keys to exact target enum names:

- Catalog: `Localization/ar/strings.json`
- Identifier map: `Localization/mappings/semantic-to-game-strings.json`
- The canonical semantic mapping now contains the verified identifier subset; all remaining source keys stay explicitly unverified.

The initial map covers confirmed menu/lobby controls, settings labels, player customization labels, basic game-settings headings, role names, and return/leave controls. It deliberately excludes dynamic labels whose placeholder order and formatting have not been inspected (for example map names, player counts, and timer values). This is a mapping-data milestone only: no Harmony patch, runtime loader, or in-game Arabic rendering is implemented yet. The map must be checked against the exact source English strings and formatting contracts before it is used by an overlay.


### Latest repository validation result (2026-12-26)

The full localization/artwork validation workflow passed after the bilingual catalog and canonical mapping were synchronized:

- Workflow: https://github.com/i7amzah/NWA_ARABIC/actions/runs/51986147537
- Commit tested: `8531bf646cfc921e240662daf973d3d93176afe6`
- All workflow steps passed, including the RTL adapter contract compile/test, Arabic/English catalog parity, placeholder and Unicode checks, artwork/export manifests, FungleAPI templates, semantic-to-game mapping, RTL fixture coverage, and LanguageAdder generator tests.
- Exact validator totals: 86 bilingual localization keys; 86 placeholder/Unicode-safe entries; 26 verified StringNames mappings; 60 source IDs still awaiting target-build inventory; 12 structurally complete RTL visual-test fixtures; 39 Python tests passed.

The 60 unmapped keys remain intentionally unverified. This workflow is source/contract validation and fixture coverage, not a live Among Us launch or visual confirmation of Arabic text in the game.


### Complete target-package StringNames inventory (2026-12-26)

The expanded metadata probe completed successfully:

- Workflow: https://github.com/i7amzah/NWA_ARABIC/actions/runs/51986223638
- Commit inspected: `d0ba84afd5cb04e7c6941c0a59aad05c0ca278ad`
- Result: package restore, package-only probe build, and metadata inspection all passed.
- Inventory: `Docs/STRINGNAMES-INVENTORY-BUILD-26576233.json`
- Count: 1,687 distinct `StringNames` field identifiers from the inspected package-generated target metadata.

This is the complete enum-field inventory exposed by the inspected package, not proof that every identifier is used by a visible screen or that a selected identifier's displayed English text exactly matches the project's semantic label. The package probe does not launch the game.

### Mapping review states

After comparing the semantic source catalog with the complete identifier inventory, the canonical map now separates three states:

- 26 `verified`: exact identifier exists in the inventory and its semantic label has been reviewed.
- 35 `candidate`: identifier exists, but its displayed source string/call-site still needs review before runtime use.
- 25 `unverified`: no mapping is assigned.

The mapping validator now accepts and reports these states separately. It still rejects unknown identifiers' malformed names, duplicate enum mappings, and inconsistent catalog key sets. No candidate mapping should be used by a runtime hook until the source string and formatting/call-site contract have been checked.


### Validation after complete-inventory mapping update

The validation workflow passed with the complete target inventory and three-state mapping review:

- Workflow: https://github.com/i7amzah/NWA_ARABIC/actions/runs/51986653969
- Commit tested: `25ec62f090cc44f0db4667953d8f681a76ca61e2`
- Results: 86 Arabic/English keys; placeholder and Unicode checks passed; all 86 source IDs are covered by the mapping file; 26 verified mappings, 35 candidate mappings, and 25 still unverified; 12 RTL visual fixtures structurally complete; 39 tests passed.
- The mapping validator now also checks every populated identifier against the saved 1,687-name target-package inventory.

The 35 candidate mappings are not approved for runtime use until their actual source strings and call sites are inspected. The 25 unverified entries remain unmapped. Passing validation does not test a live game session or RTL rendering.


### Partial LanguageAdder data export

A non-installable partial data file is now generated at `Localization/generated/LanguageAdder/Translation.partial.json`.

- It contains only the 26 mappings marked `verified`, plus `Base Language: English`.
- The 35 candidate mappings and 25 unverified semantic keys are excluded.
- The remaining 60 catalog entries are intentionally not emitted.
- The export was generated from the canonical Arabic catalog, the reviewed semantic map, and the 1,687-name target-package metadata inventory.
- The updated generator accepts either a LanguageAdder example dump or the exact-build metadata inventory, and validates target identity and each mapped identifier.

This file is a **partial translation data artifact only**. It is not a plugin, does not add an Arabic language option by itself, does not prove the English source values or call sites, and does not validate Arabic shaping/RTL or exact Build ID runtime compatibility. Do not install it as a complete translation pack.


### Validation of partial data generation

The updated generator and partial data artifact passed the repository validation workflow:

- Workflow: https://github.com/i7amzah/NWA_ARABIC/actions/runs/51986949310
- Commit tested: `e253dd15277f57b4808dce5450bc6f054ccd55fa`
- 41 unit tests passed.
- The generator accepts either a LanguageAdder-generated example dump or the exact-target metadata inventory, and rejects metadata inventories for a different App ID / Build ID.
- All existing catalog, placeholder, mapping, artwork, RTL fixture, and template checks passed.

The generated partial data file remains a data-only milestone. It is not a mod, not an installer, and not proof that the target game displays Arabic correctly.


### Final status for this continuation

The complete validation run for the partial data export passed:

- Workflow: https://github.com/i7amzah/NWA_ARABIC/actions/runs/51986949310
- All 13 workflow steps passed.
- 41 tests passed.
- The partial JSON artifact contains 26 verified strings and deliberately omits all 35 candidates and 25 unverified entries.

The next technical gate is a source-string inventory produced by LanguageAdder/StringNamesUtils from the exact target game build, followed by checking the actual display values and call sites. The metadata-only enum list is sufficient to confirm identifier presence, but not sufficient to promote candidate mappings. Runtime Arabic shaping and RTL remain separate gates.


### LanguageAdder dump inspection workflow

The upstream LanguageAdder implementation was reviewed. Its example-file generator iterates all `StringNames` values and calls `TranslationController.Instance.GetString(stringName)`, then writes the resulting English values to the generated example JSON. This is the missing evidence needed to compare our semantic mappings with actual game-provided English strings.

References:
- LanguageAdder release v1.4.4: https://github.com/ModLaboratory/LanguageAdder/releases/tag/v1.4.4
- Release notes identify the x64 Steam line beginning with Among Us v19.0 / v2026.9.29.
- Generator implementation: https://github.com/ModLaboratory/LanguageAdder/blob/main/sources/LanguageManager.cs
- The F1 example-generation behavior is also described in the upstream README.

A new offline inspector is available:
`Tools/inspect_languageadder_dump.py`

It accepts an English LanguageAdder dump, the explicit target Build ID confirmation, and emits a JSON review report. It compares observed game English text against our canonical English semantic catalog, but **never promotes mappings automatically**. Even exact text matches still require review of the UI call site and context. The dump itself does not contain a trustworthy Build ID, so the command-line build confirmation is an operator assertion, not independent provenance.

Example command, once a verified dump exists:

```bash
python Tools/inspect_languageadder_dump.py --inventory /path/to/Translation.json --target-build-id 26576233 --output Docs/languageadder-dump-review.json
```

Important limitation: this repository has no exact-build LanguageAdder dump yet. The upstream release documentation indicates how to generate one in-game; it cannot be recreated faithfully from the enum-name inventory alone. The upstream source project's current project file references an older game-library package, so the release binary's stated x64 compatibility and the source project's package version are kept as separate evidence. No game installation, F1 dump, runtime language selection, or RTL rendering is claimed here.

