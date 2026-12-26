# SkinData / SkinViewData Metadata Probe — Build 26576233 Track

Date: 2026-12-27

## Result

GitHub Actions workflow run #7 completed successfully:

- Run: https://github.com/i7amzah/NWA_ARABIC/actions/runs/51978748593
- Commit: `32b7278bc3937473557e8a1a200c3bff16f33fa1`
- Package: `AmongUs.GameLibs.Steam 2026.9.29`
- Generated interop: IL2CPPInterop `1.4.6-ci.426`
- Unity version reported by the package target: `2022.3.44`
- Inspected assembly: `Assembly-CSharp.dll`
- Total assemblies scanned: 121
- Restore and compile: success
- Metadata inspection: success

This is package-generated interop metadata evidence. It is not a runtime test and does not independently prove that this package's generated assemblies are byte-for-byte equivalent to the user's Steam Build ID 26576233 installation.

## SkinData API observed

Properties and signatures:

- `String EmptyId` with getter and setter.
- `String RHMId` with getter and setter.
- `UnityEngine.AddressableAssets.AssetReference ViewDataRef` with getter and setter.
- `String StoreName` with getter and setter.
- `Boolean IsEmpty` (getter observed).

Methods observed:

- `Innersloth.Assets.AddressableAsset<SkinViewData> CreateAddressableAsset()`
- `UnityEngine.AddressableAssets.AssetReference GetAssetReference()`
- `Il2CppSystem.Collections.IEnumerator CoLoadIcon(Il2CppSystem.Action<Sprite, AddressableAsset>)`
- `PreviewOnPlayer(PoolablePlayer, Int32, String)`
- `GetItemCategory()`

The metadata reader also printed generated `NativeFieldInfoPtr_*` fields as `IntPtr`. Those are IL2CPP interop metadata pointers, not the managed property value types; do not mistake them for the types of the public properties.

## SkinViewData API observed

Properties with getter and setter signatures:

- `UnityEngine.Sprite IdleFrame`
- `UnityEngine.Sprite EjectFrame`
- `HatData RelatedHat`
- `VisorData RelatedVisor`
- `Boolean MatchPlayerColor`
- `UnityEngine.AnimationClip IdleAnim`
- `UnityEngine.AnimationClip IdleLeftAnim`
- `UnityEngine.AnimationClip RunAnim`
- `UnityEngine.AnimationClip RunLeftAnim`
- `UnityEngine.AnimationClip EnterVentAnim`
- `UnityEngine.AnimationClip ExitVentAnim`
- `UnityEngine.AnimationClip EnterLeftVentAnim`
- `UnityEngine.AnimationClip ExitLeftVentAnim`
- `UnityEngine.AnimationClip ClimbAnim`
- `UnityEngine.AnimationClip ClimbDownAnim`
- `UnityEngine.AnimationClip SpawnAnim`
- `UnityEngine.AnimationClip SpawnLeftAnim`
- Kill-animation clip properties were also present in the generated API: `KillTongueImpostor`, `KillTongueVictim`, `KillShootImpostor`, `KillShootVictim`, `KillNeckImpostor`, `KillNeckVictim`, `KillStabImpostor`, `KillStabVictim`, and `KillRHMVictim`.
- `Int32 CustomKillAnimID`
- `String VisorID_KillAnim`
- `String HatID_KillAnim`

For all listed properties, the probe observed matching `get_*` and `set_*` methods with the property type shown above.

## What this establishes

1. The pinned package restores and builds a metadata inspection tool in CI without a local game installation.
2. The generated API surface includes the listed SkinData and SkinViewData properties and their accessor signatures.
3. The public property types can now be used to design a compile-time API probe, rather than guessing from `NativeFieldInfoPtr_*` names.

## What this does not establish

1. It does not prove runtime registration, addressable asset loading, sprite visibility, or multiplayer behavior.
2. It does not verify the actual bytes or hashes of the Steam depot manifest `689509847792777216`.
3. It does not determine valid sprite dimensions, pixels-per-unit, pivot, alpha, animation frame layout, or which animation properties can safely remain unset.
4. It does not justify adding custom kill animations or role-specific presentation. NWA outfit cosmetics remain role-neutral.
5. It does not authorize exporting or redistributing game binaries or generated interop assemblies.

## Follow-up compile-only API check

The next safe engineering step has been implemented in `BuildProbe/SkinApiCompileProbe.cs`. It references the generated public types and checks the observed property/accessor signatures without registering cosmetics, assigning unverified asset values, or running game code. The package-only workflow builds this probe alongside the metadata inspector.

The separate FungleAPI source-contract workflow also compiles the pinned framework source and NWA registration/API contract. Latest successful repository validation after the compile-only API probe: [52023037231](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52023037231). The separate pinned FungleAPI source-contract run remains [52022197285](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52022197285).

These checks still use package-generated references for `AmongUs.GameLibs.Steam 2026.9.29`; they do not prove byte-for-byte identity with the target Steam depot, runtime loading, in-game rendering, or multiplayer visibility. Keep the production `NWACosmetics.cs.template` callback unconfigured until a matching working sample and target runtime evidence establish the full asset-loading and registration behavior.
