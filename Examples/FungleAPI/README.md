# FungleAPI starter templates

These are source templates only. They are not a compiled plugin and cannot be installed into Among Us.

## Files

- `NWAArabicPlugin.cs.template`: BepInEx entry point implementing `IFungleBasePlugin` and declaring a dependency on FungleAPI.
- `NWACosmetics.cs.template`: one `ModCosmetics` implementation registering the four NWA outfit concepts as `CustomSkin` entries.

## Before turning templates into a build

1. Confirm that the selected FungleAPI release supports the exact target game build (Steam App ID 945360 / Build ID 26576233). This is not verified yet.
2. Create a real .NET project and add the matching FungleAPI and BepInEx references for that verified release.
3. Add the four original PNG skin images as embedded resources using the exact resource names in `NWACosmetics.cs.template`.
4. Establish the correct image dimensions, pixels-per-unit, transparent padding and preview conventions from a working skin on the same build. The template now uses `0f` only as a non-build sentinel; it is not a usable PPU. Replace it only after inspecting a working skin on the exact target build.
5. Copy compatible animation references from a verified vanilla skin for the exact build. The template intentionally does not guess these fields.
6. Check the `SkinViewData` initialization and preview/ejection behavior, then verify the four outfits in the target game and multiplayer setup.
7. Preserve the rule that every outfit looks the same regardless of player role.

## Arabic localization finding

The inspected FungleAPI `TranslationManager.LanguageCodes` map does not contain `ar`. Also, `TranslateFromJsonFolder` expects `language` and translator identifiers at the JSON root, while NWA's canonical catalog stores entries inside a nested `strings` object. The catalog therefore needs an adapter even if an Arabic language enum is confirmed. The target game's `SupportedLangs` enum has not yet been verified for Arabic. See `Docs/ARABIC-LOCALIZATION-INTEGRATION.md`; do not claim in-game Arabic support yet.

## Multiplayer and release

FungleAPI's `IFungleBasePlugin.RequiredOnAllClients` defaults to `true`. The intended client requirements and visibility of the custom skins must be checked with the chosen framework version. Do not promise that unmodded players can see the custom skins.

Do not include Among Us game binaries or proprietary game assets in this repository. Follow the current Innersloth mod policy and required mod identification/stamp rules before any public release.

## Current status

- Plugin entry point template: drafted, not compiled.
- Four skin registrations: drafted, not compiled.
- PNG game assets: not exported.
- Animation references: not configured.
- Arabic in-game integration: not implemented.
- Build 26576233 compatibility: unverified.
