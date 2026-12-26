# FungleAPI Custom Skin Source Audit

**Review date:** 2026-12-26  
**Repository inspected:** https://github.com/OBit508/FungleAPI  
**Branch inspected:** `master`  
**NWA target:** Steam App ID `945360`, Build ID `26576233`  
**Status:** Source-level API audit only; not a build or runtime compatibility confirmation.

## 1. Confirmed source-level facts

The inspected FungleAPI source contains these public types and methods:

- `FungleAPI.Cosmetics.CustomSkin` derives from `BaseCosmetic`.
- Its constructor accepts a `StringNames` value, an `Action<SkinViewData>` configuration callback, and an optional preview callback.
- `CreateData()` creates a `SkinData` ScriptableObject.
- `Initialize()` creates a `SkinViewData`, invokes the supplied callback, copies `MatchPlayerColor` into the skin data, uses `IdleFrame` as the default preview image, and registers the view data with `CosmeticManager`.
- `ModCosmetics` exposes a `CustomSkin[]` property named `Skins`, so a mod can declare a collection of custom skins through this registration surface.
- `BaseCosmetic.Initialize()` sets `Data.Free = true` and `Data.NotInStore = true` for registered cosmetics.
- `AssetLoader.LoadSprite(...)` reads an embedded assembly resource, loads its bytes into a Unity `Texture2D`, then creates a `Sprite` using the caller-supplied pixels-per-unit value.
- `AssetLoader.LoadBundle(...)` is a separate route for loading an embedded AssetBundle. The inspected skin class does not itself require that route.

These findings confirm that FungleAPI has a source-level registration path for custom full-body skin data. They do not prove that the current NWA project template compiles against a particular FungleAPI binary or that the target Steam build accepts it.

## 2. What the API does not establish

The inspected files do not specify a universal NWA-ready PNG size, canvas dimensions, sprite pivot, pixels-per-unit value, texture compression setting, or animation sheet layout. Those values must come from a working skin asset built against the exact target game/framework combination.

The API also does not turn separate shirt, trousers, hat, mask, and backpack illustrations into independently wearable layers through `CustomSkin`. The current four NWA outfits must therefore be authored as complete skin artwork unless a separate, independently verified cosmetic system is selected for individual accessories.

The public source inspection does not prove:
- Compatibility with Steam Build ID `26576233`.
- Successful compilation of the existing NWA template.
- Successful registration or display in a live game.
- Multiplayer visibility or client requirements for the exact target build.
- That the five NWA visual effects have a supported effect-registration API.

## 3. NWA export decision

Keep the four approved designs as complete, role-neutral outfits:

1. Black Edition
2. Reverse Edition
3. Shadow Edition
4. Gray Edition

For each outfit, keep editable source artwork and prepare a complete-skin image plus a separate preview image. Do not invent final pixel dimensions, pivot coordinates, or pixels-per-unit. Record those values only after they are measured from a verified reference asset for the selected build.

The intended integration shape is:

1. Embed each exported image in the plugin assembly under an explicit resource name.
2. Load the image through a verified resource-loading path.
3. Create one `CustomSkin` entry per outfit.
4. Configure the relevant `SkinViewData` fields using values taken from the exact target-build declarations and a working reference skin.
5. Reuse only compatible built-in presentation data where the target build has been verified.
6. Register all four through the mod's `ModCosmetics.Skins` collection.
7. Confirm that the same outfit is available and looks the same regardless of player role.

This is an implementation outline, not installable code. Do not fill in unresolved members or resource names by guessing.

## 4. Required asset handoff checklist

For each of the four outfits:

- [ ] Approved editable source artwork exists.
- [ ] Complete player-skin composition is exported with transparency.
- [ ] Preview image is exported.
- [ ] Exact image dimensions are recorded from the verified reference convention.
- [ ] Pivot and pixels-per-unit are recorded from the verified reference convention.
- [ ] Resource name is unique and matches the project file's embedded-resource configuration.
- [ ] Image is checked for alpha edges, clipping, and visual consistency.
- [ ] Same appearance is confirmed across player roles.
- [ ] Target-build rendering and multiplayer behavior are verified.

## 5. Implementation blockers, in order

1. Obtain or inspect a legally acquired target-build environment or a trustworthy matching reference project to verify exact framework/game assembly compatibility.
2. Confirm the exact `SkinViewData` members and expected animation references from the target build, not merely from a different public game declaration.
3. Establish texture dimensions, pivot, pixels-per-unit, and preview conventions from a working skin for that exact combination.
4. Export the four original NWA outfit images and previews.
5. Build a real plugin against pinned, compatible dependencies and run automated compilation checks.
6. Verify registration, display, role-neutral appearance, and multiplayer visibility before calling the package installable.

## 6. Source files inspected

- [CustomSkin.cs](https://github.com/OBit508/FungleAPI/blob/master/Cosmetics/CustomSkin.cs)
- [BaseCosmetic.cs](https://github.com/OBit508/FungleAPI/blob/master/Cosmetics/BaseCosmetic.cs)
- [ModCosmetics.cs](https://github.com/OBit508/FungleAPI/blob/master/Cosmetics/ModCosmetics.cs)
- [CustomHat.cs](https://github.com/OBit508/FungleAPI/blob/master/Cosmetics/CustomHat.cs)
- [AssetLoader.cs](https://github.com/OBit508/FungleAPI/blob/master/Assets/AssetLoader.cs)

## 7. Project safety and distribution constraints

- NWA Arabic remains separate from NWA • IMPOSTOR.
- All outfits remain cosmetic-only and role-neutral.
- Do not distribute the Among Us base game or proprietary game files.
- Keep the required Innersloth disclaimer and in-game mod stamp in any public release.
- Do not describe this source audit or the existing templates as a completed, tested, or installable mod.
