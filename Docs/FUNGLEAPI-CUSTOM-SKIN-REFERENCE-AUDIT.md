# FungleAPI Custom Skin Reference Audit

**Review date:** 2026-12-27  
**NWA target:** Among Us Steam App ID `945360`, Build ID `26576233`  
**Reviewed FungleAPI source:** `OBit508/FungleAPI` commit `95402669e0d7068b195b8e6c882bc39100d7289f`  
**Decision:** Keep the NWA skin runtime template blocked. A useful external Among Us custom-skin implementation has been located, but it uses a different registration/addressable system and is not proven against NWA's pinned FungleAPI source or target Build ID.

## 1. What the pinned FungleAPI source establishes

The inspected `Cosmetics/CustomSkin.cs` shows that:

- `CustomSkin` receives a `StringNames` value and an `Action<SkinViewData>` configuration callback.
- `CustomSkin.Initialize()` creates a `SkinData` and a `SkinViewData`.
- It invokes the supplied configuration callback before registering the view data.
- It copies `SkinViewData.MatchPlayerColor` into `SkinData.PreviewCrewmateColor`.
- It calls `SetPreview(viewData.IdleFrame)`.
- It registers the view data using the generated product ID.

The inspected `Cosmetics/BaseCosmetic.cs` shows that the default preview path stores the supplied sprite in `PreviewViewData.PreviewSprite`; a custom preview callback replaces that default configuration.

The inspected `Assets/Late/LateSprite.cs` confirms that the sprite is loaded lazily from an embedded assembly resource using the supplied pixels-per-unit value. The source does not establish a universal texture size or pixels-per-unit value for NWA assets.

## 1.1. Pinned FungleAPI registration lifecycle traced end to end

The pinned source establishes the framework-side discovery path:

1. The dependent plugin implements `IFungleBasePlugin`. Its default `UseAutoRegistration` value is `true`.
2. FungleAPI observes the plugin load, creates its `ModPlugin` record, and calls `ModPluginManager.Register(...)` to collect the plugin assembly's types.
3. During `RegisterTypes()`, the manager discovers a type assignable to `ModCosmetics` and passes it to `CosmeticManager.RegisterCosmetics(type, plugin)`.
4. `RegisterCosmetics` constructs that cosmetics class and calls `CosmeticManager.Add(...)`.
5. **Important distinction:** `CosmeticManager.Add(ModCosmetics)` immediately calls the *container's* `modCosmetics.Initialize()` before it reads and collects the `Skins` array into `AllSkins`. Thus, the `ModCosmetics.Initialize()` override is the source-defined place where a container may prepare its cosmetic arrays before collection. This is distinct from `CustomSkin.Initialize()`.
6. On the first-scene event (`FirstSceneLoadEvent`), `CosmeticManager.SetCosmetics(...)` iterates `AllCosmetics` and calls `Initialize()` on each individual `CustomSkin`.
7. `CustomSkin.Initialize()` creates the data/view-data objects, invokes the skin configuration callback, sets the preview from `IdleFrame`, and registers the view data.

The same source shows that `IFungleBasePlugin.FullyLoaded()` is called after type registration, whereas each individual `CustomSkin.Initialize()` is deferred to the first-scene event. Do not conflate the container's immediate `ModCosmetics.Initialize()` with the later per-skin `CustomSkin.Initialize()`.

This is a source-level lifecycle trace for the pinned FungleAPI commit only. It does not supply a working skin callback, prove the target game build, or approve any sprite field values. The NWA template's compile guard remains required.

## 1.2. Pinned repository tree checked for an upstream working example

The complete Git tree for pinned FungleAPI commit `95402669e0d7068b195b8e6c882bc39100d7289f` was enumerated through the GitHub tree API. The response reported `truncated: false`. Within that complete tree, the cosmetic-related paths consist of the API implementation under `Cosmetics/` (including `CustomSkin.cs`, `ModCosmetics.cs`, `CosmeticManager.cs`, and helper/patch files); there is no separate example/sample project or sample plugin path demonstrating a working `ModCosmetics` subclass with configured `CustomSkin` objects.

This narrows the search result: the pinned upstream repository itself supplies the framework code, but not a ready-made implementation sample. It does not prove that no third-party project exists elsewhere.

