# TextMeshPro Evidence Review for Build 26576233

**Review date:** 26 December 2026  
**Target:** Steam App ID 945360 / Build ID 26576233  
**Status:** Public-source evidence only; exact-build component inventory is not available.

## Question

Can we justify prototyping an Arabic RTL adapter around TextMeshPro (TMP)?

## Evidence found

| Source | Public evidence | What it supports | What it does not prove |
|---|---|---|---|
| BitCrackers / AmongUsMenu generated IL2CPP function declarations | References to `TMPro.TMP_Text::get_text()`, `TMPro.TMP_Text::set_text(System.String)`, `TMP_Text::set_alignment`, and TextMeshPro methods in the `Unity.TextMeshPro` assembly. | A public Among Us-related project has worked with TMP text APIs in its generated function declarations. | That every target-build screen uses TMP, or that the declarations correspond exactly to Build 26576233. |
| g0aty / SickoMenu generated IL2CPP function declarations | Also lists TMP_Text getter/setter and alignment methods. | Independent corroboration that TMP APIs appear in Among Us modding code. | Exact target-build version, actual component coverage, or runtime compatibility for this project. |
| Unity TextMeshPro user guide | Describes TMP text components for 3D and UI canvas text. | Explains the distinction between TMP text components and their use cases. | Which component Among Us uses on any particular screen. |
| Among Us Modding Wiki | Explains Among Us IL2CPP builds and the interop layer required for C# mods. | Confirms why managed-looking API references need IL2CPP/interop context. | The exact API surface of Build 26576233. |

## Assessment

**TextMeshPro is now a credible investigation candidate, but not a verified target dependency.**

The generated declarations are useful evidence that TMP APIs are present in the wider Among Us modding ecosystem. They are not a substitute for inspecting the exact target build's assemblies or enumerating the components on actual game screens.

Do not add RTLTMPro, Unity assemblies, Harmony patches, or guessed method hooks based on these references alone.

## Required next checks

1. Obtain trustworthy type/assembly inventory for the exact Build 26576233.
2. Confirm whether the target build contains the `Unity.TextMeshPro` assembly and identify its version/metadata.
3. Identify whether menu, lobby, meeting, results, and input controls use `TMP_Text`, `TextMeshPro`, `TextMeshProUGUI`, legacy `TextMesh`, or Unity UI `Text`.
4. Identify safe text-assignment call sites and verify that patching one label does not process the same string repeatedly.
5. Only then build an isolated RTLTMPro compatibility prototype and test mixed-direction, multiline, rich-text, placeholders, and input controls.

## Project decision

Keep the existing dependency-free adapter contract. It can accept a future verified TMP-based implementation, but remains intentionally disconnected from the game. No RTL engine is bundled and no target-build compatibility claim is made.

## References

- AmongUsMenu generated declarations: https://github.com/BitCrackers/AmongUsMenu/blob/main/appdata/il2cpp-functions.h
- SickoMenu generated declarations: https://github.com/g0aty/SickoMenu/blob/main/appdata/il2cpp-functions.h
- Unity TextMeshPro user guide: https://github.com/needle-mirror/com.unity.textmeshpro/blob/master/Documentation~/TextMeshPro.md
- Among Us Modding Wiki, important terminology: https://aumodding.dev/guides/developer/first-mod/00-important-terms/
