# MM8BDM v6c migration

Started on 2026-10-28. Startup, class-slot inheritance, movement and native HUD
paths have focused v6c verification. Full-round, new map/item and 64-slot
coverage remain pending; these focused checks do not establish the whole port.

## Baseline and scope

- Recovery baseline: `a3fd10b5`, pushed to `origin/master`, including the
  CXAirMan remote energy-meter fix.
- Working branch: `migration/v6c`. Target a v6c migration beta, followed by a
  4.0.0 RC after multiplayer regression tests pass.
- Read-only reference: `../references/for_8bdm-v6c/mm8bdm-v6c/`.
- Base package: `../../../wads/mm8bdm-v6c.pk3` in the current launch profiles.
- CBM v9gh_ remains a reference for inherited code. A newer CBM release is
  not a prerequisite. Full class rewrites are outside this migration.

## Immediate milestone: restore startup

Reproduce the failure with the smallest v6c load before broader system ports.
Use `tools/mm8bdm-v6c.launch.json`: `megagame.wad`, v6c, then `out/build.pk3`.
Do not carry v6b miscfixes or standalone UIX into this profile without auditing
whether v6c already provides their changes.

Capture each actual startup error, identify the conflicting source definition,
and fix dependencies in load order. Do not remove a UH feature merely to silence
a parser error. Recompile affected ACS and repack before testing each change.
A map that loads proves startup only; it does not prove gameplay compatibility.

## Confirmed merge points

1. **Data registration must migrate as a unit.** v6c DTADD sets an API version
   and uses `_8bdm_*` mailboxes for new calls. DTADDR supports both old and new
   callers. UH overrides the old DTADDR and CORE8BDT, so updating only one side
   can break registration. Preserve UH capacities and custom registration data.
2. **Class slots require an inheritance audit.** v6c connects ClassBase2 to
   ClassBaseSlot100; the initial UH implementation connected to ClassBaseSlot50.
   The endpoint is now updated to ClassBaseSlot100. Preserve the UH
   damage, pain, movement, and death layers while checking all new slot labels
   and overrides. Changing the final number alone cannot establish correctness.
3. **Jump handling uses hooks.** v6c JUMPCANC dispatches HF_JUMP_* hooks, while
   UH overrides the previous implementation. Port UH movement features onto
   the new implementation without suppressing base-game hooks.
4. **HUD and UI have separate integration points.** v6c loads UIWEPBAR,
   UITEAMIT, UIINVWHL, and other built-in UI libraries. UH shadows standalone
   UIX v3bh libraries. Check actual library names, APIs, teammate filtering,
   and portrait consumers rather than assuming those shadows cover the new UI.
5. **Old fixes need individual review.** Establish which v6b miscfixes are
   already included in v6c before retaining any such override.

## ACS override inventory

Match each override filename uniquely in both reference trees and compare
text lines after decoding. Of 22 matching files, 18 changed upstream. This
measures audit scope, not confirmed failures or estimated effort.
`uh_corereplace.acs` has no same-name upstream source and needs a separate audit.

| Override | Upstream comparison | v6b to v6c lines |
|---|---|---|
| `8BDT.acs` | Changed | 817 → 875 |
| `8BDMDEFS.acs` | Changed | 520 → 678 |
| `8BDMEFCT.acs` | Changed | 138 → 190 |
| `8BDMHELP.acs` | Changed | 222 → 222 |
| `8BDMINFO.acs` | Changed | 85 → 92 |
| `8BDMLIB.acs` | Identical | 15 → 15 |
| `8BDMMATH.acs` | Changed | 215 → 211 |
| `8BDMVARS.acs` | Changed | 12 → 13 |
| `COLOFUNC.acs` | Identical | 34 → 34 |
| `MEGAPAL.acs` | Identical | 297 → 297 |
| `ASSTLIB.acs` | Changed | 102 → 54 |
| `BARLIB.acs` | Changed | 150 → 199 |
| `DTADD.acs` | Changed | 348 → 397 |
| `BARCLEAR.acs` | Changed | 51 → 106 |
| `BARHNDLE.acs` | Changed | 98 → 106 |
| `DTADDR.acs` | Changed | 507 → 661 |
| `COLOTRNS.acs` | Changed | 77 → 77 |
| `JUMPCANC.acs` | Changed | 238 → 75 |
| `PROJTRAN.acs` | Changed | 50 → 99 |
| `TEAMCOL.acs` | Changed | 480 → 475 |
| `TOTLTRAN.acs` | Identical | 264 → 264 |
| `FOOTCHEC.acs` | Changed | 59 → 93 |


## Subsequent milestones

1. Merge shared headers, 8BDT, and DTADD/DTADDR together. Preserve UH tables,
   capacities, imports, and shadow library names. Resolve the class-slot chain.
2. Port jump/movement, translations, bars, and built-in UI integration. Record
   whether each existing override is retained, ported, or removed and why.
3. Verify class selection, boss morphing, weapons/items, death/revival, a full
   LMS round, and map changes. Exercise new maps and items in the engine.
4. Test a dedicated server and remote clients: energy bars, spectator health,
   teammate bars, identities/portraits, reconnects, and map changes. Run the
   existing CXAirMan regression with the v6c profile.
5. Publish a migration beta. Enter RC only when serious defects are resolved
   and the feature scope is stable.

## Validation boundaries

The pre-migration smoke gate passed 31 checks against v6b. It does not establish
v6c compatibility. Record the base package, launch profile, compiled objects,
and load order for each later validation. Existing test defaults remain v6b
until they are explicitly migrated.

## Startup milestone results (2026-10-28)

The initial minimal load failed with four duplicate constants and five duplicate
inventory classes now supplied by v6c. After resolving those definitions, the
old CORE8BDT/DTADDR shadows prevented hook registration and produced assist
script stack/VM errors. The old PROJTRAN shadow also lacked core_projtransgive.

Completed changes:

- Use the base-game constants and property counters after checking their values
  and capacities. Use the base DefaultPropertiesSet_F marker.
- Base CORE8BDT, DTADDR, DTADD, and shared definitions on v6c. Preserve UH color
  modes, the Endless Ammo rune, and getPitCount. v6c provides 500 item slots,
  exceeding the former UH limit of 256.
- Keep getPitCount after upstream declarations. Pin the missing ACC header's
  RejumpDelay value to engine src/p_acs.h (150) under a UH-specific macro.
- Replace UH's writes to the removed defaultproperties array with the v6c
  core_defineaproppowers initializer. The checked v6c implementation does not
  add the old spawn-invulnerability side effect.
- Add the new party-ball weight argument (0) to the two existing assist-item
  registrations; this keeps those UH entries out of that new pool.
