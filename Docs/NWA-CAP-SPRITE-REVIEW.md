# NWA cap sprite review

Status: concept studies only. Neither cap is a game-ready export.

## Sources

- Gray jersey cap: `Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg`
- Black streetwear cap: `Artwork/Masters/Modular/Headwear/nwa-cap-black-streetwear.svg`
- Direction study: `Artwork/Concepts/Headwear/nwa-cap-direction-studies.svg`

The original reference images must remain unchanged. The study sheet is schematic and is not an atlas; do not crop it into sprites. Compare each proposed view against the approved references before exporting.

## Review checklist for each cap

| Slot | Gray jersey | Black streetwear |
| --- | --- | --- |
| main | Pending | Pending |
| back | Pending | Pending |
| left-main | Pending | Pending |
| left-back | Pending | Pending |
| climb | Pending | Pending |
| floor | Pending | Pending |
| left-climb | Pending | Pending |
| left-floor | Pending | Pending |

For each slot, review silhouette, brim direction, crown emblem placement, readable NWA lettering, transparency and alignment. A mirrored image may reverse lettering; do not assume mirroring is correct for every state. Keep the normal cyan visor visible and all designs role-neutral.

## Before exporting

1. Obtain evidence from a working custom hat for the target build (Steam 945360, Build 26576233). Confirm the actual mapping of views and states.
2. Record canvas size, transparent padding, pivot, pixels per unit and placement for each required image. The 300 x 375 layout is only a candidate, not a verified requirement.
3. Prepare separate transparent PNGs using the verified settings. Inspect each on light and dark backgrounds and in a character placement preview.
4. Check embedded resource names against the template and verify every sprite loads. Test in the target game before declaring compatibility.

The FungleAPI template remains blocked by `#error` and uses a zero PPU sentinel. Source-level checks do not establish runtime compatibility. Do not remove the block until the required evidence is available.
