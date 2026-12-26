# Steam Package-Only Build Probe (No Local Game Install)

**Review date:** 2026-12-26  
**NWA target:** Steam App ID `945360`, Build ID `26576233`  
**Candidate game-library package:** `AmongUs.GameLibs.Steam 2026.9.29`  
**Status:** Public-source feasibility evidence found; NWA compile probe not yet implemented or run.

## Why this matters

The NWA project should not require the user to install Among Us locally merely to build or inspect a candidate compile-time API surface. A public IL2CPP mod project documents a dedicated Steam project that restores `AmongUs.GameLibs.Steam 2026.9.29`, uses `BepInEx.IL2CPP.MSBuild` to generate Steam interop references, and compiles without a local Steam installation. Its pinned project file also shows the package and build-tool references.

This demonstrates that a package-only build route is feasible in at least one public project. It does **not** prove that the exact same route works unchanged for NWA or that the package contains the exact API metadata for Build ID `26576233`.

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

## NWA next probe

Create an isolated CI-only project that restores the same Steam package and interop generator, then inspects the generated/reference assemblies for the exact candidate type metadata needed by NWA:

1. Confirm the package restore succeeds from the documented package feeds.
2. Record the package version, package content hashes, and generated assembly names.
3. Locate the candidate `SkinViewData` type without hard-coding a namespace guess.
4. Record its declared fields, field types, and nullability/interop representation where metadata exposes them.
5. Record the `SkinData` members needed for registration.
6. Compare the results against the pinned FungleAPI source's actual member accesses.
7. Keep the NWA plugin callback unchanged until the probe demonstrates the required fields and a minimal sample can compile.

The probe must not download, redistribute, or commit the game itself, generated proprietary game assemblies, or package binaries. CI logs should emit only type/member metadata needed for the compatibility review. Keep any generated interop files in ignored temporary build output.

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

Proceed with an isolated package-only metadata probe. Do not ask the user to install the game, do not bundle game files, and do not activate the production cosmetic callback based only on package version labels.
