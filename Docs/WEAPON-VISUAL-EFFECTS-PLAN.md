# NWA Weapon Visual Effects — Production Plan

**Status:** Design specification only; no runtime implementation.
**Project:** NWA Arabic
**Target game:** Among Us, Steam Build ID 26576233
**Compatibility:** Unverified

## Scope and project boundary

The four weapon images are artwork assets, not runtime weapon models or proof of a supported gameplay API. The current NWA Arabic project is explicitly scoped to role-neutral cosmetics and preservation of the original game mechanics. It does not currently contain a verified kill-event integration or a supported custom weapon/effect runtime.

Accordingly, this document records the requested visual direction without adding a kill hook, changing gameplay, assigning an effect to an impostor role, or claiming that the effects work in-game.

## Existing artwork

| Weapon | Artwork |
|---|---|
| M4 | `Artwork/Weapons/nwa-m4.jpg` |
| M16 | `Artwork/Weapons/nwa-m16.jpg` |
| Desert Eagle | `Artwork/Weapons/nwa-desert-eagle.jpg` |
| FAL | `Artwork/Weapons/nwa-fal.jpg` |

## Asset registration\n\nThe four source images are now indexed in `Artwork/asset-manifest.json` under `weapon_artwork`. Their status is `artwork_reference_only`; `runtime_asset` remains `null`. This is an inventory change only and does not add weapons, kill hooks, animations, or audio to the game.\n\n## Requested visual/audio direction

These are concept briefs only. Do not create realistic weapon-use instructions or copy real-world weapon recordings.

- **M4:** brief silver-white flash, compact stylized motion accent, original synthetic game sound.
- **M16:** short sequence of distinct light pulses, original synthetic sound distinct from M4.
- **Desert Eagle:** one stronger silver flash and a brief exaggerated cartoon-style visual recoil, original synthetic sound.
- **FAL:** heavier-looking single flash and a short gray motion accent, original synthetic sound.

All visual effects must remain non-graphic. No injury depiction, blood, or realistic impact detail.

## Runtime gates — all unresolved

- [ ] Confirm whether the intended target is a cosmetic-only effect or a gameplay/kill-event feature.
- [ ] Verify a version-matched API for the target Steam build before implementing any event hook.
- [ ] Verify whether the API supports locally rendered effects and multiplayer synchronization without exposing hidden roles.
- [ ] Define an audio asset format, loading path, and cleanup/lifetime behavior from a verified framework sample.
- [ ] Produce original audio assets and record their source/license and technical properties.
- [ ] Test effect timing, cleanup, host/client visibility, and role privacy in a private session.
- [ ] Update the asset manifest only after actual assets exist and have been validated.

## Explicit non-goals

- No modification to the game's kill rules, cooldowns, or player state.
- No role-specific cosmetic that reveals an impostor or other hidden role.
- No claim of runtime compatibility based only on artwork or source inspection.
- No fabricated sound files, sprite dimensions, animation frame counts, or API calls.

## Current decision

Keep this feature at the design stage until the project scope and a supported, build-matched runtime API are established. The existing weapon artwork remains unchanged.
