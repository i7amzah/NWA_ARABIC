# NWA cap sprite review

Status: concept studies only. Neither cap is a game-ready export.

## Sources

- Gray jersey cap: `Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg`
- Black streetwear cap: `Artwork/Masters/Modular/Headwear/nwa-cap-black-streetwear.svg`
- Direction study: `Artwork/Concepts/Headwear/nwa-cap-direction-studies.svg`

The original reference images must remain unchanged. The study sheet is schematic and is not an atlas; do not crop it into sprites. The Gray Jersey Cap master has been recolored to a lighter gray. Requested orientation reversal is recorded for the gray cap only: the former back view is assigned to the front slot and the former front view to the back slot, including the corresponding left-facing pair. In the in-game front-facing pose, the cap's rear opening/adjustment strap must face the viewer and the brim must point away behind the crewmate; in the rear-facing pose, the brim and front NWA crown panel must face away from the viewer. This is a worn-backwards cap, not a mirrored drawing. The black streetwear cap remains unchanged. The gray cap's backwards-worn orientation must be consistent in every state: the four climb/floor sprites must be authored with the cap worn backwards too (they are not fixed by swapping the front/back slots). Do not horizontally mirror the art or reverse the lettering as a shortcut. Compare each proposed view against the approved references before exporting.

## Additional visual reference files found in the repository

The following existing artwork files are useful as design references and must be preserved unchanged:

- `Artwork/WhatsApp Image 2026-12-27 at 3.54.22 AM.jpeg`: composite NWA character/outfit sheet that also shows a cap from front, side, and rear.
- `Artwork/صورة ChatGPT 27 ديسمبر 2026، 03_57_31 ص.png`: gray-cap character concept sheet with front, side, and rear character views plus a separate cap illustration.
- `Artwork/صورة ChatGPT 27 ديسمبر 2026، 03_57_50 ص.png`: black-cap character concept sheet with front, side, and rear character views plus a separate cap illustration.

These are full concept/reference sheets, not transparent, independently aligned runtime sprites. Do not crop the character views or the small cap illustrations directly into the 16 export slots. The gray reference sheet depicts the cap in its ordinary forward-worn orientation; the approved final gray cap must still be redrawn as worn backwards according to the brief below (rear opening/strap toward the viewer in the front-facing pose, brim pointing behind). The black reference remains normally worn. The two later hoodie sheets in `Artwork/` are clothing references, not cap sprite sources.

## Gray-cap backwards-wear visual guide

See `Artwork/Concepts/Headwear/gray-cap-backwards-wear-guide.svg` for a two-view visual reference of the approved wear direction. In the front-facing pose, the rear opening and adjustment strap face the viewer while the brim points behind the crewmate. In the rear-facing pose, the front crown panel and NWA wordmark face away. This guide is explanatory concept artwork only; it is not a runtime sprite, does not replace the eight independently authored gray-cap views, and does not establish game placement or export dimensions.

## Per-view drawing brief

Treat the eight slots as eight separately authored views/states, not eight crops of one illustration. Keep the cap's silhouette, scale, attachment point, and character-relative placement consistent across the set.

| Slot | Required composition | Gray jersey cap | Black streetwear cap |
| --- | --- | --- | --- |
| main | Character facing forward; cap view that belongs in the framework's main slot. | Show the rear opening/adjustment strap toward the viewer; brim points away behind the character. | Normal wear; show the front crown and NWA wordmark. |
| back | Character facing away; rear-facing cap view. | Show the front crown panel and brim facing away from the viewer; do not mirror the lettering. | Normal wear; show the rear crown/opening as appropriate to the rear view. |
| left-main | Left-facing counterpart of main, preserving the same wear direction. | Backwards wear remains obvious; keep the strap/opening on the viewer-facing side. | Normal-wear left-facing counterpart; preserve the side emblem and brim direction. |
| left-back | Left-facing counterpart of back. | Backwards wear remains consistent; show the front crown/brim orientation from this angle. | Normal-wear left-facing rear counterpart. |
| climb | Climbing pose/state, independently drawn for this state. | Cap must still be worn backwards; preserve strap-forward / brim-back relationship as visible from this state. | Cap remains normally worn; preserve crown and brim attachment. |
| floor | Lying/fallen pose/state, independently drawn for this state. | Cap must still be worn backwards; do not reuse a standing view. | Cap remains normally worn; draw the correct floor-state perspective. |
| left-climb | Left-facing climbing counterpart. | Same backwards-wear orientation as climb. | Same normal-wear orientation as climb. |
| left-floor | Left-facing floor counterpart. | Same backwards-wear orientation as floor. | Same normal-wear orientation as floor. |

