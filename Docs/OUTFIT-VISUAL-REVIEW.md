# NWA Outfit Visual Review

Status: visual-master review update committed; runtime export remains blocked by framework/build verification.

## Shared visual language

All four masters retain the same character silhouette, visor treatment, body proportions, and general placement of the cap/hood and backpack. The outfit identity is carried by the clothing palette and headwear rather than any role-specific marker.

## Wordmark update

The four clean visual masters now display a clear `NWA` wordmark on the chest in place of the previous three-line placeholder mark:

- Black Edition: silver-gray wordmark.
- Reverse Edition: light-gray wordmark.
- Shadow Edition: silver-gray wordmark.
- Gray Edition: dark wordmark for contrast against the light-gray clothing.

The crown-shaped cap/hood detail remains part of the shared NWA visual identity. The original concept SVGs remain unchanged; the update is limited to the clean visual masters.

## Individual visual distinctions

| Outfit | Main palette | Identifying clothing details |
|---|---|---|
| Black Edition | Graphite body, dark cap and backpack | Silver chest wordmark and silver crown detail |
| Reverse Edition | Black body, light-gray cap and backpack | Light-gray side accents and chest wordmark |
| Shadow Edition | Near-black hooded outfit | Dark hood silhouette with restrained silver-gray details |
| Gray Edition | Light graphite hooded outfit | Dark trim and dark chest wordmark |

## Source-level review notes

- The four masters use a shared 512 × 512 SVG authoring viewBox. This is not a runtime sprite-size specification.
- The character drawing stays within the canvas with visible internal margin; this is a source-art observation, not proof of in-game sprite framing.
- The background remains transparent because no background rectangle or raster backdrop is included.
- The SVG masters remain editable and are not yet PNG exports, atlas entries, or installable game assets.
- The wordmark uses SVG text with a sans-serif font fallback. Before raster export, verify that the chosen SVG renderer resolves the font consistently; convert text to vector paths if a renderer-independent result is required.

## Acceptance checklist

- [x] All four outfit masters have one clear NWA chest wordmark.
- [x] The four palette variants remain distinguishable.
- [x] Original concept SVGs are preserved.
- [x] Role-neutral appearance remains the design rule.
- [ ] Confirm the wordmark rendering in the final approved export renderer.
- [ ] Verify the exact framework/game-build sprite requirements.
- [ ] Export PNGs and record their actual dimensions, alpha status, and checksums.
- [ ] Test visual appearance in a private game session after compatibility is established.

No claim of in-game testing or target-build compatibility is made by this review.