- Port PROJTRAN to the v6c entry points and fourth translation argument while
  retaining the UH class-palette toggle exception and Decoy rail helper.
- Add tools/mm8bdm-v6c.launch.json without v6b fixes or standalone UIX.

Validation:

- All project ACS libraries compile with native ACC.
- The existing 31-check smoke gate passed. Its environment defaults and frozen
  asset allowlists still target v6b and need a later tooling migration.
- The v6c profile passes path resolution. The actual MCP smoke run with that
  profile reports 0 compile/fatal errors, returns a live player state at
  (96, -320, -32), and quits cleanly on MM2DW1.
- Runtime command:
  `ZANDRONUM_LAUNCH_PROFILES=tools/mm8bdm-v6c.launch.json node tools/mcp/smoke-test.mjs --profile mm8bdm-v6c-smoke --json`
- The rebuilt out/build.pk3 is now a v6c migration artifact. Do not test it with
  the unchanged v6b profile. Rebuild the recovery commit to obtain a v6b package.

Still pending after this startup checkpoint: jump hooks, bar APIs, built-in UI,
full-round behavior, new maps/items, and dedicated-client regression tests.
These startup changes are included in the first migration checkpoint.


## Training fatal-damage crash (2026-10-28)

The maintainer reported an immediate Windows exit (code 5) while playing Igniter
against Juggernaut in TRAINING. It also occurred without addons. Local Linux
checks confirmed nonlethal damage was safe, then reproduced the crash with a
single lethal JuggerShot damage call in the minimal v6c load. Removing the death
tip library did not prevent it. GDB captured a native stack overflow with
repeated weapon-state dispatch and conditional jumps.

v6c inserts a deselect hook before the weapon death guard. The UH DeselectDeath
overrides still returned to DeselectSwap+1, which now points at that guard. A
zero-health owner immediately re-entered DeselectDeath; the offline zero-tic
path overflowed the native stack. All four occurrences were changed to +2,
matching the new base's lowering entry: three weapon bases and Magic Specialist's
cleanup override. Timings and cleanup actions remain intact.

A focused runtime regression is provided in tools/mcp/weapon-death-test.mjs;
its diagnostic fixture is excluded from the game package. Validation results
are recorded in the relay checkpoint after running the test.

The diagnostic attempts to select a newly given weapon did not switch away
from the class weapon in TRAINING. This is not included in the death regression's
passing criteria; normal weapon switching still needs its own v6c investigation.
The crash fix changes only the branch entered for a dead owner.

Crash-fix validation: Igniter, Juggernaut, and Magic Specialist each passed the
focused lethal-damage regression with a live engine after death. The original
addon load order, with hitbox display enabled, also survived nonlethal damage
and an explicit lethal hit (health 0) on Linux. The 31-check smoke gate passed.
The maintainer confirmed on Windows that death no longer crashes the game
and approved pushing this migration checkpoint. This confirms the reported
death crash fix; the remaining migration work listed above is still pending.


## ClassBase extension slots (2026-10-28)

The effective ClassBase2 parent is now ClassBaseSlot100. The chain still begins
at ClassBaseSlot0 inheriting ClassBase_UH40_DeathEffects, so all UH pain, status,
movement, and death layers remain below the base-game extension slots.

Audited all 100 stock include entries and their corresponding package files.
Every slot inherits its immediate predecessor and has an empty body. Slots
51-100 extend the addon inheritance surface; they do not add playable classes
or new stock behavior. The stock slot files remain in the v6c package and are
not copied into this repository. Generic robot and shootable-actor slot chains
are separate systems and retain their existing counts.

A temporary diagnostic addon overrides only the base slot-100 include with
unique pain/death markers. This tests whether actual survivor and boss bodies
inherit an extension at the new endpoint while retaining UH death handling.
The diagnostic addon is excluded from out/build.pk3.

Validation passed for Igniter, Juggernaut, and a debug morph into Magic
Specialist. A 10-point nonlethal hit left each body at 990 HP and set only the
slot-100 pain marker. A subsequent lethal hit set the slot-100 death marker,
left the body at 0 HP, and kept the engine responsive. This confirms both the
new extension endpoint and continued survivor/boss death handling. All 100
stock include paths and predecessor links also matched the actual v6c archive.
The rebuilt package was checked byte-for-byte against the edited ClassBase2
source; it contains neither copied slot definitions nor the diagnostic library.
The existing smoke gate passed 31 checks. This milestone was pushed as b870b636.


## Jump and movement hooks (2026-10-28)

JUMPCANC now uses the v6c dispatcher for nonspecific, pressed, held, released,
and idle jump hooks. Rising and falling follow the active gravity orientation.
The existing UH bot exclusion remains; this port does not change bot movement
ownership. The old landing-velocity heuristic is replaced by footing checks,
as in v6c.

A COREJUMP shadow supplies the v6c callbacks, jet-adaptor behavior, dash-property
helpers, and independent wall-thrust property. The base LOADACS already owns
this library; no new mod LOADACS entry is needed. UH ceiling, Venus blast, and
water-treading jumps register before stock wall and adaptor hooks. Consumed-jump
results propagate through the remaining callbacks. The jet callback also honors
that result.

Preserved UH behavior includes the AirFraud landing reset, legacy high-jump-rune
lookup, cancellation toward the supporting surface, and ceiling-flipped air/wall
jump impulses without a second sign inversion. Generic Boss still requires and
spends exactly 100 energy only when an air jump succeeds.

FOOTCHEC now exposes the v6c ceiling, custom footing, signed-offset, and
projectile-based wall-check interfaces. The existing UH ceiling support band
and attachment flag remain. RNC Clash Man's 32-unit stair tolerance moved to
uh_CheckFootingTolerance so it cannot redefine the v6c offset argument.

The focused diagnostic addon and runner are tools/mcp/fixtures/movement/ and
tools/mcp/movement-test.mjs. Build/run instructions are in tools/README.md.
The addon is never packed into the shipped mod. Contract checks isolate
individual callbacks; real input separately checks dispatcher delivery.

Validation: all project ACS libraries compile. The focused native v6c run
passed 29 movement/footing assertions and 7 Generic Boss energy assertions.
Real input delivered all five hook types, propagated a consuming hook result,
and performed an air jump with one use and a 12-unit vertical impulse.
The existing smoke gate passed 31 checks; its v6b defaults are still a limitation.
Map-specific wall detection, all assist-item combinations, full LMS rounds, and
dedicated-client movement/ammo synchronization remain separate requirements.
The next migration milestone is the HUD/bar APIs and built-in v6c UI.


