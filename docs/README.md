# Unholy Razon Documentation Index

Technical references, modder API specifications, server host guides, and core architecture contracts for **Unholy Razon**.

---

## 1. Modder APIs & Extension Points

Unholy Razon provides extensible ACS APIs via [`src/acs_source/_includes/mod_api/uhadd.acs`](../src/acs_source/_includes/mod_api/uhadd.acs) and DECORATE extension slots so addons can add content without editing core mod files.

| Document | Description |
|---|---|
| [**Boss API**](boss-api.md) | Define custom boss classes (`DefineBoss`), player-count HP scaling, rage alerts, morph setup scripts, and custom music. |
| [**Survivor & Class API**](survivor-api.md) | Register custom survivor classes (`DefineSurvivor`), KEYCONF setup, automatic weapon stripping (`DefineSurvivorWep`), multi-weapon registration, and shiny variants. |
| [**Bonus Event API**](bonus-event-api.md) | Define custom gamemode rounds (`DefineBonusEvent`), FFA/One-vs-All flags, round lifecycle callbacks (`start`/`rebuild`/`end`), and EX progression. |
| [**Boss Combo API**](boss-combo-api.md) | Configure multi-boss lineups (`DefineBossCombo`), cooperative rosters, boss versus duels, and Shadow mode sequences. |
| [**LMS Event API**](lms-event-api.md) | Register last-survivor reward events (`DefineLMSEvent`), item drops, and Bad LMS penalties. |
| [**Demoneye & Eye Morph Pool API**](demoneye-api.md) | Register custom Demoneyes (`DefineDemoneye`) and configure weighted transformation pools (`DefineEyeMorphPool`) for Money Bait and Money Bombs. |
| [**Boss Stage Portraits**](boss-phase-portraits.md) | Register dynamic multi-phase mugshots and HUD icons based on inventory triggers (`DefineTeamPhasePresentation`). |
| [**Damage Protection Slots**](damage-protection-slots.md) | Add damage factors to Boss, Demoneye and item protection powers. |
| [**Coop Enemy Extension Slots**](generic-robot-slots.md) | `GenericRobotSlot1..50` DECORATE inheritance chain for extending coop enemies. |
| [**Shootable Actor Extension Slots**](shootable-actor-slots.md) | `UH_ShootableActor1..50` DECORATE inheritance chain for destructible walls, mines, and shootable objects. |
| [**Bubble Status Integration**](bubble-status.md) | Reusable Bubble status (`UH_Bubble` / `LightBeam` opt-in, `UH_BubbleImmune_F` eligibility, and `rz_debug_Bubble*` probes). |

---

## 2. Server Administration & Host Guides

Guides and CVAR references for dedicated server operators and host setups.

| Document | Description |
|---|---|
| [**Server Gameplay CVARs**](server-gameplay-cvars.md) | Round thresholds, copy-weapon counts, NegaMan daily ammo, SinfulBusterExpert unlocks, bonus stage death effects, Zangief pull, and Clownpiece timing. |
| [**Boss Selection Settings**](boss-selection-settings.md) | Host commands (`uh_boss_set`, `uh_boss_show`, `uh_boss_export`), per-boss rule overrides (`uh_sv_bossrules`), selection strategies, and tier probabilities. |
| [**Boss Win-Rate Statistics**](boss-stats.md) | Debug counters (`uh_bossstats`), counting rules, session scope, and host-only reset. |
| [**Bonus Event Settings**](bonus-event-settings.md) | Host commands (`uh_event_set`, `uh_event_show`, `uh_event_export`), per-event rules (`uh_sv_eventrules`), player thresholds, and EX counters. |
| [**Daily Friendly Fire**](daily-friendly-fire.md) | `uh_sv_teamdamage`, daily Qwant/NegaMan/Decoy/Survivor friendly-fire pools, generator checks, and addon Survivor opt-in API. |
| [**Round Settlement**](round-settlement.md) | Server option `uh_sv_resumeonrevive`, cancellable exit windows, and mid-settlement revival rules. |
| [**MegaMan Daily Weapons**](megaman-daily-weapons.md) | Server CVARs for MegaMan M2 weapon pool size and daily weapon synchronization. |
| [**AFK Penalties**](afk-penalties.md) | Server AFK detection rules, punishment items (Fire, GUHU, Money Bait, Money Bomb), and delay thresholds. |
| [**TLMS-Style Display**](tlms-display.md) | Bottom ally/enemy counters, ALLY overhead icons, and client switches (`uh_cl_TlmsCounters`, `uh_cl_TlmsAllyIcons`). |
| [**Unholy Pickup Automap**](automap-items.md) | Pickup automap icons (`uh_cl_automap_items`, `uh_sv_automap_items`), `gen_item_automap.py`, and addon marker hooks. |

