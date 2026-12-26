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

## 1A. Automatic discovery and registration lifecycle

The pinned source also makes the plugin discovery sequence explicit:

1. When a plugin implementing `IFungleBasePlugin` is loaded, FungleAPI creates its `ModPlugin` record and calls `AlmostLoaded()`.
2. When BepInEx finishes loading plugins, FungleAPI calls `ModPluginManager.RegisterTypes()` for each registered mod.
3. During type processing, the first discovered type assignable to `ModCosmetics` is instantiated through `CosmeticManager.RegisterCosmetics(type, plugin)`. The manager calls `CosmeticManager.Add`, which invokes the cosmetics class's `Initialize()` and collects its `Skins` property.
4. The collected skins are held in `CosmeticManager.AllSkins` and `AllCosmetics`.
5. On the first-scene event, FungleAPI's cosmetic setup calls `Initialize()` on each registered cosmetic. For `CustomSkin`, this is where the `SkinData`/ `SkinViewData` objects are created and the supplied configuration callback is invoked.
6. The `HatManager.Initialize` postfix inserts the resulting custom `SkinData` objects into the game's skin list, ahead of the existing vanilla entries (while retaining the empty skin first).

Two practical conclusions follow from this exact source snapshot:
- NWA's single `NWACosmetics : ModCosmetics` class matches the framework's auto-discovery shape. The source's `ProcessType` guard only accepts a `ModCosmetics` subtype while the plugin has not yet acquired one; do not split NWA's four outfits across multiple `ModCosmetics` subclasses.
- The `CustomSkin` callback is not the point where the skin list is first discovered. It is invoked later, during cosmetic initialization on first-scene setup. This is a source-level lifecycle observation, not proof that the pinned framework works with Build ID `26576233`.

Pinned sources:
- [FungleApiPlugin.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Api/FungleApiPlugin.cs)
- [ModPluginManager.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/PluginLoading/ModPluginManager.cs)
- [HatManagerPatch.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/Patches/HatManagerPatch.cs)
- [ExileControllerPatch.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/GlobalPatches/ExileControllerPatch.cs)
- [Translator.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Translation/Translator.cs)

## 1B. SkinViewData members consumed by the pinned FungleAPI source

A precise distinction is needed between members that the pinned FungleAPI source itself consumes and members approved for NWA's target build.

In `CustomSkin.Initialize()`, the pinned FungleAPI source:
- invokes the supplied configuration callback with a newly created `SkinViewData`;
- reads `viewData.MatchPlayerColor` and copies it into `SkinData.PreviewCrewmateColor`;
- reads `viewData.IdleFrame` and passes it to `SetPreview()`;
- registers the view data and stores the returned reference in `SkinData.ViewDataRef`.

A second consumer exists in `GlobalPatches/ExileControllerPatch.cs`: the exile sequence reads `SkinViewData.IdleFrame` when the exile controller uses its idle animation, and reads `SkinViewData.EjectFrame` when it uses the ejection animation. Therefore `EjectFrame` is consumed by the pinned FungleAPI runtime path even though `CustomSkin.Initialize()` does not assign it. A skin intended to support the normal ejection animation must not assume that `EjectFrame` can be omitted.

This confirms that `MatchPlayerColor`, `IdleFrame`, and `EjectFrame` are members consumed by this FungleAPI source baseline. It does **not** establish their declarations, semantics, nullability, animation compatibility, or valid values in Steam Build ID `26576233`. Nor does it prove that setting only these members is sufficient for a valid static skin. Do not copy values from another mod or populate the NWA callback until the exact target-build contract and a matching sample are verified.

| Member | Pinned FungleAPI source fact | NWA target decision |
|---|---|---|
| `MatchPlayerColor` | Read after the callback to set preview color behavior | Source-consumed; target semantics/value unverified; do not assign |
| `IdleFrame` | Read after the callback and passed to preview setup | Source-consumed; target declaration/asset setup unverified; do not assign |
| `EjectFrame` | Read by the pinned exile-controller patch for the ejection animation; not assigned by `CustomSkin.Initialize()` | Runtime-consumed in this source snapshot; target declaration/value and asset convention remain unverified; do not assign yet |
| `ViewDataRef` | Set by FungleAPI after registering the created view data | Framework-managed in this path; do not assign in the NWA callback |

