# NWA Modular Cosmetic Catalog

The approved user references and their intended independent components are recorded in `modular-components.json`.

This catalog supersedes the earlier four-edition outfit concepts for the active NWA clothing direction. Those earlier concepts are not approved substitutes and must not be used as the new NWA designs.

## Approved design sets

- Gray Jersey
- Black Streetwear
- Light Gray Hoodie
- Black Hoodie

The two black streetwear reference images show the same design direction; the labelled sheet is the component guide. Hoodie hoods remain attached to their hoodies unless a supported, visually correct independent headwear slot is proven.

## Pinned FungleAPI category findings

The pinned source contains a dedicated `CustomHat` category, so the NWA cap has a plausible independent category pending build-matched sprite/view-data and runtime verification.

A `CustomVisor` category also exists, but it is not approved as a replacement for the scarf/face covering because the NWA design must retain the standard Among Us visor.

The inspected `ModCosmetics` contract does not expose independent upper-body, lower-body, or backpack categories. Do not simulate these as multiple full-body skins. A compatible extension and its target-build behavior must be proven before those components can be independently equipped.

## Current status

- Reference inventory: approved and present in the repository.
- Component breakdown: catalogued.
- Separate transparent artwork masters: pending.
- Cap category: source-level category exists; target-build/runtime verification pending.
- Face covering, upper-body, lower-body, and backpack categories: not established as matching independent slots by the pinned API.
- Runtime PNG exports and in-game selection: not implemented.

Run `python Tools/validate_modular_catalog.py` to check the catalog structure and verify that all five original reference files remain present. This check does not establish game compatibility.


## First separate artwork master

The first standalone cap vector master is:

- `Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg`
- Component ID: `NWA_001_CAP`
- Current state: first vector master, pending visual comparison against the approved reference and pending target-build/runtime verification.
- The same cap master is provisionally linked to the black streetwear set; confirm the reference match before creating a second color/shape variant.

This is an original transparent-canvas SVG design master, not a game-ready PNG. Do not treat its canvas size as the game's required sprite dimensions or infer pixels-per-unit from it.


## Hat canvas layout candidate (not a runtime export)

A second file, `Artwork/Masters/Modular/Headwear/nwa-cap-4x5-layout-candidate.svg`, places the existing cap drawing on a transparent 300×375 (4:5) canvas. This follows a commonly documented custom-hat artwork convention, but that convention is not proof of FungleAPI's exact target-build requirements.

- The original 512×512 SVG remains the editable artwork master.
- The 300×375 file is a layout candidate only; it is not approved as a final game texture.
- The hat's actual in-game dimensions, pivot, offsets, preview setup, and view-data requirements remain unverified.
- Do not export or register it as a game-ready asset until those values are confirmed against a working hat on Steam Build 26576233.


## Restored Steam package metadata findings (27 December 2026)

The package-only probe run [52036542611](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52036542611) completed successfully, restored the configured `AmongUs.GameLibs.Steam` package, built the metadata inspector, and inspected 121 assemblies. The inspected `HatViewData` exposes `MainImage`, `BackImage`, `LeftMainImage`, `LeftBackImage`, `ClimbImage`, `FloorImage`, `LeftClimbImage`, `LeftFloorImage`, and `MatchPlayerColor`. The `HatData` contract includes `ViewDataRef`, `InFront`, `NoBounce`, and `BlocksVisors`.

A separate compile-only source file now checks access to these exact members against the restored package. Its workflow run is [52036803845](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52036803845) and is still running at the time of this update. Even a successful compile proves only that the members exist in this package snapshot; it does not prove exact Steam Build ID 26576233 matching or in-game behavior.

The package metadata also shows that the built-in `SupportedLangs` enum has no Arabic entry. Arabic localization needs a separately verified implementation path.


### Dedicated hat registration scaffold

`Examples/FungleAPI/NWAHats.cs.template` now records the source-confirmed `CustomHat` path for the first NWA cap. It uses one stable cached `CustomHat[]`, leaves `BlocksVisors` false, and has separate placeholders for the eight `HatViewData` direction/state images. `MainImage` is required for FungleAPI's preview setup. Each lazy sprite is checked for a failed/null load.

This is a compile-blocked template, not a finished asset or plugin. No final directional PNGs exist yet; the PPU remains an explicit zero sentinel; and the 300×375 SVG remains a layout candidate only. Keep the template blocked until the complete sprite set and target-build requirements are verified.
