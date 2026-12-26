# FungleAPI Custom Skin — Source-Level Implementation Audit

Status: source inspection completed; target-build compatibility remains unverified.
Target under evaluation: Steam App ID `945360`, Build ID `26576233`.
Inspected upstream repository: https://github.com/OBit508/FungleAPI  
Pinned source snapshot: `95402669e0d7068b195b8e6c882bc39100d7289f` (master, 2026-12-12).  
This is a source snapshot, not a claim that the release or snapshot is compatible with Steam Build ID `26576233`.

The pinned `FungleAPI.csproj` also declares `AmongUs.GameLibs.Steam` package version `2026.9.29` (alongside `BepInEx.Unity.IL2CPP` `6.0.0-be.735`). This is a concrete dependency-version fact, but the package version string alone does not establish equivalence with Steam Build ID `26576233`, which SteamDB records as a separate December 2, 2026 public build. Keep compatibility marked unverified until the exact game assembly/API surface is matched.

## 1. Confirmed registration path

The inspected source establishes this sequence:

1. A mod supplies a `ModCosmetics` implementation whose `Skins` property returns `CustomSkin[]`.
2. `CosmeticManager.Add(ModCosmetics)` adds those entries to `AllSkins` and `AllCosmetics`.
3. During the first-scene setup, `CosmeticManager` calls `Initialize()` on each registered `BaseCosmetic`.
4. `CustomSkin.Initialize()` creates `SkinData` and `SkinViewData`, invokes the supplied `Action<SkinViewData>`, sets the preview from `IdleFrame`, and registers the view data through `CosmeticManager.Register`.
5. `BaseCosmetic.Initialize()` associates the cosmetic with its `StringNames` entry and marks its data `Free` and `NotInStore`.

Primary source files:
- `Cosmetics/CustomSkin.cs`
- `Cosmetics/BaseCosmetic.cs`
- `Cosmetics/ModCosmetics.cs`
- `Cosmetics/CosmeticManager.cs`

At the pinned source snapshot, `ModCosmetics.Skins` is explicitly typed as `CustomSkin[]`; `CosmeticManager.Add` adds the entries to `AllSkins` and `AllCosmetics`. The first-scene setup initializes each registered `BaseCosmetic`.

## 2. Confirmed image-loading behavior

The inspected `Assets/AssetLoader.cs` contains:

- `LoadSprite(Assembly, resource, PixelsPerUnit, ...)`: reads an embedded resource, creates a `Texture2D` using `TextureFormat.RGBA32`, calls `LoadImage`, then creates a `Sprite`.
- The sprite pivot is explicitly set to `(0.5f, 0.5f)` (center).
- The `PixelsPerUnit` value is supplied by the caller; the loader does not establish a universal NWA skin value.
- The loaded texture dimensions are determined by the decoded image. The helper does not impose a fixed width or height.
- `LoadBundle` is also available for embedded AssetBundles.
- The inspected `CustomSkin` source does not itself define a required PNG size, atlas layout, or animation-frame convention.
- `CustomSkin.Initialize()` copies `SkinViewData.MatchPlayerColor` to `SkinData.PreviewCrewmateColor`, and supplies `SkinViewData.IdleFrame` to the preview setup. This confirms the preview data flow but does not prove that those are the only fields required by the target build.

Pinned source permalinks:
- [CustomSkin.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CustomSkin.cs)
- [BaseCosmetic.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/BaseCosmetic.cs)
- [ModCosmetics.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/ModCosmetics.cs)
- [CosmeticManager.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CosmeticManager.cs)
- [AssetLoader.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/AssetLoader.cs)
- [LateSprite.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/Late/LateSprite.cs)
- [LateAsset.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/Late/LateAsset.cs)

This is useful evidence about the current helper implementation, not proof that the current master branch matches the target game build.

## 3. Constructor and lazy-sprite details

The pinned `CustomSkin` constructor signature is:

```csharp
public CustomSkin(StringNames hatName, Action<SkinViewData> configureData,
                  Action<PreviewViewData> configurePreview = null)
```

The first argument is passed to `BaseCosmetic.CosmeticName` and later associated with the created cosmetic data. The second argument is stored and invoked by `CustomSkin.Initialize()` after the `SkinViewData` instance is created. The optional preview callback is handled by `BaseCosmetic.SetPreview()`. This establishes the constructor and callback flow only; it does not establish which sprite members a working skin must populate.

`LateSprite` is a lazy wrapper, not an already-loaded sprite. Its `Asset` getter returns the default value while `Helpers.GameIsRunning` is false; otherwise it calls `LoadAsset()` on first access and caches the result. `LateSprite.LoadAsset()` calls `AssetLoader.LoadSprite()`, catches load exceptions, logs the failure, and returns null. Therefore, the template must not assume that a `LateSprite` reference is itself a ready `Sprite` or that loading cannot fail.

