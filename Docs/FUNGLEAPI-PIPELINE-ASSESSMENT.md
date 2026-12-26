# FungleAPI Pipeline Assessment

**Review date:** 2026-12-27  
**Repository reviewed:** https://github.com/OBit508/FungleAPI  
**Project target:** Among Us Steam App ID 945360, Build ID 26576233  
**Assessment status:** Promising research candidate; pinned source-contract build passed; game compatibility remains unverified.

## Executive result

FungleAPI is a stronger candidate for NWA's outfit work than the previously reviewed hats-only pipelines. Its public source contains a `CustomSkin` implementation and a registration path that inserts custom `SkinData` entries into the game's skin list. This is direct code evidence for a custom player-skin slot, rather than an inference from the README's broad phrase "custom cosmetics."

This does **not** prove that FungleAPI works in the running game on Steam Build 26576233, that its multiplayer synchronization is suitable for NWA, or that the existing SVG concept art can be exported directly into its required Unity assets. A compile-only source-contract workflow has since built the pinned FungleAPI source and compiled NWA's registration/API contract successfully; its exact scope is recorded below.

## Source evidence reviewed

The source-level observations below refer to the pinned commit above, not a moving `master` branch. The snapshot is a research reference only; it does not establish compatibility with Steam Build ID `26576233`.

| Source file | What the source shows | NWA relevance |
|---|---|---|
| `Cosmetics/CustomSkin.cs` | Creates `SkinData` and `SkinViewData`, accepts a callback to configure the skin view data, and registers the view data through the cosmetic manager. | Direct evidence of a custom skin implementation. |
| `Cosmetics/ModCosmetics.cs` | Exposes a `Skins` collection alongside hats, visors, pets and nameplates. | A mod can register skin entries through the framework's cosmetic container. |
| `Cosmetics/CosmeticManager.cs` | Maintains `AllSkins`; adds a mod's skins to that collection and initializes registered cosmetics. | Shows the framework's registration path. |
| `Cosmetics/Patches/HatManagerPatch.cs` | Rebuilds the game's skin list and inserts the registered custom `SkinData` entries. | Confirms the custom skin entries are added to the in-game skin catalog. |
| `Cosmetics/Helpers/CosmeticProvider.cs` and `CosmeticLocator.cs` | Register runtime Unity objects as Addressables resources. | Shows an asset-registration mechanism; it does not fully specify NWA's export/texture pipeline. |
| `Cosmetics/Patches/RoleEffectAnimationPatch.cs` | Applies custom color data to the existing role-effect animation renderer. | This is color handling, not evidence of a custom effect-animation or custom VFX registration API. |
| `FungleAPI.csproj` | Targets .NET 6, references BepInEx IL2CPP 6.0.0-be.735 and `AmongUs.GameLibs.Steam` 2026.9.29. | Useful target-era build metadata, but not an exact Steam Build ID compatibility declaration. |

## Compile-only source-contract verification\n\nOn 2026-12-26, GitHub Actions run [52018604741](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52018604741) completed successfully. It checked out the pinned FungleAPI source commit `95402669e0d7068b195b8e6c882bc39100d7289f`, restored and built that source, then restored and compiled NWA's compile-only contract against it. The contract covers the `BasePlugin` / `IFungleBasePlugin` shape, `ModCosmetics`, four `CustomSkin` registrations, `LateSprite`, selected `SkinViewData` members, and the plugin reference.\n\n**What this establishes:** the tested source API and selected declarations compile together in that CI environment.\n\n**What this does not establish:** target Steam Build ID `26576233` runtime compatibility, successful game launch, actual sprite creation/loading, correct in-game appearance, client synchronization, or multiplayer visibility. The workflow intentionally performs no game launch or runtime test.\n\n## Feature fit

| NWA requirement | Assessment | Notes |
|---|---|---|
| Four complete NWA player outfits | **Potentially supported as custom skins** | The source implements `CustomSkin`. Treat each outfit as a complete skin candidate, not as independently equippable shirt/pants/backpack parts. Actual visual asset setup remains to be established. |
| NWA Crown as a separate hat | **Potentially supported** | A `CustomHat` implementation exists. This can be assessed separately from the full-body outfit skins. |
| Five custom visual effects | **Not established** | The reviewed cosmetic subsystem has no demonstrated custom effect asset/animation collection. The role-effect patch only changes color handling. Keep all five effects at concept stage. |
| Same outfit for every player role | **Compatible with the project rule in principle** | The skin registration is not role-specific in the inspected class. NWA must still avoid adding role-dependent visibility logic. |
| Other players can see custom skins | **Unverified** | The reviewed files do not establish the complete multiplayer distribution/handshake behavior for the intended setup. |
| Exact Steam Build 26576233 support | **Unverified** | The project references a dated Steam game-libraries package (2026.9.29), but that alone does not prove compatibility with Build ID 26576233. |

## License and dependency note

The FungleAPI repository includes a GNU GPL-3.0 license. Before selecting it as a dependency or incorporating any of its code, review the license obligations for the intended distribution model. This assessment does not copy FungleAPI source into NWA Arabic.

## Decision

1. Add FungleAPI to the shortlist as the leading candidate for prototyping the four outfits as complete player skins.
2. Do not mark FungleAPI as selected, compatible, or install-ready yet.
3. Do not invent sprite dimensions, atlas layouts, pivots, texture formats or alpha rules. Derive them from a version-matched example or the framework's actual runtime requirements.
4. Keep the five NWA effects as concept-only until a documented effect/VFX extension point is identified.
5. Keep the NWA Crown as a possible separate custom hat; it is not a substitute for the four full-body outfit skins.
6. Preserve the role-neutral rule: all outfits must look the same regardless of the player's role.
7. Do not distribute Among Us game files or proprietary game assets.

## Evidence still required

- Runtime evidence that the pinned FungleAPI revision works with Steam Build 26576233; the source-contract build is not runtime evidence.
- A working example of a custom skin using the current framework revision, including source assets and configuration.
- Exact texture/atlas dimensions, frame layout, alpha, pivots, naming and preview requirements.
- Evidence of how custom skin IDs and assets are synchronized or made visible to other modded clients.
- A safe, reproducible test on the target build before any install-ready claim.
- A separate, documented route for the five cosmetic visual effects, if one exists.

## References

- FungleAPI repository: https://github.com/OBit508/FungleAPI
- `CustomSkin.cs`: https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CustomSkin.cs
- `ModCosmetics.cs`: https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/ModCosmetics.cs
- `CosmeticManager.cs`: https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CosmeticManager.cs
- `HatManagerPatch.cs`: https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/Patches/HatManagerPatch.cs
- `RoleEffectAnimationPatch.cs`: https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/Patches/RoleEffectAnimationPatch.cs
- `FungleAPI.csproj`: https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/FungleAPI.csproj
- Innersloth mod policy: https://www.innersloth.com/among-us-mod-policy/

## Asset loading follow-up

The pinned source-level behavior of embedded image loading, `LateSprite` lazy resolution, and `CustomSkin.Initialize()` is recorded separately in [FungleAPI Asset Loading Contract](FUNGLEAPI-ASSET-LOADING-CONTRACT.md). That audit documents implementation details only; it does not approve runtime image settings or establish target-build runtime compatibility.
