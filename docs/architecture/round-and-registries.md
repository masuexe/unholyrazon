# Round Lifecycle & ACS Registry Architecture

Internal architecture invariants for the LMS round core, shared utilities, death tips, and import-only runtime registries.

## Library layout & shared helpers

The two public UH library entry points remain in the `src/acs_source/` root:

| File | Library | Responsibilities |
|---|---|---|
| `uh_colors.acs` | `UH_COLORS` | Team color translations, dye defs, RGB translations (`systems/colors/`) |
| `uh_tools.acs` | `UH_TOOLS` | `IsBot`, `IsItOnline`, `PointerExists`, input and player-state helpers |

Other ACS libraries are grouped by responsibility under `hud/`, `classes/`, `items/`, `systems/`, `coopenemies/`, `compat/`, `debug/`, and `v6b_overrides/`. Large libraries keep their original `#library` file as an aggregator and include implementation fragments in dependency order; fragments never declare additional libraries.

- **`systems/tools/` layout**: `input.acs` holds button/WASD detection; `motion_helpers.acs` holds player velocity and angle helpers; `weather.acs` and `spawn_hooks.acs` stay separate; `rz_countinv.acs` (DECORATE-facing inventory queries) and the `rz_tools.acs` aggregator live here; Eden's C396 TID reservation stays at `classes/survivors/eden/eden_tid_reserve.acs`.
- **`_imports/uh_acsutils.acs`**: Single home for generic math/geometry helpers imported via `#import`.
  - `WrapAround(i, lo, hi)` is the single generalized angle fold — never reintroduce unit-specific `WrapAround` variants (they collided across Unholy and CBM lineages).
  - Distance family: `XYDistance` (uses `VectorLength`), `XYZDistance`, `ZDistance`, plus fixed-point `XYZDistanceFixed` / `XYHypot` / `XYHypotFixed` / `XYZHypotFixed` (keep the `XY`/`XYZ` prefix; numeric-suffix ex-CBM `fDistanceVal*` names are rejected).
  - `CeilFixedToInt` avoids reserved `Ceil`/`Floor`/`Round` names.
- **Class logic**: Survivor, boss, and demoneye logic lives under `classes/`. GemBanker's user-option bridge stays in `classes/bosses/gem_banker_hud.acs`, and shared weapon roulette stays in `classes/shared/class_weapon_roulette.acs`.

## Round and display library ownership

`unholy/unholy.acs` owns the LMS round lifecycle. Keep its single `LOADACS` entry and consult its `#include` list for fragments.

| Owner | Responsibilities |
|---|---|
| `unholy` | Round state in `uh_def`, shared helpers in `uh_funclib`, lifecycle, selection, events, boss slots, arena effects, revival, settlement, and stats. Other libraries call named scripts in `uh_access`. |
| `uh_bosses` | Boss mechanics in `classes/bosses/`, including Clownpiece spell cards, Higlur TruePower, and Sakiko's Mujica. |
| `_imports/uhmusrt.acs` | Music playback, client music sync, and result-music watchers. Imported by `unholy` and `uh_bosses`. Track registration stays in `systems/music/`. |
| `_imports/uhteamrt.acs` | Server role cache, per-viewer delivery, client snapshot, teammate bar, and HUD fragments (`scoreboard_icons.acs`, `automap_markers.acs`, `tlms_display.acs`). Imported by `unholy` and `rz_debug`. |

Key invariants:
- `uh_settlement.acs` owns ordinary result windows; `uh_postround_ff.acs` tracks team protections in `uh_postff_active`, `uh_postff_counts`, and `uh_postff_class`. Keep the six `uh_settlementstate` indices in sync with `tools/mcp/lms-round-test.mjs`.
- Keep `uhmusrt` and `uhteamrt` in `LOADACS`. Access their state through functions so importers do not allocate extra map variables (ACC caps libraries at 128 map variables — check counts in `tools/compile-acs.sh` output).
- **8-character lump uniqueness**: Every `#library` name — including import-only libraries — must be unique in its first 8 characters (WAD `ns_acslibrary` limit; enforced by `tools/check_lump_integrity.py`).
- **8BDT bridge**: Weapon display tag/ammo types come from `systems/tools/weapon_display.acs` in `UH_TOOLS`, the only UH library that may import `8BDT`. Never add that bridge to `unholy`.
- **`debug/rz_debug.acs`** includes `uh_def` and `uh_funclib` — keep those filenames stable or update its include list.

## Import-only runtime registries