The upstream code search for `new CustomSkin(` and `CustomSkin(` in the pinned FungleAPI repository surfaced the constructor declaration and manager references, but no complete concrete skin-registration example. The search was also checked against the repository's public code index; no separate version-matched implementation was established. This is a bounded search finding, not proof that no example exists elsewhere.

## 4. Independent implementation cross-check (not target-build proof)

A separate public Among Us mod repository, `Moon-Scar-Studio/LightInDark`, contains a concrete skin path in `CosmicPatches.cs` at pinned commit `429c2d0ba44b607f12f8c0168acd84ba870b288b`. Its `BuildSkinView` method creates a `SkinViewData`, sets `MatchPlayerColor = false`, and assigns a generated sprite to `IdleFrame`. Its separate `BuildSkinData` method creates `SkinData`, sets `ProductId`, `Free`, `NotInStore`, and `ChipOffset`. The repository also maintains a view-data cache and supplies the skin view through its own cache patch. This demonstrates one concrete implementation pattern in that project's API environment, but it is **not** a FungleAPI registration sample.

An additional public decompiled Among Us source snapshot (`Denis-Postal/FINAL-among-us-source-code`, commit `5d7af5d44d53ab55fd21571ae48d9345e0312131`) exposes `SkinViewData` declarations containing `IdleFrame`, `EjectFrame`, `RelatedHat`, `RelatedVisor`, and `MatchPlayerColor`. Its `SkinData` declaration includes `ViewDataRef`, `StoreName`, and an icon-loading path that reads `IdleFrame`. These are candidate API details from that snapshot only.

Neither repository is proven to use Steam Build ID `26576233`, and neither establishes the exact contract of the pinned FungleAPI version. Therefore this cross-check does **not** authorize copying its registration, cache, or asset-reference logic into the NWA template. `IdleFrame` and `MatchPlayerColor` remain plausible candidates, while `EjectFrame`, `RelatedHat`, `RelatedVisor`, `ViewDataRef`, and the other fields remain unapproved for the target. We still need declarations or a compiled assembly tied to the exact target build and exact FungleAPI dependency before changing the intentionally empty callback.

References:
- [LightInDark CosmicPatches.cs at pinned commit](https://github.com/Moon-Scar-Studio/LightInDark/blob/429c2d0ba44b607f12f8c0168acd84ba870b288b/Light/Cosmic/CosmicPatches.cs)
- [Among Us SkinViewData.cs candidate snapshot](https://github.com/Denis-Postal/FINAL-among-us-source-code/blob/5d7af5d44d53ab55fd21571ae48d9345e0312131/Assets/Scripts/Assembly-CSharp/SkinViewData.cs)
- [Among Us SkinData.cs candidate snapshot](https://github.com/Denis-Postal/FINAL-among-us-source-code/blob/5d7af5d44d53ab55fd21571ae48d9345e0312131/Assets/Scripts/Assembly-CSharp/SkinData.cs)

## 5. Concrete example availability

A code search of the pinned public FungleAPI snapshot for a concrete `new CustomSkin(...)` registration did not return a complete working mod implementation. The inspected framework files define the constructor and registration pipeline, but do not show a full, verified NWA-like skin configuration with all required `SkinViewData` fields. This is a bounded search result, not proof that no external example exists. No external example has been promoted into the template because its framework/game version would first need to match the target.

## 6. What this does and does not settle

| Property | Source-level finding | NWA decision |
|---|---|---|
| Sprite format | `LoadSprite` decodes an embedded image into RGBA32 texture | PNG remains the chosen source/export format, pending runtime test |
| Pixel width/height | No fixed dimensions enforced in this helper | Keep unset |
| Pivot | Center `(0.5, 0.5)` in `LoadSprite` | Record as helper default only; verify target skin alignment |
| Pixels per unit | Passed into `LoadSprite` by caller | Keep unset until matching sample is inspected |
| Skin registration | `CustomSkin[]` -> `AllSkins` -> `Initialize` | Registration shape is understood at source level |
| Preview | Uses `SkinViewData.IdleFrame` as preview input | Need a verified view-data setup example |
| Animation | No required frame layout established by the inspected skin class | Keep unset |
| Build compatibility | Not established by reading master source | Unverified |

## 7. Next evidence gate

Before exporting final runtime images or writing a compiled plugin:

- Pin a FungleAPI release/commit and verify its game dependency against Build ID `26576233`.
- Inspect an actual `CustomSkin` implementation using the exact same API version.
- Identify all required `SkinViewData` sprite fields and animation references from matching generated game declarations or a matching sample.
- Confirm PPU and visual alignment with a matching reference; do not infer them from the helper signature.
- Keep all four NWA outfits role-neutral and cosmetic-only.
- Do not include proprietary Among Us assets or binaries in this repository.

## 8. Scope boundary

This audit concerns cosmetic outfit registration only. It does not implement gameplay changes, role logic, or weapon/attack effects. The four NWA source designs remain separate from NWA • IMPOSTOR.
