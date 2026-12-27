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
