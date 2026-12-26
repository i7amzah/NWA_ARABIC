# Target Build 26576233 — Compatibility Research

**Review date:** 2026-12-26  
**Steam App ID:** 945360  
**Public Build ID:** 26576233  
**Build date:** 2026-12-02  
**Project:** NWA Arabic

## Result

**Compatibility remains unverified. Do not label this project install-ready.**

The public Steam build changed the Among Us content depot on 2026-12-02. SteamDB lists the build as 26576233 and reports changes to the Windows content depot, including Unity asset bundles. A Steam Build ID alone does not identify the game's managed API surface or prove that a particular mod loader/plugin works with it.

## Framework evidence reviewed

| Component | Evidence found | Conclusion for this target |
|---|---|---|
| BepInExPack AmongUs | A preconfigured BepInEx 6 IL2CPP package exists for Among Us. | Loader availability is not proof that this exact build is supported. |
| Specimen | Its published supported game version is Among Us 2024.3.5; its custom cosmetics loader currently documents hats only. | Not sufficient evidence for Build 26576233 or the planned outfit/effect set. |
| Hydra | Its v2.1.0 announcement says it added support for Among Us v19.0; later v2.3.0 release notes mention 64-bit Steam/Itch builds. | This is useful ecosystem evidence, but it is not a cosmetic SDK and does not prove support for this exact Steam Build ID. |
| AllTheRoles | Its repository README lists Among Us 19.0.0 and custom cosmetics including hats, visors and nameplates. | Evidence that some 19.0.0 mods handle those cosmetic categories; it does not establish a reusable public asset pipeline for NWA or support for full-body outfits/effects. |

## Required evidence before implementation/export

1. A framework release explicitly supporting the exact game version represented by Build 26576233, or a reproducible compatibility test against that build.
2. Confirmation of which exact cosmetic slots are supported. Current evidence points to hats, visors and nameplates in one 19.0.0 mod; it does not confirm full-body outfits or custom visual effects.
3. Confirmed texture/atlas format, dimensions, alpha handling, pivots, naming and asset registration rules.
4. A clean launch test and in-game visual test on the target build.
5. Confirmation that the mod remains cosmetic-only and does not reveal player roles.

## Project decision

- Keep the nine NWA SVG files as editable concept artwork.
- Keep all four outfits available to every role.
- Keep all five effects cosmetic, non-graphic and role-neutral.
- Do not generate guessed sprite atlases or claim that SVG files can be dropped into the game.
- Do not bundle or redistribute Among Us game files.
- Revisit this document when a framework publishes exact-build support or when a reproducible target-build test becomes available.

## Policy reminder

Innersloth's mod policy says mods are not officially supported, game updates may break them, and released mods must include the required disclaimer and in-game mod stamp. This project must remain clearly unofficial and must not include the base game.

## Research references

- SteamDB — Among Us Build 26576233: https://steamdb.info/patchnotes/26576233/
- BepInExPack AmongUs: https://thunderstore.io/c/among-us/p/BepInEx/BepInExPack_AmongUs/
- Specimen framework: https://github.com/EnoPM/Specimen
- AllTheRoles (19.0.0 release/cosmetic categories): https://github.com/Zeo666/AllTheRoles
- Hydra releases: https://github.com/MrDiamond64/Hydra/releases
- Hydra v2.1.0 announcement: https://github.com/MrDiamond64/Hydra/discussions/228
- Innersloth Mod Policy: https://www.innersloth.com/among-us-mod-policy/
