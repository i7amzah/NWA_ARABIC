# StringNames Mapping Review Queue

**Target:** Steam App ID 945360 / Build ID 26576233  
**Generated from:** `Localization/mappings/semantic-to-game-strings.json`  
**Purpose:** Track what evidence is still needed before adding more entries to the LanguageAdder translation export.

## Current counts

- 26 entries marked `verified` (identifier presence and semantic pairing reviewed; exact English dump/call-site evidence still required).
- 35 entries marked `candidate`.
- 25 entries marked `unverified`.
- Total semantic source keys: 86.

**Important status limitation:** In this queue, `verified` is a provisional mapping-review label: the identifier exists in the inspected target-package enum inventory and its semantic pairing was reviewed. It is not end-to-end verification. The exact English source value, UI call sites, runtime coverage, and compatibility with the exact installed Steam depot remain unproven until checked against a target-build LanguageAdder dump and UI evidence. The export generator currently accepts `verified` records, so do not treat the generated 26-entry partial file as release-ready or proof of correct in-game labels. Candidate entries must not be exported.

## Candidate mappings — evidence still required

For every row below, confirm the exact English value produced by the target build and inspect the UI call site(s) that use the identifier. Only then may the mapping be promoted.

| NWA semantic ID | Candidate StringNames identifier |
|---|---|
| `menu.play` | `PlayLabel` |
| `menu.online` | `OnlineButton` |
| `menu.local` | `LocalButton` |
| `menu.how_to_play` | `HowToPlayButton` |
| `menu.settings` | `SettingsLabel` |
| `menu.account` | `AccountLabel` |
| `menu.credits` | `CreditsLabel` |
| `common.confirm` | `Confirm` |
| `common.cancel` | `Cancel` |
| `common.back` | `BackButton` |
| `common.close` | `Close` |
| `common.continue` | `Continue` |
| `common.loading` | `Loading` |
| `lobby.private` | `PrivateHeader` |
| `lobby.public` | `PublicHeader` |
| `lobby.code` | `RoomCodeLabel` |
| `lobby.enter_code` | `EnterCode` |
| `lobby.waiting` | `WaitingForPlayers` |
| `lobby.start` | `StartLabel` |
| `lobby.host` | `HostNounLabel` |
| `settings.vsync` | `SettingsVSync` |
| `customize.nameplate` | `NamePlate` |
| `customize.equip` | `EquipLabel` |
| `meeting.title` | `EmergencyMeeting` |
| `meeting.report` | `ReportButton` |
| `meeting.discuss` | `DiscussLabel` |
| `meeting.skip` | `SkipVoteLabel` |
| `game.tasks` | `Tasks` |
| `game.sabotage` | `SabotageLabel` |
| `game.ghost` | `Ghost` |
| `result.victory` | `Victory` |
| `result.defeat` | `Defeat` |
| `error.connection` | `NetworkError` |
| `error.room_full` | `ErrorFullGame` |
| `error.try_again` | `TryAgain` |

## Unverified semantic IDs — no identifier assigned

Do not infer identifiers from nearby enum names. Find the actual source string and call site first, then add a mapping with evidence.

| NWA semantic ID | StringNames identifier |
|---|---|
| `menu.customize` | — |
| `common.save` | — |
| `common.search` | — |
| `common.random` | — |
| `lobby.map` | — |
| `lobby.max_players` | — |
| `lobby.impostors` | — |
| `lobby.chat_type` | — |
| `settings.accessibility` | — |
| `settings.volume` | — |
| `meeting.vote` | — |
| `meeting.voting_ends` | — |
| `meeting.no_votes` | — |
| `meeting.tied` | — |
| `meeting.ejected` | — |
| `game.completed` | — |
| `game.remaining` | — |
| `game.emergency_button` | — |
| `game.fix_sabotage` | — |
| `game.alive` | — |
| `game.dead` | — |
| `result.crew_win` | — |
| `result.impostor_win` | — |
| `error.disconnected` | — |
| `error.invalid_code` | — |

## Evidence required to promote a mapping

1. Target-build provenance for the source used to inspect the identifier.
2. Exact English string value for the identifier, not just a plausible enum name.
3. UI call-site or component evidence showing where the string is displayed.
4. Confirmation that the semantic Arabic entry matches the displayed meaning and placeholder behavior.
5. Duplicate-identifier and catalog validation passing.

## Export gate

The LanguageAdder partial export remains limited to the 26 entries currently marked `verified`. Do not add candidate or unverified entries until the evidence above is recorded. Static validation and enum membership do not prove in-game rendering or Arabic RTL support.
