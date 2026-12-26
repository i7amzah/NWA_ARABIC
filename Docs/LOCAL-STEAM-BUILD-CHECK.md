# Local Steam Build Check (No Game Files Uploaded)

**Target:** Among Us Steam App ID `945360`, Build ID `26576233`

This small Windows PowerShell check identifies the installed Steam build before any target-build compatibility work is attempted.

## Run

From the repository folder, open PowerShell and run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Tools\inspect_local_steam_build.ps1
```

The script searches the Steam registry location and detected Steam library folders for `appmanifest_945360.acf`. It reports the installed Build ID and whether the expected IL2CPP metadata files exist.

## What it does not do

- It does not modify Steam, the game, or any project files.
- It does not copy, upload, or redistribute game binaries.
- It does not prove that FungleAPI loads, that the plugin compiles against the exact depot assemblies, or that skins render in-game.
- A matching Build ID is only the first evidence gate. The actual references and runtime still need separate verification.

## Return the result

Share the console lines beginning with `AppId=` through `DetectedInstallCount=`. The script deliberately omits the local installation path. If the build ID does not match, do not downgrade or change the Steam installation; report the result first.

Exit codes:
- `0`: target Build ID and expected local files found.
- `1`: Among Us was found, but its Build ID differs from the target.
- `2`: no matching Steam app manifest was found.
- `3`: target Build ID found, but one or more expected local files are missing.
