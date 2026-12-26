# NWA Arabic — Original Cosmetic Asset Production Checklist

This document turns the approved cosmetic concepts into a production checklist without guessing the game's texture layout or importing copyrighted game assets.

## Outfits

- [ ] Black Edition — NWA crown cap, black mask, gray NWA shirt, gray trousers with black accents, matching backpack.
- [ ] Reverse Edition — gray cap, mask and backpack; black shirt and trousers with gray accents.
- [ ] Shadow Edition — black hoodie, gray details, NWA crown/logo, front pocket, matching trousers and backpack.
- [ ] Gray Edition — gray hoodie and backpack, black accents and NWA logo.

## Cosmetic effects

- [ ] Silver Flash — short, subtle silver flash.
- [ ] Light Pulse — soft silver/gray pulse.
- [ ] Gray Smoke — light cartoon-style gray cloud.
- [ ] Digital Dissolve — brief gray pixel-style fade.
- [ ] NWA Crown — brief appearance of the NWA crown emblem.

## Required production rules

1. All outfits remain available to every player role. Never create an outfit or visual treatment that identifies the Impostor.
2. Effects are cosmetic and non-graphic; they must not reveal a player's role.
3. Use original NWA artwork. Do not copy or redistribute proprietary Among Us sprites, textures, or game files.
4. Keep source artwork separate from exported game assets.
5. Do not choose sprite dimensions, UV coordinates, animation timing, or file formats until the exact target game version and supported modding pipeline are confirmed.
6. Record each exported asset's source file, dimensions, format, and checksum when production begins.

## Folder plan

- `Cosmetics/Outfits/BlackEdition/`
- `Cosmetics/Outfits/ReverseEdition/`
- `Cosmetics/Outfits/ShadowEdition/`
- `Cosmetics/Outfits/GrayEdition/`
- `Cosmetics/Effects/SilverFlash/`
- `Cosmetics/Effects/LightPulse/`
- `Cosmetics/Effects/GraySmoke/`
- `Cosmetics/Effects/DigitalDissolve/`
- `Cosmetics/Effects/NWACrown/`

## Release gate

The concepts are not game-ready assets yet. Before exporting or packaging, confirm the target Among Us version/build and the legitimate modding framework and its asset specifications. Then test visibility, animation, clipping, and role-neutral appearance in a private test environment.
