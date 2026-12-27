# NWA Weapon Visual Effects — Production Plan

**Status:** Original preview assets created; game runtime integration not implemented.
**Project:** NWA Arabic
**Target game:** Among Us, Steam Build ID 26576233
**Compatibility:** Unverified

## Scope and project boundary

The four user-provided weapon pictures remain artwork references. This project is scoped to role-neutral cosmetics and preservation of original game mechanics. There is no verified kill-event integration or supported custom weapon/effect runtime.

The new files are abstract arcade-style presentation assets only. They do not add usable weapons, firing behavior, kill hooks, role checks, or changes to gameplay.

## Original preview assets

| Reference | Animated visual | Original electronic sound |
|---|---|---|
| M4 | `Artwork/Weapon-Effects/m4-arc-flash.svg` | `Artwork/Weapon-Effects/Audio/m4-soft-chime.wav` |
| M16 | `Artwork/Weapon-Effects/m16-pulse-sequence.svg` | `Artwork/Weapon-Effects/Audio/m16-triple-pulse.wav` |
| Desert Eagle | `Artwork/Weapon-Effects/desert-eagle-orbit-pop.svg` | `Artwork/Weapon-Effects/Audio/desert-eagle-orbit-tone.wav` |
| FAL | `Artwork/Weapon-Effects/fal-heavy-wave.svg` | `Artwork/Weapon-Effects/Audio/fal-low-wave.wav` |

The four WAV files are original synthesized electronic tones (mono PCM, 16-bit, 22,050 Hz). They are deliberately arcade-like and are not realistic weapon recordings. The SVG files use abstract silver/gray geometric light effects and contain no injury or impact depiction. A browser preview page with independent animation and audio controls is available at `Artwork/Weapon-Effects/preview.html`.

## Integration status

These assets are preview-ready, not game-ready. The pinned FungleAPI research has not established a general custom VFX/audio API for target Steam Build ID 26576233. No runtime code references these files, and no sound/animation is triggered by any in-game event.

## Runtime gates

- [ ] Verify a version-matched API for loading custom animated visual effects and playing original audio.
- [ ] Verify safe asset lifetime, cleanup, volume behavior, and client synchronization.
- [ ] Keep effects role-neutral and never attach them to an impostor-only event.
- [ ] Test the effect previews in the actual target game before marking them integrated.
- [ ] Record test evidence and only then update runtime export status.

## Explicit non-goals

- No gameplay, kill-rule, cooldown, or player-state changes.
- No role-specific visual or audio cues that reveal hidden roles.
- No realistic weapon-use audio or injury depiction.
- No claim of runtime compatibility based only on source inspection or successful CI.

## Current decision

The original visual and electronic audio preview assets are now stored in this repository. Runtime integration remains blocked on a documented, build-matched, role-neutral API and an actual game test.