## 1.2.1. Additional FungleAPI ecosystem examples checked

Two projects from the FungleAPI author's GitHub account were checked at fixed revisions:

- [TheOldUs `TouCosmetics.cs`](https://github.com/OBit508/TheOldUs/blob/3c6e3cdcd4a4320c8982be25945e3060c01a2ec7/Cosmetics/TouCosmetics.cs) derives from `ModCosmetics` and overrides `Colors` with a list of `CustomColor` objects. Its complete repository tree at that revision (`truncated: false`) exposes no separate skin-registration source file; the inspected `TouCosmetics.cs` does not override `Skins` or construct `CustomSkin` instances.
- [FungleAPI-Example plugin](https://github.com/OBit508/FungleAPI-Example/blob/f41a4bc0d643cef1fd39a0703e27c54e5ca4f2e2/FungleAPI_Example_Plugin.cs) demonstrates a basic `IFungleBasePlugin` plugin and asset loading. Its complete repository tree at that revision (`truncated: false`) contains no cosmetics or skin implementation path.

These are useful confirmation that the author's ecosystem has plugin and color-registration examples, but neither is a configured `CustomSkin` example. They do not fill the NWA sprite/animation gap. This finding is bounded to the inspected commits and repository trees; it is not a claim that no such example exists elsewhere.

## 1.3. Stable cosmetic object identity required by the pinned manager

The pinned `CosmeticManager.Add(ModCosmetics)` implementation reads `modCosmetics.Skins` separately for its null check, `AllSkins.AddRange(...)`, and `AllCosmetics.AddRange(...)`. A property getter that constructs a new array and new `CustomSkin` objects on each access therefore supplies different instances to the two manager lists. The first-scene initialization loop operates on `AllCosmetics`, while `AllSkins` may retain different, uninitialized instances.

The NWA template previously used `get => new[] { new CustomSkin(...), ... }`, which had exactly this unstable-identity pattern. It now creates one instance-owned `RegisteredSkins` array and returns that same array from every getter call; the protected setter updates that same backing field, so getter and setter remain consistent. This keeps the same four `CustomSkin` instances in both manager lists, without assigning any unverified `SkinViewData` fields or changing the existing compile-time `#error`.

This is a source-backed structural correction to the registration container. It is not a runtime compatibility or in-game behavior claim.

## 2. External implementation located: TheBetterRoles

A source search located a concrete custom-skin implementation in [TheBetterRoles `CustomHatManager.cs`](https://github.com/D1GQ/TheBetterRoles/blob/d152c60aa6e2b25613e668dfbf8bbf78d5b8b6a1/src/Managers/CustomHatManager.cs), with related data and image-loading code:

- [`CustomSkinData.cs`](https://github.com/D1GQ/TheBetterRoles/blob/d152c60aa6e2b25613e668dfbf8bbf78d5b8b6a1/src/Network/Configs/CustomSkinData.cs)
- [`Utils.cs`](https://github.com/D1GQ/TheBetterRoles/blob/d152c60aa6e2b25613e668dfbf8bbf78d5b8b6a1/src/Helpers/Utils.cs)

The inspected implementation provides useful *comparative evidence*:

- It creates a `SkinData` and `SkinViewData` as Unity ScriptableObjects.
- It assigns `IdleFrame`, reuses it for `EjectFrame`, and sets `MatchPlayerColor`.
- It creates a preview reference separately.
- It loads a referenced stock skin and copies its animation references (idle, run, vent, climb, spawn, and kill-related animation fields) into the custom view data.
- Its image helper creates a sprite using the loaded texture's full rectangle, a pivot of `(0.53, 0.575)`, and a PPU calculated as `texture.width * 0.375f`.

These values describe that project's implementation only. They are not NWA asset specifications and must not be copied as NWA dimensions, pivot, PPU, frame layout, or animation requirements.

## 3. Why this does not unblock NWA

TheBetterRoles implementation uses its own `CustomAddressables` registration flow and helper methods. The reviewed source does not demonstrate that it uses the pinned FungleAPI `CustomSkin` API, nor does it establish compatibility with Among Us Build ID `26576233`.

In particular, the external example does not prove:

- That its API calls or field assignments compile against NWA's pinned FungleAPI source.
- That its game references match Build ID `26576233`.
- That its sprite PPU, pivot, texture dimensions, or animation setup are appropriate for NWA.
- That its custom skins are visible to unmodded clients or work in multiplayer.

It is a comparison reference, not a drop-in implementation or a build-matched skin sample.

## 4. NWA implementation boundary

Do not infer or fill in any of the following from this external implementation:

- FungleAPI `SkinViewData` assignments not established by the pinned FungleAPI source and target-build evidence.
- Whether NWA should reuse a stock skin's animation references.
- `EjectFrame` artwork or frame layout.
- `MatchPlayerColor` choice.
- Texture dimensions, padding, pivot, pixels-per-unit, or animation layout.
- Multiplayer visibility or compatibility with Build ID `26576233`.

Keep `Examples/FungleAPI/NWACosmetics.cs.template` blocked by its existing compile-time `#error` until the FungleAPI-specific registration and asset contract is verified against the target build.

## 5. Next evidence required

A suitable NWA reference must establish all of the following:

1. A working `CustomSkin` registration implementation for the same FungleAPI source/version selected for NWA, including the container `ModCosmetics.Initialize()` and per-skin configuration lifecycle.
2. The corresponding original skin artwork or a documented asset-generation source.
3. Explicit sprite/frame assignments and import settings, including pixels-per-unit and pivot.
4. A compile result against the target-build game references.
5. An in-game test on Build ID `26576233`; multiplayer visibility is a separate test.

Until these are available, the safe progress is source-contract validation and artwork preparation only. No runtime compatibility or game-ready status is claimed.

## 6. Sources

- [Pinned FungleAPI CustomSkin.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CustomSkin.cs)
- [Pinned FungleAPI BaseCosmetic.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/BaseCosmetic.cs)
- [Pinned FungleAPI ModCosmetics.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/ModCosmetics.cs)
- [Pinned FungleAPI CosmeticManager.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CosmeticManager.cs)
- [Pinned FungleAPI ModPluginManager.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/PluginLoading/ModPluginManager.cs)
- [Pinned FungleAPI LateSprite.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Assets/Late/LateSprite.cs)
- [FungleAPI README and credits](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/README.md)
- [TheBetterRoles custom-skin registration](https://github.com/D1GQ/TheBetterRoles/blob/d152c60aa6e2b25613e668dfbf8bbf78d5b8b6a1/src/Managers/CustomHatManager.cs)
- [TheBetterRoles custom-skin data model](https://github.com/D1GQ/TheBetterRoles/blob/d152c60aa6e2b25613e668dfbf8bbf78d5b8b6a1/src/Network/Configs/CustomSkinData.cs)
- [TheBetterRoles sprite-loading helper](https://github.com/D1GQ/TheBetterRoles/blob/d152c60aa6e2b25613e668dfbf8bbf78d5b8b6a1/src/Helpers/Utils.cs)
- [CorsacCosmetics examples tree](https://github.com/XtraCube/CorsacCosmetics/tree/master/Examples)

## 7. Target game-build and compile-reference alignment

A remaining game-reference identity question was clarified during the follow-up review:

- The NWA compile probes currently reference `AmongUs.GameLibs.Steam` version `2026.9.29`.
- The public Steam branch for Among Us Build ID `26576233` was updated on 2 December 2026.
- The referenced NuGet package listing identifies version `2026.9.29` as updated on 29 September 2026.
- A separate third-party deployment manifest maps Build ID `26576233` to game-version label `2026.9.29`.

The matching version label is useful corroboration; the later SteamDB update timestamp alone does **not** prove that the package is for a different game version. However, the label match still does not prove that the package's generated assemblies and IL2CPP references are identical to those from the target Steam depot, or that the pinned FungleAPI source was tested in that exact runtime.

Therefore, the successful source-contract workflow is **not** a compile against independently verified target-depot assemblies for Build ID `26576233`. It proves only that the pinned FungleAPI source and NWA contract compile together using the pinned `2026.9.29` package references. Exact package/depot identity and runtime compatibility remain unverified.

Do not change the package version by guessing. Before treating the compile probe as target-build evidence, identify a package or locally obtained, legitimately installed game reference set that is demonstrably built from Build ID `26576233`, update the probe references deliberately, and rerun the compile contract. Runtime and multiplayer checks remain separate.

Evidence:
- [SteamDB public branch/build record](https://steamdb.info/app/945360/depots/)
- [SteamDB Build 26576233 update record](https://steamdb.info/patchnotes/26576233/)
- [BepInEx BaGet package page for AmongUs.GameLibs.Steam](https://nuget.bepinex.dev/packages/AmongUs.GameLibs.Steam)

### Public package availability check (27 December 2026)

The public BepInEx BaGet package index was checked again on 27 December 2026. Its listed latest `AmongUs.GameLibs.Steam` version remains `2026.9.29`; no later public package version was listed there at the time of review. SteamDB records Build ID `26576233` as the public build updated on 2 December 2026.

This means there is currently no newer public package on that index that can simply be selected as the December target reference. Keep the probe pinned to its known package rather than inventing a version number. A target-build compile check must wait for a verified package update or use references generated from the user's own legitimate local Steam installation without uploading or redistributing proprietary game files.

Sources checked 27 December 2026:
- https://nuget.bepinex.dev/packages/AmongUs.GameLibs.Steam
- https://steamdb.info/patchnotes/26576233/


## 8. Follow-up audit: the pinned API does expose several cosmetic categories

A later complete-tree review of the **same pinned FungleAPI commit** found additional category classes that were not included in the earlier narrow skin-only review. The source tree contains `CustomHat.cs`, `CustomVisor.cs`, `CustomPet.cs`, and `CustomNamePlate.cs`. `ModCosmetics.cs` exposes arrays for `Hats`, `Skins`, `Visors`, `Pets`, and `NamePlates`; `CosmeticManager.Add()` collects each category into its corresponding manager list.

This changes the earlier API conclusion:

| Requested NWA component | Pinned API evidence | Assessment |
|---|---|---|
| Baseball cap | `CustomHat` and `ModCosmetics.Hats` | **Category exists**; artwork, view-data contract, target-build compilation and runtime still need verification. |
| Scarf/face covering while preserving the standard visor | `CustomVisor` exists, but it registers a visor cosmetic | **Not a proven fit**. Treating the scarf as a visor replacement may replace/obscure the standard visor, contrary to the approved visual requirement. |
| Jersey / T-shirt / hoodie as an independently selectable upper-body garment | No upper-body clothing category in the inspected `ModCosmetics` arrays | **Not exposed by this pinned API surface.** A `CustomSkin` is a full skin, not an independently selectable shirt. |
| Trousers as an independently selectable lower-body garment | No lower-body clothing category in the inspected `ModCosmetics` arrays | **Not exposed by this pinned API surface.** |
| Backpack as an independently selectable back accessory | No backpack/back-accessory category in the inspected `ModCosmetics` arrays | **Not exposed by this pinned API surface.** |
| Hoodie hood separately from hoodie body | No independent hood category; the hoodie reference depicts an attached hood | Keep hood attached to the hoodie. |

The `CustomHat` source exposes `BlocksVisors`, `NoBounce`, and `InFront`, and its configuration callback receives `HatViewData`. The `CustomVisor` source exposes `BehindHats` and configures `VisorViewData`. These are source-level API facts only; no unverified sprite dimensions, PPU, pivot, or target-build behavior should be inferred from them.

### Revised implementation decision

1. Continue with a separately registered NWA cap as the first plausible modular component, but keep it pending matching build evidence and a valid hat sprite/view-data setup.
2. Do not implement the face covering as a visor unless a safe approach is proven that retains the standard visor exactly as requested.
3. Do not fake shirts, trousers, hoodies, or backpacks as multiple full-body skins. Those categories are not independently exposed by the inspected `ModCosmetics` contract.
4. Keep the full set in the design catalog, with per-slot support clearly marked. Do not claim all pieces can be independently equipped until a compatible extension or API is proven.
5. Any alternative such as a separate extension/patch for missing clothing slots requires its own source audit, target-build compatibility proof, and multiplayer test before implementation.

### Pinned source files

- [CustomHat.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CustomHat.cs)
- [CustomVisor.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CustomVisor.cs)
- [CustomPet.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CustomPet.cs)
- [CustomNamePlate.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CustomNamePlate.cs)
- [ModCosmetics.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/ModCosmetics.cs)
- [CosmeticManager.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/CosmeticManager.cs)
