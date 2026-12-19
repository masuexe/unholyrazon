# Class Presentation, Team Sync & HUD Display Architecture

Internal network and presentation invariants for the teammate bar, scoreboard icons, TLMS counters, ALLY markers, and UIX/native team info.

## Presentation table (`uhtipdb`)

Display data for a player actor class lives in ONE place: the actor-keyed presentation table in import-only `_imports/uhtipdb.acs`, populated via `DefineTeamPresentation` (`_includes/mod_api/uhadd.acs`, mailbox CVARs in `CVARINFO.ipc`, handlers in `corescripts/api_handlers/uhaddr.acs`).

- Identity (actor, side, broadcast name) stays in `DefineSurvivor` / `DefineBoss` / `DefineDemoneye`. The presentation table adds only what those cannot express: teammate-bar short name, mugshot texture, optional differing scoreboard icon, and morph bodies without their own definition row.
- Every consumer resolves through `uhtipdb` functions (`UH_FindPlayerDefinition`, `UH_PlayerDisplayName`, `UH_PlayerPortrait`, `UH_PlayerScoreIcon`); no consumer may walk the three identity tables directly.
- Native team display and `MUGSHOTS.acs` call these directly; `UIXTEAM` calls named script `uh_GetTeamPortraitForTid`; addons call the `uhadd.acs` wrappers.
- Built-in rows are generated into `*_presentation.acs` fragments next to their definitions:
  - Regenerate: `python3 tools/gen_team_presentation.py` (`--check` to verify only)
  - Baseline check: `python3 tools/check_team_presentation.py` (pinned to `tools/fixtures/`)
  - Runtime gate: `node tools/mcp/team-presentation-test.mjs [--addon]`
  - Addon example: `examples/teampresentation_addon/`

## Per-viewer team-info protocol

In ordinary LMS, Zandronum classifies logical teammates as enemies and withholds their health. Each client computes `UHPlayerIcon` locally with `SetCustomPlayerValue`; the server never writes that column.

The server watcher `uh_ti_serverwatch` authorizes per-viewer health, armor, weapon, and ammo snapshots using `UH_Ti_ServerAreDisplayTeammates`:

- **Targeted delivery only**: Send numeric status, phase, split, policy, health, ammo, and clear updates to each eligible client with `NamedExecuteClientScript` (explicit recipient selection + 4 integer args). Keep the per-client path for all receivers (`uh_ti_sync_status`, `uh_ti_sync_phase`, `uh_ti_sync_ova`, `uh_ti_sync_policy`, `uh_ti_stat_clear`) rather than broadcasting with `ACS_NamedExecuteAlways`.
- **Weapon metadata**: Sent via `NamedSendNetworkString` (`uh_ti_weapon`: subject/token/revision/capacity prefix + actor class string) to authorized viewers only. `uh_ti_ammo` carries the matching integer token so each client resolves its own tag and native weapon-table row.

### Identity broadcast & three forbidden payloads

The team-info status broadcast carries a **`(UH_PLDEF_* kind, definition id)` pair of plain integers**, restricted to **vanilla IDs (`>= 0`)**. Never send:

1. **An ACS string index**: `NamedExecuteClientScript` copies raw ints only, and the ACS string pool is per-process and GC'd. Use `NamedSendNetworkString` with a dedicated per-client mailbox instead.
2. **A presentation table row index**: Assigned in registration order and not stable across peers.
3. **A custom `Define*(-1, ...)` ID**: Also load-order dependent across peers.

Classes without a vanilla definition sync as `UH_PLDEF_NONE`; clients retain whatever class they observed while the actor was alive, and `UH_Ti_ActorForIdentity` maps vanilla pairs back through the client's own tables.

### Authorized weapon/ammo snapshot stream

The native teammate display and UH fallback share the same authorized snapshot in `uhteamrt`. Never read a remote player's local inventory as the authoritative source:
- Read via `uh_GetTeammateWeapon` / `uh_GetTeammateAmmo`. Metadata and numeric updates may arrive in either order, so a weapon is usable only when both tokens match.
- Health/armor and ammo travel as separate 4-int messages with full positive integer values, each with its own 15-bit revision: neither stream may undo a newer clear, and a clear cannot retire a newer stream.
- Only health/armor authorizes a row. Policy/hello resets invalidate display stats while retaining metadata until the authoritative clear.
- When changing `uhtistattag` or `uhsrvwepmeta` offsets in `uhteamrt`, update both the update and reset paths.

## TLMS counters & ALLY markers

`GAMEMODE` sets `DONTPRINTPLAYERSLEFT` for `LastManStanding` because the engine would count logical teammates as enemies. TLMS counters and client-only `UH_AllyMarker` actors (`actors/player/AllyMarker.dec`, positioned with ACS `Warp`) both consult `UH_AreDisplayTeammates`, guaranteeing agreement with the teammate bar. See [TLMS-style display](../tlms-display.md) for user options.
