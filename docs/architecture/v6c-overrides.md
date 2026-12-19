# MM8BDM v6c Core Shadows & Override Architecture

Unholy Razon targets **MM8BDM v6c** (`tools/mm8bdm-v6c.launch.json`). The `src/acs_source/v6b_overrides/` directory name is kept for historical continuity, but all shadows inside it are ported to v6c. Do not load legacy v6b miscfixes or standalone v6b UIX packages in v6c profiles.

## Include search order

- UH-owned shared includes: `src/acs_source/_includes/mod_api/`
- Modified base-game shared includes: `src/acs_source/v6b_overrides/_includes/` (`common/` and `mod_api/`)
- Always pass the `v6b_overrides/_includes/` paths **before** `_includes/mod_api/` when invoking ACC.
- `src/LOADACS` lists library names (not source paths); keep its order unchanged when moving ACS source files.

## Core v6c shadow libraries

| Shadow source | Compiled object | In `src/LOADACS`? | Purpose |
|---|---|---|---|
| `v6b_overrides/_imports/8BDT.acs` | `CORE8BDT.o` *(never `8BDT.o`)* | No (base) | Base data tables + UH `getPitCount` and capacities |
| `v6b_overrides/corescripts/systems/ui/UITEAMIT.acs` | `UITEAMIT.o` | No (base) | Native v6c team display using UH teammate policy & authorized snapshots |
| `v6b_overrides/corescripts/systems/ui/MUGSHOTS.acs` | `MUGSHOTS.o` | No (base) | Resolves native team/killfeed portraits via `uhtipdb` before stock skin fallback |
| `v6b_overrides/corescripts/systems/PROJTRAN.acs` | `PROJTRAN.o` | No (base) | v6c projectile color hook (`core_projtransgive`) with UH class palettes |
| `v6b_overrides/corescripts/systems/JUMPSKIN.acs` | `JUMPSKIN.o` | No (base) | Morph-safe skin cache, inverted-gravity velocity, client-side jump-frame helpers |
| `v6b_overrides/corescripts/systems/WEPACS.acs` | `WEPACS.o` | No (base) | Prevents double ammo-capacity scaling across native + UH alias rows |
| `v6b_overrides/uh_corereplace.acs` | `uh_corereplace.o` | Yes | Core rune/knockback replacement scripts |

### `UICOMMON.acs` compile stub (critical)

`v6b_overrides/_imports/UICOMMON.acs` is a **compile interface only** — the base v6c PK3 supplies the real `UICOMMON.o`.
- Keep `.vscode/settings.json`'s `zandronum-vscode.acsLibraryExcludes` entry for `v6b_overrides/_imports/UICOMMON.acs` intact, or VS Code's Run Project will compile the stub and shadow the base game's `UICOMMON.o`.
- `tools/validate-build-pk3.sh` explicitly rejects `UICOMMON.o` inside `out/build.pk3`.

### `UITEAMIT` & `UIXTEAM` compatibility

- Native `mm8bdm_*teaminfo*` options participate in server snapshot eligibility and suppress the UH text fallback while the native display is enabled.
- Optional standalone **UIX Better Team Display** shadow: `compat/mods/uix/uixteam.acs` (`#library "UIXTEAM"`, `src/acs/UIXTEAM.o`, absent from `LOADACS`). Keeps stock v3bh drawing/CVARs and swaps only the player filter and wrap-hide count to `uh_IsUnholyTeamMode` / `uh_IsDisplayTeammate` in `lastmanstanding`. Load UIX before Unholy for the shadow to win (`compat/mods/uix/_uix_v3bh/UXTBNUM.acs` is vendored for compilation).
- Optional **PingButton** compatibility shadow: `compat/mods/pingbutton/` (`src/acs/PNGBUTTN.o`, absent from `LOADACS`). Load `trill-pingbutton-v5h` before Unholy; see `src/acs_source/compat/mods/pingbutton/README.md`.

### `PROJTRAN` projectile class colors

`core_projtransgive` selects the UH class palette when native team coloring is inactive; legacy inventory callers delegate to the same entry point. Native team coloring retains priority (`user_translateLikePlayer`), and `user_NoTranslation`, `NoProjectileTeamTranslation`, and `user_NoClassTranslation` remain effective.

### `JUMPSKIN` morph-safe jump animations

`JUMPSKIN.acs` preserves all stock `core_skin_*` entry points while fixing two Unholy incompatibilities and adding client-side custom-class helpers:
- **Morph-safe cache**: `cacheSkinInfoIfNotCached` keys by `(GetPlayerSkin(pln, PLAYERSKIN_VISIBLE), GetActorClass(0))` with bounds-checked `PlayerNumber()`, preventing stale jump/walk flags when morphing between classes sharing the `Base` skin.
- **Inverted gravity**: `UH_Skin_RelativeVelZ()` flips vertical velocity when `CeilingFlag` or negative `APROP_Gravity` is active (matching `FOOTCHEC`).
- **Client-side custom helpers**: `uh_skin_gotoIfAir(kind, step)` and `uh_skin_gotoIfGround(kind, step)` resolve integer `UH_SKINST_*` selectors (`ConstIntList_Uacsprops.dec`), respect `PlayerPropertyNoJumpSprite`, resume `See` on moving `UH_SKINST_SPAWN` landings, and run purely client-side via `A_ClientsideACSExecute`.
- Pure-visual jump-frame classes (`MegaManU`, `Qwant`, `BalladeGB`, `Juggernaut`, `JuggerbroGold`, `ElitistWaylon`, `ProtoManBadGuy`, `OfficerJohnson`, `Archivist`, `Marksman`, `Lim`, and Shiny variants) use `JUMPSKIN` / `uh_skin_goto*`; classes whose air states execute server-side gameplay/inventory actions stay server-side. Guarded by `tools/check_jumpskin_contract.py`.

### `WEPACS` shared ammo capacity & ACC frame limit

`WEPACS` deduplicates shared ammo types (e.g. `RockNRollAmmo` / `SparkShockAmmo`) during `core_updateammocapacity` so Power Generator does not double-scale alias rows (`tools/check_ammo_capacity_math.py`). Note: ACC script frame size is a 16-bit WORD — keep combined local variables and local array sizes in any script strictly below `65535`.
