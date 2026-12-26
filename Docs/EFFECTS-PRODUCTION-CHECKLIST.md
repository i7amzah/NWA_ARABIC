# NWA Visual Effects — Production Checklist

**Target:** Among Us Steam App ID `945360` / Build ID `26576233`  
**Status:** Five original concepts exist; no runtime effect assets or registration are approved.  
**Design rule:** Every effect is cosmetic-only and identical across all player roles.

## Effect inventory

| ID | Concept | Intended visual character | Current status |
|---|---|---|---|
| `NWA_FX_METALLIC` | Silver Flash | Brief, restrained silver highlight; must not obscure the player | Concept only |
| `NWA_FX_ENERGY` | Light Pulse | Soft silver/gray pulse with readable player silhouette | Concept only |
| `NWA_FX_SMOKE` | Gray Smoke | Light cartoon-gray cloud; must clear promptly and never conceal role cues | Concept only |
| `NWA_FX_DIGITAL` | Digital Dissolve | Short gray pixel-style transition; no gameplay disappearance | Concept only |
| `NWA_FX_CROWN` | NWA Crown | Brief NWA crown emblem overlay; no role-specific iconography | Concept only |

## Production gates

### 1. Framework and event contract
- [ ] Identify a documented, supported cosmetic event/renderer API.
- [ ] Verify the exact framework release against Steam Build ID `26576233`.
- [ ] Confirm the event is cosmetic-only and does not depend on role state.
- [ ] Confirm whether the effect is local-only or synchronized to other clients.
- [ ] Document renderer ownership, object lifetime, scene transitions, and cleanup callbacks.

### 2. Visual asset preparation
- [ ] Preserve the editable SVG concept under `Artwork/Concepts/Effects/`.
- [ ] Keep any cleaned master separate from the source concept.
- [ ] Confirm silhouette and contrast at actual in-game scale.
- [ ] Avoid full-screen flashes, intense strobing, or effects that impair readability.
- [ ] Do not invent frame dimensions, frame rate, duration, pivot, or atlas layout; record them only after framework evidence exists.
- [ ] Record alpha behavior and verify actual transparent pixels in exported assets.

### 3. Runtime safety and lifecycle
- [ ] Effect never changes movement, collision, visibility, voting, tasks, win conditions, or role state.
- [ ] Effect never reveals or implies Impostor/Crewmate identity.
- [ ] Effect ends cleanly when its duration completes.
- [ ] Effect objects are destroyed on player removal, scene unload, disconnect, and round reset.
- [ ] Repeated triggers do not leak renderers, particles, materials, or event subscriptions.
- [ ] Missing assets or failed initialization fall back without interrupting gameplay.

### 4. Multiplayer and acceptance
- [ ] Test with every role using the same effect trigger and appearance.
- [ ] Verify expected visibility on host and non-host clients.
- [ ] Test rapid repeated triggers and scene transitions.
- [ ] Confirm the base game remains playable when the effect module is disabled.
- [ ] Capture evidence for the exact game build and framework version.

## Current implementation boundary

The inspected FungleAPI source review found a role-animation material-color patch, not a general custom-effect registration API. Do not use role-animation patches as a shortcut for these cosmetic effects. Keep all five entries at `concept_only` until a supported role-neutral API and target-build compatibility are demonstrated.

See [NWA-COSMETIC-EFFECTS-INTEGRATION-STATUS.md](NWA-COSMETIC-EFFECTS-INTEGRATION-STATUS.md) for the source audit and [ASSET-EXPORT-HANDOFF.md](ASSET-EXPORT-HANDOFF.md) for export evidence requirements.
