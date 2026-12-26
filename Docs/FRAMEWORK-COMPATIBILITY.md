# Framework Compatibility Review

Review date: 26 December 2026

## Target build recorded by the project

- Steam App ID: `945360`
- Steam Build ID: `26576233`
- Branch: `public`
- SteamDB lists this build as updated on 2 December 2026.

Source: https://steamdb.info/patchnotes/26576233/

## Findings

### Innersloth mod policy

Innersloth states that it does not provide official technical mod support and that game updates may break mods. Its policy requires the mod stamp during gameplay and a disclaimer on the mod's webpage or GitHub. Local-appearance-only modifications are treated differently from gameplay changes for server registration.

Source: https://www.innersloth.com/among-us-mod-policy/

Required disclaimer is included in the repository README.

### BepInEx

The BepInEx Among Us pack is a general Unity IL2CPP mod loader package. Its existence does not prove compatibility with this exact Steam build or provide a custom-cosmetics API by itself.

Source: https://thunderstore.io/c/among-us/p/BepInEx/BepInExPack_AmongUs/

### Specimen

The Specimen framework page currently lists Among Us 2024.3.5 as its supported version and describes custom cosmetics as hats-only. That is not sufficient evidence for compatibility with target build 26576233, so this project must not claim Specimen support for the selected build.

Source: https://github.com/EnoPM/Specimen

### FungleAPI — code-level skin support

A source review found a real `CustomSkin` implementation, a `ModCosmetics.Skins` registration property, and a manager patch that adds custom `SkinData` entries to the game's skin list. Its `AssetLoader` can load an embedded image resource as a Unity sprite. The inspected `SkinViewData` fields include `IdleFrame`, `EjectFrame`, `MatchPlayerColor`, and existing animation references.

This makes FungleAPI the current leading candidate for prototyping the four NWA outfits as complete player skins. It is not yet selected or build-verified: the exact Steam Build ID 26576233, image settings, multiplayer visibility and effect/VFX support remain unverified. The reviewed FungleAPI source does not demonstrate a custom VFX registration pipeline.

Detailed notes: [FUNGLEAPI-PIPELINE-ASSESSMENT.md](FUNGLEAPI-PIPELINE-ASSESSMENT.md) and [NWA-SKIN-ASSET-IMPLEMENTATION-PLAN.md](NWA-SKIN-ASSET-IMPLEMENTATION-PLAN.md).

Source: https://github.com/OBit508/FungleAPI

### Official technical information

Innersloth maintains a public technical-information repository for mod developers. Its documentation distinguishes host-only and all-client mods and explains mod identification/registration. This project should continue to keep gameplay unchanged and treat the planned outfits/effects as local visual cosmetics unless the design is explicitly revised.

Source: https://github.com/Innersloth-LLC/AmongUsModdingInformation

## Decision

**Framework compatibility with build 26576233 is not yet verified.**

Do not select a framework solely because it supports an older Among Us release or because it is a general-purpose Unity loader. Before producing an installable package, verify the exact build against the framework's release notes and test it with a legally installed copy of the game.

## Work that can proceed without the game installed

- Original NWA outfit artwork and layered source files.
- Original non-graphic cosmetic effect artwork/animation concepts.
- Arabic translation review and key validation.
- Documentation, asset naming, and packaging design.

## Work that remains blocked

- Confirming in-game sprite dimensions, atlas layout, and import format.
- Runtime integration and cosmetic registration.
- Verifying that all four outfits render correctly in-game.
- Confirming effect timing and visibility in a real game session.
