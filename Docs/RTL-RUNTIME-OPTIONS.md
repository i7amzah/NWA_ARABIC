# Arabic RTL Runtime Options and Integration Decision

**Review date:** 26 December 2026  
**Target:** Among Us Steam App ID 945360 / Build ID 26576233  
**Status:** Technical assessment only. No RTL engine has been integrated or tested in Among Us.

## Why this is a separate integration problem

The Arabic JSON catalog can be valid while still rendering incorrectly. Correct Arabic UI requires more than setting text direction: contextual letter shaping, Unicode bidirectional ordering, punctuation handling, mixed Arabic/Latin text, wrapping, font glyph coverage, and correct behavior for rich-text tags and runtime placeholders.

The existing FungleAPI review establishes a candidate skin-registration path, but does not establish which text component the target game's menus use or provide a verified RTL text pipeline. Therefore, do not add an RTL package to the mod until the actual text component and target-build references are inspected.

## Candidate approaches

### 1. RTLTMPro (open-source candidate)

The upstream RTLTMPro project describes Arabic, Farsi, and Hebrew support on top of TextMeshPro, including contextual Arabic shaping, bidirectional text, rich text, multiline text, input fields, dropdowns, and tashkeel. Its repository identifies an MIT license.

- Upstream: https://github.com/pnarimani/RTLTMPro
- License: https://github.com/pnarimani/RTLTMPro/blob/master/LICENSE

**Potential fit:** If the target UI uses a compatible TextMeshPro version and the package can be adapted to the game's runtime, it is a plausible prototype candidate.

**Unverified:** The target build's TextMeshPro version, API compatibility, Unity assembly references, IL2CPP behavior, input/dropdown patch points, and multiplayer/client behavior. The project must not bundle or compile it based on the README alone.

### 2. Unity Advanced Text Generator

Unity's current documentation describes advanced RTL support in newer text systems. A Unity 6.7 TextMeshPro announcement describes an Advanced Text Generator based on HarfBuzz, ICU, and FreeType, but identifies the TextMeshPro feature as experimental.

- Unity language direction documentation: https://docs.unity.com/en-us/engine/6000.3/manual/uitoolkits/uielements/uie-work-with-text/language-direction
- Unity TextMeshPro Advanced Text Generator announcement: https://discussions.unity.com/t/advanced-text-generator-in-textmesh-pro/1744544

**Potential fit:** A future Unity-based text stack may provide shaping and bidi at the engine level.

**Unverified:** The Among Us target build's Unity version and whether this experimental feature exists in its shipped runtime. It must not be assumed available to this mod.

### 3. Pre-shaped/reordered strings

Transforming Arabic strings before assigning them to a plain text component may appear simpler, but it can break mixed-direction content, punctuation, placeholders, rich-text tags, line wrapping, selection, and dynamically formatted strings. It also risks storing visual-order text in the source catalog.

**Decision:** Do not use manual string reversal or store pre-reversed Arabic as the canonical translation. Keep the catalog in normal logical Unicode order.


### Important mixed-multiline limitation

