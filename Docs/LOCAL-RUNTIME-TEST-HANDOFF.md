# NWA Arabic — Local Runtime Test Handoff

**Purpose:** prepare the user's Windows/Steam Among Us installation for a controlled test once a target-compatible NWA plugin build exists.

**Current status:** preparation only. There is not yet an installable NWA plugin. The FungleAPI source-contract and package probes are compile-only; neither launches the game or proves runtime compatibility. Do not install the current templates: they are intentionally blocked and contain placeholder asset settings.

## A. Before a test build is issued

- [ ] Confirm the local Steam Among Us installation is on the public branch.
- [ ] Run the repository's read-only PowerShell check from the repository root: `powershell -ExecutionPolicy Bypass -File .\\Tools\\inspect_local_steam_build.ps1`. It checks Steam App ID `945360`, reports the installed Build ID, and verifies the presence of the install folder, IL2CPP metadata, and `GameAssembly.dll`. It does not modify or upload game files.
- [ ] Confirm the output reports `BuildIdMatch=TRUE` for target Build ID `26576233`. If it reports a different ID or exits with an error, stop here; do not install a test plugin.
- [ ] Share only these output lines: `InstalledBuildId`, `BuildIdMatch`, `InstallDirectoryExists`, `GlobalMetadataPresent`, and `GameAssemblyPresent`. Do not share the full Steam manifest or account details.
- [ ] Record the exact FungleAPI release/source artifact and its SHA-256. Do not mix the GitHub release tag, NuGet package version, and source commit.
- [ ] Resolve the framework package/source provenance and license review before packaging.
- [ ] Produce a plugin build against the verified game/framework references.
- [ ] Verify every embedded cosmetic resource exists and can be decoded before issuing the test package.
- [ ] Include a clean uninstall/restore path and a file list in the test package.

## B. Controlled first-launch test

Only follow this section after a separate test package has been issued with its exact dependencies and install/restore instructions.

- [ ] Close the game and back up only the files the package instructions identify as being changed.
- [ ] Install the test package exactly as documented; do not add unrelated mods during the first test.
- [ ] Launch Among Us and confirm the main menu appears without a crash.
- [ ] Confirm the NWA plugin reports successful load in the log.
- [ ] Open the cosmetics interface and check that each registered NWA outfit appears once.
- [ ] Preview each outfit and check for missing textures, incorrect scale, clipping, transparency issues, or a broken preview.
- [ ] Equip an outfit and check its appearance in a local lobby.
- [ ] Repeat with each outfit. All outfits must remain visually identical regardless of player role.
- [ ] Exit normally and relaunch once to check that registration remains stable.

## C. Multiplayer visibility test

Run only after the single-client checks pass.

- [ ] Use a second test client with the same documented mod/framework build.
- [ ] Confirm both clients see the same selected NWA outfit on the player.
- [ ] Change the selected outfit and confirm the other client receives the expected cosmetic state.
- [ ] Check that no outfit or cosmetic state changes based on player role.
- [ ] Record any missing cosmetic, mismatch, disconnect, or error from both clients' logs.

## D. Evidence to return

Send only:
- Installed Among Us version and Build ID.
- Exact test-package version/commit shown in its README.
- Whether the main menu loaded.
- Which outfit previews passed or failed.
- Whether the second client saw the same outfit.
- The relevant error lines from the log, with usernames, tokens, machine paths, and other private information removed.

A short screen recording or screenshots of the cosmetics preview and lobby are useful. Do not upload the full game directory or proprietary game files.

## E. Stop conditions and scope

Stop the test and restore the backed-up files if the game fails to launch, the plugin repeatedly errors, or the cosmetics interface becomes unstable. Do not continue testing on a live/public lobby.

This test is limited to role-neutral cosmetic registration, rendering, and multiplayer visibility. It must not change gameplay, player roles, kill behavior, cooldowns, or reveal a player's role. The four SVG/audio effect previews are not runtime effects; they remain separate until a documented, compatible cosmetic-effect API is established.
