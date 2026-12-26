# Release and Policy Compliance Checklist

Status: preparation checklist only. This repository is not a release-ready mod.

## Required project identity

- [x] The repository describes NWA Arabic as an independent community project.
- [x] The required non-affiliation disclaimer is present in the README.
- [x] The repository does not include the Among Us base-game files.
- [ ] Before publishing a functioning mod, display the mod stamp required by the current Innersloth policy during gameplay.
- [ ] Re-check the policy and technical guidance on the actual release date.

## Exact disclaimer

Keep this wording on the public project page and any release page that uses Among Us intellectual property:

> This mod is not affiliated with Among Us or Innersloth LLC, and the content contained therein is not endorsed or otherwise sponsored by Innersloth LLC. Portions of the materials contained herein are property of Innersloth LLC. © Innersloth LLC.

Do not describe NWA Arabic as official, endorsed, licensed, or supported by Innersloth.

## Mod stamp integration gate

The current Innersloth mod policy describes the required in-game mod stamp and the supported `ModManager.Instance.ShowModStamp()` entry point. Add and verify this only after the exact target game build and framework entry point are confirmed. Do not add a speculative patch or assume that a sample from another game build will work.

## Distribution checks

- [x] Do not package or redistribute Among Us executable files, managed assemblies, game assets, or a copied game installation.
- [ ] Package only original NWA-authored assets and the mod's own code.
- [ ] Record exact game build, framework tag/commit, and dependency versions for each release.
- [ ] Run the full CI workflow and inspect its logs.
- [ ] Verify the mod stamp appears in the required gameplay contexts.
- [ ] Verify the project does not change gameplay or reveal player roles.
- [ ] Verify the four outfits remain cosmetic-only and role-neutral.
- [ ] Publish the disclaimer alongside every public release.

## Official references

- Innersloth Mod Policy: https://www.innersloth.com/among-us-mod-policy/
- Innersloth technical modding information: https://github.com/InnerSloth-LLC/AmongUsModdingInformation

The official policy notes that mods are not officially supported from within Among Us and that game updates can break them. Treat every game update as a new compatibility review rather than carrying forward an old compatibility claim.

## Current release status

- Game target: Steam App ID `945360`, Build ID `26576233`.
- Framework: FungleAPI; exact target-build compatibility remains unverified.
- Runtime PNG exports: none approved.
- Installable package: not available.