Although the README advertises multiline RTL text, an upstream maintainer has stated that **multiline mixed-direction text (Arabic combined with English/Latin runs) is not supported by the plugin itself** and would require deeper TextMeshPro layout support. Treat mixed Arabic/English multiline strings as a specific blocker test, not as a feature that can be assumed to work. See [upstream issue #70](https://github.com/pnarimani/RTLTMPro/issues/70).

## New public-source TMP evidence

Public Among Us-related generated declarations in AmongUsMenu and SickoMenu include `TMPro.TMP_Text` text getter/setter and alignment APIs. This makes TMP a credible investigation candidate, but does not prove that every target screen uses TMP or that those declarations match Build 26576233. The evidence and its limits are recorded in [TMP-TEXT-EVIDENCE.md](TMP-TEXT-EVIDENCE.md).

**Decision unchanged:** do not add an RTLTMPro dependency or patch until the exact target-build component and version are confirmed.

## Required discovery before choosing a runtime implementation

1. Identify the actual text components used by the target build's menu, lobby, meeting, results, and input-field UI.
2. Confirm the exact TextMeshPro and Unity assemblies and versions present in the target build, if any.
3. Inspect the game's localization and text assignment call sites to find a reversible patch point.
4. Verify whether the selected RTL engine can be loaded under the mod loader and target IL2CPP environment.
5. Verify font licensing and glyph coverage for Arabic letters, presentation behavior, punctuation, Arabic/Western digits, and required symbols.
6. Test input fields and dropdowns separately; static labels do not prove interactive text works.
7. Test dynamic placeholders and rich-text markup without mutating the canonical source strings.
8. Verify fallback behavior and ensure non-Arabic languages pass through unchanged.

## Prototype acceptance gates

A prototype is acceptable only when it passes the cases in [ARABIC-RTL-ACCEPTANCE-CHECKLIST.md](ARABIC-RTL-ACCEPTANCE-CHECKLIST.md) on the exact target build:

- Arabic letters join contextually and remain readable.
- Arabic and Latin segments keep correct logical order.
- Numbers, punctuation, parentheses, and placeholders remain paired and legible.
- Text wraps and aligns correctly without clipping at supported UI scales.
- Buttons, dropdowns, and input fields accept and display text correctly.
- Rich-text tags do not leak into the displayed text or corrupt the order.
- English and other existing languages remain unchanged.
- No repeated conversion occurs when a label is refreshed or reloaded.

## Decision for NWA Arabic

**Do not select or bundle an RTL dependency yet.** First identify the exact text component and version used by Build ID 26576233. If it is compatible TextMeshPro, RTLTMPro can be evaluated in an isolated prototype. If the target uses another text stack, evaluate that stack's supported shaping/bidi path instead.

The target build is not installed or exercised by this repository's automated checks. All current RTL evidence is a test plan, not a runtime result.

## RTLTMPro prototype boundary

The upstream project states that it requires TextMeshPro and provides Arabic/Persian/Hebrew support, rich-text handling, multiline text, and RTL input/dropdown components. Its README also documents behavior that needs deliberate testing, including the `ForceFix` option for strings beginning with Latin characters and possible issues with multiline English when that option is forced.

- Upstream README: https://github.com/pnarimani/RTLTMPro
- Upstream license: MIT (see the repository's `LICENSE` file).

This makes RTLTMPro a reasonable **isolated prototype candidate**, not a drop-in mod dependency. The game must first be shown to use a compatible TextMeshPro API, and the prototype must test existing game labels and input controls without replacing every component blindly. Do not copy the package into this repository or claim support until those gates pass.

## Safe source-string contract

- Keep `Localization/ar/strings.json` in normal logical Unicode order.
- Apply shaping/bidi only at the final display boundary, after localization lookup and formatting.
- Never write processed visual-order strings back into the catalog or cache them as canonical translations.
- Preserve placeholders and rich-text markup; test mixed Arabic/Latin strings, numbers, and repeated refreshes.
- If the target UI is not TextMeshPro, do not force RTLTMPro into it; evaluate the actual text component instead.

## Repository adapter template

`Examples/RTL/LocalizedTextPipeline.cs.template` provides a display-boundary interface without bundling an RTL library or hooking any game component. It deliberately returns source text unchanged when no verified adapter is supplied. See `Examples/RTL/README.md` for the call order and constraints. This is architecture scaffolding only; it is not compiled or wired into the game.

## Adapter contract checks

`Examples/RTL/AdapterContract/` is a small .NET 8 console test harness that compiles the adapter template and checks its language gate, no-processor fallback, case-insensitive Arabic locale selection, original logical-string handoff, null-result fallback, and null-input rejection. GitHub Actions runs it automatically. Passing these checks validates only the isolated C# boundary; it does **not** validate Unity, TextMeshPro, IL2CPP, game UI hooks, actual Arabic shaping, or Steam Build 26576233.