For all views, preserve the approved gray/black master design language, NWA lettering direction, side emblem, and curved brim. The gray cap's reversal is a change in how it is worn, not a horizontal flip of the artwork. Keep the cyan visor unobstructed in the final character preview. These briefs describe visual intent only; they do not define unverified canvas dimensions, PPU, offsets, or target-game render behavior.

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

For each slot, review silhouette, brim direction, crown emblem placement, readable NWA lettering, transparency and alignment. A mirrored image may reverse lettering; do not assume mirroring is correct for every state. Keep the normal cyan visor visible and all designs role-neutral. The pinned FungleAPI `CustomHat.Initialize` source copies the `BlocksVisors` setting to `HatData`; the NWA template explicitly sets `BlocksVisors = false` for both caps. It also sets `InFront = true`, and `CustomHat.Initialize` uses `HatViewData.MainImage` for the cosmetic preview. These are source-level configuration facts, not proof of final in-game appearance; the cyan-visor check remains part of runtime review.

## Exact export manifest

When the target-build settings are confirmed, export these 16 independent transparent PNG files to the canonical review paths under `Artwork/Exports/Headwear/` (as listed in `Artwork/Exports/export-manifest.json`). When a verified game project is assembled, package the corresponding files under `Assets/Hats/` so their embedded resource names match `Examples/FungleAPI/NWAHats.cs.template`. Do not treat the review-export folder as an embedded Unity resource folder:

| View/state | Gray jersey cap | Black streetwear cap |
| --- | --- | --- |
| main | `gray-jersey-cap.main.png` | `black-streetwear-cap.main.png` |
| back | `gray-jersey-cap.back.png` | `black-streetwear-cap.back.png` |
| left-main | `gray-jersey-cap.left-main.png` | `black-streetwear-cap.left-main.png` |
| left-back | `gray-jersey-cap.left-back.png` | `black-streetwear-cap.left-back.png` |
| climb | `gray-jersey-cap.climb.png` | `black-streetwear-cap.climb.png` |
| floor | `gray-jersey-cap.floor.png` | `black-streetwear-cap.floor.png` |
| left-climb | `gray-jersey-cap.left-climb.png` | `black-streetwear-cap.left-climb.png` |
| left-floor | `gray-jersey-cap.left-floor.png` | `black-streetwear-cap.left-floor.png` |

These names are a planned manifest, not evidence that the PNGs exist. Keep each view as its own file; do not duplicate the front view to fill missing states. The export validator also rejects byte-identical PNG content across any of the 16 slots, so each directional/state export must be independently authored and reviewed. The pinned FungleAPI `AssetLoader.LoadSprite` source creates sprites over the full texture rectangle with a normalized center pivot of `(0.5, 0.5)`; this loader behavior is recorded in `Artwork/Exports/export-manifest.json`. The caller-supplied PPU and target-build compatibility remain unverified, and this source finding does not establish canvas dimensions or in-game placement. The gray-cap front/back reversal above is a requested slot mapping, not proof that the final directional PNGs have been exported.

## Before exporting

1. Obtain evidence from a working custom hat for the target build (Steam 945360, Build 26576233). Confirm the actual mapping of views and states.
2. Record canvas size, transparent padding, pixels per unit and placement for each required image. Use the pinned loader's centered `(0.5, 0.5)` pivot; do not infer a different pivot from the visual master. The 300 x 375 layout is only a candidate, not a verified requirement.
3. Prepare separate transparent PNGs using the verified settings. Inspect each on light and dark backgrounds and in a character placement preview.
4. Check embedded resource names against the template and verify every sprite loads. Test in the target game before declaring compatibility.

The FungleAPI template remains blocked by `#error` and uses a zero PPU sentinel. Source-level checks do not establish runtime compatibility. Do not remove the block until the required evidence is available.
