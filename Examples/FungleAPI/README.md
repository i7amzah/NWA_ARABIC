# FungleAPI starter templates

These are source templates only. They are not a compiled plugin and cannot be installed into Among Us.

## Files

- `NWAArabicPlugin.cs.template`: BepInEx entry point implementing `IFungleBasePlugin` and declaring a dependency on FungleAPI.
- `NWACosmetics.cs.template`: legacy full-skin API example only. Its four placeholder entries are not approved NWA clothing designs and must not be used as substitutes for the five uploaded reference images or their modular pieces.

## Verified FungleAPI lifecycle

The plugin template intentionally keeps `Load()` minimal and uses `FullyLoaded()` for work that depends on FungleAPI. The pinned framework calls `AlmostLoaded()` when it first registers a dependent plugin, then discovers `ModCosmetics` during `RegisterTypes()`, and calls `FullyLoaded()` after type registration completes. There are two distinct cosmetics initialization stages: `CosmeticManager.Add()` immediately calls the container's `ModCosmetics.Initialize()` before it collects the container's arrays; later, the first-scene event calls `Initialize()` on each registered `BaseCosmetic`/`CustomSkin`. Keep this order; do not move registration into BepInEx `Load()` or FungleAPI `AlmostLoaded()`.

`LateSprite` is deferred: it is queued when constructed, returns null before the game is marked running, and attempts to load/cache the embedded sprite on access afterward. A failed load can still return null. This lifecycle does not establish the NWA sprite dimensions, PPU or `SkinViewData` field setup.

### Deferred sprite queue timing

FungleAPI's main-menu startup coroutine runs each registered plugin's `CoLoadAssets` before the game's own main-menu startup. The framework processes the `LateAsset` getter queue during that phase and then clears the queue. The four `LateSprite` declarations in `NWACosmetics` are static fields, so keep their creation in the normal cosmetic type-registration path rather than constructing new wrappers later. A wrapper created after the queue is cleared will not be queued, although accessing its `.Asset` later can still trigger lazy loading once the game is running. The `Skins` property must also return the same cached array and `CustomSkin` instances on every access: the pinned `CosmeticManager.Add()` reads that property multiple times when populating `AllSkins` and `AllCosmetics`. The template uses one instance-owned array and keeps its setter consistent with its getter.

The queue suppresses exceptions from individual queued getters, and `LateSprite` can return null after a load failure. A future runtime implementation must explicitly check every loaded sprite for null and report missing embedded resources; a clean startup alone does not prove all four assets loaded.
## Before turning templates into a build

1. Confirm that the selected FungleAPI release supports the exact target game build (Steam App ID 945360 / Build ID 26576233). This is not verified yet.
2. Create a real .NET project and add the matching FungleAPI and BepInEx references for that verified release.
3. Add the four original PNG skin images as embedded resources using the exact resource names in `NWACosmetics.cs.template`.
4. Establish the correct image dimensions, pixels-per-unit, transparent padding and preview conventions from a working skin on the same build. The template now uses `0f` only as a non-build sentinel; it is not a usable PPU. Replace it only after inspecting a working skin on the exact target build.
5. Verify the exact `SkinViewData` contract and a working custom skin for the exact build before assigning any sprite, color, ejection, or animation fields. The current template intentionally leaves its configuration callback empty. `LateSprite` is a lazy wrapper; its `.Asset` getter may return null before the game is running or after a load failure, so a future callback must handle that safely.
6. Check the `SkinViewData` initialization and preview/ejection behavior, then verify the four outfits in the target game and multiplayer setup.
7. Preserve the rule that every outfit looks the same regardless of player role.

## Arabic localization finding

The inspected FungleAPI `TranslationManager.LanguageCodes` map does not contain `ar`. Also, `TranslateFromJsonFolder` expects `language` and translator identifiers at the JSON root, while NWA's canonical catalog stores entries inside a nested `strings` object. The catalog therefore needs an adapter even if an Arabic language enum is confirmed. The target game's `SupportedLangs` enum has not yet been verified for Arabic. See `Docs/ARABIC-LOCALIZATION-INTEGRATION.md`; do not claim in-game Arabic support yet.

