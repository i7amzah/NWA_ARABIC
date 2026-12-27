# NWA Cosmetic Effects: Integration Status

**Review date:** 2026-12-26  
**Target:** Among Us Steam App ID 945360 / Build ID 26576233  
**Candidate framework:** FungleAPI source snapshot `95402669e0d7068b195b8e6c882bc39100d7289f`  
**Status:** Artwork concepts only; no custom effect runtime registration is implemented.

## Scope

This review covers the five role-neutral NWA visual effects. It does not add gameplay behavior, alter player roles, or attempt to reproduce proprietary game effects.

## Source-review result

The inspected FungleAPI source contains a `RoleEffectAnimationPatch` that patches `RoleEffectAnimation.SetMaterialColor`. The implementation changes material color handling; it is not a general custom visual-effect registration or animation API.

A scoped source search for `CustomEffect` and `CustomVFX` returned no matching symbols in the indexed FungleAPI repository. This is a bounded search result, not proof that no extension point exists anywhere in the full dependency graph or runtime.

Therefore, the current evidence does **not** establish a supported way to register five independent NWA effect animations. Do not implement them by patching role animations or by changing role-specific rendering: that risks altering gameplay presentation and could reveal role information.

## Artwork cleanup

The NWA Crown visual master now uses vector paths for its `NWA` wordmark rather than font-dependent SVG text. This makes the source rendering deterministic across environments. The master remains static concept artwork; this change does not implement runtime animation or effect registration.

## Effect-by-effect tracking

| Effect ID | Concept | Current status | Required evidence before implementation |
|---|---|---|---|
| `NWA_FX_METALLIC` | Brief silver flash | `concept_only` | A documented, role-neutral cosmetic event hook and safe renderer lifecycle. |
| `NWA_FX_ENERGY` | Soft silver/gray pulse | `concept_only` | A supported animation/tween path that does not affect gameplay state. |
| `NWA_FX_SMOKE` | Light cartoon gray cloud | `concept_only` | A supported custom sprite/particle path and cleanup behavior. |
| `NWA_FX_DIGITAL` | Short gray pixel dissolve | `concept_only` | A supported sprite animation path with bounded duration and cleanup. |
| `NWA_FX_CROWN` | Brief NWA crown emblem | `concept_only` | A supported cosmetic overlay/hat-style presentation path, independent of role. |

## Safety and design invariants

- All five effects must be identical for every role.
- Effects must not reveal, imply, or change a player's role.
- Effects must not change movement, collision, visibility rules, win conditions, or other gameplay.
- Every temporary visual must clean itself up when its player object or scene is removed.
- Keep effects disabled in runtime builds until a supported API and target-build compatibility are demonstrated.

## Next gate

1. Identify a documented framework API or a version-matched working mod that registers a purely cosmetic effect.
2. Verify the API against the exact target build and dependency versions.
3. Prototype one harmless effect in isolation, with explicit cleanup.
4. Confirm all-client visibility behavior and role-neutral presentation in a controlled test.
5. Only then implement the remaining effects and change their manifest status from `concept_only`.

## References

- [FungleAPI source snapshot](https://github.com/OBit508/FungleAPI/tree/95402669e0d7068b195b8e6c882bc39100d7289f)
- [RoleEffectAnimationPatch.cs](https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/Cosmetics/Patches/RoleEffectAnimationPatch.cs)
- [FungleAPI pipeline assessment](FUNGLEAPI-PIPELINE-ASSESSMENT.md)
- [Target-build compatibility review](FUNGLEAPI-TARGET-BUILD-COMPATIBILITY-REVIEW.md)
