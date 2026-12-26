# Target Build 26576233 — Compatibility Research

**Review date:** 2026-12-26  
**Steam App ID:** 945360  
**Public Build ID:** 26576233  
**SteamDB build record:** built 2026-11-10; public branch updated to this build 2026-12-02  
**Project:** NWA Arabic

## Result

**Compatibility remains unverified. Do not label this project install-ready.**

SteamDB distinguishes the manifest timestamp from the public-branch update: manifest `689509847792777216` is dated 2026-11-10, while the public branch was updated to Build ID `26576233` on 2026-12-02. The December 2 update changed the Windows content depot, including Unity asset bundles. Do not describe November 10 as the public-branch release date or December 2 as the manifest creation date. Its changed-file listing includes `GameAssembly.dll`, `Among Us_Data/il2cpp_data/Metadata/global-metadata.dat`, Unity asset bundles, and game data files. This is consistent with the IL2CPP build layout described in Among Us modding references, but it does not reveal the exact Unity version, TextMeshPro package/API version, or the UI component used by each screen. A Steam Build ID alone does not identify the game's managed API surface or prove that a particular mod loader/plugin works with it.

SteamDB identifies the Windows content depot as `945361` and lists manifest `689509847792777216` for this public build. Its file listing names `Among Us.exe`, `GameAssembly.dll`, and `Among Us_Data/il2cpp_data/Metadata/global-metadata.dat`; SteamDB notes that file hashes require Steam sign-in. The public listing therefore helps identify the exact depot/manifest to inspect, but it does **not** provide the actual target DLL/metadata bytes or their hashes to this project. The exact `SkinData`/`SkinViewData` declarations for this manifest are still unavailable, so the cosmetic callback must remain unconfigured.

### Build/manifest date distinction

The dates refer to different Steam records:

| Record | Date | Meaning |
|---|---|---|
| Manifest `689509847792777216` | 2026-11-10 21:14:49 UTC | Timestamp shown for the depot manifest. |
| Public branch Build ID `26576233` | 2026-12-02 17:57 UTC | Time the public branch was moved to this build. |
| Depot 945361 last public update | 2026-12-02 17:58 UTC | SteamDB's last-update timestamp for the Windows content depot. |

This distinction matters when comparing third-party package versions with the target: a package date or version string is not a substitute for matching the exact public-branch build and its API metadata.

### What the public build evidence does and does not tell us

| Evidence | Safe conclusion | Not established |
|---|---|---|
| `GameAssembly.dll` and IL2CPP metadata are listed among changed files | The build contains artifacts associated with the IL2CPP player layout. | Exact generated type signatures, interop compatibility, or mod-loader support. |
| Unity Addressables asset bundles and catalog files changed | The build uses Unity asset delivery/content bundles. | Which bundle contains the menu text components or whether those components are TextMeshPro. |
| SteamDB identifies Build ID 26576233 | We have a concrete target build identifier. | Unity editor/runtime version, TextMeshPro version, or compatibility with any candidate RTL package. |

Therefore the next required discovery is not to guess a TextMeshPro dependency. It is to obtain reliable target-build assembly/type evidence and identify the actual text component at the menu, lobby, meeting, results, and input-field call sites.

## Package-only CI build route

A separate public IL2CPP mod project documents a Steam target that restores `AmongUs.GameLibs.Steam 2026.9.29`, generates Steam interop references through `BepInEx.IL2CPP.MSBuild`, and compiles without a local Steam installation. Its Steam project file is pinned in [Docs/STEAM-PACKAGE-ONLY-BUILD-PROBE.md](STEAM-PACKAGE-ONLY-BUILD-PROBE.md).

This is useful because it offers a way to investigate package-level type metadata in CI without asking the user to install the game. It is not yet an NWA build result, and it does not prove the package metadata matches the exact target depot. The next step is an isolated NWA CI probe; the production skin callback remains untouched.

## GameLibs package-version cross-check

A third-party public mod deployment manifest maps the exact Windows depot manifest and Steam Build ID under review to the game version label `2026.9.29`:

- Build ID: `26576233`
- Windows depot manifest: `689509847792777216`
- Game version label: `2026.9.29`
- Major game label: `v19` / Among Us `19.0.0`
- Manifest release-date field: `2026-09-29`

The manifest was updated on 2026-12-24. It is a third-party deployment manifest, not an Innersloth-published build record, so treat this as corroborating version-label evidence rather than definitive proof of binary/API identity.

A separate public mod project, ExtremeRoles, pins `AmongUs.GameLibs.Steam` version `2026.9.29` in its project file at the inspected source commit. This provides evidence that an independently maintained mod project uses the same game-library package version as the third-party manifest's label for Build ID `26576233`.

This corrects an earlier overly cautious inference: the fact that SteamDB records a later public-branch update date (2026-12-02) does not by itself mean the game-library package label is from a different game version. The version label matches the manifest mapping. However, the matching string does not prove the package contains the exact target depot's generated metadata, nor that FungleAPI was compiled or tested against that exact build. We still need an exact artifact/API comparison before enabling the NWA runtime template.

| Evidence | What it supports | What it does not prove |
|---|---|---|
| Third-party manifest maps Build ID `26576233` and manifest `689509847792777216` to `2026.9.29` | Public version-label correspondence | Official Innersloth provenance or exact assembly identity |
| ExtremeRoles project references `AmongUs.GameLibs.Steam 2026.9.29` | Independent mod project uses the matching package label | FungleAPI compatibility or NWA runtime correctness |
| FungleAPI pinned source references `AmongUs.GameLibs.Steam 2026.9.29` | FungleAPI source uses the same package label | Proof the pinned FungleAPI source was built/tested against the exact target depot |

References:
- Third-party build manifest: https://github.com/Maximilian2022/AmongUs-Mod-Auto-Deploy-Script/blob/67bdba249c8831dc4caa3deb6dc44dfa5b688e5f/config/version_manifest.json
- Independent mod project dependency: https://github.com/yukieiji/ExtremeRoles/blob/0006459f99b0ef4fb898f5ce01de5803cf41d289/ExtremeRoles/ExtremeRoles.csproj
- FungleAPI pinned project: https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/FungleAPI.csproj


## IL2CPP compile references versus generated interop

The source/build documentation reviewed in this pass clarifies an important distinction:

- FungleAPI's pinned `FungleAPI.csproj` declares `AmongUs.GameLibs.Steam 2026.9.29`, `BepInEx.Unity.IL2CPP 6.0.0-be.735`, and `BepInEx.IL2CPP.MSBuild 2.1.0-rc.1`. This is the framework's declared package baseline.
- AeroMenu's build guide says its plugin references the game's own assemblies from `BepInEx/interop` and `BepInEx/core`, and that those files are generated after installing BepInEx IL2CPP and launching the game once. It also explicitly says its published DLL was compiled against Among Us 2026.9.29 and that a different game version requires rebuilding.
- An independent EHR project file uses the same Steam GameLibs package version in its IL2CPP configuration and also lists `Samboy063.Cpp2IL.Core`. This is evidence of a community build configuration, not proof that FungleAPI uses the same generation pipeline or that either project targets Build ID 26576233.

| Layer | What is evidenced | What remains unverified for NWA's target |
|---|---|---|
| GameLibs NuGet package | FungleAPI pins version 2026.9.29. | Whether its reference assemblies match public Build ID 26576233. |
| BepInEx IL2CPP interop | A community build guide describes generated local assemblies under `BepInEx/interop`. | Exact interop output for Build ID 26576233 and whether the FungleAPI binary was built against it. |
| FungleAPI framework | Its project file declares the package and MSBuild versions above. | A release/build artifact tied to the target build, with verifiable API declarations. |
| NWA cosmetics | Source-level CustomSkin flow has been reviewed. | Exact target-build `SkinData`/`SkinViewData` declarations and a working matching registration example. |

