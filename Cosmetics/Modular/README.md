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
