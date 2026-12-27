# Steam package-only CI probe

This isolated project checks whether the pinned Steam GameLibs and IL2CPP MSBuild package set can be restored and compiled in GitHub Actions without a local Among Us installation.

The metadata inspector reads type/member metadata from the restored interop assemblies. Compile-only contract files additionally compile getters and setters against selected `SkinViewData`, `SkinData`, `HatViewData`, and `HatData` members. They are never invoked and do not load the game or register cosmetics.

The successful run [52036803845](https://github.com/i7amzah/NWA_ARABIC/actions/runs/52036803845) confirms that the checked hat members compile against `AmongUs.GameLibs.Steam` version `2026.9.29`. This is not proof that the package corresponds exactly to Steam Build ID `26576233`, and it does not prove runtime compatibility, sprite dimensions, pivots, offsets, PPU, or correct in-game rendering.

The workflow does not upload generated interop assemblies or game files.
