# Target UI Component Matrix

## Purpose

This matrix defines what must be inspected before NWA Arabic connects its Arabic strings to Among Us UI components. It is a verification plan, not a claim that a particular screen in Steam Build 26576233 uses a particular text component.

Target recorded by this project: Steam App ID 945360, Build ID 26576233. Exact-build component inspection remains pending.

## Evidence levels

- **Public API evidence:** public Among Us modding projects expose or use a text API. This proves the API exists in at least that project's environment, not that every game screen uses it.
- **Candidate only:** a component type worth checking when inspecting the target build.
- **Unverified:** no exact-build evidence has been recorded for this surface.

## Surface inspection matrix

| UI surface | Text to inspect | Candidate component families | Current status | Acceptance check |
|---|---|---|---|---|
| Main menu | Buttons, labels, notices, settings entry | TMPro.TMP_Text, TextMeshPro, UnityEngine.UI.Text | Unverified for target build | Capture component type and owning object for each visible label |
| Online / local menu | Navigation labels, mode descriptions | Same candidates | Unverified for target build | Confirm Arabic rendering and button hit areas |
| Lobby | Player names, room details, settings labels | Same candidates | Unverified for target build | Confirm mixed Arabic/Latin text and live refresh |
| Match HUD | Task text, timers, status labels | Same candidates | Unverified for target build | Confirm no clipping at supported resolutions |
| Meeting | Discussion labels, voting UI, player labels | Same candidates | Unverified for target build | Confirm RTL layout does not reverse player order or controls |
| Chat | Messages, input placeholder, system notices | Same candidates | Unverified for target build | Confirm message order, Latin usernames, punctuation, and input caret |
| Settings | Categories, toggles, descriptions | Same candidates | Unverified for target build | Confirm labels remain attached to correct controls |
| Results / end screen | Summary labels, buttons, player names | Same candidates | Unverified for target build | Confirm long Arabic labels fit and buttons remain usable |

## What is currently supported by public evidence

Public Among Us-related code exposes TMP APIs such as text getters/setters and alignment. This supports keeping TMP in the candidate list, but does not establish component coverage for the target build or any specific screen.

- Docs/TMP-TEXT-EVIDENCE.md records the current evidence and its limits.
- Docs/BUILD-26576233-RESEARCH.md records the target-build research boundary.
- The public IL2CPP modding documentation explains the game's IL2CPP modding context; it does not replace exact-build inspection.

## Required evidence before implementation

For every surface above, record:

1. Exact game version/build inspected.
2. Scene and owning GameObject path.
3. Actual component type (not an assumed type).
4. Whether the text is static, refreshed dynamically, or user-entered.
5. Whether the component is used by all players or only local UI.
6. Screenshot or reproducible observation for Arabic, mixed Arabic/Latin, punctuation, and long text.
7. A fallback behavior if the RTL adapter is unavailable or throws an exception.

Do not populate Localization/mappings/semantic-to-game-strings.json with guessed IDs. Do not replace source strings globally until their call sites and UI impact are understood.

## Integration gate

The localization hook may be connected only after the target build's component types and screen coverage are verified. The adapter must preserve original source text for non-Arabic locales and safely fall back to the original text when no RTL processor is available.

## Compatibility and policy notes

Game updates can break mods; compatibility must be rechecked against the exact build being targeted. The public project must include the required non-affiliation disclaimer and mod stamp, and must not distribute the base game files. See the official Among Us Mod Policy: https://www.innersloth.com/among-us-mod-policy/.