## HUD bars and built-in UI (2026-10-28)

The BARLIB shadow now provides v6c ammo-number offsets, vertical/horizontal
custom bars, and arsenal-bar color/graphic setters. UH third-bar and explicit
ammo-proxy helpers remain. The ASSTLIB shadow retains the legacy UH helpers and
adds all modern v6c assist-bar setters; v6c still supplies the legacy runtime.

BARCLEAR keeps the UH clear-callback registry and legacy 256-slot sweep, then
clears the v6c sparse registry across all 1000 slots in each of the three bar
families. Invalid mode/slot registrations are rejected. The stock ammo-cheat
cleanup scripts are retained. BARHNDLE keeps UH held-weapon remapping and third
bars, uses the stock script-name cache, and assigns a removable TID to the
script-bar marker.

Each UH core SBARINFO orientation now contains all 3000 stock v6c custom-bar
entries, copied from the matching v6c orientation. The UH-generated namespaced
bar fragments and their generator were not changed. This keeps existing UH HUD
behavior while adding slots 256-999 and independent horizontal/vertical bars.

UITEAMIT now has a v6c shadow. It retains native layout/options and switches LMS
membership and health to the shared UH policy and snapshot. The server includes
clients using native teaminfo in its snapshot audience. The native display
suppresses the UH fallback to avoid drawing both. MUGSHOTS resolves UH portraits
through the shared presentation API before falling back to stock skin behavior;
this also serves the native killfeed and follows boss morphs without a stale
player-class cache.

The v6c UIXLIB/HUDLIB headers and UICOMMON import source are vendored from the
base. UICOMMON is not compiled or replaced; the native object remains the owner
of its state. UITEAMIT and MUGSHOTS use existing base LOADACS entries.

The repository tracks `.vscode/settings.json`, which excludes the vendored
UICOMMON source from the extension build. ACC needs the file to resolve the
`#import` directive. The v6c package supplies the object. Do not remove this
exclusion. Without it, Run Project compiles the stub and the workspace PK3
replaces the base object.

UH items and MegaManU copy weapons register when the native inventory wheel is
present, without requiring standalone UIX. The existing +weapwheel/-weapwheel
bindings forward to the native wheel when standalone UIX is absent. The class
wheel adapter described below adds UH-specific routes to this initial bridge.

A focused runtime probe lives in tools/mcp/fixtures/hud-v6c/ and runs through
tools/mcp/hud-v6c-test.mjs. It covers new slot families and cleanup, existing UH
third bars, callbacks, modern assist IDs, native registry entries and portraits.
Keep it out of release packages. Dedicated-client team health/ammo, spectator
privacy, reconnects and full-round regression still need separate verification.

Validation: all project ACS libraries compile. The focused native v6c run passed
21 HUD assertions, checked Igniter and morphed Generic Boss portraits, and opened
and closed the native weapon wheel through the actual bindings. Both 3000-entry
SBARINFO sequences match their base-game orientation. The bar generator checks
and all 31 smoke checks passed. This does not establish rendered layout quality
or dedicated-client synchronization; the general smoke defaults still target v6b.

## Class weapon wheels (2026-10-29)

UH fixed-loadout classes, Qwant, Nega Man and Decoy Bot now use the native v6c
wheel framework when standalone UIX is absent. Existing class snapshots supply
the weapon groups, icons, labels, disabled entries and live ammo bars. The native
framework supplies mouse selection, layout, scale, dimming and fade. Standalone
UIX retains its existing route. Mega Man keeps the stock native wheel.

The UHWWV6C adapter reads the import-only WHEELDT table and uses named WHEELLIB
entry points; it does not shadow UIXWHEEL or copy native wheel state. Native and
legacy AddWheelItem wrappers have different contracts and collide in ACS's
case-insensitive namespace, so this unit cannot include both APIs directly.
Legacy label and overlay fonts resolve to the corresponding native resources.
Empty ammo fills skip drawing.

The native info callback runs the existing per-class validity/ammo refresh each
tic. It retains the last list for native fade-out after a cancellation. Release
revalidates the snapshot, clears the shared wheel table, and invokes the existing
class-specific selection path with a WHEELDT item index. Selection still uses
NamedSendNetworkString and the server's class/membership/ownership checks. A busy
native wheel rejects the new route without retaining UH snapshot ownership.

The focused addon is tools/mcp/fixtures/wheel-v6c/, driven by
tools/mcp/wheel-v6c-test.mjs. This is an offline diagnostic; dedicated-client
selection, all fixed-loadout classes, all disabled-entry transitions and full
rounds remain separate regression requirements.

Validation: all project ACS libraries compile. Native v6c runs passed the four
class routes (Arcanist, Qwant, Nega Man and Decoy Bot), alternate selection on
release, Arcanist cancellation after removing an unselected held weapon, font
availability without standalone UIX, snapshot cleanup and Mega Man's default
native fallback. Arcanist's open wheel also received a visual spot check. All
31 smoke checks passed; their general defaults still target v6b. The rebuilt
package contains matching wheel bytecode and no diagnostic addon.

### Class weapon bars (2026-10-30)

v6c includes the UIX functionality in the base game. The always-on weapon bar
is the base `UIWEPBAR` library. Do not load the v6b `8bdm-uix-v3bh` package on
v6c. Its DECORATE root includes a v6b actor tree and cannot load.

The mod now shadows `UIWEPBAR` with `src/acs_source/v6b_overrides/corescripts/systems/ui/UIWEPBAR.acs`.
The shadow keeps the base slot bar and adds the Unholy fixed-loadout, Qwant,
Nega Man and MakeAGoodZero bars. The bars read the same `uh_uixfw` named-script
data as the native wheel. The v6c `WHEELLIB.acs` header is vendored under
`v6b_overrides/_includes/mod_api/`. `compile-acs.sh` compiles the shadow, and
`validate-build-pk3.sh` fails when `acs/UIWEPBAR.o` is absent.

The former `UIXWEAP` shadow stays as v6b compatibility source. v6c does not
load it, so it is not packed.

## Dedicated-client native team information (2026-10-29)

The native UITEAMIT weapon display now reads the authorized UH server snapshot
for weapon identity, ammo and capacity, alongside the existing health snapshot.
Remote client-local inventory is not authoritative in ordinary LMS. Weapon
icons and colors still resolve through the client's own DTADD records, with a
per-actor lookup cache. Non-Unholy modes retain the stock inventory path.
The teammate renderer also recognizes UH Mega Man copy-weapon palette markers;
without this fallback the native weapon icon could appear without its ammo bar.
Missing DTADD lookups are cached until the actor or registry size changes.