This is a narrower and more accurate result than saying that the FungleAPI source does not name any fields: the source clearly consumes two members, while the target-build contract remains unverified. Keep the NWA callback empty until exact target-build evidence is available.

## 1C. Plugin callback timing and lazy sprite loading

The pinned framework source distinguishes three initialization moments:

- **`AlmostLoaded()`:** `FungleApiPlugin.Load()` calls this as soon as a dependent plugin implementing `IFungleBasePlugin` is registered. FungleAPI's README warns that its systems may not yet be fully initialized at this point.
- **Type registration and `FullyLoaded()`:** when BepInEx finishes loading plugins, FungleAPI runs `ModPluginManager.RegisterTypes()`. It processes the plugin's types, discovers its `ModCosmetics` subclass, and calls `FullyLoaded()` at the end of registration. The FungleAPI README explicitly recommends putting initialization that depends on API systems in `FullyLoaded()`.
- **First-scene cosmetic initialization:** the cosmetic objects already collected by `CosmeticManager.Add` are initialized on `FirstSceneLoadEvent`. This is when each `CustomSkin.Initialize()` creates its game data and invokes its view-data callback.

The NWA entry-point template already implements `FullyLoaded()` and keeps `Load()` minimal. Preserve that arrangement; do not move cosmetic registration into `Load()` or `AlmostLoaded()`.

The lazy image path is also now source-confirmed:

1. Constructing a `LateSprite` stores the resource name, assembly and caller-supplied PPU. Its base `LateAsset` constructor queues a deferred asset getter in `AssetLoader.LateAssets`.
2. Reading `LateSprite.Asset` before `Helpers.GameIsRunning` becomes true returns the default value (null for `Sprite`) without loading.
3. Once the game is running, the getter loads the sprite on first access and caches the result. `LateSprite.LoadAsset()` delegates to `AssetLoader.LoadSprite`; exceptions are logged and the result may still be null.
4. FungleAPI's asset-loading coroutine iterates the deferred asset queue and clears it after processing.

This confirms the lazy-loading lifecycle, but it does not select an NWA PPU, image size, crop, pivot or target-build-compatible sprite field. A future callback must handle a null sprite and must not turn the placeholder PPU into a runtime value.

Pinned sources:
- [FungleAPI README](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/README.md)
- [FungleApiPlugin.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Api/FungleApiPlugin.cs)
- [IFungleBasePlugin.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/PluginLoading/IFungleBasePlugin.cs)
- [ModPluginManager.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/PluginLoading/ModPluginManager.cs)
- [LateSprite.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/Late/LateSprite.cs)
- [LateAsset.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/Late/LateAsset.cs)

## 1D. Deferred asset queue and main-menu startup order

The pinned source exposes the exact consumer of the deferred asset queue:

1. `MainMenuManager.Start` starts FungleAPI's `RunStartUp` coroutine.
2. `RunStartUp` iterates `ModPluginManager.AllPlugins` and yields each plugin's `CoLoadAssets` coroutine before yielding the game's own `mainMenuManager.RunStartUp()`.
3. FungleAPI's `CoLoadAssets` starts its nested loader coroutine after the ship-prefab loading step. That coroutine invokes each queued `Func<object>`, yields once between entries, and then sets `AssetLoader.LateAssets = null`.
4. A `LateAsset<T>` constructed before the queue is cleared adds its getter to the list. A `LateAsset<T>` constructed after the queue has been cleared sees a null list and is not enqueued, because the constructor uses null-conditional `?.Add`. Its `Asset` getter can still attempt lazy loading later when accessed and `Helpers.GameIsRunning` is true.

Important limitation: the queue coroutine catches and suppresses exceptions around each queued getter. The separate `LateSprite.LoadAsset()` path logs its own load exception and returns null. Therefore, the absence of a startup exception is not proof that every sprite loaded successfully; a future NWA implementation should explicitly validate non-null sprite results and log missing embedded resources.

This adds a concrete timing rule to the template: create `LateSprite` instances during the normal plugin/cosmetic registration path before main-menu asset loading, and still treat `.Asset` as nullable. Do not create runtime sprites or choose a PPU based on this lifecycle alone.

Pinned source permalinks:
- [MainMenuManager.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/GlobalPatches/MainMenuManager.cs)
- [FungleApiPlugin.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Api/FungleApiPlugin.cs)
- [AssetLoader.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/AssetLoader.cs)
- [LateAsset.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/Late/LateAsset.cs)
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
