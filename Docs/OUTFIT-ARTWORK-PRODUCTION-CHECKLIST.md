# NWA Outfit Artwork Production Checklist

**Review date:** 2026-12-26  
**Source artwork:** `Artwork/Concepts/Outfits/*.svg`  
**Clean masters:** `Artwork/Masters/Outfits/*.svg`  
**Source canvas:** 512 × 512 SVG viewBox for all four concepts  
**Status:** Clean visual masters exist; runtime sprite artwork is not yet produced.

## 1. Existing source and master inventory

| Outfit | Editable concept | Clean visual master | Canvas | Status |
|---|---|---|---:|---|
| Black Edition | `Artwork/Concepts/Outfits/black-edition.svg` | `Artwork/Masters/Outfits/black-edition.svg` | 512 × 512 | Visual master |
| Reverse Edition | `Artwork/Concepts/Outfits/reverse-edition.svg` | `Artwork/Masters/Outfits/reverse-edition.svg` | 512 × 512 | Visual master |
| Shadow Edition | `Artwork/Concepts/Outfits/shadow-edition.svg` | `Artwork/Masters/Outfits/shadow-edition.svg` | 512 × 512 | Visual master |
| Gray Edition | `Artwork/Concepts/Outfits/gray-edition.svg` | `Artwork/Masters/Outfits/gray-edition.svg` | 512 × 512 | Visual master |

The 512 × 512 value is confirmed from the SVG `viewBox` declarations. It is only the authoring canvas size; it is not the game's sprite size, atlas size, or a recommended runtime export size.

## 2. Completed cleanup

The four clean masters have already been created separately from the editable concepts.

- [x] Keep the editable original SVG unchanged.
- [x] Remove the bottom `NWA • ARABIC` presentation caption from each clean master.
- [x] Remove the floor ellipse and its blurred drop shadow from each clean master.
- [x] Preserve transparent pixels around the character; do not flatten onto a black, white, or gray background.
- [x] Preserve the 512 × 512 source viewBox without claiming it is a game texture dimension.

## 3. Remaining artwork review

- [ ] Review all outlines and small details at the target game's on-screen scale after the real texture scale is known.
- [ ] Confirm that each design does not crop at the top, sides, or bottom after adapting it to the verified in-game silhouette.
- [ ] Keep the four designs visually distinct using only the approved black, charcoal, gray, and silver palette.
- [ ] Keep every outfit role-neutral; no role-specific symbols, colors, or visibility behavior.

## 4. Game-shape adaptation gate

The current source drawings are stylized NWA character concepts, not confirmed Among Us skin atlases. Do not simply rename these SVG files to PNG and call them game-ready.

Once a target-build reference skin and a compatible framework are verified:

1. Compare each concept with the actual in-game body outline and proportions.
2. Recompose each outfit as a complete skin image using verified body bounds.
3. Preserve the approved NWA outfit details while respecting the game's existing character silhouette and layering.
4. Reuse only animation/presentation data verified for the exact game/framework build.
5. Create a separate menu/selection preview only if the verified cosmetic API requires one.
6. Record exact image dimensions, pivot/origin, pixels-per-unit, alpha mode, and atlas layout from the verified reference and framework documentation.

Do not invent missing dimensions, pivots, frame counts, or pixels-per-unit values. The Corsac dimensions documented elsewhere in this repository are not a substitute for FungleAPI asset requirements.

## 5. Per-outfit visual acceptance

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

## 6. Export folder and evidence

Keep exports separate from concepts and masters; never overwrite either source set:

```text
Artwork/
  Concepts/Outfits/       # editable presentation concepts
  Masters/Outfits/        # cleaned, transparent visual masters
  Exports/<framework>/<build>/Outfits/
                          # only verified runtime exports
```

For each runtime export, record:

- Source SVG path and commit.
- Master-art path and revision.
- Final file format and pixel dimensions.
- Alpha/transparency mode, including proof that the exported PNG contains actually transparent pixels (an alpha channel filled entirely with opaque values is not sufficient).
- Pivot/origin and pixels-per-unit, if required.
- Atlas/frame metadata, if required.
- SHA-256 checksum.
- Target game build and framework version.
- Validation and in-game review evidence.

## 7. Current gate

The four editable concepts and four clean visual masters exist. No game-specific PNGs, previews, or verified runtime textures are currently claimed. The next real asset-production step depends on confirming a compatible framework/build and obtaining reliable asset-format evidence. Until then, the artwork remains source material only.
