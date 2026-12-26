# SkinViewData Field Review and NWA Safe Configuration

Status: source-level field inventory completed. This is not a compiled or in-game verified implementation.
Target under evaluation: Steam App ID `945360`, Build ID `26576233`.

## 1. Evidence source

The inspected public `SkinViewData` declaration is from a separate Among Us mod source snapshot:
https://github.com/AU-Avengers/TownOfUs-Mira-Unity/blob/93b5a7f3f858840a21d7cb203f93aae4e2dc897c/Assets/Among%20Us/Scripts/Assembly-CSharp/SkinViewData.cs

It exposes sprite, color-matching, related cosmetic, and animation data. This declaration is useful for identifying candidate fields, but it is not a guarantee that the same field layout exists in Steam Build ID `26576233`.

## 2. Candidate fields — not an approved configuration

The separate source declaration exposes several candidate fields, but none is approved for use in NWA until the exact Steam Build ID `26576233` declarations and a matching working skin example are inspected.

| Field | Possible relevance | Current decision |
|---|---|---|
| `IdleFrame` | Possible default outfit/preview sprite | Candidate only; do not assign yet |
| `EjectFrame` | Possible alternate presentation sprite | Candidate only; do not assign or duplicate `IdleFrame` |
| `MatchPlayerColor` | Possible player-color tint behavior | Candidate only; do not force true or false |

No `SkinViewData` field is currently on an approved NWA configuration allowlist. Keep every candidate field untouched in templates until target-build evidence confirms its existence, semantics, and minimum required setup. NWA remains role-neutral and cosmetic-only.

## 3. Asset and registration decisions

- Keep one complete player-skin image per outfit.
- Keep the four outfit identities and artwork separate.
- Keep preview handling through the existing FungleAPI `CustomSkin` preview path; confirm the preview crop using a matching working skin before finalizing it.
- Keep dimensions, PPU, and final pivot approval unset. FungleAPI's inspected `LoadSprite` helper uses a center pivot, but this does not prove the correct visual alignment for the target build.
- Do not copy animation references from an unrelated game build or framework.
- Do not add gameplay advantages or role-revealing differences.

## 4. Validation gates

Before changing the template into buildable plugin code:

1. Confirm the FungleAPI commit/release and dependency versions against the target Steam build.
2. Confirm the `SkinViewData` layout against matching target-build declarations.
3. Confirm that the three allowlisted fields above are sufficient for a static outfit on that build.
4. Inspect a legally distributable, version-matched sample skin to establish dimensions, PPU, preview handling, and alignment.
5. Run source-level checks and a build in a compatible CI environment.
6. Keep runtime and multiplayer compatibility marked unverified until there is legitimate validation evidence.

## 5. Current outcome

No runtime code was added in this step. The existing C# file remains a template, not an installable plugin. The purpose of this review is to prevent candidate fields from being mistaken for a target-build contract or an approved configuration.
