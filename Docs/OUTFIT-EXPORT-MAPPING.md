# NWA Outfit Export Mapping

Status: source-to-export mapping prepared; no runtime PNGs exported.
Target: Steam App ID `945360`, Build ID `26576233`.
Framework compatibility: unverified.

## Mapping

| Asset ID | Outfit | Editable visual master | Planned export path |
|---|---|---|---|
| `NWA_OUTFIT_001` | Black Edition | `Artwork/Masters/Outfits/black-edition.svg` | `Artwork/Exports/Outfits/NWA_OUTFIT_001.png` |
| `NWA_OUTFIT_002` | Reverse Edition | `Artwork/Masters/Outfits/reverse-edition.svg` | `Artwork/Exports/Outfits/NWA_OUTFIT_002.png` |
| `NWA_OUTFIT_003` | Shadow Edition | `Artwork/Masters/Outfits/shadow-edition.svg` | `Artwork/Exports/Outfits/NWA_OUTFIT_003.png` |
| `NWA_OUTFIT_004` | Gray Edition | `Artwork/Masters/Outfits/gray-edition.svg` | `Artwork/Exports/Outfits/NWA_OUTFIT_004.png` |

The source and planned destination for each outfit are also recorded in `Artwork/Exports/export-manifest.json`. The export validator now checks that each source SVG exists, paths stay within the repository, and planned output paths are unique and match the stable outfit IDs.

## Export status meanings

- `not_exported`: only the editable SVG master exists; the planned PNG path is a reservation, not a file.
- `exported_pending_review`: an original PNG has been created and recorded, but it is not approved as a game-ready asset.
- A future approved status must not be introduced until the exact framework/build requirements and visual validation are documented.

## Per-outfit review checklist

- [ ] Preserve transparent background and clean edges.
- [ ] Confirm the complete character silhouette is visible without accidental cropping.
- [ ] Check the NWA emblem and outfit details remain legible at the verified in-game scale.
- [ ] Confirm no role-dependent visual difference exists.
- [ ] Record actual PNG dimensions, alpha status, and SHA-256 in the manifest.
- [ ] Confirm image import, PPU, pivot, and preview behavior against a version-matched sample.
- [ ] Keep the source SVG unchanged; make any corrections in a reviewed master revision.

## Important distinction

The planned PNG destinations are not a claim that 512 × 512 is the required game texture size. The master SVGs retain a 512 × 512 authoring viewBox only. Do not create runtime exports or set Unity import values by copying dimensions from unrelated frameworks.
