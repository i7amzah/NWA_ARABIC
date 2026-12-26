# Steam package-only CI probe

This isolated project checks whether the pinned Steam GameLibs and IL2CPP MSBuild package set can be restored and compiled in GitHub Actions without a local Among Us installation.

It intentionally does not guess game namespaces or member names. A passing result proves only package restore and the empty compile probe; it does not prove that `SkinViewData` fields match Build ID `26576233`, nor does it prove runtime compatibility.

The workflow does not upload generated interop assemblies or game files.
