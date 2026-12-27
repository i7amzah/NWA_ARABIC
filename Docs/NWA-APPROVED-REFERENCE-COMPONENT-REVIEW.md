# NWA approved reference review — component separation

This review records the five approved artwork references as they appear in the repository. The original image files are source references and must remain unchanged.

## Reference 001 — gray jersey set
- Black/charcoal baseball cap: large light NWA wordmark on the front crown; crown emblem on the side panel.
- Black scarf-style face covering below the standard cyan visor.
- Gray short-sleeved jersey with NWA/crown branding and diagonal side accents.
- Dark trousers with cargo pocket detail and gray striping.
- Gray/black backpack.
- Separate concept artwork now exists for the face covering, gray jersey, black/gray trousers and backpack. The gray cap has its own isolated vector master. All remain artwork concepts, not game exports.

## References 002 and 003 — black streetwear set
- Black cap with NWA wordmark and crown mark.
- Gray face covering.
- Black short-sleeved shirt with NWA/crown branding and pale side accents.
- Black trousers with stripe and cargo details.
- Black backpack with restrained gray edging.
- The two references show the same overall direction. A dedicated black streetwear cap master exists and is distinct from the gray-jersey cap master. A separate black shirt, trousers and backpack concept set is being developed; the face-covering concept remains independent.

## Reference 004 — light-gray hoodie set
- Light-gray hoodie with attached hood, drawstrings, front pocket and NWA/crown branding.
- Light-gray/dark-panel trousers.
- Light-gray backpack with dark trim.
- Hood is part of the hoodie garment in the reference, not a separately approved slot. A standalone black hoodie concept now exists, including the attached hood, gray trim, drawstrings and front pocket. A standalone light-gray hoodie concept now exists, including the attached hood, drawstrings and front pocket.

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

## Current isolated concept files

These are separate visual assets, not a combined outfit and not runtime exports:

- `Artwork/Concepts/Components/nwa-face-covering-concept.svg`
- `Artwork/Concepts/Components/nwa-gray-jersey-concept.svg`
- `Artwork/Concepts/Components/nwa-black-gray-trousers-concept.svg`
- `Artwork/Concepts/Components/nwa-black-gray-backpack-concept.svg`
- `Artwork/Concepts/Components/nwa-light-gray-hoodie-concept.svg`
- `Artwork/Concepts/Components/nwa-black-hoodie-concept.svg`

The hoodie includes its attached hood as one garment. The concepts must remain separate/selectable only if a legitimate independent slot is later confirmed for the target build. Until then, do not claim in-game equip/removal support.

- `Artwork/Concepts/Components/nwa-light-gray-hoodie-trousers-concept.svg`
- `Artwork/Concepts/Components/nwa-light-gray-hoodie-backpack-concept.svg`

These two additional assets are coordinated with the light-gray hoodie reference and remain presentation-only concepts, not confirmed game cosmetic exports.

- `Artwork/Concepts/Components/nwa-black-streetwear-shirt-concept.svg`
- `Artwork/Concepts/Components/nwa-black-streetwear-trousers-concept.svg`
- `Artwork/Concepts/Components/nwa-black-streetwear-backpack-concept.svg`
- `Artwork/Concepts/Components/nwa-gray-face-covering-concept.svg`

These are independent black streetwear component concepts for references 002–003. The face covering is gray, as shown in the approved reference. They are not runtime exports and do not establish independent clothing slots in the game.

## Reference 001 — gray jersey outfit components

- `Artwork/Concepts/Components/nwa-gray-jersey-trousers-concept.svg`
- `Artwork/Concepts/Components/nwa-gray-jersey-backpack-concept.svg`

These are dedicated artwork concepts for the first gray-jersey reference, distinct from the black streetwear and light-gray hoodie variants. They remain presentation concepts and are not verified in-game cosmetic exports.


## Reference 005 — black hoodie matching components

- `Artwork/Concepts/Components/nwa-black-hoodie-trousers-concept.svg`
- `Artwork/Concepts/Components/nwa-black-hoodie-backpack-concept.svg`

These are separate black/gray accessory and lower-body concepts coordinated with reference 005. They remain artwork-only and do not imply that the game exposes independent clothing or backpack slots.

## Reference 005 — black hoodie component artwork

- `Artwork/Concepts/Components/nwa-black-hoodie-trousers-concept.svg`
- `Artwork/Concepts/Components/nwa-black-hoodie-backpack-concept.svg`

These coordinate with the black hoodie and keep the trousers and backpack as separate artwork files. All remain concept-only; runtime export and independent in-game slots are unverified.
