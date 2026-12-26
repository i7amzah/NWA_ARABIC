# Steam Package-Only Build Probe (No Local Game Install)

**Review date:** 2026-12-26  
**NWA target:** Steam App ID `945360`, Build ID `26576233`  
**Candidate game-library package:** `AmongUs.GameLibs.Steam 2026.9.29`  
**Status:** NWA package-only metadata probe implemented and CI-verified; exact target-depot identity and runtime compatibility remain unverified.

## Why this matters

The NWA project should not require the user to install Among Us locally merely to build or inspect a candidate compile-time API surface. A public IL2CPP mod project documents a dedicated Steam project that restores `AmongUs.GameLibs.Steam 2026.9.29`, uses `BepInEx.IL2CPP.MSBuild` to generate Steam interop references, and compiles without a local Steam installation. Its pinned project file also shows the package and build-tool references.

This demonstrates that a package-only build route is feasible in at least one public project. NWA has since implemented and run its own isolated package-only probe (see [Build Probe Results](BUILD-PROBE-RESULTS-2026-12-26.md)). The successful probe inspects package-generated metadata; it does **not** prove that the package contains API metadata byte-for-byte identical to the target Steam depot or that the plugin works at runtime.

## Independent public evidence

The inspected source project is pinned at commit:

`9ff34635007e2050f4f70894487f746f3ae78c51`

Its dedicated Steam project references:

- `AmongUs.GameLibs.Steam 2026.9.29`
- `BepInEx.Unity.IL2CPP 6.0.0-be.735`
- `Il2CppInterop.Generator 1.4.6-ci.426`
- `Il2CppInterop.Runtime 1.4.6-ci.426`
- `Il2CppInterop.HarmonySupport 1.4.6-ci.426`
- `BepInEx.IL2CPP.MSBuild 2.1.0-rc.1`

The project's README explicitly states that its dedicated Steam target restores the pinned GameLibs package, generates Steam interop references, and does not require a local Steam installation to compile. It separately says that Windows x64 runtime testing remains pending.

Sources:
- Project: https://github.com/muhie-1/AmongUsAntiCheatMod
- Pinned Steam project file: https://github.com/muhie-1/AmongUsAntiCheatMod/blob/9ff34635007e2050f4f70894487f746f3ae78c51/src/AntiCheat.Steam/AntiCheat.Steam.csproj
- Pinned README: https://github.com/muhie-1/AmongUsAntiCheatMod/blob/9ff34635007e2050f4f70894487f746f3ae78c51/README.md
- Steam NuGet feed listing: https://nuget.bepinex.dev/packages/AmongUs.GameLibs.Steam

## NWA probe completed

The isolated CI-only project now restores the Steam package and interop generator, builds the metadata inspector, and scans generated/reference assemblies for the candidate type metadata needed by NWA. The verified workflow is [run 51986223638](https://github.com/i7amzah/NWA_ARABIC/actions/runs/51986223638). Its recorded result is 121 assemblies inspected, with metadata-only output and no game binaries or generated interop assemblies exported.

The probe's current scope includes:

1. Confirm the package restore succeeds from the documented package feeds.
2. Confirm the pinned package version from the project file and restore/build log, then record the metadata findings emitted by the inspector. The current probe does not calculate package-content hashes or emit a complete generated-assembly inventory.
3. Locate the candidate `SkinViewData` type without hard-coding a namespace guess.
4. Record declared field, property, and method signatures as emitted by the inspector. The current inspector does not perform nullable-reference-annotation analysis.
5. Record the `SkinData` members needed for registration.
6. Compare the results against the pinned FungleAPI source's actual member accesses.
7. Keep the NWA plugin callback unchanged until the probe demonstrates the required fields and a minimal sample can compile.

The probe must not download, redistribute, or commit the game itself, generated proprietary game assemblies, or package binaries. CI logs should emit only type/member metadata needed for the compatibility review. Keep any generated interop files in ignored temporary build output.

## .NET 6 target-framework warning

The package-only inspector currently targets `net6.0`, and its CI workflow installs the .NET 6 SDK/runtime to build and execute that inspector. The BepInEx IL2CPP runtime family used by this project is also based on .NET 6; the pinned BepInEx IL2CPP package line and current BepInEx source project both identify `net6.0` as the IL2CPP target.

The CI warning that `.NET 6.0 is out of support` is therefore a real lifecycle warning, not a failed build. Do not silence it by changing the plugin target to .NET 8: that would change the runtime contract and is not validated for the pinned Among Us/BepInEx combination. Revisit this only when the project's pinned IL2CPP runtime/toolchain moves to a supported target framework and a target-build compatibility check is available.

References:
- BepInEx IL2CPP project target framework: https://github.com/BepInEx/BepInEx/blob/master/Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj
- BepInEx IL2CPP build family, including build `6.0.0-be.735`: https://builds.bepinex.dev/projects/bepinex_be

## What a successful probe would and would not mean

| Result | Meaning |
|---|---|
| NuGet restore succeeds | The package-only dependency route is reachable. |
| Interop generation succeeds | The build tooling can produce references from the package in CI. |
| Candidate type and fields are found | We have package-level metadata evidence for those members. |
| NWA sample compiles | The selected code compiles against this package/toolchain combination. |
| Runtime test succeeds | Still required before claiming game compatibility or install readiness. |

A successful package-only compile is not an in-game test. Keep runtime loading, preview rendering, ejection rendering, and multiplayer visibility as separate release gates.

## Current decision

The package-only metadata probe is complete. The next compile-only API check is represented by `BuildProbe/SkinApiCompileProbe.cs`, and the FungleAPI source contract is maintained separately. Do not ask the user to install the game, do not bundle game files, and do not activate the production cosmetic callback based only on package version labels. The package label `2026.9.29` matches a third-party manifest's version label for Build ID `26576233`, but exact depot assembly identity and runtime compatibility remain unverified.