## Multiplayer and release

FungleAPI's `IFungleBasePlugin.RequiredOnAllClients` defaults to `true`. The intended client requirements and visibility of the custom skins must be checked with the chosen framework version. Do not promise that unmodded players can see the custom skins.

Do not include Among Us game binaries or proprietary game assets in this repository. Follow the current Innersloth mod policy and required mod identification/stamp rules before any public release.

## Current status

- Plugin entry point template: drafted, not compiled.
- Four skin registrations: drafted; configuration callback intentionally empty pending target-build evidence, not compiled.
- PNG game assets: not exported.
- Animation references: not configured.
- Verified end-to-end `CustomSkin` sample for Build 26576233: not located in the inspected public FungleAPI snapshot.
- Arabic in-game integration: not implemented.
- Build 26576233 compatibility: unverified.


## Approved modular clothing direction (27 December 2026)

The active NWA visual direction is recorded in `Cosmetics/Modular/modular-components.json`. The four earlier presentation-only editions are not approved designs. The five uploaded reference images remain unchanged and are the only approved source references.

Two separate cap masters are available: `Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg` and `Artwork/Masters/Modular/Headwear/nwa-cap-black-streetwear.svg`. The pinned source exposes `CustomHat` and `ModCosmetics.Hats`; the compile-only contract now includes that category. A successful compile would only prove source-level API compatibility, not target-build or runtime compatibility.

The pinned source also exposes `CustomVisor`, but it is not approved as a scarf substitute because the normal Among Us visor must remain visible. The inspected cosmetic container does not expose independent shirt, hoodie, trousers, or backpack categories. Do not register these as multiple full-body skins and claim they are separate clothing slots. See `Docs/FUNGLEAPI-CUSTOM-SKIN-REFERENCE-AUDIT.md` and `Cosmetics/Modular/README.md`.


## Dedicated NWA hat template

`NWAHats.cs.template` is a separate, intentionally compile-blocked scaffold for both approved NWA caps (gray-jersey and black-streetwear). It uses the pinned source's actual `CustomHat(StringNames, Action<HatViewData>, ...)` registration shape and the `ModCosmetics.Hats` category. It keeps one cached `CustomHat[]` because `CosmeticManager.Add()` reads the category property multiple times (null check, then each of the two list additions).

The template declares two separate `CustomHat` registrations and sixteen embedded-resource placeholders: eight `HatViewData` image properties per cap, confirmed by the package metadata probe. `MainImage` is also used by `CustomHat.Initialize()` as the preview image. Every loaded sprite is checked for null before assignment. The template intentionally remains blocked by `#error`: neither cap has a final directional PNG set yet, PPU is still a zero sentinel, and the 300×375 artwork is only a layout candidate. Do not remove the block or reuse one front image for every direction/state without reviewing the actual artwork and target-build behavior.

The pinned FungleAPI source contract now compile-checks the `CustomHat` constructor, `Hats` category, `BlocksVisors`, `NoBounce`, `InFront`, and the `HatViewData` callback assignments. A successful compile is source/package compatibility evidence only; it is not a game launch or proof of Steam Build 26576233 compatibility. Neither hat replaces the standard visor, and no role-dependent code is used.

### Direction study (concept only)

`Artwork/Concepts/Headwear/nwa-cap-direction-studies.svg` is a schematic comparison sheet for the two caps and eight named view/state slots. It is not a sprite atlas or a game-ready export. Left-facing lettering is kept readable, but the silhouettes, side details, rotations, alignment and state mapping are provisional and need visual review against the approved references and a working target-build asset. Do not crop this sheet into runtime sprites. The 16 resource placeholders and the compile block remain unchanged.
