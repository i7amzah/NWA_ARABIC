# SkinViewData Field Review and NWA Safe Configuration

Status: source-level field inventory completed, including the pinned FungleAPI source's member accesses. This is not a target-build verified or in-game implementation.
Target under evaluation: Steam App ID `945360`, Build ID `26576233`.

## 1. Evidence source

The inspected public `SkinViewData` declaration is from a separate Among Us mod source snapshot:
https://github.com/AU-Avengers/TownOfUs-Mira-Unity/blob/93b5a7f3f858840a21d7cb203f93aae4e2dc897c/Assets/Among%20Us/Scripts/Assembly-CSharp/SkinViewData.cs

It exposes sprite, color-matching, related cosmetic, and animation data. This declaration is useful for identifying candidate fields, but it is not a guarantee that the same field layout exists in Steam Build ID `26576233`.

## 2. Source-consumed members versus target-approved configuration

The pinned FungleAPI source snapshot `95402669e0d7068b195b8e6c882bc39100d7289f` directly reads `SkinViewData.MatchPlayerColor` and `SkinViewData.IdleFrame` inside `CustomSkin.Initialize()`. It also assigns the registered view-data reference to `SkinData.ViewDataRef` itself. Separately, `GlobalPatches/ExileControllerPatch.cs` reads `SkinViewData.EjectFrame` when the exile controller uses its ejection animation, and reads `IdleFrame` when it uses its idle animation. These are facts about the FungleAPI source baseline, not proof that its dependency matches Steam Build ID `26576233`.

The separate public game-source declaration still provides only a candidate field inventory for this target. No field is approved for assignment in NWA until exact target-build declarations and a matching working skin example are available.

| Field | Possible relevance | Current decision |
|---|---|---|
| `IdleFrame` | Read by pinned FungleAPI and passed to preview setup | Source-consumed in FungleAPI baseline; target declaration/semantics unverified; do not assign |
| `EjectFrame` | Read by the pinned FungleAPI exile-controller patch for the ejection-animation branch | Source-consumed in FungleAPI baseline; exact target declaration, valid sprite and animation convention unverified; do not assign yet |
| `MatchPlayerColor` | Read by pinned FungleAPI and copied to `PreviewCrewmateColor` | Source-consumed in FungleAPI baseline; target semantics/value unverified; do not assign |
| `ViewDataRef` | Set by FungleAPI after registering `SkinViewData` | Framework-managed in the inspected path; do not assign from NWA callback |

No `SkinViewData` field is currently on an approved NWA configuration allowlist. Keep every field untouched in the NWA callback until target-build evidence confirms its declaration, semantics, and minimum required setup. The framework-managed `ViewDataRef` is not part of the callback configuration. NWA remains role-neutral and cosmetic-only.

### Independent source corroboration (not target-build evidence)

Two separately maintained Among Us mod repositories also contain exile-rendering paths that pass `SkinViewData.EjectFrame` to `FixSkinSprite`:

- [SuperNewRoles `CosmeticsPatches.cs`](https://github.com/SuperNewRoles/SuperNewRoles/blob/a4d0684c1c55f60df5ded44de41197eddc3c54f6/SuperNewRoles/CustomCosmetics/CosmeticsPlayer/CosmeticsPatches.cs) reads `EjectFrame` in its exile-controller path.
- [ExtremeRoles `ExileControllerPatch.cs`](https://github.com/yukieiji/ExtremeRoles/blob/0006459f99b0ef4fb898f5ce01de5803cf41d289/ExtremeRoles/Patches/Controller/ExileControllerPatch.cs) also passes `skinViewData.EjectFrame` to `FixSkinSprite`.

This independent source evidence corroborates the practical role of the member in Among Us mod code. These repositories are not being claimed as compatible with NWA's Steam Build ID `26576233`; they do not establish the target declaration, nullability, valid sprite reference, frame layout, or a safe value for NWA. The existing no-assignment decision remains unchanged.
## 3. Asset and registration decisions

- Keep one complete player-skin image per outfit.
- Keep the four outfit identities and artwork separate.
- Keep preview handling through the existing FungleAPI `CustomSkin` preview path; confirm the preview crop using a matching working skin before finalizing it. Also verify both idle and ejection presentation paths, because the pinned framework reads `IdleFrame` and `EjectFrame` in different exile-controller branches.
- Keep dimensions, PPU, and final pivot approval unset. FungleAPI's inspected `LoadSprite` helper uses a center pivot, but this does not prove the correct visual alignment for the target build.
- Do not copy animation references from an unrelated game build or framework.
- Do not add gameplay advantages or role-revealing differences.

## 4. Validation gates

Before changing the template into buildable plugin code:

1. Confirm the FungleAPI commit/release and dependency versions against the target Steam build.
2. Confirm the `SkinViewData` layout against matching target-build declarations.
3. Confirm the exact target-build declarations and required values for `IdleFrame`, `EjectFrame`, and `MatchPlayerColor`, and determine whether any additional fields are needed for a static outfit.
4. Inspect a legally distributable, version-matched sample skin to establish dimensions, PPU, preview handling, and alignment.
5. Run source-level checks and a build in a compatible CI environment.
6. Keep runtime and multiplayer compatibility marked unverified until there is legitimate validation evidence.

## 5. Current outcome

No runtime code was added in this step. The existing C# file remains a template, not an installable plugin. The purpose of this review is to prevent candidate fields from being mistaken for a target-build contract or an approved configuration.
