# FungleAPI Asset Loading Contract — Pinned Source Audit

**Review date:** 2026-12-26  
**Source repository:** https://github.com/OBit508/FungleAPI  
**Pinned source commit:** `95402669e0d7068b195b8e6c882bc39100d7289f`  
**NWA target:** Among Us Steam App ID `945360`, Build ID `26576233`  
**Status:** Source behavior documented; target runtime and asset settings remain unverified.

## 1. Confirmed source behavior

The following observations come from the pinned source files, not from a live game test.

### Embedded image loading

In `Assets/AssetLoader.cs`, `LoadSprite(Assembly assembly, string resource, float PixelsPerUnit, bool readable = false, bool dontUnload = true)`:

1. Reads the named embedded resource using `assembly.GetManifestResourceStream(resource)`.
2. Creates a `Texture2D(2, 2, TextureFormat.RGBA32, false)`.
3. Calls `LoadImage(stream.ToArray(), !readable)`.
4. Creates a sprite over the full texture rectangle.
5. Uses center pivot `(0.5, 0.5)`.
6. Passes the caller-supplied `PixelsPerUnit` to `Sprite.Create`.
7. Calls `DontUnload()` by default.

The helper does **not** prescribe a universal pixel dimension or pixels-per-unit value. The source code does not validate a missing resource stream or check the boolean result from `LoadImage`. NWA must therefore verify resource names and image decode success before treating a loaded sprite as valid.

### Lazy sprite lifecycle

In `Assets/Late/LateSprite.cs`, the constructor stores the resource name, caller assembly and PPU; it does not immediately decode the image.

In `Assets/Late/LateAsset.cs`:

- The `Asset` getter returns the default value while `Helpers.GameIsRunning` is false.
- Once the game is running, the getter calls `LoadAsset()` when its cached asset is null.
- The constructor attempts to add an asset getter to `AssetLoader.LateAssets`; the queue may be null depending on lifecycle timing.
- A failed load that returns null can be attempted again on a later getter call.

In `LateSprite.LoadAsset()`, exceptions are caught and logged, and the method returns null after failure. A successful plugin startup or registration therefore does not by itself prove every embedded sprite decoded successfully.

### Custom skin initialization order

In `Cosmetics/CustomSkin.cs`, `Initialize()`:

1. Creates the `SkinData`.
2. Creates a `SkinViewData`.
3. Invokes the supplied configuration callback.
4. Copies `viewData.MatchPlayerColor` into `data.PreviewCrewmateColor`.
5. Calls `SetPreview(viewData.IdleFrame)`.
6. Registers the view data and assigns the returned reference to `data.ViewDataRef`.

This ordering means a configured, valid `IdleFrame` is required by the preview setup path. The pinned FungleAPI source also consumes `EjectFrame` in its exile-controller animation path, as documented in the separate pipeline assessment. Neither observation supplies approved target-build values or proves which animation references NWA should assign.

## 2. NWA implementation consequences

- Keep the current cosmetics template blocked from compilation until a matching target-build asset example is available.
- Do not treat the template's zero PPU sentinel as a usable value.
- Do not guess dimensions, PPU, crop, animation layout or alpha conventions.
- Before registration, verify each embedded resource exists under its exact manifest name.
- After lazy loading, explicitly validate each sprite result and log a per-outfit success/failure result.
- Do not mark a skin successful merely because FungleAPI discovered the `ModCosmetics` subclass.
- Keep all four outfits role-neutral and visually identical across roles.
- Do not add custom effects or gameplay changes through this skin path.

## 3. Evidence still required

- A working FungleAPI custom-skin sample matching the target build/version.
- Confirmed image dimensions, PPU, pivot and alpha requirements from that sample or authoritative framework documentation.
- Confirmed idle and ejection presentation requirements for the target build.
- A buildable NWA plugin against a pinned, compatible FungleAPI release.
- Runtime validation of embedded resource lookup, sprite creation, preview and in-game rendering.
- Multiplayer visibility validation for the intended client setup.

## 4. Pinned source references

- [AssetLoader.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/AssetLoader.cs)
- [LateAsset.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/Late/LateAsset.cs)
- [LateSprite.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/Late/LateSprite.cs)
- [CustomSkin.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CustomSkin.cs)
- [ModCosmetics.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/ModCosmetics.cs)
- [ExileControllerPatch.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/GlobalPatches/ExileControllerPatch.cs)


### Custom hat asset and registration path