---

## 3. Mechanics & Gameplay References

- Community proposals & backlog tracker: [Unholy Razon 企划与任务看板](https://docs.qq.com/smartsheet/DY0VLQkZxeG5RSm9C) (`cEKBFqxnQJoB`, managed via `tools/tracker.py` and `tools/smartsheet.schema.json`).
- Internal task terminology: [**Class Aliases / 机体别名表**](class-aliases.md) maps community nicknames to canonical actors and source paths.

| Document | Description |
|---|---|
| [**Class Specific Mechanics**](class-mechanics.md) | Combat mechanics and controls for Zangief charge pull, Star Force Mega Man Battle Cards, Eden Isaac artifacts, and Clownpiece adaptive phase timing. |
| [**Void Walker Elemental Orbs & Phase 2**](voidwalker-orbs.md) | Destructible orb hitboxes, HUD health monitoring, Phase 2 spell controls, and focused regression tests. |
| [**Bonus Boss Choice**](bonus-boss-choice.md) | Rules and timing for winner boss selection during bonus events. |

---

## 4. Internal Architecture & Contracts

Evergreen internal architecture invariants and data contracts for core Unholy subsystems.

| Document | Description |
|---|---|
| [**Round Lifecycle & ACS Registries**](architecture/round-and-registries.md) | Library layout, round/display ownership (`unholy`/`uh_bosses`/`uhmusrt`/`uhteamrt`), `uh_acsutils`, `deathtips`, and all import-only registries (`uhdt`..`uhcombodb`). |
| [**Class Presentation & Team Sync**](architecture/team-presentation-and-sync.md) | `uhtipdb` presentation table, per-client `NamedExecuteClientScript` protocol, forbidden network payloads, and dual-stream weapon/ammo sync. |
| [**v6c Core Shadows & Overrides**](architecture/v6c-overrides.md) | Shadowed MM8BDM v6c libraries (`CORE8BDT`, `UITEAMIT`, `MUGSHOTS`, `UICOMMON` stub exclusion, `PROJTRAN`, `JUMPSKIN`, `WEPACS`, `UIXTEAM`). |
| [**Custom HUD Bars**](custom-bars.md) | Data-driven HUD bar compiler (`tools/bars.toml` + `tools/_gen_barpos.py`), multi-bank positions, SBARINFO generation, and unified clearing. |
| [**UHDT Identity CRUD Contract**](modding/uhdt-identity-crud-contract.md) | Internal lifecycle, tombstone rules, and IPC contracts for UHDT identity tables. |
| [**Music Row Contract**](modding/uhdt-music-row-contract.md) | Internal lifecycle, capacity, and pick logic for shared boss and event music tables. |
| [**Agent Relay**](agent-relay.md) | Cross-harness handoff protocol: `tools/relay.py` state machine, staleness rules, and gate layers. |

---

## 5. Working Addon Examples

Minimal, functional PK3 addon templates under [`examples/`](../examples/):

- [`examples/defineboss_addon/`](../examples/defineboss_addon/) — Custom boss registration with morph setup and music.
- [`examples/definesurvivor_addon/`](../examples/definesurvivor_addon/) — Custom survivor class with teammate bar presentation.
- [`examples/eyemorph_addon/`](../examples/eyemorph_addon/) — Custom Demoneye and private weighted eye-morph pool.
- [`examples/lms_penalty_addon/`](../examples/lms_penalty_addon/) — Custom last-survivor LMS event with Bad LMS penalties.
- [`examples/teampresentation_addon/`](../examples/teampresentation_addon/) — Dedicated teammate bar, UIX, and scoreboard presentation row.
- [`examples/deathtips_addon/`](../examples/deathtips_addon/) — Client-side death tip registry.
- [`examples/shinywep_addon/`](../examples/shinywep_addon/) — Shiny move-weapon override registration.
- [`examples/bonus_event_settings/`](../examples/bonus_event_settings/) — Host configuration export and import sample.
