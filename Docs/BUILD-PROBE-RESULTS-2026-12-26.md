# NWA Arabic — Build Probe Results

**Recorded:** 2026-12-26  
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

This contract is intentionally isolated from the runtime plugin. It checks the source-level registration shape and API references against the pinned FungleAPI source and the target-era package references. Its workflow must complete successfully before the contract is treated as compile-verified.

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
2. Verify the exact `SkinViewData` declarations and asset conventions.
3. Complete the FungleAPI source-contract workflow.
4. Export original transparent NWA art and record measured metadata.
5. Compile and test in the target game, then verify role-neutral appearance and multiplayer visibility.

A green CI check is not an in-game compatibility certification.