The pinned `Cosmetics/CustomHat.cs` source confirms the constructor shape `CustomHat(StringNames, Action<HatViewData>, Action<PreviewViewData>?)`. During `Initialize()`, FungleAPI creates `HatData`, copies the `BlocksVisors`, `NoBounce`, and `InFront` flags from the `CustomHat` instance, creates a `HatViewData`, invokes the supplied configuration callback, copies `MatchPlayerColor` to `PreviewCrewmateColor`, sets the preview from `MainImage`, and registers the view data as `ViewData.<ProductId>`.

Consequences for NWA:
- `MainImage` must be a successfully loaded sprite because FungleAPI passes it directly to `SetPreview()`.
- The eight image members confirmed in the package metadata are represented as separate resource placeholders in `Examples/FungleAPI/NWAHats.cs.template`; this avoids silently treating a front image as a valid back/left/climb/floor image.
- The NWA hat sets `BlocksVisors = false` so the standard visor is not intentionally blocked.
- The template checks each lazy sprite for null, but remains blocked by `#error` until all final assets and target-build settings are verified.
- `CustomHat.Initialize()` source behavior does not supply sprite dimensions, PPU, pivot, crop, or a target-build asset recipe.

`CosmeticManager.Add()` reads each category property repeatedly: it checks for null, then reads the property again for `AllHats.AddRange`, and again for `AllCosmetics.AddRange`. Therefore, the NWA `Hats` getter must return the same cached array and same `CustomHat` instances each time. Do not allocate a new array in the getter.

The new compile-only source contract covers the constructor, `Hats` category, three hat flags, and all eight `HatViewData` image assignments plus `MatchPlayerColor`. It does not instantiate the game, load sprites, or prove Build ID 26576233 compatibility.


### Exact sprite-construction behavior from pinned source

The pinned `Assets/AssetLoader.cs` implementation of `LoadSprite()` confirms three concrete details:

1. It reads the embedded resource stream from the supplied assembly and calls `Texture2D.LoadImage()` on its bytes.
2. It creates the sprite with a full-texture rectangle and a fixed normalized pivot of `(0.5, 0.5)`.
3. It passes the caller-supplied `PixelsPerUnit` value directly to `Sprite.Create()`.

Therefore, the pinned helper does not expose a per-sprite pivot parameter: all sprites created through this helper are centered. The PPU is configurable, but the correct NWA value is still unknown and must not be guessed. The helper also does not resize or crop the image; it uses the loaded texture's full width and height. This is direct evidence about the pinned FungleAPI helper, not proof that its behavior matches the target game's exact build or that a particular source-image dimension is correct.

`LateAsset<T>.Asset` returns the default value while `Helpers.GameIsRunning` is false, and otherwise loads once on first access. The NWA template therefore treats a null sprite as a hard failure rather than allowing an invalid preview or view-data registration to proceed. The exact queue-drain timing remains subject to the lifecycle evidence in the existing late-asset timing notes.


### LateSprite timing — pinned lifecycle traced

The pinned source lifecycle was traced through `FungleApiPlugin.Load()`, `SceneManager.sceneLoaded`, `FirstSceneLoadEvent`, `CosmeticManager.SetCosmetics()`, `CustomHat.Initialize()`, and `FungleApiPlugin.CoLoadAssets()`.

- Plugin `Load()` registers the NWA plugin and hooks the first scene-loaded callback.
- On the first scene load, FungleAPI sets `Helpers.GameIsRunning = true`, calls `FirstSceneLoadEvent`, and only after that calls `FungleAssets.LoadAll()`.
- `CosmeticManager.SetCosmetics(FirstSceneLoadEvent)` iterates registered cosmetics and calls each cosmetic's `Initialize()`.
- `CustomHat.Initialize()` invokes the supplied `HatViewData` configuration callback. At this point `LateSprite.Asset` is permitted to load because `GameIsRunning` is already true; if not loaded yet, the getter loads and caches the sprite synchronously.
- `LateAsset` also queues a deferred getter. During the later loading coroutine, `CoLoadAssets()` invokes queued getters one by one and then clears the queue. If a sprite was already loaded during cosmetic initialization, the queued getter simply returns its cached asset.

Conclusion for the current NWA template: resolving `LateSprite.Asset` inside the `CustomHat` view-data callback is consistent with this pinned source's first-scene lifecycle; it does not depend on the later coroutine running first. This is source-level lifecycle evidence only. The template remains blocked until the actual directional/state image set, PPU, target build, and in-game appearance are verified.

Failure-handling caveat: `CoLoadAssets()` catches and suppresses exceptions from queued getter invocation, and `LateSprite.LoadAsset()` catches loading exceptions and returns null. The NWA template's explicit null check is therefore important: it converts a swallowed late-load failure into a visible initialization failure rather than silently registering missing artwork.
