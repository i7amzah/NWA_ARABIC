# NWA approved reference review — component separation

This review records the five approved artwork references as they appear in the repository. The original image files are source references and must remain unchanged.

## Reference 001 — gray jersey set
- Black/charcoal baseball cap: large light NWA wordmark on the front crown; crown emblem on the side panel.
- Black scarf-style face covering below the standard cyan visor.
- Gray short-sleeved jersey with NWA/crown branding and diagonal side accents.
- Dark trousers with cargo pocket detail and gray striping.
- Gray/black backpack.
- The isolated cap master is being redrawn from this reference. It is still a design master, not a game export.

## References 002 and 003 — black streetwear set
- Black cap with NWA wordmark and crown mark.
- Gray face covering.
- Black short-sleeved shirt with NWA/crown branding and pale side accents.
- Black trousers with stripe and cargo details.
- Black backpack with restrained gray edging.
- The two references show the same overall direction; the cap still needs its own reference-specific isolated master. It must not silently reuse the gray-jersey cap master.

## Reference 004 — light-gray hoodie set
- Light-gray hoodie with attached hood, drawstrings, front pocket and NWA/crown branding.
- Light-gray/dark-panel trousers.
- Light-gray backpack with dark trim.
- Hood is part of the hoodie garment in the reference, not a separately approved slot.

## Reference 005 — black hoodie set
- Black hoodie with attached hood, gray trim, drawstrings, front pocket and NWA/crown branding.
- Black trousers with gray panel accents.
- Black backpack with gray trim.
- Hood is part of the hoodie garment in the reference, not a separately approved slot.

## Implementation boundaries
- Only the headwear category is currently evidenced as a plausible independent slot in the inspected pinned FungleAPI source.
- Do not use the visor category for the face covering if that changes or hides the standard Among Us visor.
- The inspected FungleAPI cosmetic categories do not establish independent upper-body, lower-body, or backpack slots.
- Keep all cosmetics role-neutral. Never make a clothing item indicate a player's role.
- The source references are preserved; the isolated SVG master is a separate working asset.
- No art in this review is marked as a runtime export. Target build and in-game rendering remain unverified.
