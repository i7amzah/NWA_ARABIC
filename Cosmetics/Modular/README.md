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

The pinned source contains a dedicated `CustomHat` category, so the NWA caps have a plausible independent category pending build-matched sprite/view-data and runtime verification.

A `CustomVisor` category also exists, but it is not approved as a replacement for the scarf/face covering because the NWA design must retain the standard Among Us visor.

The inspected `ModCosmetics` contract does not expose independent upper-body, lower-body, or backpack categories. Do not simulate these as multiple full-body skins. A compatible extension and its target-build behavior must be proven before those components can be independently equipped.

## Current status

- Reference inventory: approved and present in the repository.
- Component breakdown: catalogued.
- Two separate cap vector masters: present; visual comparison against the approved references remains pending.
- Remaining separate transparent component artwork masters: pending.
- Cap category: source-level category exists; target-build/runtime verification pending.
- Face covering, upper-body, lower-body, and backpack categories: not established as matching independent slots by the pinned API.
- Runtime PNG exports and in-game selection: not implemented.

Run `python Tools/validate_modular_catalog.py` to check the catalog structure and verify that all five original reference files remain present. This check does not establish game compatibility.


## Separate cap artwork masters

Two standalone cap vector masters are now recorded independently:

- Gray Jersey: `Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg` — component ID `NWA_001_CAP`.
- Black Streetwear: `Artwork/Masters/Modular/Headwear/nwa-cap-black-streetwear.svg` — component ID `NWA_002_CAP`.

Each master has its own source file and design entry. The Gray Jersey cap is no longer described as provisionally shared with the Black Streetwear set. Both masters remain pending visual comparison against their respective approved references and pending target-build/runtime verification.

These are original transparent-canvas SVG design masters, not game-ready PNGs. Do not treat their canvas size as the game's required sprite dimensions or infer pixels-per-unit from them.


## Hat canvas layout candidate (not a runtime export)

A separate file, `Artwork/Masters/Modular/Headwear/nwa-cap-4x5-layout-candidate.svg`, places the existing cap drawing on a transparent 300×375 (4:5) canvas. This follows a commonly documented custom-hat artwork convention, but that convention is not proof of FungleAPI's exact target-build requirements.

- The original 512×512 SVGs remain the editable artwork masters.
- The 300×375 file is a layout candidate only; it is not approved as a final game texture.
- The hat's actual in-game dimensions, pivot, offsets, preview setup, and view-data requirements remain unverified.
- Do not export or register it as a game-ready asset until those values are confirmed against a working hat on Steam Build 26576233.


## Restored Steam package metadata findings (27 December 2026)

The package-only probe run [52036542611](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52036542611) completed successfully, restored the configured `AmongUs.GameLibs.Steam` package, built the metadata inspector, and inspected 121 assemblies. The inspected `HatViewData` exposes `MainImage`, `BackImage`, `LeftMainImage`, `LeftBackImage`, `ClimbImage`, `FloorImage`, `LeftClimbImage`, `LeftFloorImage`, and `MatchPlayerColor`. The `HatData` contract includes `ViewDataRef`, `InFront`, `NoBounce`, and `BlocksVisors`.

A separate compile-only source file checks access to these exact members against the restored package. Its workflow run [52036803845](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52036803845) completed successfully. This proves that the members exist in that package snapshot; it does not prove exact Steam Build ID 26576233 matching or in-game behavior.

The package metadata also shows that the built-in `SupportedLangs` enum has no Arabic entry. Arabic localization needs a separately verified implementation path.


### Dedicated hat registration scaffold

`Examples/FungleAPI/NWAHats.cs.template` records the source-confirmed `CustomHat` path for the first NWA cap. It uses one stable cached `CustomHat[]`, leaves `BlocksVisors` false, and has separate placeholders for the eight `HatViewData` direction/state images. `MainImage` is required for FungleAPI's preview setup. Each lazy sprite is checked for a failed/null load.

This is a compile-blocked template, not a finished asset or plugin. No final directional PNGs exist yet; the PPU remains an explicit zero sentinel; and the 300×375 SVG remains a layout candidate only. Keep the template blocked until the complete sprite set and target-build requirements are verified.