**Decision:** do not replace the current empty cosmetic callback with guessed field assignments. The next acceptable evidence is either (1) exact target-build interop declarations for the skin types, or (2) a reproducible, source-visible FungleAPI skin sample built against the same game build. Until then, keep compatibility unverified and exports ungenerated.

References:
- Pinned FungleAPI project file: https://github.com/OBit508/FungleAPI/blob/95402669e0d7068b195b8e6c882bc39100d7289f/FungleAPI.csproj
- AeroMenu build guide: https://github.com/Aero-Apex/AeroMenu/blob/main/docs/BUILDING.md
- EHR IL2CPP project configuration: https://github.com/Gurge44/EndlessHostRoles/blob/main/EHR.csproj

## Target-build interop evidence gate

The current public evidence confirms that Build ID `26576233` changed both `GameAssembly.dll` and `global-metadata.dat` in the Windows depot, alongside Unity content bundles. Those are precisely the kinds of target-build artifacts that matter when validating IL2CPP interop; a package version label alone cannot stand in for them.

Reactor's Among Us BepInEx guide explains that the first game launch after installing BepInEx IL2CPP dumps the game's assemblies and populates `BepInEx/interop` with generated DLLs. This describes the generation process, but does not provide the actual interop output for this project's target manifest. The target's SteamDB listing names the files but does not expose their bytes or hashes without Steam sign-in.

Accordingly, the evidence chain currently stops at the depot manifest:
1. Target identified: Steam App 945360, Windows depot 945361, Build ID `26576233`, manifest `689509847792777216`.
2. Target IL2CPP artifacts identified by filename: `GameAssembly.dll` and `Among Us_Data/il2cpp_data/Metadata/global-metadata.dat`.
3. Exact target interop DLLs and type declarations: **not obtained**.
4. Matching FungleAPI build output and a working custom-skin sample for this exact manifest: **not obtained**.

Do not infer that a local generated interop folder from an earlier game installation matches this manifest. Do not ask the project owner to install the game just to fill this evidence gap; keep the repository's compatibility status explicit and continue with source-only checks where possible.

Acceptance evidence required before enabling the skin callback:
- A build/manifest identifier attached to the interop dump or a reproducible record of the exact game files used to generate it.
- The generated declarations for `SkinData` and `SkinViewData` from that same target.
- A FungleAPI skin registration sample whose referenced API and build baseline can be verified against those declarations.
- A successful compile/test result for the NWA plugin against that same baseline.

References:
- SteamDB changed-file listing for Build 26576233: https://steamdb.info/patchnotes/26576233/
- SteamDB Windows depot 945361 / manifest listing: https://steamdb.info/depot/945361/
- Reactor BepInEx first-launch and interop-dump guide: https://docs.reactor.gg/quick_start/install_bepinex

## Text-component investigation

Public Among Us-related mod declarations expose methods on `TMPro.TMP_Text`, including text getters/setters and alignment. This is useful ecosystem evidence, but it does not prove that the exact Build 26576233 uses TMP on all relevant screens. See [TMP-TEXT-EVIDENCE.md](TMP-TEXT-EVIDENCE.md) for source-by-source limits and the next verification gates.

The exact target build's Unity/TextMeshPro assembly versions and the components used by menu, lobby, meeting, results, and input UI remain unknown. Do not wire RTLTMPro or guessed Harmony patches based on third-party declarations alone.

## Framework and cosmetic-pipeline evidence reviewed

