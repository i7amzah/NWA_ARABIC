# NWA Outfit Skin Asset Implementation Plan

**Review date:** 2026-12-26  
**Candidate framework:** FungleAPI (research candidate only)  
**Target:** Steam App ID 945360 / Build ID 26576233  
**Status:** Technical asset plan; not an installable mod.

## 1. What is now confirmed

FungleAPI's public source provides a `CustomSkin` type. It creates a `SkinData` object and a `SkinViewData` object, then registers that view data with its cosmetic manager.

The pinned FungleAPI source audit confirms the automatic registration lifecycle: a single `ModCosmetics` subclass is discovered, its `CustomSkin[]` entries are collected, and each skin is initialized during first-scene setup. `CustomSkin.Initialize()` invokes the callback, reads `MatchPlayerColor` for preview-color behavior, reads `IdleFrame` for the default preview input, and lets FungleAPI assign `ViewDataRef`. Separately, `GlobalPatches/ExileControllerPatch.cs` reads `EjectFrame` when the ejection controller uses its ejection animation. Thus `EjectFrame` is consumed by the pinned framework even though `CustomSkin.Initialize()` does not assign it. These are source-baseline facts only. They do **not** establish the complete `SkinViewData` contract, valid sprite values, all required fields, or animation requirements for Steam Build ID `26576233`.

A separate public Among Us mod source snapshot contains a `SkinViewData` declaration with candidate fields such as `IdleFrame`, `EjectFrame`, `MatchPlayerColor`, and animation references. That declaration is from a different source snapshot and is not proof that the same members or semantics exist in the target build. See [SkinViewData Field Review](SKINVIEWDATA-FIELD-REVIEW.md).

A public Among Us mod implementation reviewed for comparison copies animation references from a vanilla skin. This is only a research lead; it is not a FungleAPI-specific, version-matched working sample and must not be treated as a tested NWA implementation.

## 2. Proposed NWA outfit asset layout

Each outfit should be exported as a single complete player-skin image, not as separately equipped shirt, trousers and backpack layers.

| Outfit ID | Display name | Proposed source files |
|---|---|---|
| `nwa_black_edition` | NWA Black Edition | `black-edition/idle.png`, `black-edition/preview.png` |
| `nwa_reverse_edition` | NWA Reverse Edition | `reverse-edition/idle.png`, `reverse-edition/preview.png` |
| `nwa_shadow_edition` | NWA Shadow Edition | `shadow-edition/idle.png`, `shadow-edition/preview.png` |
| `nwa_gray_edition` | NWA Gray Edition | `gray-edition/idle.png`, `gray-edition/preview.png` |

These are planned filenames only. No PNG export has been created, and no texture dimensions, pixels-per-unit value, pivot, or crop have been guessed.

## 3. Image-dimension evidence gate

The 270 × 428 px value documented by CorsacCosmetics belongs to that separate framework workflow. It is not a verified FungleAPI full-body skin dimension and must not be used as an export preset for this project. See [Cosmetic Image Dimensions: Evidence and Scope](COSMETIC-IMAGE-DIMENSION-EVIDENCE.md). All pixel dimensions, pivots, pixels-per-unit, alpha rules, preview crops and animation layout remain unset until a matching target-build FungleAPI asset is inspected.

## 4. Expected runtime mapping

The eventual adapter is expected to follow this **provisional** shape, subject to matching target-build evidence:

1. Create one `CustomSkin` per outfit with a stable NWA display name.
2. Load original outfit art as a Unity `Sprite` from an embedded plugin resource.
3. Configure the required `SkinViewData` members only after confirming their exact target-build declarations and semantics.
4. Establish the correct `IdleFrame` for preview and normal presentation; the pinned FungleAPI source shows it is read by the default preview path and by the exile controller's idle-animation branch.
5. Establish a valid `EjectFrame` for the ejection-animation branch. The pinned FungleAPI source reads this member when `useIdleAnim` is false, so leaving it unset may break that presentation. The exact sprite/animation convention remains unknown.
6. Decide color matching and any additional animation references only after inspecting a version-matched working sample and validating the result.
7. Register all four skins through one `ModCosmetics` implementation.

Do not assume that assigning the same sprite to `EjectFrame`, setting `MatchPlayerColor=false`, or copying any animation fields is correct for the target build. These remain unapproved implementation decisions.

In the pinned source snapshot, FungleAPI's `AssetLoader.LoadSprite` reads an embedded image resource, creates an RGBA32 texture, and creates a Unity sprite using a center pivot `(0.5, 0.5)`. The pixels-per-unit value is supplied by the caller; the helper does not prescribe a universal value or fixed image dimensions. This is only the inspected helper's behavior, not an approved final pivot/PPU setup for NWA or proof of target-build compatibility. See [FungleAPI Custom Skin Implementation Audit](FUNGLEAPI-CUSTOM-SKIN-IMPLEMENTATION-AUDIT.md).

## 5. Starter plugin and registration templates