The former integer weapon-tag argument was an unsafe cross-process ACS string
index. It is now a weapon token, paired with a per-viewer NamedSendNetworkString
mailbox containing the actor name and capacities. Each client resolves its own
localized tag. The server registers UH Mega Man weapon metadata as well as the
client, so authoritative ammo-type lookup can resolve those copies. This does
not add DTADD records for every other UH-specific weapon.

Metadata is sent on weapon/capacity changes and after authorization or connection
changes. Numeric packets and strings may execute in either order; consumers wait
for matching tokens. Stats and clears share a 15-bit sequence, including wrap
handling, so an old packet cannot restore a cleared row. Display-only hello or
policy resets retain metadata for the next numeric packet. Explicit server
clears retire it. At this milestone the snapshot shared the round core's
map-variable budget. The snapshot now lives in `_imports/uhteamrt.acs`.

The server clears previously authorized rows when their relation or display
eligibility changes. True spectators receive live stats only while
lms_spectatorview permits following players. A reconnect resets the viewer's
metadata delivery cache. The focused addon and runner are
tools/mcp/fixtures/native-teaminfo/ and tools/mcp/native-teaminfo-test.mjs.

At this checkpoint, health/max health were still 16-bit and armor/ammo amounts
were 10-bit. The following milestone removes those legacy wire limits. Missing
custom-weapon DTADD records, 64-slot load, all event policies and full-round
regression still need further work.

Validation: all project ACS libraries compile. The focused v6c dedicated-server
run passed 20 remote snapshot checks and local packet-order/wrap probes (110
assertions across the initial connection and reconnect). It verified a
native-only viewer, correct weapon-tag contents, health/ammo/capacity changes,
deliberately wrong local inventory, relation/display/spectator permission clears,
restoration, reconnect and named bot removal. The actual native weapon renderer
consumed the snapshot, and its visible ammo bar received a screenshot spot check.
All 31 smoke checks passed. This does not establish the wider value ranges or
64-player/full-round coverage listed above.

## Full-range teammate values (2026-10-29)

The numeric snapshot now uses two four-integer messages: uh_ti_stat carries the
subject/flags/revision header, health, maximum health and armor; uh_ti_ammo
carries the same header, weapon token and two ammo amounts. Values retain the
full nonnegative ACS integer range through 2147483647. An ammo value of -1 means
absent or infinite; zero means present but empty. Metadata decimal parsing also
accepts ten-digit capacities with an overflow guard.

Each numeric stream has an independent 15-bit revision. Either packet can
arrive first; ammo alone never authorizes a display row. Both streams reject
updates older than a clear, and a clear cannot retire either half of a newer snapshot. String
mailbox token matching remains unchanged. The extra stream state shares the
client array now owned by `uhteamrt`.

The native teammate renderer normalizes health/ammo fractions before calling
UIXLIB, whose pixel-extent multiplication otherwise overflows with large raw
values. The fallback's health percentage avoids its former multiply overflow.

Validation: all ACS compile, and the extended dedicated-client diagnostic passed
23 remote snapshot checks plus ordering/wrap/sentinel probes (170 assertions
across the initial connection and reconnect). Real server pawns exercised
1000000007 health, 2000000003 maximum health, 1500000123 armor, 1073741947 ammo
and a 2000000001 capacity, then 2147483647 boundaries. Local probes covered two
independent full-range ammo values, an absent resource, a present empty bar,
cross-stream reorder, stale clears and revision wrap. The large-value native
bars received a screenshot spot check. The general smoke gate passed 31 checks.

## Team palettes and remaining shared-header APIs (2026-10-29)

TEAMCOL now stores all four v6c palette columns for each of the 18 UH color
slots: secondary, primary, lighter and darker. Native radar, domination and
possession consumers can request the added columns without reading another
team's data. UH source anchors and the class-only translation ranges remain.
The legacy assist registration for core_runteambar was removed because the
native UI hook already calls it. Color preset menus use the native OpenMenu
entry point. COLOTRNS honors mm8bdm_sv_playerteamcolor while retaining UH mugshot
and ready/charge dye bookkeeping.

The remaining changed shared-header APIs now match v6c: normalize folds a full
turn to zero, zanRound uses the new half-step rule, clampBySign is available,
setIntenseMusicState preserves multiple states, and getCameraPln forwards the
native camera query. 8BDMEFCT adds replacement-aware inventory checks/removal.
SetInventory2 and SetActorInventory2 live beside the existing setters in the
imported UH utilities library; BARLIB/8BDMEFCT deliberately avoid duplicate
setter bodies. Existing ceilOld and UH distance-helper ownership remain.

A source-level name audit found no missing v6c function/script entry points in
uniquely matched overrides after resolving those shared utility functions. This
proves interface presence only. uh_corereplace keeps the UH integer-force target
wrapper and UH rune counters; the base still supplies its separate v6c native
knockback/rune APIs. Do not replace the UH integer-force contract with the base's
fixed-point force contract without changing its DECORATE callers.

Validation: the actual translation function passed 320 server-option, team,
startup and charge combinations under C stubs. Its mutation case caught removal
of the server-option condition. The focused v6c runtime passed 96 palette,
hook, helper, music-state, camera and inventory-replacement assertions, including
all four palette columns for all 18 slots and one native team-bar hook. All ACS
compile. The smoke gate now includes the color contract and passes 32 checks.

## Canonical runtime profiles (2026-10-29)

The MCP smoke, network, class, presentation and scenario runners now default to
`tools/mm8bdm-v6c.launch.json`. The gate and agent-configuration checker use the
same canonical profile. The v6b profile remains an explicit historical template.
The v6c file includes a minimal profile, an optional addon stack without v6b
miscfixes or standalone UIX, and the presentation example addon profile. Listing
an optional profile does not establish interoperability; that audit remains open.

The project MCP server wrapper extends the backend's exported startup I/O
adapter to 120 seconds, preserving its registry ownership and cleanup. Launch
requests allow 150 seconds. No external MCP backend files were modified.
Machine-local references to this project's previous canonical profile were
updated; a previously running shell may still need an explicit v6c environment
override until it restarts.

Validation: strict agent-configuration checks passed, profile resolution selected
only the IWAD, v6c base and current mod, and an actual default MCP smoke launch
reported no compile/fatal errors, returned player state and quit cleanly.

### Default migration follow-up (2026-10-29)