| Component | Evidence found | Conclusion for this target |
|---|---|---|
| BepInExPack AmongUs | A preconfigured BepInEx 6 IL2CPP package exists for Among Us. | Loader availability is not proof that this exact build is supported. |
| Specimen | Its published supported game version is Among Us 2024.3.5; its custom cosmetics loader currently documents hats only. | Not sufficient evidence for Build 26576233 or the planned outfit/effect set. |
| Hydra | Its v2.1.0 announcement says it added support for Among Us v19.0; later v2.3.0 release notes mention 64-bit Steam/Itch builds. | Useful ecosystem evidence, but it is not a cosmetic SDK and does not prove support for this exact Steam Build ID. |
| AllTheRoles | Its repository README lists Among Us 19.0.0 and custom cosmetics including hats, visors and nameplates. | Evidence that some 19.0.0 mods handle those cosmetic categories; it does not establish a reusable public asset pipeline for NWA or support for full-body outfits/effects. |
| CorsacCosmetics fork | Its README describes a client-side loader for hats, visors and nameplates, optional cosmetic bundles, and a 270×428 player-cosmetic template. | A useful candidate to inspect for asset conventions. The README's explicit supported-type list does not establish full-body outfit or effect support, and it does not confirm compatibility with Build 26576233. Do not apply its dimensions to NWA exports until the actual loader/version and target build are verified. |
| FungleAPI | Code-level review found a `CustomSkin` class, a `Skins` collection, and a patch that inserts custom `SkinData` into the game's skin list. Its project file references `AmongUs.GameLibs.Steam` 2026.9.29. | Leading candidate for prototyping the four outfits as complete skins. Exact Build 26576233 support, multiplayer visibility, asset-export requirements and custom VFX support remain unverified. See [FUNGLEAPI-PIPELINE-ASSESSMENT.md](FUNGLEAPI-PIPELINE-ASSESSMENT.md). |

## Required evidence before implementation/export

1. A framework release explicitly supporting the exact game version represented by Build 26576233, or a reproducible compatibility test against that build.
2. Confirmation of which exact cosmetic slots are supported. Current evidence points to hats, visors and nameplates in several projects; it does not confirm the full-body NWA outfits or custom visual effects.
3. Confirmation from the selected loader's source and examples of texture/atlas format, dimensions, alpha handling, pivots, naming and asset registration rules.
4. A clean launch test and in-game visual test on the target build.
5. Confirmation that the mod remains cosmetic-only and does not reveal player roles.

## Project decision

- Keep the nine NWA SVG files as editable concept artwork.
- Keep all four outfits available to every role.
- Keep all five effects cosmetic, non-graphic and role-neutral.
- Do not generate guessed sprite atlases or claim that SVG files can be dropped into the game.
- Do not treat another project's image dimensions as NWA's export specification.
- Do not bundle or redistribute Among Us game files.
- Revisit this document when a framework publishes exact-build support or when a reproducible target-build test becomes available.

## Policy reminder

Innersloth's mod policy says mods are not officially supported, game updates may break them, and released mods must include the required disclaimer and in-game mod stamp. Local-appearance-only changes are excluded from the policy's stated official-server registration requirement; this does not remove the disclaimer or stamp requirements. This project must remain clearly unofficial and must not include the base game.

## Research references

- SteamDB — Among Us Build 26576233: https://steamdb.info/patchnotes/26576233/
- SteamDB — Windows content depot 945361 and manifest for Build 26576233: https://steamdb.info/depot/945361/
- Among Us modding wiki — IL2CPP and interop terminology: https://aumodding.dev/guides/developer/first-mod/00-important-terms/
- BepInExPack AmongUs: https://thunderstore.io/c/among-us/p/BepInEx/BepInExPack_AmongUs/
- Specimen framework: https://github.com/EnoPM/Specimen
- AllTheRoles (19.0.0 release/cosmetic categories): https://github.com/Zeo666/AllTheRoles
- CorsacCosmetics fork (supported categories and asset notes): https://github.com/quark365/CorsacCosmetics
- NWA assessment of Corsac's fit: [CORSAC-PIPELINE-ASSESSMENT.md](CORSAC-PIPELINE-ASSESSMENT.md)
- FungleAPI source review: [FUNGLEAPI-PIPELINE-ASSESSMENT.md](FUNGLEAPI-PIPELINE-ASSESSMENT.md) (source repository: https://github.com/OBit508/FungleAPI)
- Hydra releases: https://github.com/MrDiamond64/Hydra/releases
- Hydra v2.1.0 announcement: https://github.com/MrDiamond64/Hydra/discussions/228
- Innersloth Mod Policy: https://www.innersloth.com/among-us-mod-policy/
