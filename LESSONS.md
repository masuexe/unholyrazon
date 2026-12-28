<!-- reviewed-through: 0c0e3b79 (2026-12-19) -->
# Lessons from merged work

Read this file before changing code. It records what recent work in Unholy Razon got wrong, what had to be fixed a second time, and what slipped past verification.

## How this file works

- **Format**: Each entry states a **rule in bold**, why the defect happened, concrete commit or investigation evidence, and a `Seen N× (YYYY-MM-DD, ...)` counter tracking how many separate days the pattern appeared.
- **When to add an entry**: Whenever a commit fixes a regression from recent work, requires a follow-up fix on a sibling actor/script, or reveals a verification gap.
- **3-day promotion rule**: A lesson seen on **3 or more separate days** (or any rule that can be deterministically enforced right away) is promoted into a static/runtime check in [`tools/gate.py`](tools/gate.py) (paired with a mutation case in [`tools/mutation_test.py`](tools/mutation_test.py)) and/or the relevant doc under `docs/architecture/` (or [AGENTS.md](AGENTS.md) if brief and global), then moved to [Promoted to AGENTS.md and tools/gate.py](#promoted-to-agentsmd-and-toolsgatepy).

---

## Network, online replication, and Dedicated Server authority

**Recheck slot-based rewards at level initialization after intermission.**
- In `9b6f90ad`, a disconnect immediately after an LMS win cleared the pending prize. Disconnecting during the scoreboard left the deferred `DISCONNECT` script behind on the old map. A new client in the same slot received the prize. Test both timings and check the carried roster at `GAMEEVENT_LEVEL_INIT` before new connections can take vacant slots.
- Seen 1× (2026-12-27).

**Allow independent players to start a yielding NET action.**
- The Open All Boxes binding used plain `pukename`. Zandronum locks a running script by number across all players, so an overlapping request was dropped. Use `always` with a per-player guard. ACS item use also bypasses total freeze, so check Unholy game over during special endings before every use.
- Seen 1× (2026-12-26).

**Keep viewer-only settings local when the server has no consumer.**
- A v6c remote client changing the old Round Music user setting and the display style in quick succession was kicked for a user info change flood. Both music selectors can use archived local CVars. Check migration from the old preference and rapid changes on a connected client.
- Seen 1× (2026-12-26).

**Test broadcast and targeted delivery separately before attributing a stale cache to the engine.**
- A dedicated Zandronum 3.3-alpha server with two remote clients delivered three integers to both clients through `ACS_NamedExecuteAlways`. Only the selected client received the four integers sent through `NamedExecuteClientScript`. Keep the targeted team-info protocol and test late joins and clears separately.
- Seen 1× (2026-12-13).

**Unmorph and death cleanup must release flight, speed, and HUD state before clearing the identity token that gates the cleanup.**
- `3e9e1514` (2026-11-13) restored `MosquitoDemoneye` pit-stamina flight and unmorph cleanup, but `c1943331` (later on 2026-11-13) had to fix death-time flight release: `IsAnEye` (a non-persistent `Powerup`) was stripped by the engine on death before `UH_BossHoverRelease` ran, leaving `MosquitoDemoneye_HoverActive_F` and `PlayerPropertyFlight` active on the dead body.
- Earlier morph/extra-life transitions hit the same ordering trap (`043a0b68` and `5aa7fb90` on 2026-10-19; guarded for survivors by `check_survivor_morph_cleanup.py` and `check_extra_life_transition.py`).
- Always verify both voluntary/timeout unmorph and lethal damage while the morphed ability is active.
- Seen 2× (2026-10-19, 2026-11-13).

**Keep `DTADD_HF_PROJ` / `DTADD_SFT_PROJ` spawn hooks O(1) per projectile, and pair `dumptrafficmeasure` with wire-level UDP capture when profiling stalls.**
- `uh_DailyFFStamp` -> `uh_DailyFFPointerOrigin` ran on every `+USESPAWNEVENTSCRIPT` projectile and performed `FindSurvivorByActor` (`O(128)` over `uh_survdefs`) twice per Boss/Demoneye projectile without an early exit for `id < 0`, burning `26M–47.3M` server ACS instructions in a single boss ultimate cast until per-player caching was added (2026-11-19 network stall investigation).
- Additionally, Zandronum's `dumptrafficmeasure` (`NETTRAFFIC_AddActorTraffic` in `p_mobj.cpp`) only accounts bytes for actors that reach the end of `AActor::Tick()`: actors executing `stop` in the same tic (such as `SuperMegaEndlessBeamDamager` and `HellTatoruShockwavesBoss`) report `0 B` in `dumptrafficmeasure` even while saturating reliable client packets on the wire.
- Seen 1× (2026-11-19).

**Never rely on global MM8BDM `replaces` or stock gamemode CVARs when a behavior belongs only to an Unholy class or Unholy LMS.**
- `b9135bae` (2026-10-30) had to decouple Mega Man copywep projectiles from global MM8BDM actor replacements so base weapons and other classes were not altered.
- `18c60d2d` (2026-11-16) had to introduce a dedicated `uh_sv_teamdamage` scalar because stock `teamdamage` in standard LMS did not match Unholy's logical survivor/boss team friendly-fire rules.
- Seen 2× (2026-10-30, 2026-11-16).

---

## Verification and benchmarks

**Test optional diagnostics with the host setting both off and on.**
- All v6c launch profiles enabled deprecation warnings. At `22119fd1`, the same three legacy calls still printed three warnings with the setting off. The no-argument named call also printed a string index in place of its name.
- Check server and client output, the script name and the forwarded result. Invalid arguments should remain visible independently of deprecation warnings.
- Seen 1× (2026-12-19).

**Confirm each bot spawn and verify the starting roster on both maps.**
- At `8f0005b2`, the 64-slot probe passed with a highest slot of 56 after a reload. The dedicated console merged consecutive commands into `addbot addbot` and rejected them. Under load, separate reads of the live side totals also raced combat deaths.
- Wait for the reconnect snapshot and each spawn acknowledgement. Read the highest slot, starting survivors, assigned bosses and game state in one console request. Require all requested bot slots on both maps.
- In the combo 207 probe, four bots entered before LMS collected the living roster. Calling `ub_SelectBossAndEvent` at that point made `ub_MorphSelectedBosses` run away. Set the forced combo before countdown and let the round controller select it after roster collection.
- Seen 2× (2026-12-13, 2026-12-20).

**Scan all allocated slots when an addon can remove a definition.**
- At `fd584757`, removing item -1 left item -2 intact during an inventory-clearing Bad LMS event. The scan terminated at the first missing id. The registry test exercises the actual penalty function with a removed item followed by a disabled but still defined one.
- Seen 1× (2026-12-13).

**Keep synchronous ACS diagnostics bounded and read-only.**
- At `0bb08c26`, a v6c dedicated server running `rz_debug_BonusEventDBCheck` terminated the script as runaway during 400 pairs of weighted draws. A synchronous caller then hit a bad script definition, disconnected the client and reset the map.
- Visit the built-in rows once. Test RNG boundaries and destructive registration scenarios offline. Exercise the synchronous handler with a connected client because an empty dedicated server skips the map ticker.
- Seen 1× (2026-12-13).

**When moving ACS state, update the instructions for finding, compiling and inspecting its owner.**
- After `059d9cbf` moved the team cache into `uhteamrt`, the server dump comments still pointed to `unholy` and the maintainer guide still described an exhausted round-core budget. ACC reported 62 of 128 slots in use at `6a248494`.
- Check include roots, test probes, addon examples and maintainer instructions for the previous path. Use ACC output for current capacity and compare compiled objects before and after comment-only edits.
- Seen 1× (2026-12-13).

**Gate thrown pickup eligibility on ground contact when the throw must land first.**
- Mega Man's Reload could return items to the thrower during a forward run, especially against a wall. The collision grace expired independently of landing, and the stock pickup checker could release the collision flag.
- Reproduce with live Reload input and sustained movement. Check that a drop remains visible on the floor before pickup becomes possible, then verify pickup and expiry.
- Seen 1× (2026-11-18).

**Network traffic and performance benchmarks must lock player aim, disable mouse/joystick input, and run in a deterministic arena.**
- During the 2026-11-09 network stall investigation, an initial Super Megaman beam run showed `870,866` vs `925,621` UDP bytes across two builds whose weapon definitions were byte-identical. The difference came from unlocked aim and normal-map geometry changing beam segment counts.
- Rerunning in a flat arena with `use_mouse=0`, `use_joystick=0`, `cl_capfps=1`, and per-tic zero-aim assertions produced repeatable equal-work baselines.
- Seen 1× (2026-11-09).

**When a runtime MCP probe fails inside a full-suite batch with `bridge port never opened`, rerun the probe alone and check for leftover engine processes before reporting a regression — but never wave away a failure without an isolated green run.**
- In a batch `--full` run on 2026-10-26, `mcp-network` and `mcp-team-info-sync` failed when WADs were read across a slow mount, then passed alone on the exact same tree.
- Always record in the handoff and commit body which gate layer and which isolated probes actually ran at `HEAD`.
- Seen 1× (2026-10-30).

---

## Promoted to AGENTS.md and tools/gate.py

These lessons recurred across multiple tasks and are now enforced by [AGENTS.md](AGENTS.md), [`tools/gate.py`](tools/gate.py), and [`tools/mutation_test.py`](tools/mutation_test.py):

- **Check inventory changes across normal and Shiny bodies, assists, wheels and drops.** Reload needed separate assist and copy pools (`d4c2a474`, 2026-11-15), full v6c coverage (`4ba4c16c`, 2026-11-17), and preservation through TruePower (`1ac76147`, 2026-11-23). The tank and death-drop fixes in `64dede9d` (2026-11-20) also crossed the UIX and inventory boundary. See the inventory guidance in `AGENTS.md` and the wheel tests in `check_registry_contracts.py`.
- **Every static checker must be paired with a mutation case in `tools/mutation_test.py` (`gate.py --meta`)** (`ff6a5ba6` on 2026-10-22; expanded on 2026-10-30). `tools/check_state_loops.py` originally matched only single-line `States {` headers and silently skipped 52 two-line `States` + `{` blocks (the defect class behind the Half Press Hardman zero-tic crash); `tools/check_actor_contracts.py` counted actor declarations inside unterminated `/*` comments.
- **Deliver every `CLIENTSIDE` team-info and HUD receiver per connected client via `NamedExecuteClientScript`, and never send raw ACS string indices or custom `-1` registration IDs as network identities** (`73e84762` on 2026-10-21, `de693731` on 2026-10-24, `2d9a024b` on 2026-10-20). Documented in `AGENTS.md` under *ACS* and *Class presentation*, and guarded by `tools/check_team_visibility.py`, `tools/check_team_presentation.py`, and `tools/mcp/team-presentation-test.mjs`.
- **Every DECORATE actor reference, sound alias, LANGUAGE key, TEXTURES patch, and documented addon API entry point must resolve statically** (`f85eb0ab` on 2026-10-23, `0ea5ca62` on 2026-10-28, `6b1e4b4f` on 2026-10-30). Guarded by `check_actor_contracts.py`, `check_asset_references.py`, `check_lump_integrity.py`, `check_addon_api_contract.py`, and `check_addon_examples.py` in `gate.py --fast`.
- **Every ACS `#library` name must be unique in its first 8 characters (WAD `ns_acslibrary` lump limit)** (2026-11-26). Naming the extracted music runtime `#library "uh_music"` collided with `uh_musicdefs` (`uh_musicdefs[:8] == "uh_music"`), causing Zandronum's `Wads.CheckNumForName` to shadow one library with the other and jump unresolved imported calls to offset 0 (`Unknown P-Code 5456705`, ASCII `ACS\0`). Renamed to `uhmusrt` / `uhteamrt` and guarded permanently by `tools/check_lump_integrity.py` + `tools/mutation_test.py` (`loadacs-8char-collision`).
- **Boss and Demoneye damage dealers must declare a `DamageType` covered by the friendly-fire protection tables** (`3b1ec3b3` on 2026-10-24, Tidal Tito explosions hurting Boss teammates). Guarded by `tools/check_damage_types.py`.
- **Razon 3 parity behaviors (Mercy banner colors, sequential Spread AirStrike, Eden Damocles death drop, rare Unholy Book suction) must be pinned by contract tests** (`4d92138a` on 2026-10-23, `168db904` on 2026-11-16). Guarded by `tools/check_razon3_parity_contracts.py` and `tools/mutation_test.py`.
- **Never follow a 0-tic `A_Jump*` / `A_JumpIf*` state with `wait` on a networked weapon or actor** (2026-11-19). In Zandronum online client mode, `A_Jump` and `A_JumpIf` do not jump on non-`+CLIENTSIDEONLY` actors, while `wait` sets `NextState` to the state itself and `P_SetPsprite` has no loop-limit guard—causing an immediate client freeze on `BassBuster`/`RushBikeWep`/`TrebleBoost` M2 and after `MegaReroll`/`MegaThrow`. Guarded by `tools/check_state_loops.py` and `tools/mutation_test.py` (`state-loop-zero-tic-wait`).
- **Pure-visual projectile trails, beams, and explosion FX must inherit `BasicClientSide` (or strip `+USESPAWNEVENTSCRIPT`), and damage actors keep their own `Obituary` while sweeping siblings together** (seen 3×: `1f477e60`/`a9470547`/`950ea57e` on 2026-11-13, `349abf5f` on 2026-11-17, and 2026-11-19 for `SuperMegaman`, `ShinHellbot`/`ZankokunaHellbot`, `SovietFrostBite`, and `BlueSpeciman`; documented in `AGENTS.md`).
- **Avoid server-side per-tic state mutations (`Thing_ChangeTID`, `A_ScaleVelocity`, `ThrustThingZ`, `A_ChangeFlag`, `A_FadeOut`, random `A_Jump` frame sync) on high-count projectiles when spawn parameters, deterministic `+CLIENTSIDEONLY` visual pairs, or tic waits express the same motion** (seen 3×: `d46878d6` on 2026-11-13, `349abf5f` on 2026-11-17, and 2026-11-19 on `SpecimanBlockShard`, `HellApocMeteorAttackBoss`, `HailRainSpawnerBoss`, `HellTatoruShockwavePart*`, `HailRainShotBoss`/`SovietColdShotBit`; documented in `AGENTS.md`).
