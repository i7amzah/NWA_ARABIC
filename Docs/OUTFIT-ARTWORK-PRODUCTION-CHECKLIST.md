# NWA Outfit Artwork Production Checklist

**Review date:** 2026-12-26  
**Source artwork:** `Artwork/Concepts/Outfits/*.svg`  
**Current canvas:** 512 × 512 SVG viewBox for all four concepts  
**Status:** Concept artwork only; not runtime sprite artwork.

## 1. Existing source inventory

| Outfit | Source file | Source canvas | Current status |
|---|---|---:|---|
| Black Edition | `black-edition.svg` | 512 × 512 | Concept |
| Reverse Edition | `reverse-edition.svg` | 512 × 512 | Concept |
| Shadow Edition | `shadow-edition.svg` | 512 × 512 | Concept |
| Gray Edition | `gray-edition.svg` | 512 × 512 | Concept |

The 512 × 512 value is confirmed from the SVG `viewBox` declarations. It is only the concept-art canvas size; it is not the game's sprite size, atlas size, or a recommended runtime export size.

## 2. Artwork cleanup required before a runtime export

The current SVGs are presentation illustrations. Before any game-specific export, prepare a separate clean master for each outfit:

- [ ] Keep the editable original SVG unchanged.
- [ ] Remove the bottom `NWA • ARABIC` caption from the runtime-art master; it is presentation labeling, not part of the character texture.
- [ ] Remove the floor ellipse and its blurred drop shadow from the runtime-art master.
- [ ] Preserve transparent pixels around the character; do not flatten onto a black, white, or gray background.
- [ ] Review all outlines and small details at the target game's on-screen scale after the real texture scale is known.
- [ ] Ensure the artwork does not crop at the top, sides, or bottom.
- [ ] Keep the four designs visually distinct using only the approved black, charcoal, gray, and silver palette.
- [ ] Keep every outfit role-neutral; no role-specific symbols, colors, or visibility behavior.

## 3. Game-shape adaptation

The current source drawings are stylized NWA character concepts, not confirmed Among Us skin atlases. Do not simply rename these SVG files to PNG and call them game-ready.

Once a target-build reference skin is available:

1. Compare the concept silhouette against the reference skin's actual body outline and proportions.
2. Recompose each outfit as a complete skin image using the verified body bounds.
3. Preserve the NWA outfit details while respecting the game's existing character silhouette and layering.
4. Reuse only animation/presentation data verified for the exact game/framework build.
5. Create a separate menu/selection preview if the verified cosmetic API requires one.
6. Record the exact image dimensions, pivot/origin, pixels-per-unit, alpha mode, and any atlas layout from that reference.

Do not invent missing dimensions, pivots, frame counts, or pixels-per-unit values.

## 4. Per-outfit visual acceptance

### Black Edition
- [ ] Black NWA cap and approved crown mark are readable.
- [ ] Black mask detail remains distinct from the dark outline.
- [ ] Graphite shirt and gray trousers remain distinguishable.
- [ ] Backpack silhouette is clear.
- [ ] Silver NWA insignia remains legible at small scale.

### Reverse Edition
- [ ] Gray cap and backpack remain distinct from the black body.
- [ ] Black outfit remains the dominant color.
- [ ] Gray accent lines do not disappear against the visor or outline.

### Shadow Edition
- [ ] Hood shape is clear without hiding the player silhouette.
- [ ] Gray trim, chest mark, and pocket remain readable.
- [ ] Dark backpack does not merge invisibly with the body outline.

### Gray Edition
- [ ] Gray hoodie and backpack remain distinct from the visor.
- [ ] Black details and NWA mark remain readable.
- [ ] Gray surfaces retain enough contrast on bright and dark maps.

## 5. Export folder and evidence

Keep exports separate from concepts and never overwrite the source SVGs:

```text
Artwork/
  Concepts/Outfits/       # editable presentation concepts
  Masters/Outfits/        # cleaned, transparent master artwork
  Exports/<framework>/<build>/Outfits/
                          # only verified runtime exports
```

For each runtime export, record:

- Source SVG path and commit.
- Master-art path and revision.
- Final file format and pixel dimensions.
- Alpha/transparency mode.
- Pivot/origin and pixels-per-unit, if required.
- Atlas/frame metadata, if required.
- SHA-256 checksum.
- Target game build and framework version.
- Validation and in-game review evidence.

## 6. Current gate

The four SVG concepts exist and share a 512 × 512 authoring canvas. No cleaned masters, game-specific PNGs, previews, or verified runtime textures are currently claimed. The next real asset-production step depends on obtaining a matching reference skin and confirming the target build/framework combination.
