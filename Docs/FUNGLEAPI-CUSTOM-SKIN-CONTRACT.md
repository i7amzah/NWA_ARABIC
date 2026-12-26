# FungleAPI Custom Skin Source Contract

**Review date:** 2026-12-27  
**Pinned source:** FungleAPI `95402669e0d7068b195b8e6c882bc39100d7289f`  
**Target:** Among Us Steam App ID `945360`, requested Build ID `26576233`  
**Status:** Source-level API inspection only; no in-game runtime or multiplayer validation.

## Confirmed from the pinned source

### 1. Registration shape

- A mod supplies a `ModCosmetics` implementation.
- `ModCosmetics.Skins` exposes an array of `CustomSkin` entries.
- `CosmeticManager.RegisterCosmetics` creates the implementation and passes it to `CosmeticManager.Add`.
- The manager initializes each registered cosmetic during its first-scene-load path.

This confirms the source-level registration path used by the compile-only contract. It does not prove the NWA plugin is loaded by the game.

### 2. CustomSkin configuration

The inspected `CustomSkin` constructor accepts:
- a `StringNames` value for the cosmetic name;
- an `Action<SkinViewData>` configuration callback;
- an optional `Action<PreviewViewData>` preview callback.

During initialization, the framework creates a `SkinViewData`, invokes the configuration callback, copies `MatchPlayerColor` into `SkinData.PreviewCrewmateColor`, and uses `IdleFrame` as the default preview sprite.

The source exposes `IdleFrame`, `EjectFrame`, and `MatchPlayerColor` as fields/properties used by the current compile-only contract. Their correct runtime values, required frame content, and target-build expectations still need a matching reference skin and in-game test.

### 3. Sprite loading and scale

The pinned `LateSprite` constructor requires the caller to provide a `PixelsPerUnit` float. It does not provide a verified NWA default. The source-level contract therefore accepts a caller-supplied `verifiedPixelsPerUnit` value rather than embedding an arbitrary number.

The reviewed `AssetLoader.LoadSprite` implementation provides more concrete loader behavior:\n\n- It creates a `Texture2D` using `TextureFormat.RGBA32` with mipmaps disabled.\n- It loads the embedded resource bytes through `Texture2D.LoadImage`.\n- Its `readable` argument is inverted for `LoadImage`'s `markNonReadable` parameter: the default `readable = false` requests a non-readable texture after loading.\n- It creates a sprite over the full texture rectangle, with a centered pivot `(0.5, 0.5)`, and passes the caller-supplied PPU to `Sprite.Create`.\n- Unless disabled, the resulting sprite is marked `DontUnload`.\n\n`LateSprite` resolves the resource from the calling plugin assembly by its exact manifest-resource name and forwards the PPU to `AssetLoader.LoadSprite`. Therefore, any eventual PNG must be included as an embedded resource and its resource name must match exactly. The repository has not yet verified a target-build image size, PPU, atlas layout, or frame sequence; those values must not be guessed from this loader code.

## What this does not establish

- Exact runtime PNG width or height.
- A valid PPU value for any NWA outfit.\n- The exact embedded-resource naming convention used by a future NWA project file.
- Whether every `SkinViewData` field must be assigned for the target build.
- Whether the game accepts the resulting cosmetic without errors.
- Whether other players can see the cosmetic in multiplayer.
- Whether any of the five planned NWA visual effects have a supported role-neutral registration API.

## Required next evidence

1. Obtain a version-matched, working FungleAPI skin sample or inspect a legally installed target-build reference skin.
2. Record its source build, framework revision, image dimensions, PPU, pivot, frame naming/layout, exact embedded-resource name, and all populated `SkinViewData` fields.
3. Adapt one NWA outfit to that verified contract without copying proprietary game artwork.
4. Test loading, preview, in-game appearance, host/client visibility, and cleanup in a private session.
5. Only after those tests, change the export manifest from `not_exported` and compatibility status from unverified.

## Pinned source files

- [CustomSkin.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CustomSkin.cs)
- [ModCosmetics.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/ModCosmetics.cs)
- [BaseCosmetic.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/BaseCosmetic.cs)
- [LateSprite.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/Late/LateSprite.cs)
- [CosmeticManager.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CosmeticManager.cs)
