# FungleAPI Package Provenance and License Review

**Review date:** 2026-12-26  
**NWA target:** Among Us Steam App ID `945360`, Build ID `26576233`  
**Decision:** Do not consume the public NuGet package until its provenance and licensing relationship to the reviewed source are clarified.

## 1. Public NuGet listing

The NuGet Gallery page lists:

- Package: `FungleAPI`
- Version: `1.0.1.7`
- Target framework: `.NET 6.0`
- Last updated: 2026-08-27
- Listed license: MIT
- Listed dependencies: HarmonyX (>= 2.15.0) and Reactor (>= 2.3.1)
- Listed project/source URL: `https://github.com/Whmstve/FungleAPI`

Source: https://www.nuget.org/packages/FungleAPI/1.0.1.7

## 2. Separately reviewed GitHub source

The NWA source audit uses repository `OBit508/FungleAPI` pinned to commit `95402669e0d7068b195b8e6c882bc39100d7289f`.

At that pinned revision:

- The repository contains a GNU GPL-3.0 license file.
- `FungleAPI.csproj` targets .NET 6.
- Its project file references `AmongUs.GameLibs.Steam 2026.9.29`, `BepInEx.Unity.IL2CPP 6.0.0-be.735`, and `BepInEx.IL2CPP.MSBuild 2.1.0-rc.1`.

Pinned source references:

- License: https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/LICENSE
- Project: https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/FungleAPI.csproj

## 2A. GitHub release artifact identity

The public GitHub release endpoint for `v0.3.6-3` identifies an attached `FungleAPI.dll` asset with:

- Release tag: `v0.3.6-3`
- Tag commit: `12f965ddc155cc22b8ac7332311b2a17f3e80bed`
- Asset size: `559104` bytes
- GitHub-reported SHA-256: `e8d82ec8fa2e03bf696928a905a31e317c5d73babb735071b67bdbc9b616b83d`
- Release page: `https://github.com/OBit508/FungleAPI/releases/tag/v0.3.6-3`

The tag commit's project file also targets .NET 6 and references `AmongUs.GameLibs.Steam 2026.9.29`, `BepInEx.Unity.IL2CPP 6.0.0-be.735`, and `BepInEx.IL2CPP.MSBuild 2.1.0-rc.1`. Its `LICENSE` file is GPL-3.0, matching the license found at the later pinned source commit.

The release tag commit (`12f965...`) and the later source-audit commit (`954026...`) are distinct revisions. Do not describe the release DLL as a byte-for-byte build of the later source snapshot without a reproducible build comparison. The GitHub asset digest is an identity check for the published asset, not a compatibility certificate.

## 3. Unresolved provenance

The NuGet listing's project URL names `Whmstve/FungleAPI`, while the reviewed source and GitHub release are published under `OBit508/FungleAPI`. The NuGet-linked repository returned HTTP 404 from the public GitHub repository endpoint during this review. No verified evidence currently establishes that NuGet package `1.0.1.7` was built from the OBit508 source or release artifact, or that its listed MIT metadata applies to the GPL-3.0 project. The separately published OBit508 GitHub release has its own identifiable DLL digest and GPL-3.0 source tag; that does not resolve the NuGet package's separate provenance.

The version number `1.0.1.7` is not treated as a source commit or compatibility identifier.

## 4. NWA decision and safe build route

- Do not add the NuGet `FungleAPI 1.0.1.7` package as a dependency yet.
- Keep the pinned OBit508 source as a research/build input only, with its commit and license recorded.
- A CI-only source-contract probe may build that exact source revision and compile a separate NWA contract assembly against its output. This does not copy FungleAPI source into NWA or authorize distributing it.
- Before any public binary release or source incorporation, review the applicable license obligations and obtain clarification if the package/source licensing relationship remains uncertain.
- This review does not constitute legal advice.

## 5. References

- NuGet package metadata: https://www.nuget.org/packages/FungleAPI/1.0.1.7
- NuGet-listed source URL: https://github.com/Whmstve/FungleAPI
- Reviewed source repository: https://github.com/OBit508/FungleAPI/tree/95402669e0d7068b195b8e6c882bc39100d7289f
