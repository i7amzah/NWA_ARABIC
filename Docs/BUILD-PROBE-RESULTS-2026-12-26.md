# NWA Arabic — Build Probe Results

**Recorded:** 2026-12-27  
**Target:** Steam App ID `945360`, Build ID `26576233`  
**Repository:** `i7amzah/NWA_ARABIC`

## Verified CI result

The Steam GameLibs package probe completed successfully:

- Workflow run: https://github.com/i7amzah/NWA_ARABIC/actions/runs/51986223638
- Job: `restore-and-build`
- Package restore: passed
- Package-only compile probe: passed
- Metadata inspection: passed
- Assemblies inspected: 121
- Output boundary: metadata only; no game binaries or generated interop assemblies were exported.

This proves that the pinned package/tooling set can be restored and that the metadata inspection program runs in GitHub Actions. It does **not** prove that FungleAPI loads in Among Us, that custom skins render, or that multiplayer clients see them.

## FungleAPI source contract

The repository also contains a separate compile-only contract project:

- Project: `BuildProbe/FungleApiSourceContract.csproj`
- Workflow: `.github/workflows/probe-fungleapi-source-contract.yml`
- Pinned upstream source: `OBit508/FungleAPI@95402669e0d7068b195b8e6c882bc39100d7289f`

This contract is intentionally isolated from the runtime plugin. It checks the source-level registration shape and API references against the pinned FungleAPI source and the target-era package references.

Latest workflow result:

- Workflow run: https://github.com/i7amzah/NWA_ARABIC/actions/runs/52022197285
- Job: `source-contract`
- Restore pinned FungleAPI source: passed
- Build pinned FungleAPI source: passed
- Restore NWA compile-only source contract: passed
- Compile NWA registration and API contract: passed
- Overall result: success

This verifies that the current compile-only contract compiles against the pinned source snapshot and package references. The package label `2026.9.29` matches a third-party version-label mapping for Build ID `26576233`, but exact depot assembly identity and runtime compatibility remain unverified. It does **not** load the plugin in Among Us, validate actual target-build runtime behavior, create game-ready sprites, or verify multiplayer rendering.

## Cosmetic implementation boundary

The four NWA outfit designs remain role-neutral:

1. Black Edition
2. Reverse Edition
3. Shadow Edition
4. Gray Edition

The export manifest remains authoritative for asset status. PNG exports, dimensions, pixels-per-unit, pivots, animation layout, and resource names remain unset until a working reference skin for the target build establishes those conventions.

Do not remove the compile guard from `Examples/FungleAPI/NWACosmetics.cs.template` or mark the export manifest as ready based on this package probe.

## Next gates

1. Obtain a legally acquired, version-matched working skin example or target-build environment.
2. Verify the exact `SkinViewData` declarations, image dimensions, pivots, frame layout, and resource conventions.
4. Export original transparent NWA art and record measured metadata only after those conventions are confirmed.
5. Compile and test the actual plugin in the target game, then verify role-neutral appearance and multiplayer visibility.

A green CI check is not an in-game compatibility certification.