Same-name import-only registry sources are listed in `tools/acs-registries.txt`. Their `.o` objects must ship in `src/acs/`, and their names stay **out of `LOADACS`**. Always access registry state through functions (including the built-in combo readiness flag).

- **`uhdt`**: Owns all Boss, Survivor, and Demoneye identity reads and writes. `uhaddr` passes cross-registry references to removal functions so `uhdt` does not import its own consumers. `UH_IdentitySlot` and `UH_IdentityId` also serve the item registry. Never send these offsets over the network.
- **`_imports/uhitemdb.acs`**: Item definitions, box drops, pending hat pickups, and coin spends. Public IDs stay signed. Inventory scans walk slots in vanilla-then-addon order (always scan all allocated slots; never stop at the first deleted slot). Each drop row selects the exact grant, amount, and sound together.
- **`_imports/uhcopydb.acs`**: Copy and Shiny move definitions; per-player equipped weapons and animations stay in `uh_copyweps`. Main and alt pools keep the first registration per actor; combined pool keeps one row per `(actor, kind)`. A `TRUE` registration returns the alt index.
- **`_imports/uhbedb.acs`**: Bonus event definitions, callbacks, EX relationships, host-adjusted getters, and edits (host overrides remain in `uhbeset`). Use `GetBonusEventRegisteredWeight` for diagnostics and `GetBonusEventWeight` for selection (they differ when a host enables a force-only event). Live round state and EX progress stay in `unholy`.
- **`_imports/uhlmsdb.acs`**: Last-survivor event definitions, edits, penalties, and drops. All four drop kinds share a single row budget. Only `UHLMS_PENALTY_USE_DEFAULT` selects the fallback for a defined event; explicit empty penalties suppress it. Recipient selection stays in `unholy`.
- **`_imports/uhmusdb.acs`**: Music registration, row state, and weighted selection (`uhmusrt` owns playback). Disabling a track excludes it from draws while preserving its Boss reference; removing it releases the reference and reserves the key for restoration. See [Music Row Contract](../modding/uhdt-music-row-contract.md).
- **`_imports/uhempool.acs`**: Eye morph pools (`acs/uhempool.o`, absent from `LOADACS`). `uhaddr` registers pool rows on each peer via `uhadd.acs`. Items and revival draw actors through `PickEyeMorphActorCore`. `UHDBCRUD` checks `IsEyeReferencedByMorphPool` before removal, including zero-weight rows addons may re-enable. Keep arrays private.
- **`_imports/uhcombodb.acs`** (`#library "UHCOMBDB"`, `src/acs/UHCOMBDB.o`, absent from `LOADACS`): Server-owned boss-combo registry imported by `unholy` and `rz_debug`. Include `uhcombo_defs.acs` before importing it (ACC skips includes inside imports). Built-ins register from `unholy/uh_combo_definitions.acs` in `ub_StartUpSettings`; addons register via `DefineBossCombo` / `SetBossComboMember` / `SetBossComboMusic` / `CommitBossCombo` from a server `OPEN` script. Drafts are never selected; committed records are immutable. Built-in IDs (201/207/etc.) stay stable; auto addon IDs start at 10000 and are never network identities. Registration readiness is separate from member availability. `check_batch_d.py --source-only` pins the 26 migrated rows and 58 members to `tools/fixtures/boss_combos_v1.json`.

## Death-tip registry

`hud/deathtips.acs` + `hud/deathtips_data.acs` form a **client-only** runtime registry of `(text, byline, wrap width, pool)` rows:
- Addons register tips with `UH_RegisterTip` from a single `OPEN CLIENTSIDE` script (working example: `examples/deathtips_addon/`); pools are byline groups only. Do not register into `UH_POOL_CUSTOM` without a per-tip byline.
- Selection is weighted (`weight / total_weight`, `0` = parked). The server `DEATH` script draws one 16-bit roll in `[0, UH_TIP_ROLL_VALUES-1]` and forwards it; the client scales it into weight space and walks the registry. The server must never read the registry (dedicated servers have no client side, and client `random()` re-seeds per map).
- Easter-egg rarity is data (`UH_TIP_SECRET_WEIGHT`, `UH_TIP_WEIGHT_404`), not special-case code.

## Inventory changes checklist

When changing inventory behavior, trace normal and Shiny bodies through morph, death, and drops. Check the v6c assist pool, item/weapon wheels, and automap markers for sibling changes, and preserve separate sprites and state sequences where they differ.
