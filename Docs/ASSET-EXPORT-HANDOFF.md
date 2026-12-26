# NWA Arabic — Asset Export & Integration Handoff

Status: preparation document  
Target: Steam App ID `945360`, Build ID `26576233`, public branch  
Current compatibility state: **not verified**

## 1. Source assets available now

The repository contains nine original SVG source illustrations:

- Four outfit concepts in `Artwork/Concepts/Outfits/`.
- Five non-graphic effect concepts in `Artwork/Concepts/Effects/`.
- A structured index in `Artwork/asset-manifest.json`.

Each SVG currently uses a 512 × 512 viewBox for consistent concept authoring. This is a source-art canvas only; it is **not** a claim about the game's required sprite dimensions.

## 2. Required framework evidence before export

Do not export runtime assets until all of the following are documented:

- Framework name and exact release/tag.
- Explicit support evidence for Steam Build ID `26576233` (or a verified matching game version).
- Supported custom-cosmetic types: outfits/clothing, hats, accessories, and any supported visual effects.
- Required texture formats, color mode, alpha handling, atlas layout, sprite scale, pivot/origin, and naming rules.
- Whether assets are loaded locally, by host, or by every client.
- Licensing and redistribution terms for the framework and any dependencies.

A generic Unity loader or support for an older Among Us release is not sufficient evidence.

## 3. Export package structure

When framework requirements are verified, keep exported assets separate from editable source artwork:

```text
Exports/
  <framework-id>/
    <game-build-id>/
      Outfits/
        BlackEdition/
        ReverseEdition/
        ShadowEdition/
        GrayEdition/
      Effects/
        SilverFlash/
        LightPulse/
        GraySmoke/
        DigitalDissolve/
        NWACrown/
      export-report.json
```

Replace placeholders only with verified framework/build identifiers. Do not create guessed game textures or atlas coordinates.

## 4. Per-asset export record

For every exported file, record:

- Asset ID from `Artwork/asset-manifest.json`.
- Source SVG path and source revision.
- Exported file path and format.
- Pixel dimensions and color mode.
- Alpha/transparency status.
- Pivot/origin and atlas coordinates, if required by the framework.
- Animation frame count and frame timing, if applicable.
- SHA-256 checksum.
- Validation result and test evidence.

## 5. Visual and role-neutral acceptance checks

- All four outfits are available regardless of player role.
- No outfit, accessory, or effect signals the Impostor role.
- Effects remain non-graphic and cosmetic-only.
- No clipping, missing transparency, broken layers, or unintended scaling.
- All supported clients display the assets consistently, where the framework requires client-side installation.
- The game remains unmodified in gameplay logic.

## 6. Release blockers

The following are intentionally not marked complete:

- Framework/build compatibility verification.
- Game-specific texture and atlas export.
- Runtime registration and packaging.
- In-game appearance and multiplayer visibility tests.

The source SVGs and manifest are ready for the next technical stage, but they are not installable game assets yet.
