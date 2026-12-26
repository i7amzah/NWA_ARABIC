# StringNameUtils Inventory Pipeline Assessment

**Review date:** 2026-12-26  
**Target:** Among Us Steam App ID 945360 / Build ID 26576233  
**Candidate:** xChipseq/StringNameUtils  
**Decision:** Useful as a *reference-build inventory dumper only*; not an approved dependency and not verified for the NWA target build.

## What the inspected source actually does

The public project exposes a generic `StringNameDumper<T>`. Its `Dump()` method reads the active `TranslationController` language, iterates the runtime enum values, resolves each identifier through the selected language unit, and writes a JSON dictionary when a dump directory is configured. Its plugin can dump the current language or iterate the supported language enum values.

That makes it potentially useful for obtaining real enum identifiers and their source-language strings from a running game. It is not a standalone database of the target game's identifiers: the dump depends on the game assemblies and runtime loaded by the version on which it runs.

The project README says the output is written under `StringNameUtils/Dumped`, and that its replacement loader accepts `replace_{language}.json` files. The NWA project does not need to copy or bundle this utility to use a separately obtained data dump.

## Critical version mismatch

The inspected project file references:

- `AmongUs.GameLibs.Steam` version `2025.9.9`
- `Reactor` version `2.3.1`
- `BepInEx.Unity.IL2CPP` version `6.0.0-be.735`

Those package references do **not** establish compatibility with NWA's target Steam Build ID `26576233`. They are older than the 2026.9.29 game-library reference seen in the current FungleAPI research. Therefore, do not assume this particular published source build can run against the target build or produce a valid target-build inventory.

The tool is also an in-game plugin. It requires a running Among Us process and its loaded `StringNames` enum. It cannot produce the target inventory from this repository alone.

## NWA-side data bridge added

An independent converter has been added:

~~~bash
python Tools/convert_stringnameutils_dump.py \
  --dump path/to/dumped_English.json \
  --base-language English \
  --output path/to/target-inventory.json
~~~

It validates that the dump is a non-empty JSON object, that identifiers look like C# enum names, and that values are strings. It writes the normalized `Base Language` + identifier structure expected by `Tools/build_languageadder_translation.py`.

This converter is original NWA tooling. It does not import, copy, or bundle StringNameUtils code. It does not prove the dump came from Build ID `26576233`; that provenance must be checked separately before any mapping is marked verified.

## Recommended use

1. Treat StringNameUtils as a possible way to obtain an enum inventory only if a compatible build is available.
2. Do not use the inspected 2025.9.9 package as proof of compatibility with Build ID `26576233`.
3. Obtain a dump generated from the exact target build, or a trustworthy public inventory tied to that exact build.
4. Normalize the dump with the NWA converter.
5. Review semantic-to-game mappings against that inventory; never infer identifiers from similar English labels.
6. Keep Arabic shaping, bidi, font coverage, and layout validation as separate release gates.

## Licensing

The upstream StringNameUtils repository is GPL-3.0. NWA's converter was written independently and only consumes a user-supplied JSON data file. Do not copy upstream source or bundle its binary without reviewing the applicable license obligations.

## Sources reviewed

- Upstream project and usage: https://github.com/xChipseq/StringNameUtils
- Dumper implementation: https://github.com/xChipseq/StringNameUtils/blob/main/StringNameUtils/StringNameDumper.cs
- Loader implementation: https://github.com/xChipseq/StringNameUtils/blob/main/StringNameUtils/StringNameLoader.cs
- Project package references: https://github.com/xChipseq/StringNameUtils/blob/main/StringNameUtils/StringNameUtils.csproj
- NWA Arabic backend assessment: `Docs/CUSTOM-ARABIC-LANGUAGE-BACKEND.md`

## Current status

StringNameUtils is a potential inventory source, not a confirmed compatible tool for this target build. The NWA catalog contains 86 semantic keys: 26 are marked verified, 35 remain candidates pending source-string/call-site review, and 25 remain unverified. The target-package enum inventory is available, but it does not replace a LanguageAdder English text dump or the required UI-context review.
