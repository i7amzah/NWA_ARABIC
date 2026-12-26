# Cosmetic Image Dimensions: Evidence and Scope

**Review date:** 2026-12-26  
**Target game:** Among Us / Steam App ID 945360 / Build ID 26576233  
**Status:** Public-reference assessment; target-build image contract remains unverified.

## Finding

A public continuation of CorsacCosmetics documents 270 × 428 px PNG images for its player-cosmetic workflow. It also documents PNG-only loading and static images for that framework. This is useful evidence for that Corsac pipeline, not a universal Among Us texture specification.

The NWA full-body outfit implementation is currently being evaluated against FungleAPI's `CustomSkin` / `SkinViewData` path. The Corsac dimensions must **not** be copied into the FungleAPI export settings unless a version-matched FungleAPI skin sample or target-build asset proves that the dimensions are correct.

## Scope separation

| Evidence | What it supports | What it does not prove |
|---|---|---|
| CorsacCosmetics documentation | A 270 × 428 px PNG convention for that framework's player-cosmetic images | FungleAPI full-body skin dimensions, pivots, pixels-per-unit, animation frame layout, or Build 26576233 compatibility |
| FungleAPI public source | A custom-skin registration path using `CustomSkin` and `SkinViewData` | Exact pixel dimensions or complete target-build export settings |
| NWA SVG visual masters | Editable design direction and color/shape references | A runtime-ready game sprite, correct in-game body silhouette, or animation atlas |

## Export settings intentionally left unset

Do not assign final values yet for:

- PNG width and height
- Pixels per unit
- Sprite pivot and bounds
- Alpha and padding rules
- Preview crop and preview dimensions
- Idle/eject frame dimensions
- Movement, vent, climb, spawn, and other animation references
- Any atlas or frame packing layout

## Evidence required to unlock export

1. Identify a working FungleAPI custom skin built against the same target game build, or obtain an authoritative target-build skin asset and metadata.
2. Confirm the actual image dimensions and Unity sprite import settings from that matching example.
3. Confirm whether the main skin image is a single sprite or whether the target implementation expects additional animation assets.
4. Record the pivot, pixels-per-unit, alpha, preview, and animation-reference conventions.
5. Update the NWA export manifest only after the evidence is reviewed.

## References

- CorsacCosmetics project documentation: https://github.com/AtonyGit/CorsacCosmetics
- BetterCrewLink HatTools README (its own export format): https://github.com/OhMyGuus/BetterCrewlink-HatTools
- FungleAPI source repository: https://github.com/OBit508/FungleAPI

The references describe different pipelines. Their image dimensions and metadata are not interchangeable.
