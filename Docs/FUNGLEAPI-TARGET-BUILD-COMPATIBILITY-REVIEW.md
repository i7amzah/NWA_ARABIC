# FungleAPI Release and Target Build Compatibility Review

Status: compatibility is **not verified**. This review records public version evidence only; it does not certify runtime compatibility.

## 1. NWA target

- Steam App ID: `945360`
- Branch: `public`
- Build ID: `26576233`
- SteamDB records this build as updated on 2 December 2026.

Evidence: https://steamdb.info/app/945360/depots/ and https://steamdb.info/patchnotes/26576233/

## 2. FungleAPI version evidence

The public FungleAPI releases page lists `v0.3.6-3` as the latest release inspected for this review (published 1 November 2026). Its release note says it fixes a crash on game end.

The inspected upstream source snapshot is pinned to commit `95402669e0d7068b195b8e6c882bc39100d7289f` (2026-12-12). Its project file at that exact commit targets .NET 6 and references:
- `AmongUs.GameLibs.Steam` version `2026.9.29`
- `BepInEx.Unity.IL2CPP` version `6.0.0-be.735`
- `BepInEx.IL2CPP.MSBuild` version `2.1.0-rc.1`

Evidence:
- https://github.com/OBit508/FungleAPI/releases
- https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/FungleAPI.csproj

### Published package metadata is a separate version track

The public NuGet listing also exposes a package named `FungleAPI`, version `1.0.1.7`, targeting .NET 6. The listing reports that package version as last updated on 27 August 2026. This package version is not the same identifier as the GitHub release label `v0.3.6-3`, and the public listing does not establish that package `1.0.1.7` was built from the pinned source commit `95402669e0d7068b195b8e6c882bc39100d7289f` or against Steam Build ID `26576233`.

Do not mix the package version, GitHub release tag, source commit, and AmongUs.GameLibs dependency version as though they were interchangeable. Before selecting a dependency, record the exact package artifact or source commit, verify its contents/dependency graph, and connect that exact artifact to a game-build-matched compile/test result.

Evidence: [FungleAPI on NuGet](https://www.nuget.org/packages/FungleAPI/1.0.1.7).
### Target game-version label cross-check

A third-party deployment manifest updated on 24 December 2026 maps Steam Build ID `26576233` and Windows depot manifest `689509847792777216` to game version label `2026.9.29` (Among Us v19 / 19.0.0). Separately, an inspected ExtremeRoles project file references `AmongUs.GameLibs.Steam 2026.9.29`. This means the package label does match the target build's reported game-version label; the later SteamDB public-branch update timestamp alone should not be treated as evidence of a different game version.

These are third-party/public project records, not an official binary identity statement. They improve the version-label match but do not prove that the exact NuGet package contents correspond byte-for-byte to the target depot's generated IL2CPP metadata, or that the pinned FungleAPI source was compiled and tested against that exact manifest.

References:
- [Third-party target build manifest](https://github.com/Maximilian2022/AmongUs-Mod-Auto-Deploy-Script/blob/67bdba249c8831dc4caa3deb6dc44dfa5b688e5f/config/version_manifest.json)
- [ExtremeRoles project dependency](https://github.com/yukieiji/ExtremeRoles/blob/0006459f99b0ef4fb898f5ce01de5803cf41d289/ExtremeRoles/ExtremeRoles.csproj)

## 3. Compatibility conclusion

The public source and release metadata do not establish that FungleAPI `v0.3.6-3` or the pinned source snapshot `95402669e0d7068b195b8e6c882bc39100d7289f` was built and tested against Steam Build ID `26576233`.

The game-library package version `2026.9.29` matches the third-party manifest's game-version label for Build ID `26576233`, but the matching label is not proof of exact assembly/API identity or FungleAPI runtime compatibility. Therefore:

- Keep `compatibility_verified` false in the export manifest.
- Do not pin the NWA plugin to a claimed compatible framework release yet.
- Do not compile against a mismatched or assumed set of game assemblies.
- Keep the four outfit exports and runtime plugin as pending.
- Re-check the FungleAPI release/tag and its game-library dependency when a matching target-build update or explicit compatibility evidence becomes available.

## 4. Next technical gate

A valid build target requires a documented relationship between the exact FungleAPI tag/commit, its game-library dependency, and the target Steam build. After that, compile the NWA plugin against those exact references and run automated source checks. Runtime and multiplayer visibility remain separate validation gates.

## 5. Scope

This review is limited to compatibility evidence for the visual NWA outfits and Arabic localization project. It does not add gameplay or role logic. The project remains separate from NWA • IMPOSTOR.
