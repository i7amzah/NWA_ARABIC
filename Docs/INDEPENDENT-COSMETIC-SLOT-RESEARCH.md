# Independent Cosmetic Slot Research

**Date:** 2026-12-27  
**Target:** Among Us 2D, Steam App ID 945360, Build ID 26576233  
**Purpose:** Find a compatible way to expose NWA clothing pieces as separately selectable items without disguising them as full-body skins.

## Current pinned framework: FungleAPI

The pinned FungleAPI source exposes these cosmetic containers:

- `CustomHat[] Hats`
- `CustomSkin[] Skins`
- `CustomVisor[] Visors`
- `CustomPet[] Pets`
- `CustomNamePlate[] NamePlates`

The source-level compile contract for `CustomHat[] Hats` now passes in CI. This proves the hat category compiles against the pinned source snapshot only. It does not prove compatibility with Steam Build 26576233 or in-game behavior.

The inspected contract does not expose independent upper-body, lower-body, or backpack slots. The visor slot is not an acceptable face-covering workaround because the NWA design must preserve the standard Among Us visor.

## Public project comparison

| Project | Publicly described cosmetic types | Relevance to this target |
|---|---|---|
| [Specimen](https://github.com/EnoPM/Specimen) | Custom cosmetics loader; its README says hats only are supported at the documented point. | No independent shirt, trousers, or backpack slot evidenced. |
| [CustomCosmetics](https://github.com/mxyx-club/CustomCosmetics) | Hats, visors, and nameplates. | No matching clothing/backpack slots evidenced. |
| [CorsacCosmetics](https://github.com/AtonyGit/CorsacCosmetics) | Hats, visors, nameplates, and bundles. | Bundles package supported cosmetic types; no independent shirt/trouser/backpack type evidenced. |
| [MessHallAPI](https://github.com/Team-Mess-Hall/MessHallAPI) | Its repository describes itself as an API for Among Us 3D/VR and lists backpack cosmetics. | Different game product/target; not evidence of compatibility with Among Us 2D Steam Build 26576233. Do not integrate without explicit target support. |

## Decision

No inspected public project currently proves a compatible independent upper-body, lower-body, or backpack slot for the target build.

- Keep the NWA cap as a candidate `CustomHat`, pending correct sprite/view-data setup and runtime verification.
- Do not replace the standard visor with the face covering.
- Do not use full-body skins to imitate separate clothing items.
- Do not integrate an API that targets Among Us 3D/VR into the 2D project based only on a shared product name.
- Continue searching the target build's actual cosmetic component model or a maintained 2D-compatible framework extension before claiming modular clothing support.

## Evidence limits

All findings above are source/documentation-level. The game is not installed in the current development environment, so no target-build or multiplayer runtime test has been performed.

## Hat registration contract inspection (27 December 2026)

A direct inspection of the pinned FungleAPI source confirms the following `CustomHat` behavior:

- Its constructor accepts a `StringNames` value, an `Action<HatViewData>` configuration callback, and an optional preview callback.
- During initialization, it creates a `HatData` object and a `HatViewData` object, invokes the configuration callback, reads `MatchPlayerColor` and `MainImage`, assigns the preview, and registers the view data reference.
- `BlocksVisors`, `NoBounce`, and `InFront` are exposed as `CustomHat` behavior flags.

This narrows the next verification task to the actual `HatViewData` member definitions and the target-build sprite conventions. The pinned FungleAPI repository does not define `HatViewData` itself; it comes from the game assemblies. Therefore, no texture field names, pivots, offsets, pixels-per-unit values, or exact sprite dimensions are asserted here. The existing 300×375 SVG remains only a layout candidate, not a verified runtime texture.


## Steam GameLibs metadata probe (27 December 2026)

The GitHub Actions package-only probe completed successfully (run [52036542611](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52036542611)). It restored the pinned `AmongUs.GameLibs.Steam` package version `2026.9.29`, built the metadata inspector, and inspected 121 assemblies. This is a package metadata result only; the workflow explicitly does not test game runtime compatibility, and the package version has not been proven to correspond exactly to Steam Build ID `26576233`.

### Confirmed hat view-data members in the inspected package

The metadata output identifies `HatViewData` in `Assembly-CSharp.dll` with these public properties (all image properties are `UnityEngine.Sprite`):

- `MainImage`
- `BackImage`
- `LeftMainImage`
- `LeftBackImage`
- `ClimbImage`
- `FloorImage`
- `LeftClimbImage`
- `LeftFloorImage`
- `MatchPlayerColor` (`Boolean`)

It also identifies `HatData` properties `EmptyId`, `ViewDataRef`, `InFront`, `NoBounce`, `BlocksVisors`, `StoreName`, `RelatedSkin`, and `IsEmpty`. These names provide a real metadata contract for the next code probe; they do not reveal sprite pivot, pixels-per-unit, texture import settings, sprite dimensions, or exact positioning values.

### Localization metadata note

The inspected `SupportedLangs` enum lists English, Latam, Brazilian, Portuguese, Korean, Russian, Dutch, Filipino, French, German, Italian, Japanese, Spanish, SChinese, TChinese, and Irish. It does not list Arabic. `TranslationController` exposes `Languages`, `SetLanguage(SupportedLangs)`, and `TryParseLanguage(String, SupportedLangs&)`. Therefore, Arabic UI support cannot be assumed to be a built-in language enum value; any Arabic translation approach needs a separately verified custom localization path.

### Next verification boundary

Use these discovered member names to add compile-time member checks against the restored package, then investigate sprite creation/import conventions from trustworthy 2D Among Us examples. Do not choose final canvas dimensions, pivots, offsets, or PPU from community convention alone. Runtime and exact target Build ID validation remain pending.


### Follow-up compile-only member check — completed

Workflow run [52036803845](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52036803845) completed successfully. The `HatApiCompileProbe.cs` source compiled getters and setters for all eight `HatViewData` sprite properties, `MatchPlayerColor`, and the checked `HatData` properties (`ViewDataRef`, `InFront`, `NoBounce`, `BlocksVisors`, and `StoreName`) against the restored `AmongUs.GameLibs.Steam` 2026.9.29 package. This confirms the member names and compile-time types in that package snapshot. It does not prove the package exactly matches Steam Build ID 26576233, nor does it test sprite creation, offsets, pivots, pixels-per-unit, registration, or runtime rendering. The next investigation must establish those asset conventions from verified game-specific evidence before finalizing the cap export.


## Community artwork convention cross-check (27 December 2026)

A second-source review found that established Among Us mod cosmetic documentation commonly specifies a 4:5 hat texture ratio and recommends 300×375 pixels. TheOtherRolesAU/TheOtherHats documents the 4:5 / 300×375 convention, and the SpexGH/TheOtherUs README describes the same ratio and separate optional flipped, back, and climb textures. These are community modding conventions, not a specification from the pinned FungleAPI source or proof of the exact Steam Build ID 26576233 asset pipeline.

For NWA, retain the existing 300×375 SVG only as a proportion/layout candidate. It is not yet a PNG export, does not establish a pivot or PPU, and must not be marked game-ready. The inspected HatViewData member set is compatible in concept with separate direction/state images, but the actual registration path, texture import requirements, sprite bounds, and offsets still need target-build evidence.

References:
- TheOtherRolesAU / TheOtherHats: https://github.com/TheOtherRolesAU/TheOtherHats
- SpexGH / TheOtherUs: https://github.com/SpexGH/TheOtherUs


## Presentation-preview inspection (27 December 2026)

The latest presentation-only preview workflow completed successfully in run [52037847742](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52037847742). Its artifact contains four 1024×1024 PNG previews, one for each visual master. The previews were inspected after download.

Important distinction: these four previews are complete character mockups, not independently selectable clothing sprites. Each corresponding `Artwork/Masters/Outfits/*.svg` file is a single composed SVG containing the character body, visor, clothing treatment, headwear/hood treatment, and backpack silhouette as one drawing. They do not yet provide isolated, independently exportable hat, face-covering, shirt/hoodie, trousers, or backpack master files. The previews are for visual presentation only and must not be used as in-game texture exports.

This inspection confirms the current art stage is still concept/mockup stage. It does not change the API support decision above: only the cap has a plausible dedicated FungleAPI category, while separate upper-body, lower-body, and backpack categories remain unproven. The standard visor must remain unchanged, so the face covering also needs a separately proven rendering layer before it can be implemented.

### Required next art split

- Keep the four complete outfit mockups as reference/presentation assets.
- Create new, separate transparent artwork masters for each independently selectable component; never edit or overwrite the approved reference images or the existing complete mockups.
- Start with the cap because `CustomHat` is the only matching independent clothing-like category currently evidenced.
- Keep the face covering, upper-body garments, trousers, and backpacks as artwork-only components until a compatible target-build rendering slot is proven.
- Do not combine component images into a single full-body skin to make the catalog appear modular.
