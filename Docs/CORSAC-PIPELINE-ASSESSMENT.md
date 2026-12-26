# CorsacCosmetics Pipeline Assessment

**Review date:** 2026-12-26  
**NWA target:** Steam App ID 945360, Build ID 26576233  
**Decision:** Research candidate only — not selected as the NWA implementation framework.

## What the inspected project documents

The public CorsacCosmetics README describes a client-side BepInEx mod that loads user-provided cosmetic images. Its documented cosmetic categories are:

- Hats
- Visors
- Nameplates
- Cosmetic bundles for grouping supported cosmetic assets and sprite variants

The README states that the current image loader accepts PNG files and static images. It gives a 270×428 player-cosmetic image size and says nameplates are scaled. The project also describes custom source and asset-reader interfaces for extending its loading pipeline.

## Fit against NWA's agreed assets

| NWA asset | Corsac documented support | Assessment |
|---|---|---|
| Black Edition outfit | No full-body outfit/skin category listed | Not supported by the documented public interface |
| Reverse Edition outfit | No full-body outfit/skin category listed | Not supported by the documented public interface |
| Shadow Edition outfit | No full-body outfit/skin category listed | Not supported by the documented public interface |
| Gray Edition outfit | No full-body outfit/skin category listed | Not supported by the documented public interface |
| Silver Flash effect | No custom effect category listed | Not supported by the documented public interface |
| Light Pulse effect | No custom effect category listed | Not supported by the documented public interface |
| Gray Smoke effect | No custom effect category listed | Not supported by the documented public interface |
| Digital Dissolve effect | No custom effect category listed | Not supported by the documented public interface |
| NWA Crown | A hat category exists, but this SVG is currently a concept emblem, not a finished hat sprite | Possible separate future hat adaptation; not an outfit/effect implementation |

## Important limitations

1. The 270×428 value belongs to Corsac's documented player-cosmetic image workflow. It is not a verified NWA full-body skin specification and must not be used to export the four outfits as if they were supported.
2. Corsac documents static PNG images. It does not document animated cosmetic effects for the five NWA effect concepts.
3. Its README says other players see custom cosmetics only when they have the same mod and the same cosmetic files installed. This is a distribution/consistency requirement, not proof of compatibility with the target build.
4. The inspected README does not establish support for Steam Build 26576233. A current-looking fork or a successful load on another game version is not enough.
5. Bundles and custom asset-reader interfaces extend the documented supported cosmetic pipeline; they do not automatically add new in-game cosmetic slots such as full-body outfits or player effects.

## NWA decision

- Do not adopt Corsac as the framework for the four full-body outfit concepts or five effects.
- Do not convert the current SVG files into 270×428 PNGs and call them game-ready.
- Keep the existing SVGs as concept artwork.
- If desired later, evaluate a separate NWA Crown hat adaptation as its own cosmetic asset, after verifying exact-build compatibility, sprite placement, metadata, licensing and multiplayer visibility.
- Continue researching a framework that explicitly supports full-body player skins and cosmetic-only effects on Build 26576233. If no such supported path can be evidenced, keep those features marked unimplemented rather than simulating support.

## References inspected

- CorsacCosmetics README: https://github.com/AtonyGit/CorsacCosmetics
- CorsacCosmetics fork README: https://github.com/quark365/CorsacCosmetics
- NWA target-build research: [BUILD-26576233-RESEARCH.md](BUILD-26576233-RESEARCH.md)
- NWA art asset handoff: [ASSET-EXPORT-HANDOFF.md](ASSET-EXPORT-HANDOFF.md)
