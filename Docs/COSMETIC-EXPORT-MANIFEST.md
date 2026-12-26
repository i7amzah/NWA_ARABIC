# NWA Arabic — Cosmetic Export Manifest

The file `Artwork/Exports/export-manifest.json` is the source of truth for the four original NWA outfit exports.

## Current state

All four outfits are `not_exported`. The export contract records PNG with transparency as the intended delivery format, but leaves width, height, pixels-per-unit, pivot, and animation layout unset. These values must come from evidence for the selected framework and target build, not from a different modding pipeline.

## Automated PNG integrity checks

The export validator checks more than the PNG signature and IHDR dimensions. For any future file marked `exported_pending_review`, it also checks:

- Required chunk order and presence of IHDR, IDAT and IEND.
- Chunk CRC values, legal color-type/bit-depth combinations, and valid IHDR method values.
- Palette structure and palette transparency bounds where indexed PNG is used; duplicate transparency chunks and out-of-range transparency samples are rejected.
- Chunk identifiers must use valid ASCII letters and the reserved bit must be clear.
- Alpha support is distinguished from actual transparency: the validator reconstructs filtered scanlines and confirms that at least one used pixel is transparent (including indexed palette and tRNS transparency).
- Consecutive IDAT chunks and a complete zlib-compressed image-data stream.
- Decoded scanline byte count against the declared dimensions, including Adam7 pass sizing.
- Valid PNG row filter values and an actual alpha channel (including palette transparency).

These checks establish file integrity only. They do not prove that a PNG uses the correct Among Us skin silhouette, texture dimensions, pivot, pixels-per-unit, preview crop, animation frames, or FungleAPI compatibility. Those remain separate evidence and review gates.

## When an export is eventually added

1. Put the original NWA PNG under `Artwork/Exports/`.
2. Inspect its PNG header and transparency.
3. Record the relative file path, actual width and height, and lowercase SHA-256 checksum in the matching outfit entry.
4. Change its status to `exported_pending_review`.
5. Keep framework compatibility unverified until the framework release is checked against Steam Build ID `26576233`.
6. Run `python Tools/validate_cosmetic_exports.py` and the full CI workflow.
7. Only after visual and multiplayer acceptance checks may a later reviewed status be introduced.

## Guardrails

- Do not copy or redistribute proprietary Among Us game files or artwork.
- Do not use the 270×428 dimensions from the separate Corsac/BetterCrewLink asset formats as FungleAPI skin dimensions.
- Do not claim a source SVG or a standalone PNG is a working in-game cosmetic.
- All four outfits must remain role-neutral and available regardless of player role.
- This manifest tracks artwork packaging only; it does not implement runtime registration.
