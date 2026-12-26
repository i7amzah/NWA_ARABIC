# Framework Compatibility Review

**Review date:** 2026-12-26  
**Target:** Among Us Steam App ID `945360`, Build ID `26576233`  
**Candidate framework:** FungleAPI  
**Decision:** Candidate only; runtime compatibility and cosmetic export contract remain unverified.

## What public documentation confirms

- The FungleAPI project README lists custom cosmetics and asset loading among its features.
- Its documented plugin lifecycle recommends performing feature initialization in `FullyLoaded()`, after the framework has completed loading and registration.
- The public repository identifies its license as GPL-3.0.
- Innersloth's official modding-information repository states that mods are not officially supported and that requirements or restrictions may change. It directs mod developers to the official mod policy for applicable rules.

These statements establish that FungleAPI is a plausible framework to investigate. They do not prove that the pinned FungleAPI source revision works with the exact Steam Build ID above, nor do they specify the required sprite dimensions, pivots, PPU, animation frames, or atlas layout for NWA outfits.

## Compatibility gates still open

- [ ] Obtain a version-matched FungleAPI build or working custom-skin sample for Build ID `26576233`.
- [ ] Verify the exact framework binary/source revision and its game-library dependencies.
- [ ] Resolve the GPL-3.0 source and dependency licensing/provenance review before packaging or redistributing framework-derived code.
- [ ] Confirm the complete custom-skin asset contract from that matching sample.
- [ ] Confirm plugin initialization and registration against the target build.
- [ ] Run an actual in-game validation before marking any outfit runtime-ready.

## Current implementation boundary

The NWA repository keeps the FungleAPI integration template intentionally compile-blocked until the required target-specific evidence is available. Do not remove that guard, invent sprite settings, or convert presentation previews into runtime assets.

All four NWA outfits remain role-neutral visual concepts. This review does not add role-specific cosmetics or gameplay changes.

## References

- Innersloth technical information: https://github.com/Innersloth-LLC/AmongUsModdingInformation
- FungleAPI project and README: https://github.com/OBit508/FungleAPI
- FungleAPI license: https://github.com/OBit508/FungleAPI/blob/master/LICENSE
- Innersloth mod policy: https://www.innersloth.com/among-us-mod-policy/
