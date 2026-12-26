# NWA Effects Visual Masters

**Target:** Among Us Steam App ID `945360`, Build ID `26576233`  
**Status:** Five cleaned, transparent SVG visual masters have been created. They are artwork source files only, not game-ready sprites, animations, atlases, or registered runtime effects.

## Master/source mapping

| Effect | Original concept | Clean visual master |
|---|---|---|
| Silver Flash | `Artwork/Concepts/Effects/silver-flash.svg` | `Artwork/Masters/Effects/silver-flash.svg` |
| Light Pulse | `Artwork/Concepts/Effects/light-pulse.svg` | `Artwork/Masters/Effects/light-pulse.svg` |
| Gray Smoke | `Artwork/Concepts/Effects/gray-smoke.svg` | `Artwork/Masters/Effects/gray-smoke.svg` |
| Digital Dissolve | `Artwork/Concepts/Effects/digital-dissolve.svg` | `Artwork/Masters/Effects/digital-dissolve.svg` |
| NWA Crown | `Artwork/Concepts/Effects/nwa-crown.svg` | `Artwork/Masters/Effects/nwa-crown.svg` |

## Artwork constraints

- Each master uses a 512×512 SVG viewBox and transparent canvas.
- These are static visual masters; no frame timing, animation sequence, pivot, atlas, or in-game scale is implied.
- Keep the original concept files unchanged as references.
- Preserve the player silhouette and all role indicators in any future in-game implementation.
- All five visuals must be cosmetic-only and identical for every role.
- Do not use Digital Dissolve or Gray Smoke to simulate invisibility or concealment.
- Do not add flashing/strobing behavior based solely on these static files.

## Before runtime export

1. Identify a documented effect API supported by the exact target game build.
2. Verify the framework version and renderer/event lifecycle.
3. Derive export dimensions, pivot, frame layout, timing, and alpha handling from that verified API.
4. Export and inspect actual transparent PNGs; record hashes and dimensions.
5. Test role-neutral appearance, multiplayer visibility, cleanup, repeated triggers, disconnects, and scene transitions.

See [EFFECTS-PRODUCTION-CHECKLIST.md](EFFECTS-PRODUCTION-CHECKLIST.md) for the full production gates.