Two non-build templates are stored in the repository: [\`Examples/FungleAPI/NWAArabicPlugin.cs.template\`](../Examples/FungleAPI/NWAArabicPlugin.cs.template) is the BepInEx/FungleAPI plugin entry point, and [\`Examples/FungleAPI/NWACosmetics.cs.template\`](../Examples/FungleAPI/NWACosmetics.cs.template) is the cosmetics registration class. It demonstrates the verified FungleAPI shape: a `ModCosmetics` subclass exposes four `CustomSkin` entries, names use FungleAPI's `Translator`, and PNG sprites are loaded through `LateSprite`. The resource names and pixels-per-unit are placeholders, the PNG files do not exist yet, and animation references are deliberately left as a required implementation step. Neither file is included in a build and neither must be treated as installable code.

## 6. Arabic localization integration finding

The inspected FungleAPI `TranslationManager.LanguageCodes` source maps several game language codes, but the mapping does not include `ar`. The project's Arabic JSON files therefore cannot be assumed to load through FungleAPI's built-in `Translator` pipeline. Arabic in-game support needs a separate verified localization integration or a framework update that explicitly supports Arabic. The current starter templates use English fallback labels only.

See [the starter-template README](../Examples/FungleAPI/README.md) for the setup checklist and this limitation.

## 7. Role-neutral visual requirements

- All four outfits must be selectable and rendered identically for every player role.
- No outfit may reveal, imply, or change a player's role.
- Do not add role-specific colors, symbols, masks, animation variants, or visibility rules.
- Keep the five NWA visual effects separate from outfit registration.
- Do not change gameplay behavior or add gameplay advantages as part of the outfit implementation.

## 8. Animation and field-configuration policy

The current NWA requirement is cosmetic outfit replacement only. No `SkinViewData` field is currently approved for assignment: the separate field declaration remains a candidate inventory, not a verified contract for Steam Build ID `26576233`. The pinned FungleAPI source consumes `IdleFrame` and `MatchPlayerColor` in `CustomSkin.Initialize()`, and consumes `EjectFrame` in the exile-controller ejection-animation branch. These reads make all three important implementation requirements to investigate, but do not approve assignments or values for the target build. Do not assign them or animation references until their exact target-build declarations and a matching working custom-skin example are verified.

After that evidence exists, configure only the minimum fields required for a static, role-neutral outfit. Do not copy animation references from an unrelated build or silently substitute arbitrary data. This outfit task does not add gameplay, role-dependent presentation, or custom animation behavior.

## 9. Build and distribution constraints

- FungleAPI's project file references .NET 6, BepInEx IL2CPP 6.0.0-be.735 and `AmongUs.GameLibs.Steam` 2026.9.29. This is useful metadata but does not prove support for Steam Build ID 26576233.
- FungleAPI's plugin interface defaults `RequiredOnAllClients` to `true`. Until its runtime behavior is validated, plan conservatively for every player who needs to see the custom cosmetics to use the same compatible mod and asset set.
- The framework's source contains a `CustomSkin` API, but the reviewed public repository does not provide a complete NWA-ready skin example with source artwork, exact image settings and multiplayer verification.
- Do not package the base game or proprietary game assets.
- Any public release must retain the project's Innersloth disclaimer and required in-game mod stamp.

## 10. Release gates

Do not mark any outfit as game-ready until all of these are satisfied:

- [ ] Exact target-build compatibility is demonstrated.
- [ ] A version-matched working custom skin establishes the image dimensions, pixels-per-unit, pivot, alpha and preview conventions.
- [ ] Four original PNG skin images and previews are exported from the approved NWA artwork.
- [ ] All four skins register without errors.
- [ ] Idle, movement, vent, ejection (including the `EjectFrame` path), and preview rendering are checked in the target build.
- [ ] Every outfit remains identical across all roles.
- [ ] Multiplayer visibility and required-client behavior are verified with the intended setup.
- [ ] No gameplay or role-identification behavior has been introduced.

## 11. References inspected

- FungleAPI source snapshot `95402669e0d7068b195b8e6c882bc39100d7289f` (2026-12-12): [CustomSkin.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CustomSkin.cs), [BaseCosmetic.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/BaseCosmetic.cs), [ModCosmetics.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/ModCosmetics.cs), [CosmeticManager.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CosmeticManager.cs), and [AssetLoader.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/AssetLoader.cs), and [ExileControllerPatch.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/GlobalPatches/ExileControllerPatch.cs).
- FungleAPI `IFungleBasePlugin.cs`: https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/PluginLoading/IFungleBasePlugin.cs
- Public `SkinViewData` definition inspected for field names: https://github.com/AU-Avengers/TownOfUs-Mira-Unity/blob/93b5a7f3f858840a21d7cb203f93aae4e2dc897c/Assets/Among%20Us/Scripts/Assembly-CSharp/SkinViewData.cs
- Example of loading a custom skin sprite and reusing vanilla animation references: https://github.com/D1GQ/TheBetterRoles/blob/d152c60aa6e2b25613e668dfbf8bbf78d5b8b6a1/src/Managers/CustomHatManager.cs
- Innersloth mod policy: https://www.innersloth.com/among-us-mod-policy/