The remaining tracked runner defaults now select v6c:
`direct-startup-test.mjs`, `xray-test.py` and `batch-d-acceptance.sh` use the
v6c smoke/full profiles. `check_environment.py` and `unpack_references.py` read
`references.root` and per-target overrides from `paths.local.json` before
`MM8BDM_REFERENCES_DIR`; the default unpack target is v6c and v6b stays available
through `--target mm8bdm-v6b`. The gate pins the canonical profile for its engine
and dry-run probes, so a stale ambient `ZANDRONUM_LAUNCH_PROFILES` from an older
shell cannot turn a default `--smoke` into a failure; the preflight warning still
reports the mismatch.

Validation: `python3 tools/gate.py --smoke` passes 33 of 33 checks with only the
stale-ambient warning; the edited runners pass syntax checks and a
`direct-startup-test.mjs --dry-run` resolves the v6c smoke profile and the v6c
IWAD/base/mod file set.

### Frozen asset baselines (2026-10-29)

The frozen external-name constants in `check_asset_references.py` (sounds,
LANGUAGE keys, HUD graphics) and `check_lump_integrity.py` (base graphics) were
re-verified against `../wads/mm8bdm-v6c.pk3`. Every frozen v6b name is present
in the v6c base game, so the allowlists are a strict subset of v6c coverage; no
source reference resolves through a v6b-only name. A new smoke check,
`tools/check_base_baselines.py`, fails when any frozen name is absent from the
v6c package, so a future base rename cannot hide behind the frozen list. The
static checkers still fall back to the frozen sets in a fresh clone without WADs.

### Base delta and engine regression (2026-10-29)

Compare the embedded map packages and DECORATE actor registration between the
v6b and v6c bases, then exercise the additions in the engine.

Base delta:
- Map WADs: v6b has 181, v6c has 187. Added MMCTF26 and MMDOM01 through MMDOM05;
  none were removed.
- New native pickup items (from actor registration, not a directory listing):
  AutoRecover, BalloonAdaptor, CapsuleCatcher, Carry, CounterAttacker,
  DamageAbsorber, EnemyAnalyzer, EnergyBalancerNeo, Exchanger, MagnetBeam,
  PowerGenerator, PowerShield, RushPogo, ShockGuard, SpareBody, SuperArrow,
  SuperGuard, SuperRecover and Transceiver items, plus the ItemPresenter system.
  New adaptive upgrades: JetAdaptor, PowerAdaptor, RockKick, RollSwing and
  RushBike. v6c also adds the assist category actors (Attack, Buff, Dash, Escape,
  Flight, FullRestore, Gift, Heal, Jump, Map, Passive, Reload).
- v6c adds about 6832 DECORATE classes over v6b. Most are internal: 2000
  CustVSBAR slot actors, 213 map markers and 262 respawn shadows. The item and
  upgrade names above are the gameplay additions.

Map load: `tools/map-load-test.mjs` launches a headless engine per map and waits
for the map banner. All six new maps load with the v6c base and `out/build.pk3`
with no startup fatal: MMCTF26, MMDOM01, MMDOM02, MMDOM03, MMDOM04 and MMDOM05
(44, 43, 43, 43, 43 and 43 s).

Engine regression under the v6c profile:
- `mcp-smoke` pass (54 s): startup and player state.
- `mcp-team-info-sync` pass (142 s): per-client CLIENTSIDE delivery.
- `mcp-team-presentation` pass (252 s): portrait resolver end to end.
- `mcp-network` first failed: the direct second client did not finish loading
  the larger v6c package inside the fixed 45 s window, so BatchDClient2 never
  connected. `network-test.mjs` now polls for client authentication for up to
  90 s instead of a fixed sleep. The re-run passes (155 s): both remote clients
  authenticate and receive a snapshot.

### Runtime scenario evidence (2026-10-29)

CXAirMan remote-ammo regression: `tools/mcp/boss-ammo-test.mjs` passed with the
v6c profile and the diagnostic probe. The client meter was one point stale, the
insufficient-energy cast was rejected, refill and normal cast worked, and reload
spent then recovered boss ammo.

LMS lifecycle scenario: `tools/mcp/lms-round-test.mjs` now passes 36 assertions
on the current v6c package (205 s) and is registered as `mcp-lms-round` in the
full gate. Both bosses and the debug morph equip their expected weapons.
The earlier missing-weapon failures were a parser bug: the server reader dropped
the `weapon` line from `dumpactor` output.

Disconnect cleanup was correct. The engine's `g_game.cpp` skips `P_Ticker` when
no real clients remain, even with bots, so pending DISCONNECT scripts cannot run
until another client connects. The scenario now keeps a second remote spectator
connected and waits for the role clear. Frozen/protected participants prevent
combat from changing the result while a third engine loads. Native
`GAMEMODE_PreventPlayersFromJoining` also forbids a fresh mid-round LMS life:
the reconnect is checked as a true spectator with the current boss snapshot,
not as a new survivor. No gameplay disconnect or morph change was necessary.

The run also verifies the pending-result HUD, a survivor's revival through the
production delayed Dickhead path with a real spawned Dickhead pickup as the
source actor, cancellation of settlement, removal of the pending-result HUD, and
shutdown of both clients and the dedicated server.
Phase 3b then kills the revived survivors again and lets the second window
expire without a revival. `gameover` commits, and the unified exit advances
MM2DW1 to MM2DW2 with fresh round state. The scenario now covers the final
result commit and real next-map progression.

DECORATE replacement audit:
- 326 `actor ... replaces <base>` declarations; every replaced base actor exists
  in v6c, and none were removed.
- Most replacements inherit their v6c base actor properties and override only
  selected states. Forwarding wrappers based on `BasicWatcher` are exceptions;
  their native child actors inherit the updated base definitions.
- Core `unepic` replacements: SmallHealth, BigHealth and MegaHealth states are
  byte-identical. WeaponEnergy, BigWeaponEnergy and MegaWeaponEnergy changed only
  the base `core_AmmoScript` amount, which UH does not use because it replaces
  the Pickup state with `uh_Health`. PartyBall already uses `PartyBallSpawnFunc`.
- Review candidates where UH copies the v6b state while v6c changed that state:
  `UH_CopyVision` (v6c adds `CopyVisionDeployedCount`, `CopyVisionTimer`,
  `CopyVisionRedirect_P`; UH keeps the v6b counter path), `UH_TeleportFogGiver`
  (v6c uses `nodelay`), and the teleport watchers that v6c extended with
  `user_noProjectileTrails`. These are behaviour reviews; the build and engine
  checks pass.
- v6b miscfix carryovers: `compat/mods/miscfixes/{WEPHIDE,PICKRPLC}.acs` and
  `FixCoreActors.dec:Rush_UH_Fix`. The v6c base has no banwep/WEPHIDE library and
  no Unholy code calls banwep, so WEPHIDE and PICKRPLC are inert under the v6c
  profile; keep them for the historical miscfixes package and do not add them to
  LOADACS. Rush_UH_Fix remains a live behaviour fix.

