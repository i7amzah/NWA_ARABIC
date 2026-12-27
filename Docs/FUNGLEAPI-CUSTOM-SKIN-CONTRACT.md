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

### 2.1. Callback and preview behavior

The pinned `CustomSkin` implementation has two separate callbacks:

- `Action<SkinViewData>` configures the actual skin view data. The callback is invoked synchronously inside the individual `CustomSkin.Initialize()` path, after the framework creates the `SkinViewData` ScriptableObject and before it registers that object.
- The optional `Action<PreviewViewData>` is passed to `BaseCosmetic`. If it is absent, `SetPreview(viewData.IdleFrame)` creates the preview data and assigns that supplied idle sprite as `PreviewSprite`. If it is present, the callback configures preview data instead of the default sprite assignment.

The callback order matters: the preview callback is executed by `SetPreview` after the skin configuration callback. A preview callback does not replace or populate the in-game `SkinViewData` fields. The framework also does not validate that `IdleFrame` is non-null before passing it into the default preview path. A future implementation must validate the resolved sprite before relying on either the in-game view data or default preview. No field values or sprite assignment strategy are selected here.

### 2.2. Compile-probe field coverage

The repository's compile-only `BuildProbe/SkinApiCompileProbe.cs` checks read/write access for the following members against its configured generated interop references:

- `SkinViewData.IdleFrame` and `SkinViewData.EjectFrame` as `UnityEngine.Sprite` references.
- `SkinViewData.MatchPlayerColor` as a `bool`.
- `SkinViewData.IdleAnim` and `SkinViewData.RunAnim` as `UnityEngine.AnimationClip` references.
- `SkinData.ViewDataRef` and `SkinData.StoreName`.

This confirms that those members compile against the references supplied to that probe. It does not establish that the package is byte-for-byte the official target Steam depot for Build ID `26576233`, that every field is required, or that any particular animation reference is valid for an NWA skin. The exact target-build assembly identity and runtime behavior remain unverified.

### 3. Sprite loading and scale

The pinned `LateSprite` constructor requires the caller to provide a `PixelsPerUnit` float. It does not provide a verified NWA default. The source-level contract therefore accepts a caller-supplied `verifiedPixelsPerUnit` value rather than embedding an arbitrary number.

The reviewed `AssetLoader.LoadSprite` implementation provides more concrete loader behavior:

- It creates a `Texture2D` using `TextureFormat.RGBA32` with mipmaps disabled.
- It loads the embedded resource bytes through `Texture2D.LoadImage`.
- Its `readable` argument is inverted for `LoadImage`'s `markNonReadable` parameter: the default `readable = false` requests a non-readable texture after loading.
- It creates a sprite over the full texture rectangle, with a centered pivot `(0.5, 0.5)`, and passes the caller-supplied PPU to `Sprite.Create`.
- Unless disabled, the resulting sprite is marked `DontUnload`.

`LateSprite` resolves the resource from the calling plugin assembly by its exact manifest-resource name and forwards the PPU to `AssetLoader.LoadSprite`. Therefore, any eventual PNG must be included as an embedded resource and its resource name must match exactly. The repository has not yet verified a target-build image size, PPU, atlas layout, or frame sequence; those values must not be guessed from this loader code.

### 3.1 Lazy sprite resolution and failure behavior

The pinned `LateAsset<T>` and `LateSprite` implementations add an important timing constraint:

- Constructing a `LateSprite` stores the assembly, manifest-resource name, and PPU; it does not immediately create the Unity sprite.
- `LateAsset<T>.Asset` returns the default value while `Helpers.GameIsRunning` is false. Once the game is running, it calls `LoadAsset()` lazily and caches the returned object.
- The `LateAsset<T>` constructor also registers a deferred accessor in `AssetLoader.LateAssets`.
- `LateSprite.LoadAsset()` catches load exceptions, logs the failure, and returns its local sprite variable. A failed load can therefore leave `Asset` null; the wrapper does not supply a substitute sprite.
- `AssetLoader.LoadSprite` resolves the exact embedded manifest-resource name from the selected assembly, decodes the PNG bytes, and creates the sprite using the caller-supplied PPU.

Consequently, a future skin callback must not assume that a `LateSprite` field is already a valid `Sprite` merely because the wrapper was constructed. The callback needs an evidence-backed runtime timing point and a deliberate null/load-failure path before assigning any view-data member. Do not add a guessed fallback image or assign a null sprite to make the template compile. The existing compile guard remains in place.

Pinned source files:
- [LateAsset.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/Late/LateAsset.cs)
- [LateSprite.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/Late/LateSprite.cs)
- [AssetLoader.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/AssetLoader.cs)

## What this does not establish

- Exact runtime PNG width or height.
- A valid PPU value for any NWA outfit.
- The exact embedded-resource naming convention used by a future NWA project file.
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
