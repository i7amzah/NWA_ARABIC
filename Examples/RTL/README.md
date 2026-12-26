# RTL display-boundary template

This folder contains an **adapter seam**, not an Arabic shaping engine and not a game-ready integration.

## Files

- `LocalizedTextPipeline.cs.template`: small C# boundary that keeps source strings canonical and invokes a verified processor only for language code `ar`.

## Intended call order

1. Look up the logical source string from `Localization/ar/strings.json`.
2. Resolve runtime placeholders and formatting while the string is still in logical order.
3. Call `LocalizedTextPipeline.Prepare(...)` immediately before assigning the result to the game's text component.
4. Assign the returned display string. Never save it back into the translation catalog.

## Contract

- Non-Arabic language codes are returned unchanged.
- If no RTL adapter is registered, Arabic is also returned unchanged; this is an explicit safe fallback, not successful RTL rendering.
- The adapter receives the original logical-order string and must return a display-only value.
- A null adapter result or an adapter exception falls back to the original source string. Production adapters should log exceptions through their own logger.
- Do not call the pipeline on an already processed display string. Always start from the canonical catalog value on every refresh.
- The adapter must preserve placeholders and rich-text tags and must be tested for mixed-direction text, digits, punctuation, multiline text, and input controls.

## Not implemented

There is no RTLTMPro reference, package, Unity assembly, Harmony patch, or runtime hook in this template. RTLTMPro is only a candidate if the target build is confirmed to use a compatible TextMeshPro API. See [RTL-RUNTIME-OPTIONS.md](../../Docs/RTL-RUNTIME-OPTIONS.md).

## Compatibility status

Steam App ID 945360 / Build ID 26576233 remains unverified. This source template has not been compiled against Among Us, FungleAPI, BepInEx, or IL2CPP.