### Copy Vision lifetime review (2026-10-29)

The active weapon/clone pair is `CopyVisionWepU` / `CopyVisionU`, included after
`UH_CopyVision`; the later replacement is the one used by normal weapon spawns.
UH deliberately retains its deployment flag and per-clone countdown. The native
v6c actor changed from reaction time 40 to 1 because it now uses an owner timer.
Inheriting 1 caused the UH clone to disappear after its first firing cycle.
`CopyVisionU` now explicitly keeps 40; the UH weapon's balance and redirect
sequence remain unchanged.

The focused `copyvision-v6c-test.mjs` diagnostic reproduced two failed lifetime
assertions against the previous package and passed all six assertions against
the fix. It checks spawn, survival beyond the first firing cycle, owner deployment
state, bounded expiration, and deployment/redirect cleanup. The diagnostic addon
is not part of the shipped package.

The other flagged core differences do not require a behavior change:
- `UH_TeleportFogGiver` starts with a zero-tic dummy followed by its guarded
  action chain. Native v6c uses a zero-tic `nodelay` action instead. In the target
  engine's `AActor::Tick`, both execute that zero-tic chain on the first tick;
  UH retains its sound stop and `NoTeleportFX_Flag` guard.
- `RushTeleportCopy`, `RushMarineTeleportCopy`, `RushJetTeleportCopy` and
  `EddieTeleportCopy` inherit their v6c parents, including
  `user_noProjectileTrails`. The UH forwarding wrappers derive from the
  noninteracting `BasicWatcher`, not `ProjSpawnFuncActor`; they do not run the
  native projectile spawn callback and do not need a trail marker of their own.

### Maintainer-provided item icons (2026-10-29)

Replaced 81 matching item PNGs from the maintainer's `../resources/items`
collection. All matched images are 16 by 16 and have valid PNG chunk checksums;
one additional matched image was already identical. Five unreferenced template
images and Windows Zone.Identifier streams were not added to the runtime.
The refreshed Pandora Box PNG omits its old grAb chunk, so TEXTURES preserves
its world sprite origin at (8, 16). Existing HUD composites keep their names
and dimensions.

A focused runtime using the refreshed assets passed 81 assertions covering all
19 new native assist pickups, their native spawn hooks, eight active-item uses,
Counter Attacker enable/disable, stationary Auto Recover healing and three UH
icon composites. Custom-weapon capability flags were explicitly opted in by the
diagnostic; the test does not change the classes' default pickup policy.
Dedicated LMS coverage and upgrade behavior remain separate work.

### Native item effects and UH capsule integration (2026-10-29)

The external item diagnostic now has 108 assertions and can run on the controlled
remote player through `lms-round-test.mjs --items-probe`. A dedicated v6c run
passed all 108 item assertions and the entire 31-assertion LMS scenario (134 s).
The ordinary runner now has 36 assertions when no diagnostic addon is supplied.
The launcher selects the registered display name MegaMan, which resolves to
MegaManU; using the actor name as the playerclass value selected a random class.
The Copy Vision runner now uses the display name too and passes its six checks
on the current runtime package.

Coverage includes all 19 physical assist pickups, four native custom-class
capability restrictions, eight active-item uses, the native heal/reload/ammo
capacity/hitstop/fling factors, Counter Attacker's damage-factor enable/reset,
stationary Auto Recover, and UH icon composites. The diagnostic grants the four
custom-weapon capability flags explicitly; the default class pickup policy is
preserved. A Super Arrow may immediately become an impact platform when fired
near a wall, so the diagnostic accepts either the projectile or its native
impact actors.

The expanded checks found a real integration gap: UH health capsules bypassed
native heal and success hooks. Super Recover did not boost them and a full-health
Exchanger pickup could be consumed without giving ammo. Those five targeted
health assertions failed on the previous package. All capsule variants now use
the native flat-point heal pipeline, keeping UH's 25/80/100/150/200/300/500/2000
point amounts and AntiDamageHealth bookkeeping. Other UH heals and maximum-health
growth keep their existing API. The diagnostic verifies all ten capsule actor
variants with the 1.5 heal factor, native success notifications, full-health
conversion and rejection without Exchanger.

The current PK3 was rebuilt from runtime files with compiled ACS, excluding ACS
sources, error logs and all diagnostic objects. The full ACS compile and smoke
gate pass; no native-item diagnostic is added to the game's LOADACS.

### Shared ammo capacity (2026-10-29)

The earlier capacity diagnostic found that Power Generator factor 2.0 gave the
unique RockNRollAmmo the correct capacity 56, but the shared SparkShockAmmo
capacity 112 instead of 56. The native WEPACS updater visits every weapon row.
The stock weapon and its UH replacement have separate DTADD rows that share one
ammo type, so the type scaled twice.

The project now shadows WEPACS. `weapon_ammo_capacity.acs` reimplements only
`core_ResetAmmoCapacity` and `core_updateammocapacity`; every other native script
stays identical. Two passes deduplicate the ammo types. The first pass records
each type across both channels and whether any alias row is owned. The second
pass scales each type once. A processed bit stops the native row and the UH alias
row from scaling the same type twice. `weapon_ammo_capacity_math.acs` replaces
the native 16.16 fixed-point shift, which overflowed above 32767, with exact
integer scaling that rounds ties upward and saturates at 2147483647.

The first implementation declared two 32768-entry local arrays plus a 10000-entry
order array. ACC compiles that, but the ACS script frame is a 16-bit WORD. The
combined frame exceeded 65535 and the VM reported "out of bounds access to local
variables" at runtime. The final version uses two 16384-entry buckets and no
order array, with a two-pass processed bit.

Validation: `tools/check_ammo_capacity_math.py` compares the scaler with a
big-integer oracle over 54096 boundary and random cases under UBSan. The runtime
probe passes 30 of 30 assertions: RockNRollAmmo and SparkShockAmmo both become
56, case and channel aliases scale once, an owned alias after an unowned row
scales the amount, a secondary-only type is not skipped, fractional and
same-factor round trips hold, values near 2147483647 saturate, and the full
5000-row table scales once. No default UH class pickup permissions changed.
The full gate then passed 40 of 40 checks on this tree, including mcp-smoke,
mcp-lms-round (30 assertions), mcp-network, mcp-team-info-sync and
mcp-team-presentation.

The standalone item fixture now restores the original safe position between
physical pickups and holds position during the stationary-healing check. This
prevents mobility-assist movement or walking off a spawn ledge from changing
that check. The updated standalone run passed 108/108; the earlier dedicated
remote run passed 108/108 plus all 31 lifecycle assertions.

