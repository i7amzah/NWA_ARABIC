# NWA Arabic — Original Artwork Concepts

This folder contains original, editable SVG concept artwork created for NWA Arabic.

## Outfits
- `Concepts/Outfits/black-edition.svg`
- `Concepts/Outfits/reverse-edition.svg`
- `Concepts/Outfits/shadow-edition.svg`
- `Concepts/Outfits/gray-edition.svg`

## Cosmetic effects
- `Concepts/Effects/silver-flash.svg`
- `Concepts/Effects/light-pulse.svg`
- `Concepts/Effects/gray-smoke.svg`
- `Concepts/Effects/digital-dissolve.svg`
- `Concepts/Effects/nwa-crown.svg`

## Structured manifest

`asset-manifest.json` is the machine-readable index for all nine source assets. It records IDs, source paths, concept status, target build metadata, and the export gate. The validation tool checks that each manifest path exists and that no asset is incorrectly marked game-ready.

## Important implementation note
These are real vector artwork files stored in the repository and can be edited at any time. They are **concept artwork**, not yet Among Us-ready sprites or atlas assets. Final sprite dimensions, pivots, masks, animation frames, and export format must wait until the exact compatible mod framework and target game build are verified. Do not import these SVGs into the game as if they were finished runtime assets.

All outfits and effects are role-neutral. Nothing in the visuals identifies an Impostor or changes gameplay.