### Native Buster upgrade eligibility

`BaseMM8BDMWep` forbids `CustWepClassBase` with `+INVENTORY.RESTRICTABSOLUTELY`.
`BaseMM8BDMCustWep` remains restricted to `CustWepClassBase`. The thirteen
registered Buster weapons opt into `MegaManUBuster`, which allows the stock
Mega Man and the MegaManU class family. The upgrade item pickup and use paths
check for the exact standard `MegaManU` class. Rush Bike keeps its stock
pickup behavior.

The weapon definitions keep their stock actor names for v6c's movement and
weapon helpers. The shadow files under `actors/inventory/buster/` preserve
the stock primary states and add MegaManU's M2 and Reload dispatch at the
weapon's own ready states. `tools/check_native_buster_policy.py` guards the
base restrictions and the explicit Buster exception.

### High-slot stress (2026-10-29)

`tools/mcp/high-slot-stress-test.mjs` starts a 64-slot dedicated LMS server with
`sv_maxclients` and `sv_maxplayers` 64, connects one real client, queues 63 bots
during a 60 s LMS countdown, then reloads the map with a console `map` command.

A v6c run reached max player slot 63 with 62 survivors and 1 boss before the
reload. The server stayed alive through the roster and the reload with no ACS VM
fault, and the reloaded MMDOM01 round rebuilt a high-slot roster (max slot 61,
`gameover` 0). Bots are re-added after the reload because a console map change
does not guarantee that the roster survives. The probe is registered as
`mcp-high-slot` in the full gate.

### Optional addon profiles (2026-10-29)

Built `out/teampresentation_addon.pk3` from `examples/teampresentation_addon`
and ran the presentation gate in addon mode with the
`mm8bdm-v6c-teampres-addon` profile. The example class `UHExampleTerrance`
resolved to `Example Terrance` / `EXTPMUG` / `EXTPICN` with no Unholy source
edit, and the addon run passed. The first two runs failed the identity check
because one cache dump caught a valid boss-morph transient where the actor class
and the authoritative role had not converged. The test now re-dumps the cache and
re-reads roles for up to eight attempts; both the addon run and the base
`mcp-team-presentation` gate check pass. The `mm8bdm-v6c-full` profile (damage
display, Underworld Radio music, hitvoxel) also completed a real startup with no
compile or fatal error and a clean quit. This proves startup compatibility, not
that every addon feature was exercised.

### Copy-weapon v6c parity (2026-10-29)

The Unholy MegaMan copy weapons were copied from the v6b base game and then
edited for Unholy. They now follow the v6c base game behavior and base values.
The port keeps every Unholy-specific mechanic.

Scope: all files under `src/actors/classes/survivors/megaman_copyweps/`.
Staged `mm4/pharaohshot.dec` and `mm8/waterballoon.dec` changes were the
reference example. The remaining files were ported the same way.

Method:

- For each file, compare the matching v6b and v6c reference file under
  `actors/inventory/mm*/`. Apply every v6c change that the Unholy file owns.
- A `replaces` actor owns all of its properties and states, so it takes every
  v6c change. An inheriting actor takes only changes to the properties and state
  labels it declares.
- Damage stays on the Unholy x10 convention: a base damage N becomes
  `CallACS("uh_TodayDmgMul", 10 * N)`. A value that already differs from the
  base is Unholy-tuned and stays.
- Plain values (speed, radius, height, reaction time, durations, ammo counts)
  follow the base only when the Unholy value still matched v6b.
- Base-only actors (`*_Respawn`, `*_Marker`, native ammo, arsenal bars) are
  never copied into the Unholy files. New v6c base actors that the port needs are
  added to the frozen baselines in `tools/check_actor_contracts.py` and
  `tools/check_asset_references.py`.
- Large redesigns were rebuilt in the Unholy files: `mmv/breakdash.dec` (v6c
  charge/attack flow; the base attack custom inventories spawn Unholy
  replacements of `BreakDashCheck1` to `BreakDashCheck3`), `mm2/crashbomb.dec`
  (v6c latch projectile), `mm8/flamesword.dec` (v6c slash flow with scaled
  hitbox and afterburn damage), `mm10/watershield.dec` (v6c orbiting spawner and
  damage-scaled blobs), `mm5/gravityhold.dec` (v6c spawner chain with scaled
  explosions) and `mm3/searchsnake.dec` (v6c spawner/crawler chain).
- `mm1/rollingcutter.dec` takes the v6c pierce limit, merged spawn frames and
  TID teardown.
- `ClassBaseUH00` now inherits native `ClassBase1`; UH layers still precede
  the stock custom slots. Native `goto` destinations remain bound to native
  states, so UH10 keeps adapters for Gravity Hold and adds the missing Skull
  Barrier, Rock Kick, Roll Swing, Rush Bike and campaign copy-Flame Sword pain
  paths. These run native effects and then UH pain bookkeeping. Native-only
  death paths also get adapters so they retain UH death cleanup. The redundant
  early `Pain.GravityHold` alias is removed; its effect-to-UH adapter remains.
- `JUMPCANC` must run the nonspecific movement hooks for bots too. Skipping
  their entire movement loop leaves `IsGrounded` unset, so Gravity Hold takes
  its airborne branch and pushes grounded bots into the floor. Bots now run
  the passive hooks every tic; UH bot AI still owns their jump input.

Intentional deviation kept (Unholy mechanic):

- `mm1/oilslider.dec` keeps the Unholy ride system instead of the v6c slide
  states. Only its assist icon follows the v6c original (`OILBRD` and
  `OILBROUT`).
- `mmv/breakdash.dec` restores the v6b Break Dash mechanic that v6c
  removed: a fully charged dash that strikes a player keeps the charge. The
  `BreakDashCheck3U` hit returns `BreakDashHit` to the shooter, and the Recoil
  state then restores the charge instead of clearing it. The retained state
  keeps the charged hand sprites and colour cycle running without M1, and it
  clears the charge when the ammo left is below the full-dash cost. The Fire
  state checks the carried charge first, so the next shot starts at the
  matching charge tier instead of the uncharged one.
- Per-weapon Unholy damage tuning, ready regeneration
  (`uh_CopyWepReadyRegen`), the `uh_SurvivorProperty` movement wrappers and the
  ammo-spend proxies stay.

Verification: `python3 tools/gate.py --smoke` passes 35 of 35 checks, including
the DECORATE actor/label contract and the ACS compile. `python3 tools/gate.py
--meta` passes. `out/build.pk3` was rebuilt and validates.
`tools/mcp/smoke-test.mjs` starts the v6c profile with no compile or fatal error
and reports a valid player state. The changed weapons were reviewed file by file
against the reference diff.

## Completion status (2026-10-29)

The acceptance items are verified.

- Minimal v6c load: `mcp-smoke` passes, and the full gate passes 41 of 41 checks
  in 908.78 s.
- Core LMS behavior: the 36-assertion lifecycle scenario covers round start, boss
  morph and weapons, the cancellable settlement window, revival cancellation,
  disconnect and spectator reconnect, the final result commit and MM2DW1 to
  MM2DW2 progression.
- New maps and items: all six added maps load; native item behavior passes
  108/108; shared ammo capacity passes its 30-assertion probe and 54096-case
  oracle; the 64-slot high-slot and map-reload check passes.
- Dedicated-client synchronization: `mcp-network`, `mcp-team-info-sync`,
  `mcp-team-presentation` and `mcp-high-slot` pass in the full gate.
- Audits: DECORATE replacement inventory, ACS override inventory, native buster
  restriction, frozen asset baselines, presentation addon and full-profile
  startup.

All 181 existing embedded map WADs changed in the v6c rebuild, so "changed
existing arenas" is covered by representative in-engine runs: MM2DW1 and MM2DW2
in the LMS scenario, plus the six added maps. Loading all 181 maps is not part of
the acceptance.

Optional remaining work: a real-client native-body diagnostic for the five
adaptive buster upgrades. The restriction policy itself is guarded statically,
so this is not required for the acceptance above.


## Projectile class colors (2026-10-30)

The v6c projectile hooks call `core_projtransgive` directly. The previous UH
class-color branches lived only in `ProjTeamColor2`, so ordinary projectile
spawns bypassed them and the native team-mode guard terminated coloring in LMS.
The v6c entry point now selects the UH class palette when native team coloring
is inactive. Legacy inventory callers delegate to the same entry point.
Native team coloring retains priority, including the v6c `user_translateLikePlayer`
translation argument. `user_NoTranslation`, the owner's
`NoProjectileTeamTranslation`, and the class-only `user_NoClassTranslation`
opt-out remain effective. The first Shiny Mega Man palette (slot 6) now also
ignores the client team-color toggle, as the other class palettes already did.
The existing Decoy rail helper remains in place for effects without an owner.

The entry point separates eligibility (`CanTranslateProjectile`), palette
selection (`TeamProjectileSlot` and `uh_ProjectileClassSlot`), and translation
base selection (`ProjectileTranslationBase`). `paletteSlot` denotes a palette
index rather than a team identity. Named UH class-slot constants cover lookup,
client-toggle policy and the Decoy rail helper; `IsClassProjectileSlot` keeps
the legacy four-argument setter's slot classification explicit.

Validation: the smoke gate passed all 35 checks. A temporary instrumented
PROJTRAN addon on the v6c smoke profile passed 288 offline engine assertions:
six class flags, four white/black combinations and two opt-out markers, both
server/client toggle values, and both direct-script and legacy-inventory entry
points. The probe observed the actual translation id applied by the client
setter. It did not test remote-client delivery or native team-mode precedence.
The release PK3 contains the uninstrumented library.


## Player skin and jump-frame animation (`JUMPSKIN`, 2026-12-19)

`src/acs_source/v6b_overrides/corescripts/systems/JUMPSKIN.acs` now shadows the
base v6c `JUMPSKIN` library (still owned by the base `LOADACS`; absent from
`src/LOADACS`). It preserves all stock `core_skin_*` entry points while fixing
two Unholy-specific incompatibilities and adding client-side custom-class
helpers:

- **Morph-safe cache keying**: `cacheSkinInfoIfNotCached` keys each player's
  cache entry by `(GetPlayerSkin(pln, PLAYERSKIN_VISIBLE), GetActorClass(0))`
  instead of skin index alone, and bounds-checks `PlayerNumber()`. Morphing
  between classes that share the `Base` skin no longer reuses stale
  `user_jumpAnimations`, `user_runAndGunAnimations`, or `WalkAnimation_<Class>`
  results.
- **Inverted-gravity velocity**: all six rising/falling `core_skin_*` jump
  scripts evaluate `UH_Skin_RelativeVelZ()`, flipping the vertical velocity sign
  when `CeilingFlag` or negative `APROP_Gravity` is active to match `FOOTCHEC`.
- **Client-side custom air/ground helpers**: `uh_skin_gotoIfAir(kind, step)` and
  `uh_skin_gotoIfGround(kind, step)` resolve integer `UH_SKINST_*` selectors
  (mirrored in `src/actors/ConstIntList_Uacsprops.dec`) via `StrParam`, respect
  `PlayerPropertyNoJumpSprite`, resume `See` on ordinary `UH_SKINST_SPAWN`
  landings while moving (preventing remote standing glides), and run purely
  client-side through `A_ClientsideACSExecute`.

`MegaManU` (and inherited `MegaManUShiny`) now uses the v6c `MegamanCore`
`JUMPSKIN` state layout while keeping its `VivifyDelay3` → `GetWeapon` branch
and a 20-tic server-side `See` cadence (with `core_skin_gotoSpawn` returning
non-walking clients to `Spawn` after 1 tic so dedicated servers do not broadcast
`STATE_PLAYER_SEE` every tic). Ten pure-visual custom jump-frame classes
(`Qwant`, `BalladeGB`, `Juggernaut`, `JuggerbroGold`, `ElitistWaylon`,
`ProtoManBadGuy`, `OfficerJohnson`, `Archivist`, `Marksman`, `Lim`, and their
inherited Shiny variants) migrated 370 per-tic server footing transitions to
`uh_skin_gotoIfAir` / `uh_skin_gotoIfGround`; `BalladeGB`'s server-entered
`VivifyDelay8` alt-fire keeps its own `Missile_Air` state with server-side
landing exit. Classes whose jump/air states carry server-side gameplay actions
or inventory branches (`ArchArcanist`, `SumoWrestler`, `Balrog`, `KickChamp`,
`SadFaceToadMan`, `Troutius`, `TheCommandoChamp`, `Scrotoman`, `KFCDragon756`,
`NegaMan`, `ShinNegaman`) remain untouched.

Validation: `tools/check_jumpskin_contract.py` (with `jumpskin-morph-cache` and
`jumpskin-inverted-velz` mutation cases), the full smoke and meta gates, and a
live offline v6c Zandronum run verifying `MegaManU` walk/`GetWeapon`,
`Juggernaut` air/landing/`PlayerPropertyNoJumpSprite`/air-attack transitions,
and `Qwant` jump frames with zero ACS/VM errors.
