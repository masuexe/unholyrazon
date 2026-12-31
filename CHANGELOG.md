# Changelog

**English** | [简体中文](CHANGELOG.zh-CN.md)

---

## 4.2.0

- Added **Horse mEYEtus** as a playable Demoneye: sprays pressurized sticky fluid that builds a decaying assimilation bar on targets (morphing them at 100% into DLC Centaurman, Green Elf, Weak Horse, Horse Demoneyeshole, or Horse mEYEtus) and can revive a dead player onto the floor as a Weak Horse. Also added the **Horse mEYEtus** 1-vs-All Bonus Event pitting one Super Megaman against a swarm of Horse mEYEtus and their offspring, where Super Megaman's defeat guarantees another player spawns as Super Megaman Boss next round for revenge.
- Win the individual LMS round on Cold Man Stage to receive one Cold Dragoon Delivery at the start of the very next round, including bonus events. Draws award nothing.
- Sakiko now sees the band size and four recruits’ portraits in the lower left. Joining the band leaves player colors unchanged. A musical note above each visible recruit stays in place when they switch weapons. A disconnect frees the seat for the next recruit.
- Crystrap and Shiny Crystrap can now track the player tagged by their crystal eye through walls and on the automap. Invisible targets stay hidden. Press Reload to release the target.
- Clownpiece gains more health per phase, especially in larger matches. She takes half damage for the first 1.5 seconds of W4, W6 and W7 and can move and attack immediately. Survivors need the same damage as before to shorten W2 and W8.
- In **Unholy Menu → User Options → Round and Boss**, choose Unholy or map music separately for Boss battles and the last survivor. Both start with your previous Round Music choice.
- Bind **Open All Boxes** in the same menu to open the reward boxes you already carry. Boxes you win stay in your inventory for the next press. Coins, hats and throwable boxes are left alone.
- A Random Maverick now has more death tips, including lines about X9, Layer and Dual Override.
- Boss selection now stops if the round ends during preparation. Players switching to spectator mode at the start can no longer leave the game stuck trying to pick a Boss.
- New arrivals can no longer inherit a departed player’s Boss selection, place in the Boss queue or betting prize when the player leaves during the scoreboard.
- Addons can now use 50 slots each for custom item damage multipliers and opt-in Demoneye protection. Ordinary Demoneyes can still hurt one another.
- Addon authors can use 50 slots to protect allied Bosses from custom attacks in multi-Boss rounds. Boss duels and post-round friendly fire keep their usual rules.
- The PK3 now lists the original gameplay files covered by MPL-2.0 and where to get their source. If you redistribute changes to those files, share the matching source with recipients under MPL-2.0. The public addon headers and examples remain under MIT.

## 4.1.0

- Added **Horse Demoneyeshole** as a playable Demoneye (passively scatters rear shots continuously; holding Primary Fire focuses the spread and extends range) along with the **Horse Eyes** Bonus Event.
- Added **Boss-vs-Boss duel betting**: during the 12-second opening window of a Boss duel, survivors can double-tap Primary Fire, Secondary Fire, or Reload to wager on Boss 1, Boss 2, or a Draw (changeable until the window closes) to win bonus item drops in the next normal round.
- Fixed jump-frame animations staying stale after morphing between classes that share a base skin or inverting incorrectly on ceilings, and moved jump-frame visuals client-side for Mega Man and 10 other classes to reduce multiplayer network traffic.
- Fixed Shiny survivor forms occasionally failing to be recognized by class checks and resolved case-sensitive resource path mismatches.
- Turning off “Show deprecation warnings” now silences legacy addon warnings on the server and clients. With warnings enabled, named scripts without arguments now appear by name.
- When an addon removes an item, Bad LMS events that clear inventory now also clear items registered after it.
- Server hosts can run the Bonus Event self-check without resetting the map, disconnecting players or changing the next event draw.

## 4.0.0

- Fixed v6c assist items drawn via MegaMan's Reload disappearing when a survivor activates `TruePowerItem`: `uh_StripSurvivorWeps` now takes a `keep_assists` flag and `uh_shinyclassmorpher` passes `1` so Shiny survivors retain held assist items (while Boss and Demoneye morphs continue stripping them).
- Fixed missing-script error `P_StartScript: Unknown script "PBMug_Megaman"` when standalone UIX/PBSKINS is not loaded: `PBMug_MegaManU`, `PBMug_MegaManUShiny`, and `UH_PlayerAppearancePortrait` now guard the `PBMug_Megaman` delegate with `SpawnForced("PBMug_Megaman", ...)` and fall back to the shared UH portrait resolver / `UMUG_0`.
- Fixed v6c Mega Man Buster upgrades always dealing friendly fire to survivor teammates: added the 8 missing v6c Buster `DamageType`s (`RockKick`, `RushBike`, `PowerJab`, `PowerStraight`, `MegaArm`, `MegaArmHand`, `RollSwing`, `RollSwingSweep`) to `PowerProtectSurvivorBaseline` and regenerated `daily_ff_data.acs`.
- Fixed Meister Wahwee Phase 2 being unable to switch weapons (`Wahwee_W1` ↔ `Wahwee_W2`) online: routed `UnholyBossAmmo300` and `Wahwee_Cooldown` updates through server-authoritative ACS helpers in [server_power.acs](src/acs_source/classes/shared/server_power.acs) so clients mirror the switch-cooldown meter and unlock `WRF_DISABLESWITCH`, and cleared `UH_PhaseResume_F` before removing the Phase 1 weapon.
- Fixed Wonder Stone and Mini-Vile kills falling back to default obituaries: corrected `WonderStoneShot1`'s `DamageType` typo (`WanderStone` -> `WonderStone`), added `Obituary`/`SelfObituary` to `WonderStoneShot1..X` for ownerless `A_SpawnItemEx` shots, and added `HazardTag_WonderStone` and `HazardTag_MiniVileFire` for kill-assist credits.
- Fixed edge cases where 1UP (`UnholyInsuranceItem`) and other `PlayerPropertyBuddha`-based extra lives could be stripped or bypassed: `BuddhaRestore_P` and `BuddhaOff_P` now respect `PlayerPropertyBuddha`, and `ClassBase_UH10_BaseDamageTypes` adds a `Pain.EclipsePunch` adapter that routes Buddha-protected players into `Pain_Buddha`.
- PharaohMan 4MI (`Pharaohman4MI`) now clears all active curses across players on death and unmorph (unless another living `Pharaohman4MI` remains in play).
- DLC Centaurman (`DLCCentaurman`) now marks any hit target with `DLCCentaurHitFlag` (`Pain.DLCCent` / `Pain.DLCCentBomb`) so they drop a Centaur weapon or option pickup upon any subsequent death (RaThor-style), without double-dropping on direct kills.
- Self-Fire (`OnFire`) now loses 1 `OnFireItemFlag` stack (and clears `SUDDENLYONFIRE` at 0 stacks, with steam FX) whenever the burning player takes positive ice-type damage (`uh_OnFireIceQuench`).
- Restored the Unholy Unbound animated healing weapon bar overlay (`26_F_BAR` / `26_F_VAR` and Shiny `26_FSBAR` / `26_FSVAR`) for `TreeHugger` and `TreeHuggerShiny` when `PowerTreeHuggerFlag` is active.
- Made the three Destron bosses' red bullets (`DestronShotPurple`, `DestronShotBlue`, `DestronShotRed`) shootable by survivors (`UH_ShootableActor` + `+SHOOTABLE` + `-NOBLOCKMAP`, immune to Destron self/ally damage), while keeping the 2x2 white dot (`DestronVeryVerySmallShot`) unshootable.
- Added server CVar `uh_sv_dickhead_revive_delay` (0–60s, default 3s; exposed in `Unholy Server Options -> Game Rules`) so hosts can customize the Dickhead revival delay for both initial arming and delayed watch revivals.
- Shrunk `MosquitoDemoneye` (`Scale 0.6`, `Radius 8`, `Height 16`, `Player.ViewHeight 18`, `Player.AttackZOffset 6`) to match `GyromanRazorwing`-style compact mosquito proportions, and lowered `MosquitoeyeGrabber` / `MosquitoeyeDamager` spawn Z offsets accordingly.
- Restored and updated the Unholy Menu information pages (`UH_ClassHelpMenu`, `UH_BossHelpMenu`, `UH_EyeHelpMenu`, and illustrated `UH_ItemHelpMenu` via `MENUDEF.CHELP`, `MENUDEF.BossHelp`, `MENUDEF.EyeHelp`, `MENUDEF.ItemHelp`), syncing legacy and new survivor/boss/demoneye stats and mechanics, Reload tips, Jump-to-Current shortcuts, and Unbound-ordered item pages with Razon additions.

## 4.0.0-beta.261122

- Reduced client-side HUD, team-display, and network-sync CPU overhead in populated LMS matches:
  - **Generated HUD bar clearing (`UHBar_ClearAll` in [class_bars_generated.acs](src/acs_source/hud/class_bars_generated.acs) / [\_gen\_barpos.py](tools/_gen_barpos.py))**: Replaced the unconditional per-tic 145-item `SetActorInventory(..., 0)` sweep with dirty-slot tracking and single-activator `TakeInventory` cleanup.
  - **Custom bar clearing (`core_DrawBar_Clear` in [BARCLEAR.acs](src/acs_source/v6b_overrides/corescripts/api_handlers/BARCLEAR.acs))**: Prebuilt static legacy slot-flag string names once instead of formatting 256 `StrParam` strings every tic, and batched cleanup under one `SetActivator` with `TakeInventory`.
  - **Weapon bar scanning (`updateSlotData` in [UIWEPBAR.acs](src/acs_source/v6b_overrides/corescripts/systems/ui/UIWEPBAR.acs))**: Throttled the full buster/weapon inventory scan to run once every 5 tics while immediately invalidating on player, camera TID, weapon, class, or table-count changes (and forcing a fresh scan when opening the weapon wheel), and replaced the in-place `slotVals[slot][weap]--` draw mutation with a local index.
  - **Teammate display** — Reduced repeated updates to portraits, health, armor and ammo. Fixed location caching in the native teammate bar.
  - **Scoreboard mugshots & TLMS overlay ([MUGSHOTS.acs](src/acs_source/v6b_overrides/corescripts/systems/MUGSHOTS.acs), [tlms_display.acs](src/acs_source/hud/tlms_display.acs))**: Gated `core_scoreboard_mugshots` in LMS to update only when viewing scores (`BT_SHOWSCORES`) or during intermission at a lighter cadence (`5` tics), and merged `UH_Tlms_Tick` into a single pass over active players.

## 4.0.0-beta.261120

- Fixed M-Tank (`MTank`), E-Tank (`ETank`), and W-Tank (`WTank`) issues for Standard MegaMan (`MegaManU`) and high-HP classes:
  - Fixed a 32-bit signed integer overflow in `PercentHeal` ([HELTHACS.acs](src/acs_source/v6b_overrides/corescripts/systems/HELTHACS.acs)) when `maxHealth >= 328`, which previously caused 100% percentage heals (`ETank` / `MTank`) to heal `0` HP.
  - Unconditionally registered `MegaManU` copy weapons (`*WepU`) into `8BDT` even in singleplayer or when UIX is not loaded, allowing `MTank`, `WTank`, and Energy Balancer to detect and refill copy-weapon ammo.
  - Granted `CustWepCanHoldWTank` to `MegaManU` so picked-up `WTank` items are stored in the inventory bar instead of being immediately consumed or vanishing at full ammo.
- Fixed `MegaManU` not dropping held v6c assist items on death: `UH_DropItemsOnDeath` now also drops all held `uh_megaassistactors` items (including `UH_MegaDrop*` wrappers for the four passive assists).
- Reworked `SpareBodyItem` for Unholy LMS: activating Spare Body now grants an `ELP_SPAREBODY` extra life that records the player's last safe position and revives them at full health back at that safe position on lethal damage instead of waiting for a `RESPAWN` event.
- Renamed `TimemanC`'s `Player.SoundClass` (and its `$playersound` entries) to `UHTimemanC` so CBM taunt packs targeting `TimemanC` no longer override Unholy's `TimemanC` taunts.
- Reduced online network congestion and server/client stuttering during SuperMegaman's, ShinHellbot's, ZankokunaHellbot's, and SovietFrostBite's ultimates, as well as BlueSpeciman's dash ice-shard bursts, while preserving original damage, visual effects, freeze deaths, and kill messages.
- Fixed online energy/reload meter desyncs where server-side ACS/watchers and client-predicted DECORATE states modified the same ammo meter ([server_power.acs](src/acs_source/classes/shared/server_power.acs)):
  - **CXAirMan (`UnholyBossAmmo200`)**: Moved Reload bar regeneration in `Fire`, `Altfire2`, and `CXAirMan_Ready0_P` to server-authoritative `uh_CXAirMan_ReloadRegen` to match `uh_CXAirMan_ReloadSpend`, preventing clients from staying stuck at a full bar online.
  - **Mikamo Neru (`UnholyPower500` / `UnholyPower1500`)**: Moved `Neru_W_Ready_P`, `Neru_W_NotSo_P`, and `WrathManifest_P` meter gains to server-authoritative `uh_Neru_PowerRegen` so they no longer drift against the server-only watcher drains.
  - **Lim / LimShiny (`DireEnergyAmmo`)**: Unified `Ready` regen, bot `random(...)` regen, and `Lim_AltFlash_P` consumption into `uh_DireEnergy_Give`, `uh_DireEnergy_GiveRandom`, and `uh_DireEnergy_Spend` so DECORATE RNG and `uc_LimHealth` never diverge online.
  - **PlasmaSpark (`Voltage_Stocker`)**: Moved `Fire` charge-clear calls to server-authoritative `uh_PlasmaSpark_ClearCharge` to match `uh_PlasmaSparkChargeTick`.
  - **Qwant (`MoveRelearnAmmo`)**: Moved weapon-state `A_GiveInventory("MoveRelearnAmmo", ...)` calls across `Qwant_W` and `qwant_copyweps` to server-authoritative `uh_Qwant_MoveRelearnGive` to match `copy_weapon_regen.acs` and `copy_weapon_runtime.acs`.

## 4.0.0-beta.261119.hotfix1

- Fixed an online client freeze when Standard MegaMan (`MegaManU`) presses M2 with `Bass Buster`, `Rush Bike`, or `Treble Boost`, or finishes an M2 reroll / Reload throw on any Buster upgrade: `MegaManUBuster` used 0-tic `A_Jump(256, ...) + wait` frames that looped infinitely in `P_SetPsprite` on network clients (where `A_Jump` does not jump), and `BassBuster`, `RushBikeWep`, and `TrebleBoost` now define explicit `Altfire` states for direct M2 prediction.

## 4.0.0-beta.261119

- Standard MegaMan can collect and equip all 13 v6c Buster upgrades. Upgraded attacks deal ten times their stock damage to match Unholy's 1,000 HP baseline. M2 uses the equipped Buster's secondary attack, or its primary attack if it has no secondary, during the shared cooldown. With a full meter, a fresh M2 press rerolls copy weapons and Reload throws items. Switching Busters preserves the cooldown.
- Standard MegaMan's Reload draws from all 55 registered v6c items. Thrown items become collectible shortly after landing, even during a running throw. Power Generator, Damage Absorber, Exchanger, and Energy Balancer Neo activate on pickup.
- SuperSpeciman's Reload healing can now exceed max health.
- Kamikaze Demoneye has a new alternate taunt voice line.
- Added a new death tip to `The Luser` pool.

## 4.0.0-beta.261117

- Reduced online network traffic and server/client CPU stalls during Qwant's `Ice Beam` (`IceBeamWep` / `QwantShiny_IceBeam_W`) and Morshu's ultimate (`Morshu_W`):
  - Converted pure-visual `Ice Beam` trails (`ICELAZORTrail1`, `ICELAZORTrail2`, `S_IceBeamTrail1`, `S_IceBeamTrail2`) to client-side (`BasicClientSide`) actors with spawn-time velocity scaling, and restored `Ice Beam`'s own kill obituary (`ICEBEAM` / `S_IceBeam`) instead of falling back to `BasicFastProjectile`'s missing-obituary message.
  - Moved Morshu ultimate bomb/debris explosion visuals and sounds (`MorshuBombLiteExplosionFX`, `MorshuBombDebrisExplodeFX`) plus `MorshuBombDebrisFX` back to `BasicClientSide`, removed unneeded `+USESPAWNEVENTSCRIPT` hooks, unused `Scale 5.5` on `ForcedNegotiationHitbox`, and per-death `ThrustThingZ`/`A_ChangeFlag("NOGRAVITY", 1)` network broadcasts on ultimate-only projectiles while preserving damage, timing, and custom obituaries.

## 4.0.0-beta.261116

- Fixed Unholy LMS friendly fire dealing zero damage before, during, and after rounds on servers where Zandronum's native `teamdamage` remained at its `0` default: Unholy LMS friendly-fire scaling (including daily friendly-fire pools, unprotected teammate item hits, and post-round settlement) now uses its own `uh_sv_teamdamage` server setting (`Friendly Fire Scalar` under **Unholy Server Options → Game Rules**), defaulting to `1.0` (`0` disables Unholy friendly-fire damage, `0.5` halves it, `1.0` deals normal damage) while leaving native `teamdamage` untouched for native team modes.
- Fixed Party Balls showing the generic assist item icon instead of the Party Ball icon on the automap, and added missing Party Ball respawn indicator definitions.
- Players with X-Ray Vision (such as two-player X-Ray, Lin, or bonus-round X-Ray) now see revealed targets marked on the automap while viewing the map, and both X-Ray nametags and X-Ray automap markers now automatically disappear while a target is cloaked or invisible.
- Fixed Infinite Rocket, Infinite Rubber Band, and Infinite Football missing their red item frames: their inventory icons, item-wheel icons, world pickups, and automap markers now use dedicated red-bordered sprites.
- Fixed Killer Box Demoneye and Golden Killer Box Demoneye icons appearing shifted off-center in the item wheel.
- During loss-streak Mercy rounds, the `"Prepare yourselves!"` banner now appears in light blue instead of yellow.
- Using Air Strike Beacon with a Spread Rune now drops three meteors sequentially instead of all at once, and any remaining meteors continue dropping at the user's death spot even if the user dies mid-sequence.
- Fixed Eden's Damocles sword vanishing instead of falling when Eden dies while holding Damocles: the sword now drops to the ground on death and remains planted as a continuous area hazard.

## 4.0.0-beta.261115

- Synchronized first-person weapon HUD hands, boots, and sword graphics with MM8BDM v6c: added 18 v6c-proportioned base hand, kick/boot, and held-weapon sprites (`BasicHandV6C`: 12 `W_HV*` poses + `6V00W0`/`6V00X0` boots + 4 held-weapon poses `V_HVV0`/`V_HVX0`/`V_HVY0`/`V_HVZ0` derived from v6c `BUSHS0` Rolling Cutter, `BUINA0`/`BUSHJ0` Metal Blade, `BUSHA0` Shadow Blade, and `SCRHA0` Screw Crusher, plus `W_HYA0..J0` duo-hand composites), updated `BasicSword` (`U_HDA0..O0`) sprites, and realigned all eligible Survivor, Shiny Survivor, and Boss kits (including `849` updated and `15` added `TEXTURES` composites across whole-kit sword/hand/boot/held-weapon families including `Kate_W`/`KateShiny_W`, `CaptainBlitzkrieg_W`, and `JoeOfDuty_W`, decoupled `6G51`/`7G50` Zangief entries preserving `6G50D0`/`E0` for `TEXTURES.bars`, and Eden's split wide-arm fire frames `6H59 Q/R/S` in [Eden_W.dec](src/actors/classes/survivors/Eden_W.dec)), while preserving non-v6c custom-gesture kits (`PartyBomber_W*`, `Raider_W*`, `Electrician_W*`, `Rogue_W*`, `MegaMan`/`megaman_copyweps`, `FinalSampi` `8L02`, `ScrotoStuntDouble` `9I13`) on their original kits.
- Remapped the wrist-divider color index (`8`) on unified-color v6c hand and held-weapon HUD kits (`89` `TEXTURES` composites) to the cuff highlight (`192`) target for seamless wrist highlights while preserving independent seam coloring on two-tone glove/cuff kits.
- Updated all 31 v6c hand, held-weapon, and sword base sprites (`16` `BasicHandV6C` `W_HV*`/`V_HV*` + `15` `BasicSword` `U_HDA0..O0`) to MM8BDM v6c's two-tone `195`/`204` wrist connector ring shading in place of flat `195` (keeping `TEXTURES` translations untouched so unremapped `204` renders directly).
- Synchronized Qwant's copy-weapon HUD frames with MM8BDM v6c: switched `Bullet Seed`'s `Select`/`Deselect` states to `6H1E A`, updated `Rapid Spin`'s startup animation to `TOPH BBCCD 1` / `TOPH E 1` frames, and aligned `Flame Tackle` (`FTAT*`) to `SCLA*` dimensions and offsets.
- Breaking a Zako Box now bursts bouncing energy orbs that transform into enemies upon landing, bouncing out of tight corners or crowded spots (and falling back to smaller enemies in cramped spaces when needed) so all five enemies reliably appear instead of failing to spawn near walls or when multiple boxes or enemies stack together.
- Separated Standard MegaMan's (`MegaManU`) weapon and assist draws: M2 now rerolls copy weapons only while keeping held assist items (`Assists Per M2` / `rz_sv_mega_m2_item_count` removed), and Reload plays a hand-throw animation to toss drawn curated v6c `+INVBAR` assist items onto the ground in front of MegaMan (`Assists Per Reload` / `rz_sv_mega_reload_item_count`) without stripping held copy weapons or assists; any player below capacity (including Survivors, Shiny Survivors, Bosses, and Demoneyes) can pick them up, while uncollected drops blink in the final 3 seconds and despawn after 30 seconds (`1050` tics).

## 4.0.0-beta.261113

- Fixed Mosquito Demoneye failing to activate flight after spawning (`uh_EyeFlightPit` now tracks Demoneye ownership separately from Boss watchers) and ensured hover flight and stamina state clean up properly on death, unmorph, and Dickhead revival.
- Reduced online UDP traffic spikes on v6c during Boss ultimates and heavy projectile spawns: replaced v6c `HF_PROJ` spawn-hook `Thing_ChangeTID` calls in `DTADDR`/`uh_corereplace` with TID-free pointer checks, moved Boss ultimate visual/fader effects (`SuperMegaman` Endless Beam, `ShinHellBot` Molten Fireball/Waves, `ColonelKachidonga` Charged Blunderbuss/Cannon) to client-side actors, and replaced `VoidWalker`'s Razing Ray pinpoint spawn loop with a client-side beam plus a single fast ray projectile.
- Standard MegaMan (`MegaManU`) can now draw curated MM8BDM v6c `+INVBAR` assist items via both M2 (alongside copy weapons, default 1 assist via `rz_sv_mega_m2_item_count` / `Assists Per M2`) and Reload (rerolling assists while keeping current copy weapons, default 2 assists via `rz_sv_mega_reload_item_count` / `Assists Per Reload`), balanced across mobility/escape (14) and combat/defense (6) buckets with unowned-first selection and `0` disabling the respective draw/Reload. `MegaManU_W` shows a Reload HUD icon while `rz_sv_mega_reload_item_count > 0` (hidden when `0`), and all 7 damaging v6c assist projectiles (`BeatSupportProjectile`, `EddieBomberBomb` direct + explosion, `ReggaeCan`, `TrebleShot`, `TangoAttack`, `SuperArrow`, `WireAdaptorHook`) are scaled 10x for Unholy's 1000 HP baseline.

## 4.0.0-beta.261109

- Fixed the remaining enemy/ally counts overlapping the follow-player text while spectating.
- Permanent-flight bosses (Purple/Blue/Red Destron, Higlur) and Mosquito Demoneye now drain hover stamina over damaging pits like Misery: stamina depletes while hovering above a pit, flight cuts out when it runs out so they fall in, and stamina refills after leaving the pit. Unlimited flight height is unchanged.
- Overhauled Void Walker's Phase 2 as a tribute to *Super Mario RPG* and its Switch Remake (Culex 3D): switched the Phase 2 body to a 3D voxel appearance, updated skill names and obituaries to the Remake localization (`Hot Shot`, `Fire Saber`, `Flare`, `Light Bubble`, `Static Electricity`), added Culex 3D crystal death buffs (`Nimble Force`, `Valor Force`, `Magic Force`, `Vigor Force`) and orb pain sounds, and reworked the behaviors, visuals, and sound effects of Phase 2 spells (`Blast`, `Boulder`, `Storm`, `Water Blast`, `Sand Storm`, `Crystal`, `Ice Rock`, `Solidify`, `Blizzard`, `Petal Blast` & Mushroom status, `Hot Shot`, `Fire Saber`, `Flame`, `Flame Wall`, `Flare`, `Flame Stone`, `Dark Star`, `Shredder`, `Meteor Blast`, and `Final Claw`).

## 4.0.0-beta.261105

- Added the Mihato picture and infinite Rubber Band, Football, and Rocket to the item wheel. Selecting another item now works when one of these is selected in the inventory.
- The bottom HUD now shows TLMS-style ally and enemy counters, for example "3 enemies 7 allies left". Unholy teammates no longer count as enemies, and the line shows "allies dead" when no teammate remains. Dead players, spectators and free slots do not count.
- Teammates now show the ALLY icon above their heads, like TLMS. The icon follows the head, disappears on death or role change, and obeys the engine icon settings.
- Both displays use the same side relation as the teammate bar. New user options "TLMS Counters" and "ALLY Icons" are in the Teammate Bar menu, and each one works without the bar.
- Addon creators can opt ordinary Survivor classes into the daily class friendly-fire pool; truepower/shitpower forms remain protected.

- Standard Qwant, Nega Man, and Decoy Bot now each have 6–10 daily friendly-fire weapons. Three other standard Survivor classes are selected for friendly fire each day. Hosts can adjust the counts or disable either pool; damage follows `teamdamage`. Existing harmless grabs, throws, and slide kicks remain harmless to teammates.
- Unholy LMS friendly-fire damage now follows Zandronum's `teamdamage` multiplier, including daily friendly-fire weapons. Use `0` to disable damage, `0.5` for half damage, or `1` for normal damage; the engine default is `0`. Daily eligibility and harmless teammate interactions still apply.
- Automap S/B/E icons now follow each player's colors, making Boss colors visible on the map.
- Player automap markers now use v6c's native arrows with the Unholy S/B/E icons. Removed the dotted direction rays that could cover player icons; markers follow the native automap display options.
- Fixed F-Beast failing to gain rage when taking damage, preventing Primal Beast-Over from charging.
- Killer Box Demoneye and Golden Killer Box Demoneye now display their own distinct red-eyed icons in the item wheel and inventory instead of falling back to the ordinary Box Demoneye icon.
- Fixed map victory music overriding Unholy's result jingle after the v6c migration, including games with no time limit. Later map-music switches still follow the remaining-player and time rules.
- Fixed spectators continuing to twitch and spin in place after Morshu's ultimate ended.
- Fixed Dickhead revival turning players into ordinary Demoneyes during the MLG eye minigame. All-eye minigames now preserve their selected eye type and event effects after revival.

## 4.0.0-beta.261104

- Fixed Oil Slider showing two assist HUD icons while riding; only one fuel indicator is now shown.
- Urine Bottle now deals half damage to Survivor teammates and applies its damage vulnerability effect. Bottles thrown by Bosses deal full damage to Survivors.
- Bosses now receive the same six-second speed boost as Survivors when using Unholy Water, including its automatic-use pickups.
- Bosses now also receive Mountain Dew's six-second reverse movement boost, including its automatic-use pickups.
- Restored Deadly Firearms' v7a machine-gun icon in the assist HUD.
- Void Walker survives its first lethal hit to enter phase two, restoring all four elemental orbs and unlocking the core weapon in Slot 5.
- Void Walker's Wind Orb Lightning Orb now fires a single high-speed projectile using Spark Shock visuals. On hitting a target, it envelops them in a persistent electric cage that warps with their movement for ~1.5 seconds, dealing periodic shock damage ticks.
- Void Walker's Wind Orb Light Beam is now a large translucent bubble that floats forward a short distance and bursts. Every enemy survivor caught in the burst takes 30 damage and is sealed inside a Bubble for 2.5 seconds: the player cannot move, attack, or turn the camera until the bubble breaks or expires.
- Removed Void Walker's bright charge sparks from the Wind orb's primary and secondary attacks. The sparks flickered every tic while charging, which is a photosensitivity hazard; the charge stage is still visible on the weapon frame and the HUD charge icon.
- Void Walker's Wind Orb Static E! is no longer a radial spark burst. It is now a screen-wide discharge that strikes every enemy survivor within 4096 units three times for 18 damage each, without a line-of-sight check, so walls and cover cannot stop it. A flash covers the boss and each victim is marked with electric sparks.
- Void Walker's Wind Orb Electroshock now locks onto the closest visible enemy within 1024 units. Sparks rain onto the target as a brief warning, followed by a vertical lightning bolt strike (70 damage) and an enclosed electric ball that tracks their movement for ~1.1 seconds, delivering four 15-damage shock pulses (total 130 damage). If no enemies are in range and sight, the strike descends 400 units in front.
- Added Void Walker's complete second-phase spell selection. Primary attacks are free, secondary spells use boss ammo, and Reload uses rage:
  - Wind: Lightning Orb / charged Electroshock; Bolt / Light Beam / Static E! secondary charge stages costing 30 / 60 / 90 ammo; Petal Blast ultimate turns hit survivors into mushrooms for three seconds.
  - Earth: Blast / charged Boulder; Storm / charged Water Blast; Sand Storm ultimate.
  - Water: Crystal / Ice Rock / Solidify as primary charge stages; Diamond Saw secondary; Blizzard ultimate.
  - Fire: Drain / charged Mega Drain; Flame / charged Flame Wall; Corona ultimate. Drain and Mega Drain deal damage without healing the boss.
  - Core: Flame Stone / charged Dark Star; Shredder / charged Meteor Blast; Final Claw ultimate, costing all 1000 rage. Elemental ultimates cost 500 rage.
- Diamond Saw sends two blades outward at 45 degrees, followed by two blades converging on a survivor selected from the boss's forward view. If no survivor is visible, it uses a point along the crosshair. Blades pass through walls, deal repeated nearby cutting damage and then disappear.
- Sand Storm applies five seconds of SMRPG Fear: damage dealt is halved and damage received increases by 50%. Ice attacks can chill targets; Solidify briefly freezes them.
- Shredder removes temporary shields and combat buffs without dealing direct damage or removing team protection. Countdown Meteor strikes can reduce players to one HP but cannot kill them; Meteor Blast remains lethal.
- All second-phase spells show their names when cast. Void Walker's rage meter is available across all five weapon slots.
- Fixed the missing elemental-orb health monitor when holding Void Walker's Slot 5 weapon, including during phase two.

## 4.0.0-beta.261031

- Strengthened Keep on Fire's boiling water effect: scalding now reaches all players in the same water area, regardless of distance or walls. Both the heat source and targets must still be at least half submerged; damage and the half-damage rule for teammates are unchanged.
- Added real-time elemental orb health percentage monitoring to Void Walker's HUD: displays a compact 4-orb health percentage matrix with element colors, equipped-orb bracket highlighting, <=25% critical red alert, and dead orb dimming. Orb health also appears in the UIX/v6c weapon wheel secondary meters.
- Void Walker's four elemental orbs can now be destroyed independently, with 4750 base HP plus a population bonus of 385 per additional participant (matching Void Walker's body HP and scaling), shared across the round’s Boss count. Orb HP is fixed at spawn. Losing an orb removes its elemental weapon until the next transformation; losing all four leaves a basic Void Shot. Orbs are immune while hidden and cannot be damaged by allies.
- Fixed Void Walker’s secondary-attack skill banners and notification sounds being hidden from other players and spectators online.
- Fixed Decoy Bot, Nega Man and related Shiny classes losing their projectile colors after upgrading to MM8BDM v6c, including when projectile team colors are disabled.

## 4.0.0-beta.261030

- Migrated core runtime to MM8BDM v6c. Adapted the class hierarchy to inherit native v6c ClassBase1 with dedicated pain and death adapters to ensure Unholy immunity and proper cleanups.
- Restored native v6c weapon mechanics and hit properties (Skull Barrier counter knockback, Roll Swing sweep knockback and hit sounds, Rush Bike hit slowdown).
- Synchronized Mega Man's copy weapons with v6c behaviors and baseline damage values. Established a decoupled architecture: added CoreDamageReplace for static 10x MM8BDM damage scaling (for map hazards/generic entities) and isolated copy weapons into pure _U chains to preserve daily damage multiplier scaling.
- Break Dash retains full charge state and visual FX after hitting a player, allowing an immediate follow-up dash.
- Restored in-game medals in LMS matches, taking advantage of MM8BDM v6c's native Accuracy/Precision medal suppression and 8-bit medal presentation.
- Unholy assist timers now share the native v6c assist bar stack and use the small icons. Long status lists such as multi-jump no longer overlap Deadly Firearms or other Unholy timers.
- Fixed CXAirMan's energy bars staying filled online after spending energy on his ultimate or teleport.

## 4.0.0-beta.261024

- Fixed Tidal Tito's laser trail and wave shield explosions damaging Boss teammates in multi-boss matches. Boss teammates are now properly immune to his splash damage.
- Fixed missing hazard kill credit when Zangief and other grab-and-throw users drop a teammate into a pit without dealing damage. The death message now names the thrower; credit stays active while carrying and follows the server's normal timeout after release.
- Fixed the health bar staying at a Boss's starting health when spectating online, including after dying or reconnecting. It now follows the Boss's current health even with teammate displays disabled.
- Purple Destron, Blue Destron, and Red Destron now take damage only from the small triangle on the head. Body hits show impact effects but cause no damage, and projectiles pass through the body. Head hits keep the normal damage type, armor, and kill credit.

## 4.0.0-beta.261023

- Added host-tunable MegaMan daily copy-weapon damage and friendly-fire randomization: 14 server CVars for the permutation/count salts, strides, RNG and hash constants under Unholy Server Options → Rules → MegaMan Weapons → Advanced Tuning. The local date remains the seed, defaults preserve the existing daily results, and changes apply immediately without a restart.
- Added independent host-tunable NegaMan daily copy-weapon ammo-cost randomization: `rz_sv_nega_ammo_salt`, `rz_sv_nega_rng_a`, `rz_sv_nega_rng_b` and `rz_sv_nega_hash_base` under NegaMan Weapons → Advanced Tuning, defaulting to the existing costs.
- Repeated True Power use by survivors now heals 2000 HP as well as adding 2000 maximum HP, healing up to the new maximum. Maximum HP still caps at 30000.
- Strongman countdown warnings now recover if missed and appear when rejoining during the countdown.
- Fixed unlit oil pools dealing damage when a server pit-damage override was enabled.
- Restored Unholy Book's Razon 3 behavior: a 12.5% chance of a map-wide pull during charge-up; other books keep their normal suction range.
- Eating a Dickhead now plays the standard MM8BDM item pickup sound.
- Fixed Shiny survivor portraits missing from the UIX killfeed.
- Fixed two-player X-Ray sometimes failing to show names and distances in online matches, including after joining an ongoing map.
- Fixed Unholy Insurance failing after Rogue's shield broke, causing the next lethal hit to kill him without calling the ambulance.
- Fixed a possible game crash when Half Press Hardman was in the match: once his energy bar filled, the refill could get stuck and exhaust memory.
- Fixed a possible game freeze or crash when Tropical MWS's coconut projectile exploded against a ceiling.

## 4.0.0-beta.261022

- Survivors can use True Power again after their first use; each extra use adds 2000 maximum HP without healing or repeating the transformation or power bonuses, up to the existing 30000 HP cap.
- Restored Higlur's True Power transformation into Ballade GB.
- Restored Gem Banker's rainbow portraits. Added a local Off / Slow / Fast option under User Options → Round and Boss, defaulting to Slow, for the HUD, Boss display, scoreboard, and UIX portraits. The existing weapon rainbow option remains separate.
- Fixed Shiny Aero Unit repeatedly releasing its death burst after dying.
- Fixed FFA opponents appearing in the native and UIX teammate displays and revealing their health, armor, weapons, and ammo.
- Prevented older status updates from restoring outdated automap teams or visibility rules, and stopped stale death information from revealing opponents' positions after revival.
- Restored Red Warrior's missing Reload HUD icon across all six weapon slots.
- Fixed DecoyBot sometimes spawning or respawning empty-handed online until manually switching to an owned weapon with the mouse wheel.
- Fixed THE GENERIC BOSS sometimes air-jumping without spending energy online.
- Restored the missing sound when using the Infinite Rubber Band.
- Fixed Captain Blitzkrieg's and Iron Curtain's charge bars staying on a single frame.
- Fixed True BusterMistress's boxes missing from the UIX Item Wheel, preventing players from selecting and using them through the wheel.
- Restored Business Eye's coin-burst M2 from Razon 3: at a full energy bar it spends the entire bar to scatter a large burst of high-value coins. The bar now recharges on its own, and M2 stays locked until it is full.

## 4.0.0-beta.261019

- True Power's inventory icon now cycles through its colors as in Unbound.
- Fixed Mortis extra lives failing to activate and reworked their effect: lethal damage now consumes a life, dissolves the player's body for a 1-second invulnerable pause, then heals and returns them at a random spawn point. Protection lasts about 0.5 seconds after reappearing and ends on firing input. Eating a Dickhead now grants this extra life instead of triggering the insurance truck.
- The Malt Shop's hamburger can now play the extra voice.
- Fixed survivors remaining unable to move, frozen, or retaining lingering status effects when abilities are interrupted by a morph (such as into a Demoneye) or Shiny form transition:
  - **Movement lock & freezing**: Fixed interrupted states on Miu (W1 M2), Juggernaut (dash), Archivist (charge), DecoyBot (suplex), and affected bot actions.
  - **Copy weapons**: Fixed Astro Crush, Lightning Bolt, Tengu Blade, Break Dash, Super Arm, Hard Knuckle, Charge Kick, Leaf Blade, and Rapid Spin leaving the player stuck if interrupted.
  - **Lingering flight & debuffs**: Fixed hovering, zero-gravity, air-jump restrictions, and lasting slowdown from Lim's primary fire (and DecoyBot's copy) persisting after interrupted casts, while preserving legitimate restrictions from other sources.
  - **Notes**: Existing behavior for Nega Super Arm carrying and MegaMan Time Stopper after morphing remains unchanged for now.

## 4.0.0-beta.261018

- Added automap icons for all 88 Unholy items and their pickup variants, including boxes, hats, food, and special pickups. Icons disappear when picked up and support dropped items and players joining mid-game; players and server hosts can disable the display.
- True Power's automap icon now cycles through its colors as in Unbound.
- Restored Eden's Damocles hazard from Razon 3: the falling sword deals contact damage and remains planted after landing, continuously damaging players who touch it.
- Added Boss win-rate statistics for balance checks. Every player can view the overall and per-Boss results with `uh_bossstats` in the console; the server host can clear the counters with `uh_bossstats_reset` without affecting Boss selection history.
- On MM4DIV, Moby now leaves a disguised MiniVile among the item pickups at a random spot after a short delay. (Ported from Unbound)
- Restored the MiniVile's missing sounds.
- Fixed the win/loss theme being replaced by the old battle music near the end of a round that was force-ended by the timer (the full-screen kill, including the wish and EXE endings), and the longest themes being cut short: a delayed battle-music restore no longer replaces a result theme or any newer track, and no longer plays after the round has ended.
- Fixed the map music that returns after a timer-forced full-screen kill being cut off about ten seconds later on a server that is still waiting for players: the delayed music restore now returns the map's own music, as the original Unbound mod did, instead of silence.

## 4.0.0-beta.261017

- Fixed Iron Curtain and Half Press Hardman not refilling their ammo while M2 was held in online games.
- Ordinary LMS results can switch to map boss music when later losses leave two players, or map victory music when one remains. The replacement music is no longer cut off by the previous jingle. Switching requires at least 3 or 2 seconds before the map change respectively and never extends results. Results starting with two players skip boss music; those starting with one keep only the Unholy jingle.
- Fixed remaining icon color, size, and alignment issues for Awful Box Demoneye and Super Awful Box Demoneye in the UIX Item Wheel after the previous fix.
- Fixed the arena staying dark when Zankokuna Hellbot's rage is interrupted during its build-up.
- Fixed the same dark-arena problem for Sakiko Togawa's "Sora no Musica" finisher when it is cancelled while preparing (her death, a member dropping out, and so on).

## 4.0.0-beta.261016

- Zero Boss now changes color to match the selected phase-two chip's energy bar; phase three uses cheat-form colors.
- Corrected Zero Boss phase-two music timing: the transition is silent while Zero is invisible, and the music starts after he reappears.
- Fixed Zero Boss entering phase two with only the default chip available in online.
- Restored Shadow Tricks reveal selection rules, fixing AbePenny and other special bosses appearing far too rarely.
- Slugger's M2 airdrop now damages survivor teammates.
- Clownpiece's final spell now launches its moon attack immediately on phase entry, without requiring an M1 press.
- Fixed Eden's Blue Fly hits being attributed to the fly instead of Eden, which could leave nonlethal hits out of player damage tracking.
- Added persistent host settings for automatic boss counts under **Boss Setup → Automatic Boss Count**: press Enter to type the minimum player counts for 2/3/4/5 bosses. Changes apply at the next boss selection; tiers unlock in order, and setting a tier to 0 disables it and higher tiers.
- Completed the rare "Invalid LMS Event" reward.
- Void Walker now announces elemental specials with a skill banner.
- Fixed Berserker's falling slam crediting Dixieandoff in the Obituary.
- Fixed becoming a Demoneye removing the "Prepare yourselves!" banner. The identity line now appears below it.
- Win/loss results now wait long enough for themes with a registered duration before advancing, while retaining the stop after one pass that prevents short themes from looping.
- Fixed Brick Eyes showing the round timer and its own countdown together. Only the brick countdown remains.
- Fixed Qwant's Flame Wheel hiding its charge bar behind the energy bar.
- Fixed Chieftain Tomahawk's charge bar staying on a single frame.
- Fixed Eden's stat numbers drawing under teammate info.
- Fixed infinite rocket and infinite rubber band item icon.
- Infinite football icon now uses the red outline.
- Fixed being crushed by Gutsman bosses not showing butt jumpscare.
- Tree Hugger's aura heals 20 → 30, shiny form 30 → 90.
- Purple Hero gets survivor box when he first drops to half health.

## 4.0.0-beta.261015

- Fixed short result themes (including NSF and MIDI tracks) looping during the post-round wait.
- Fixed Top Fiend's tops lingering and piling up after getting stuck.
- Sutoka now automatically opens all 4 Pandora Boxes at full Rage, granting random items without manual box use.
- Added UIX weapon wheel and weapon bar support for regular DecoyBot.
- Added the "A Random Maverick" death tip group featuring community quotes and unhinged takes, alongside new quotes added to the miscellaneous pool.

## 4.0.0-beta.261014

- Added 50 addon extension slots for coop enemies to share damage resistances and reactions.
- Added 50 addon extension slots for destructible walls, mines and other supported shootable objects, allowing addons to share damage resistances and reactions.
- Fixed Battle Time disappearing before the victory/defeat and streak messages during round settlement.
- Awful Box Demoneye now displays the correct item icon in the UIX Item Wheel.
- Fixed SuperMegaman's rage kills missing the frozen death effect.
- Fixed DecoyBot occasionally starting empty-handed until the player switched weapons with the mouse wheel.
- Fixed recruited Ave Mujica members surviving Sakiko Togawa's death; her death now kills all living recruited members and cancels the finisher if it is preparing.
- Added Isaac-style dynamic stat change indicators for Eden: when attributes increase or decrease (such as from starting items upon spawning, picking up passives, Void stat absorption, or D8 rerolls), a green `+` or red `-` delta hint appears next to the modified stat for 2 seconds.
- Adjusted Eden's vertical stat HUD placement to the right of the health and energy bars.
- Fixed SadFaceToadMan remaining unable to move in phase two when the phase transition interrupted a normal rain attack.
- Fixed `ub_LMS_EventTime` entering an infinite reward retry loop when the last survivor died, disconnected, or lost their pawn, triggering `Runaway script` / `Bad script definition` errors and disconnecting players.
- Fixed MM2 Telly enemies visually glitching with incorrect animation frames while rotating.

## 4.0.0-beta.261013

- Fixed multiplayer jump gauges staying full for Redead Guts, GutsBuddy, and Russian Guts. Ammo spent in Flash states or immediately after server-controlled weapon branches now synchronizes the actual remaining amount; applied the same fix to other affected bosses, normal/shiny survivors, and copy weapons while preserving costs, charge timing, and infinite-ammo rules.
- Added configurable NegaMan daily copy-weapon ammo multiplier bounds `rz_sv_nega_ammo_mul_min` / `rz_sv_nega_ammo_mul_max` under **Unholy Server Options → Rules → NegaMan Weapons**; defaults remain 0–2, with decimal, fixed-multiplier and zero-cost support. Settings take effect immediately, including registered addon weapons; the existing randomization toggle restores original ammo costs when disabled. See [NegaMan Daily Ammo Cost](docs/server-gameplay-cvars.md#negaman-daily-ammo-cost).
- Fixed severe screen flashing when spectating Plasma Spark in first person.
- Fixed an issue where Eden's Ipecac tear projectile explosion effect would not display in multiplayer.
- Added a server toggle `uh_sv_postroundfriendlyfire` (enabled by default) under **Unholy Server Options → Game Rules → Friendly Fire After Round End**; uniformly covers survivors, bosses, and demoneyes across settlement delays, round completions, and native LMS victory sequences, including Bonus Event friendly-fire protection overrides.
- Enabling post-round friendly fire no longer grants post-round team invulnerability, preserving character innate defenses; cancelling settlement to resume battle or turning off the CVAR restores previously stripped protections, discarding stale player snapshots upon death, revival, morph, or disconnect to prevent erroneous restoration.
- Fixed an issue where players grabbed by Zangief could not use items after morphing (e.g. into a Demoneye); grab-inflicted item restrictions are now stripped on morph while preserving restrictions from other sources.
- Restored Razon 3 Zangief Atomic Buster AltFire2 charge pull ability: max pull force 25 (normal) / 50 (shiny), 250 unit radius with distance falloff; added server boolean toggle `uh_sv_zangiefpull` (default true) under **Unholy Server Options → Game Rules → Zangief Charge Pull**, taking effect immediately on the next charge pulse. See [Class Mechanics: Zangief Charge Pull](docs/class-mechanics.md#1-zangief-charge-pull-altfire2).

## 4.0.0-beta.261012

- Restored Razon 3 automap player positions, heading indicators, and 5-second death markers using client markers and existing team snapshots; displays self and teammates while alive in normal rounds, self-only during special events, and all living players while dead/spectating; supports singleplayer and remote standalone clients (note: listen server hosts do not display locally).
- Added server unlock policy setting `uh_sv_sbe_unlockmode` for SinfulBusterExpert: default `0` uses Unbound rules (starts with W1–W7, unlocks W8 at <= 40% health); `1` retains progressive health loss unlocks. Configurable in **Unholy Server Options → Boss Setup → Weapon Unlocks**, evaluated during each morph. See [Server Gameplay CVARs: SinfulBusterExpert Unlocks](docs/server-gameplay-cvars.md#3-sinfulbusterexpert-weapon-unlock-policy).
- Added cancellable round settlements for standard Survivor vs Boss/Demoneye rounds: when opposing sides become alive again during the settlement delay, the current outcome is cancelled, battle resumes, combat BGM and remaining timer are restored, and a cancellation alert is displayed; native LMS victory sequences, special events, and forced ends follow their standard flow.
- Win/loss outcomes and streak counters now display immediately when settlement begins; cancelling settlement rolls back streaks and clears victory banners; streak rewards and other round rewards are granted only upon final confirmation.
- Added server toggle `uh_sv_resumeonrevive` (default true) under **Unholy Server Options → Game Rules → Resume Battle If Enemies Return**; disabling it restores legacy termination behavior, taking effect on the next outcome evaluation. See [Round Settlement](docs/round-settlement.md).
- Fixed 9 active items erroneously classified as passives and missing from the UIX item wheel:
  - Super Mystic Tank, Unholy Insurance, Dickhead categorized as Recovery.
  - On Fire, Ztar, Demoneye.exe Wishing Star, Ass Counter Device categorized as Offensive.
  - Periwinkle Tank categorized as Buff, Invincible Candy categorized as Defensive; both displayed in the wheel Misc category.
- Fixed an issue where Lim (including Shiny) could not move after morphing into a Demoneye while casting M2 standing.
- Improved warning banner text color for 1-minute round warning and forced end alerts (changed from dark red to prominent yellow/orange-white), avoiding misidentification as a Boss rage alert in dark maps.

## 4.0.0-beta.261011

- Streamlined Star Force Mega Man (`WarRockStelar`) controls: M1 dedicated to Buster, M2 dedicated to Shield, Reload activates Battle Cards sequentially (hold to continuously execute queued cards across animation cooldowns); Mouse Wheel Up draws 6 cards when custom gauge is full, Mouse Wheel Down toggles Lock-on; both wheel inputs return automatically to combat weapon with a shared cooldown. See [Class Mechanics: Star Force Controls](docs/class-mechanics.md#2-star-force-mega-man-controls--battle-cards).
- Added Lock-on HUD status indicator for Star Force Mega Man.
- Updated Star Force Mega Man's Ammo2 card gauge to a custom gauge assembled from MM8-style tiles.
- Fixed card queue shift logic reading index 6 in a 6-card hand; an exhausted hand now clears cleanly and stops continuous firing without automatically drawing a new hand.
- Fixed an issue where Dickhead projectile throws were blocked by shields.
- Fixed an issue where Bosses taking damage in Boss FFA could not build Rage.

## 4.0.0-beta.261010

- Optimized input responsiveness for Shin Negaman, Alpha, and AlphaEX where continuously holding M1 prevented Reload input when resources were full; restored Shoryuken response windows during Alpha/AlphaEX triple-slash transitions and standard secondary attack recovery.
- Fixed an issue where Mega Man's Gyro Attack, Black Hole Bomb, and Spread Drill did not automatically regenerate energy.
- Fixed `strlen called with invalid string argument` engine warnings during map loads, boss morphs, and phase mugshot queries: teammate bar initializes cache before sync reception, Decoy weapon cleanup skips unassigned records, and phase mugshot query verifies record existence; patched missing WEPHIDE string check in the required base fix without modifying external packages.
- Optimized single-boss rule storage `uh_sv_bossrules`: long configs are saved in multi-line INI format to prevent 256-byte line truncation while preserving 256 rules and 16,384 character capacity; `uh_boss_export` outputs chunked commands compatible with 4096-byte `exec` line limits for `.cfg` execution. See [Boss Selection Settings](docs/boss-selection-settings.md).
- Morshu can now cast rope with Reload during bomb lifting, throwing, and recovery without interrupting weapon actions.
- TropicalMWS can now cast ultimate ability with Reload during skateboarding, shooting, and recovery.
- Fixed erroneous `RCON set …` notifications during automatic random Boss Events; notification now only appears when explicitly forcing a Boss Combo or setting event counters.
- Removed the extra 3-second post-phase invulnerability on Clownpiece, preserving protection only during health recovery and weapon switching; boss is immediately attackable when the next phase begins.
- Added round timer adaptation for Clownpiece's 6 phases: dynamically budgets remaining round time across phases while keeping phase countdowns fixed; added server options `uh_sv_clownpiece_autotime` (default true) and `uh_sv_clownpiece_w2_time` / `uh_sv_clownpiece_w8_time` (default 30s each, range 1–300s) under **Server Options → Boss Setup**.
- Adjusted Clownpiece W2/W8 spell card mechanics: Boss takes no damage; survivor damage converts into phase timer reduction (up to 50% max reduction); HUD displays total seconds reduced; team/environmental damage yields no reduction; preserves spell card bonus condition when no survivors die.
- Buffed Mosquito Demoneye: latching bite base damage and self-heal increased from 25 to 40; added 80% damage reduction while latched.
- Fixed an issue where Shiny KickChamp's energy bar remained fixed without displaying slide/dive consumption.
- Fixed missing PingButton compatibility bytecode in release build packages causing player pings to be visible only to self in standard LMS.

## 4.0.0-beta.261009

- Added server read-only diagnostic commands `uh_boss_check <actor>` and `uh_boss_pool [tier]`: inspect eligibility, player count thresholds, pick counts, repeat bans, weights, and empty pool fallback states for specific bosses or tiers (common/rare/special/ultra/ex or 1–5). See [Boss Selection Settings](docs/boss-selection-settings.md).
- Added per-boss rule configuration commands and archived storage `uh_sv_bossrules` (16,384 char capacity): override `mode` (random/forced/disabled/inherit), `weight` (1–1000000), `minplayers`, and `maxplayers` (0–64); provides `uh_boss_set`, `uh_boss_show`, `uh_boss_reset`, `uh_boss_list`, `uh_boss_export`, `uh_boss_reload`, and `uh_boss_save`. See [Boss Selection Settings](docs/boss-selection-settings.md).
- Added server CVARs for Boss selection strategies and probabilities: `uh_sv_bossselectmode` (0 least-frequent priority with weighted tiebreak / 1 pure weighted random), `uh_sv_bossavoidrepeat`, `uh_sv_bossavoidduplicates`, `uh_sv_bossforcedplayerlimits`, `uh_sv_bossrarelimit`, and `uh_sv_bossshadowchance`; added conditional full-pool tier probabilities `uh_sv_bossfullultrachance`, `uh_sv_bossfullspecialchance`, `uh_sv_bossfullexchance`, and `uh_sv_bossfullrarechance`. See [Boss Selection Settings](docs/boss-selection-settings.md).
- Added Bonus Event server read-only diagnostic commands `uh_event_check <stem>` and `uh_event_pool`: inspect event configuration, history, pick blocks, and EX progression. See [Bonus Event Settings](docs/bonus-event-settings.md).
- Added Bonus Event selection policy and player limit CVARs: `uh_sv_bonusselectmode`, `uh_sv_bonusavoidrepeat`, `uh_sv_bonusforcedplayerlimits`, and `uh_sv_bonusexplayerlimits`; added `uh_event_policy` query command. See [Bonus Event Settings](docs/bonus-event-settings.md).
- Added per-event EX progression configuration commands (`ex_count`, `ex_target`) supporting target validation, self-reference prevention, and delayed addon verification.
- Added per-event rule configuration and archived storage `uh_sv_eventrules` (multi-line INI format): configure random/forced/disabled modes, weights, and player thresholds via `uh_event_set`, `uh_event_show`, `uh_event_list`, `uh_event_export`, `uh_event_save`, and `uh_event_load`.
- Added global Bonus Event player limit and EX threshold CVARs in **Server Options → Events** (defaults: 12 players / 3 occurrences).
- Rebalanced Bonus Event random pools: Boss FFA and Football FFA moved to no-player-limit pool; Parade, Darkness, Brick, and Mosquito retain 12-player limit; Satan Seal FFA converted to unconstrained EX version of Boss FFA (triggers on 4th appearance after 3 Boss FFAs).
- Fixed an issue where morphing into a Demoneye retained multi-jumps and wall-jumps from original classes: round start Bonus Events, Money Bait, and Money Bomb morphs now clear inherited jump tokens and heights upon initial transformation.
- Fixed Clownpiece spell card titles, timers, and bonus states not displaying on remote clients and spectators.
- Adjusted Mega Man Noise Crush phase 2 wave: checks for bounce recovery immediately upon floor collision, enabling close-range ground bouncing into phase 3.
- Oil Slider oil puddles can now be ridden by all classes: self and teammates mount directly; enemies take damage before mounting; riding operates independently of current weapon; stepping on puddles extends ride duration.
  - Pressing M1 while riding jumps off the board without consuming ammo; M2 continues shooting oil to extend ride time.

## 4.0.0-beta.261008

- Converted the following enemies to cooperative mobs:
  - Biribaree
  - Blader
  - ScrewBomber
  - Metrenger
  - KillerBullet: flies along original heading, accelerates linearly towards detected targets, and detonates upon piercing players, hitting walls, or destruction.
- Fixed an issue where Zangief (including Shiny) spawned two corpses upon death.
- Fixed an issue where DLC Centaurman Options disappeared early, became invisible, or had desynced angles on remote clients; Options now spawn and manage per-player without stealing slots across multiple Centaurmen.
- Fixed an issue where DLC Centaurman Reload did not inflict invisibility.
- Adjusted standard Time Stopper freeze: takes damage after armor calculation to unfreeze target early, restoring mobility on the next tic; initial hit does not unfreeze; subsequent Time Stopper damage does not immediately re-freeze; global time-stop branches preserve standard rules.
- Reduced Mega Man Noise Crush phase 3 explosion base damage from 314 to 50, aligning with Razon 3; daily damage multiplier, explosion frequency, and radius preserved.
- Fixed Sad Toadman phase 2 MadFire, StormFlush, and Toadgasso ultimates preventing turning: changed to movement lock only (`uh_stopplayer`), restoring aim turning and view-aligned Toadgasso dash; jumping remains disabled during casting.
- Fixed Captain Blitzkrieg ultimate energy bar desync in multiplayer where edge-case R input caused desynced activation between server and client; energy gain, deduction, and casting authority are now strictly server-governed (introduced shared helper `classes/shared/server_power.acs`).
- Added `FISHBLACKPAINT_DYE = 19999` solid black translation for ColdDragoon paint effect; removed unused ACS palette constant `POWERFLIGHT = 10680`.
- `tools/compile-acs.sh` now automatically compiles `UHCOMBDB.o`.

## 4.0.0-beta.261007

- Added match duration display to Survivor defeat screens, formatted with two decimal places (e.g. `Battle Time: 12.34s`); quick-kill rewards preserved.
- Added Keep on Fire (On Fire) boiling water effect: boiling starts ~0.5s after submerging at least half body in water; water cools down after heat source departs; scalds players within 128 units line-of-sight with `80 x fire stacks` damage every ~0.5s (teammate damage halved); replaces fire AoE damage in water with scald damage, adding bubbles, surface steam, and sound FX.
- Added `trill-pingbutton-v5h` compatibility overlay: pings, death markers, and positions visible to all players and spectators across teams in Unholy LMS; supports third-person and death cameras; targets integrate with Unholy teammate logic and portraits; PingButton must load before Unholy.
- Merged TidalManiac (and Shiny) water mine M1 into main weapon Reload, preserving energy consumption, animations, and shield branch; removed separate mine weapon; bots fire mines directly and use mine scatter / Torrent for special attacks.
- Improved TidalManiac weapon HUD animation.
- Restored Razon 3 host threshold settings: win streak, lose streak, Hell Mark, Speciman kills, Gauntlet treasure redemption, Bad LMS count, and Bonus Event round interval in **Server Options → Game Rules → Round Thresholds** (range 1–100). See [Server Gameplay CVARs: Round Thresholds](docs/server-gameplay-cvars.md#1-round-threshold-limits).
- Connected Bonus Event random selection to least-frequent priority system matching Boss selection: prioritizes events with lowest appearance count, using weights for tiebreaking; appearance counters persist across rounds and maps.
- Improved spectator join interface (Enter key): allows manual class name entry via TextField to join the match.
- Restored missing text color definitions from Unbound: added `w Ice`, `x Fire`, `y Sapphire`, and `z Teal` in `TEXTCOLO` so `\c[Teal]` and `\c[Sapphire]` render properly.
- Fixed an issue where Nega Super Arm (and Shiny) grab duration bar continued flashing after throwing.
- In Bonus Event winner boss selection, if the winner spectates or disconnects before match assignment, the chosen boss is preserved and assigned to another random living player.
- Re-categorized Qwant moves into functional slots: 2 Ranged, 3 Rapid Fire, 4 Melee, 5 Power, 6 Area/Control, 7 Defense/Support; UIX weapon bar and wheel updated accordingly.
- Removed 4-move starting cap for Qwant, supporting all registered moves and addons; move relearning replaces current move with unowned moves without consuming ammo when all moves are owned; Pharaoh Roulette and UIX wheel read full move list.
- Added server CVARs for Qwant and NegaMan opening copy weapon counts in **Server Options → Rules**: Qwant default 4, NegaMan default 3; gives all weapons if count exceeds pool. See [Server Gameplay CVARs: Opening Copy Weapons](docs/server-gameplay-cvars.md#2-opening-copy-weapon-counts-qwant--negaman).
- Fixed Mega Man's GyroAttack secondary projectiles, FireStorm fire shield, ChillSpike initial shots, OilSlider fire puddle, PharaohShot charge ball, and TenguBlade dash/slash bypassing daily friendly fire lists.
- Added friendly fire protection for `GyroChopper` and `WheelCutterSaw` when random copy-weapon friendly fire is disabled.

## 4.0.0-beta.261006

- Converted the following enemies to cooperative mobs:
  - SpaceMetall
  - FireTelly
- Changed Mega Man charge shots (stages 3 and 4) from multi-shot to single-shot; cleaned duplicate firing branches and legacy `NoWeaponsBusterOnlyFinalFlag` markers.
- Fixed BreakDash M2 and CopyVision Mega Buster firing base game 10-damage shots; updated to 100-damage `MegaShotU`; patched BlackHole, TimeStopper, SkullBarrier, and FlashStopper robot Buster branches.
- Added server setting `rz_sv_mega_m2_weapon_count` for Mega Man copy weapons granted per M2 (default reduced from 6 to 3); distributes evenly across slots; full weapon pool granted if setting exceeds pool size; subsequent M2 replaces copy weapons while preserving base Buster.
- Ported Razon 3 AFK penalties: supports On Fire, GUHU, Super GUHU, Money Bait, Money Bomb, and Random modes; added menu settings `rz_sv_noafk_item` and `rz_sv_noafk_delay` (default disabled, 60s delay, range 30–300s). See [AFK Penalties](docs/afk-penalties.md).
- AFK detection tracks button inputs, aim angles, and 3 movement axes; rotating view to search for enemies is not flagged as AFK; timers reset upon death, revival, or morph; warns 10 seconds before punishment.
- Added console alert when both mod AFK penalties and engine `sv_afk2spec` are active; set `sv_afk2spec 0` to use mod penalties exclusively.
- Added `NOINFIGHTING` flag to `GenericRobot` base class to prevent cooperative mobs from attacking each other on accidental hits.
- Ported TopFiend as cooperative mob from Razon 3 (standard and 3BC bouncing top variants); restored TopFiend spawns in mob crates.
- Added skin immunities for Mega Man copy weapons: NeedleMan skin using Needle Cannon is not forced to spectate; DustMan skin using Dust Crusher does not turn into YustMan.
- Fixed Slugger retaining pistols and crate weapons upon morphing into a boss by registering weapons in the shared morph cleanup table.
- Corrected EyelentoMajor grenade throwing animation.
- Buffed RedBaron missile explosion: primary explosion damage increased from 35–50 to 120–150; 5 secondary explosions increased from 35–50 to 80–120; explosion radii expanded from 50 to 100; secondary explosion spawn distance expanded from 0–32 to 0–200.
- Reduced Napalm Bomb nuke chance from 1/32 to 1/128.
- Added unique death sound effect when killed by Ice Wall projectile variants.
- Fixed an issue where GUHU, Super GUHU, Fortune Coin, On Fire final burn, and Damocles fell back to generic hazard death tips when lethal damage was preceded by player attacks; added dedicated HazardTags preserving the recent attacker's kill credit.
- Converted Dickhead revival explosion to dedicated `DickheadRevive` damage type with custom HazardTag; telefrag multiplier and death FX preserved; Eden Holy Mantle exemption preserved.
- Corrected SniperArmorShotU_Exile explosion colors.
- Corrected TropicalMWS_W Reload icon.

## 4.0.0-beta.261005

- When Bosses win standard LMS, boss friendly-fire protection is removed immediately upon `gameover`, allowing surviving bosses to fight post-round.
- Adjusted Atomic Fire ammo bar: charge stages 30/40 use Unbound two-color flashing; stage 50 uses v7a rainbow animation; horizontal and vertical HUDs synchronized; separated ammo FX from charge progress layers to prevent overlay corruption.
- Updated Mega Man Homing Sniper random pool classification to slot 4, Centaur Flash to slot 7; synchronized DTADD weapon registrations for UIX; daily randomized weapon IDs preserved.
- Fixed an issue where `BlackHoleWepU` ammo bar regenerated energy while greyed out; energy regeneration resumes after grey bar concludes.
- Synchronized MegaManU_W ammo bar and base skin portrait charge flashing based on charge value and client timer, matching CBM Mega Man behavior.
- Fixed Commando Bomb M2 direct hit using base game 20 damage; updated to 200 base damage scaled by daily multiplier.
- Slugger Flame Shot flames now ignite oil puddles and trigger flame death FX via `SluggerFire` damage type.
- Nerfed Slugger Flame Shot: reduced damage instances from 3 to 1 per flame, damage reduced from 15–35 to 15–25.
- Slugger airdrops display weapon letter icons upon landing and grant weapons on pickup; weapon selection rolls upon landing rather than on pickup.
- Moved Typhoon Bonus to unconstrained player count random pool matching standard FFA; remaining high-count Bonus events retain 12-player threshold.
- Fixed Typhoon Bonus startup using event ID 16 instead of Demoneye body ID 13, resolving morph failure; added startup argument validation for all-Demoneye events.
- Fixed C-Section M1 weapon HUD waiting for server jump before playing in multiplayer; added locally predicted entry point while preserving Bob’s Rotten Head throws and firing cadence.
- Ported Holy Mantle, Soy Milk, The Bible, Guppy’s Head, and Free Lemonade for Eden from Razon 3, integrating into shared item registry, HUD icons, and active charges; Shiny Eden天使 pool now draws Holy Mantle / Godhead. See [Class Mechanics: Eden Items](docs/class-mechanics.md#3-eden-isaac-item-artifacts).
- Fixed Damocles sword and line FX disappearing prematurely on remote clients due to unexecuted inventory jumps.
- Cleaned unused legacy actors (`CopyNerfGiver_P`, `WeaknessBase_P`, `BasicPain_SlamHit`, DecoyBot `P_CheckOld`), removing calls to 4 missing ACS scripts.
- Fixed Sutoka whip hit calling renamed `uc_istracerenemy`, which caused Unknown Script errors and prevented item steal checks; patched lightning claw hooks, restored Wonder Stone alerts, and updated Eyelento Major tracer checks.
- Connected Bonus Stage music to shared weighted music pool via `AddBonusEventMusic` / `AddBonusEventMusicByStem`; MLG, Sumo, Kamikaze, and Business eyes randomize between original and Unbound legacy tracks. See [Bonus Event API: Music Pools](docs/bonus-event-api.md#7-bonus-event-music-pools).
- Fixed false-positive baseline warnings in Boss Combo tests due to music and title adjustments.
- Enabled gravity on CrowNest bird turrets so they fall to the ground naturally upon spawning.
- Fixed GBeast EraseCross incorrectly playing Claws animation on remote clients, eliminating HUD stutter.
- Migrated Slugger weapon crate to dynamic registry database managing weapons, weights, voices, and icons; shared cleanup and weapon switching logic implemented.
- Restored and optimized DrawBar and ammo HUD displays for Slugger (and Shiny).
- Reworked Slugger secondary attack (M2): changed from manual wooden crate throw to targeted airdrop call, crashing down with explosive AoE damage and leaving weapon crate supplies.
- Replaced Slugger Shotgun weapon HUD with Razon 3 assets and firing/reload animations.
- Added automatic melee bayonet for Slugger pistols, heavy machine guns, rocket launchers, and shotguns: initial M1 within 48 units of an enemy performs a free bayonet strike.
- Added slight homing tracking to Slugger Rocket Launcher.
- Ported Slugger Flame Shot, Enemy Chaser, Drop Shot, and Two Machine Guns from Razon 3; Enemy Chaser applies strong homing under Unholy team targeting rules.
- Fixed BirdNest (Crow Nest) rapid and scatter projectiles lacking damage source actors, which caused `core_damageactor` errors and uncredited damage.
- Fixed an issue where firing interrupted Floovy ultimate preservation state, leaving permanent invulnerability.
- Fixed Floovy M1 premature unmorph protection skipping camera creation and failing to transition to unmorph view.
- Adjusted Floovy ultimate self-preservation heal: immediately restores full max HP rather than healing based on marked target's remaining HP; environmental damage triggers retain kill credits and defensive buffs on marked targets.

## 4.0.0-beta.261004.hotfix1

- Fixed a 0-tic loop in GBeast/FBeast death explosion animations that caused client crashes; corrected shared death flash translation indices.
- Fixed an issue where cancelling ChargeCross dash with M2 during Beast Out left permanent invulnerability on GBeast.
- Fixed KFCDragon756 resetting to phase 1 colors after entering phase 2; phase 2 translation is now preserved across weapon ready states.

## 4.0.0-beta.261004

- Fixed Rogue M1 3-hit punch damage being nullified by Survivor protection.
- Expanded Rogue punch collision from Radius 5 / Height 5 to Radius 24 / Height 32 to improve combo consistency.
- Expanded Rogue combo kick radius from 80 to 160, maintaining full damage within 80 units.
- Added continuous wind gusts during CXAirMan M2 stealth stacks: stacks 1–5 blow enemies back within 512 units in a 90° arc without penetrating walls, harming teammates, or dealing damage; stops at stack 6 full stealth or upon uncloaking.
- Fixed CXAirMan Reload teleporting out of map bounds when targeting wall corners.
- Fixed CXAirMan Reload after 6th M2 full stealth stacking stealth properties repeatedly, causing permanent invisibility.
- Adjusted CXAirMan Reload sound FX: plays `weapon/airshooter` once on start and once on reappearance, eliminating duplicate audio stacking.
- Adjusted CXAirMan decloak timing: decloaks or restores alpha only on the final frame of `CXAirManTeleportFX`, preventing stale FX from prematurely clearing newly activated stealth.
- Granted permanent hovering mobility to CXAirMan matching Misery.
- CXAirMan M1 projectiles can now be shot down by enemy attacks.
- Consolidated hovering logic for Misery and CXAirMan into a shared controller managing ceiling limits, stamina, and flight states.
- Added a 5-second grab duration limit to Nega Super Arm (and Shiny), auto-throwing upon expiration.
- Added a 5-second stealth duration limit to RNC Clashman Reload, auto-decloaking into standard cooldown upon expiration.
- Fixed teammate sync triggering ACS execution limits on servers with >32 players.
- Fixed MosquitoEye misidentifying enemies with Survivor protection as teammates, preventing grabs and life drain.
- Removed EdenBomb immunity from Survivor protection, allowing Eden bombs (including Troll Bomb and Mega Troll Bomb) to damage self, teammates, and enemies.
- Increased `TimeStopperUFlag` cap from 560 to 2240 (recovering 1 pt/tic), restoring full recharge duration to Unbound original 64 seconds.
- Fixed FFA mini-games misidentifying enemies as teammates, which prevented Zangief grabs/slams and caused KickChamp slides to grant enemy protection.
- Restored v7a health regeneration on KamikazeEye held M1 explosion: heals 2 HP every 2 tics for 250 HP total.
- Fixed GhostEye event invisibility prematurely clearing M2 stealth when overlapping.
- Cooldown weapons (such as Spark Shock) now pause automatic energy recovery during active cooldowns.
- Ported Razon 3 Death Shitting mechanics into Bonus Stages, controlled via server toggle `uh_sv_bonusdeathshitting` (default true). See [Server Gameplay CVARs: Bonus Death Effects](docs/server-gameplay-cvars.md#4-bonus-stage-death-effects).
- Ported Razon 3 Bonus Event winner boss selection: countdown presents 3 common bosses and 1 rare boss selectable via movement / attack keys; winner priority-morphs into the chosen boss for the following round.
- Overhauled Mega Man daily randomized copy weapons: host can configure multipliers for common, minor, and major god weapons, with min/max quantity limits. See [Mega Man Daily Weapons](docs/megaman-daily-weapons.md).
- Removed legacy 40–60x and 80–120x ultra-rare god weapon tiers; default common multiplier set to 0.75–1.25, minor god weapons 2–4/day at 2–3x, major god weapons 0–1/day at 4–6x, friendly fire weapons 6–10/day across the pool.
- Added Mega Man Daily Weapons server menu with direct numeric input.
- Updated Napalm Bomb nuclear explosion visuals.

## 4.0.0-beta.261003

- Added magazine, skill, and rage progress bars and Rage/Wrath tier displays for Neru.
- Fixed Neru projectiles calling missing `neru_countinv_acs`, which caused console spam and failed to read shooter Rage/Wrath tiers.
- Fixed an issue in Shiny Zangief air slam second half misinterpreting aim direction as grabbed player TID.
- Fixed Zangief dropping teammates instead of throwing them on subsequent M1 presses; normal and shiny variants now apply horizontal toss velocity with teammate damage immunity.
- Fixed Shiny and True Power attack chains incorrectly falling back to standard definitions, restoring amplified values for Kate, RageUnit, HandyMan, Trickster, Igniter, GloryGuster, Tristana, HeavyBomber, TidalManiac, PartyBomber, Quickster, DecoyBot, and bot attacks.
- Fixed Electrician Shiny lingering projectiles not scaling damage upon inheriting base explosion chains: explosion damage set to 100 for normal and 150 for Shiny based on shooter body.
- Fixed Kate and TidalManiac Shiny bots selecting normal weapons, YellowWizard Shiny bot attempting to swap non-existent weapons, and Nega Shiny SearchSnake reverting to standard projectile chains after jumping.
- Restored standard Juggernaut dash explosion base damage to 200, preserving Shiny variant at 300.
- Ported HarpStrumm luck system, storing luck in class-dedicated variables to prevent shared variable collisions.
- Integrated Razon 3 special items into corresponding crate item pools.
- Changed 1UP LMS event to grant one Dickhead item.
- Migrated LMS penalty messages, icons, and effects to a dynamic database via `DefineLMSEvent`. See [LMS Event API](docs/lms-event-api.md).
- Replaced Deadly Firearms assist icon with v7a variant.
- Fixed Cobe spawning without weapons or attack capabilities after morphing.
- Adjusted Cobe weapon bar: fills only after throwing axe with M1, clearing upon axe return or recall, matching Unbound original behavior.
- Improved Cobe weapon bar visual effects.
- Added multilingual randomized "dadadadada" voice clips for Cobe attack and taunt lines.
- Fixed Boss VS names and icons in online Boss Duels.
- Fixed Clownpiece spell card titles, bonus status, and timers not displaying on remote clients, correcting phase transition timer restarts and mid-game sync.
- Added missing ReloadIcon definitions for BlackDevilEye, ThomasTheTrain, Magnetismo, Elitist Sue, MakeAGoodZero Phase 2, and TorontoCalifornia.
- Fixed LMS penalty automatic Super GUHU calculating zero explosion damage when players held no regular items; auto-triggers now calculate at least one baseline item.
- Removed 30-second restriction on X-Ray when two players remain.
- Removed the last two non-spell card phases from Clownpiece.
- Fixed missing BlueElephant jumpscare on kills, restoring sound effects.
- Converted shared Mega damage type used across Nega copy weapons into dedicated types (including Shiny, Search Snake, and Chill Shot variants), adding teammate protections and pain/death mappings.
- Increased Spring Eye lifetime from 61 to 600 tics.
- Reduced Misery movement speed from 1.2 to 1.0.

## 4.0.0-beta.261002

- Improved running and wall-climbing HUD animations for `RedeadGuts_W_Pissed`, alternating climbing claw actions when holding M1.
- Fixed PlasmaSpark full-energy shield disappearing prematurely on remote clients.
- Fixed Scrotoman remaining invulnerable after exiting vehicle upon casting ultimate.
- Fixed Scrotoman vehicle sprite not displaying during ultimate.
- Added sound effects for Scrotoman ultimate.
- Optimized Scrotoman M2: now allows shield charging dash with improved sprites and HUD animations.
- Added dedicated damage types for Nega Napalm Bomb, Needle Cannon, and Ice Wave (including Shiny), removing daily randomized friendly fire.
- Added Unknown curse effect for Pharaohman4MI.
- Fixed missing M2 blue bar on NegaMan_W and Shiny NegaMan in horizontal HUD mode.
- Adjusted Shiny NegaMan Skull Shield: M1 interrupts uncharged/half-charged shields; full charge release cannot be interrupted by M1 and transitions to the next weapon upon completion.
- Fixed missing continuous contact damage on Astromancer M1 shields.
- Fixed Handyman (and Shiny) unable to boost upwards with M1 when falling after M2.
- Added missing weapon tags for all Shiny NegaMan charge-switch weapons.
- Improved X-Ray visuals: indicators automatically hide when enemies are fully visible in line of sight; vision outlines render translucently at 3D head coordinates to eliminate close-range aim obstruction.
- Added death and pain sound effects for Berserker; added death sound effects for WarRockStelar and MeguhMang.
- Restored phase mugshot transitions for TimemanC and KFCDragon756 across boss health borders, UIX teammate bars, scoreboards, and HUD ScoreIcons.
- Added phase mugshot API `DefineTeamPhasePresentation` for addons and custom bosses. See [Boss Phase Portraits](docs/boss-phase-portraits.md).
- Updated Misery skin (by Soundwave).
- Updated Misery weapon HUD and attack animations.

## 4.0.0-beta.261001

- Fixed Redead Gutsman phase 2 not automatically draining health.
- Migrated Boss Combo rosters, player thresholds, weights, and music configs to runtime registry with public addon API. See [Boss Combo API](docs/boss-combo-api.md).
- Fixed Three Destrons playing incorrect BGM, restoring Destron intro theme.
- Added Final Speciman and Speciman DX to Speciman Rush candidate pool, selecting 5 bosses out of 8 candidates.
- Adjusted Shadow Tricks Duel: fake identity can move, attack, and display Boss VS HUD upon initial morph; real identity rolls rarity weights matching standard Shadow.
- Fake Shadow bosses dying before identity reveal cancel remorphs, re-checking alive status to avoid respawning dead bosses.
- Converted Misery multi-jumps to permanent hovering mobility: flight disables at 160 units above ground and resumes at 152; hovering over hazard pits drains stamina under CBM Alien rules.
- Increased KickChamp ammo cap from 200 to 300.
- Fixed missing kill sound effect when Destron frags players.
- Added pain sound effects for Destron.
- Fixed projectile trajectory anomalies on BlackDevileye.
- Added missing Ice and Fire death mappings in ClassBase, triggering frozen and burning death effects across shared damage types.
- Added environment interactions for Ice and Fire attacks.
- Restored Unbound True Power behavior for Bosses and Demoneyes: maxes out Rage if rage bar exists; increases max health and heals 2000 HP if no rage bar exists (reusable).
- Fixed Eden item icons not displaying in online matches.
- Added `+FORCEXYBILLBOARD` flag to Eden tear projectiles.
- Removed debug functions from ShinNegaman Reload.
- Improved ShinNegaman attack HUD animations and sound effects.
- Improved ShinNegaman obituary strings.
- Added SpreadRune compatibility for ShinNegaman Nega Astro Wave and Nega Flame Sword.
- Restored Unbound continuous dash for Miu W1 M2 (and Shiny): allows directional re-dash during pauses up to 3 consecutive dashes at full energy; fixed attribute stacking bugs.
- Improved Miu HUD elements.
- Nega Super Arm (and Shiny) can now grab teammates.
- Fixed a game crash triggered by specific inputs immediately upon morphing into MosquitoDemoneye.
- Fixed console warning spam from DecoyBot.
- Fixed Dawnbreaker standard shots bypassing friendly fire randomization; shots now adhere to daily friendly fire pool.
- Added direct hit damage for Dawnbreaker BlastRuneB/D/M, standardizing base damage at 50 with daily multipliers.

## 4.0.0-beta.260930

- Fixed an issue where Misery could continuously cast M2 on client before energy refilled after Reload.
- Fixed Misery Reload only displaying teleport effects in multiplayer.
- Fixed missing audio alert when "A powerful foe approaches!" notification appeared during round preparation.
- Fixed X-Ray vision not displaying in online matches when 2 players remained or when Lin reached half health.
- Restored Unbound speed recovery on Balrog after grabs: grab success clears dash slowdown; throwing and ground slam share unified cleanup to prevent lingering slowdown.
- Restored Balrog M2 ground slam root effect on survivors (80 tics).
- Unified player pointer validation: `uh_PointerExists` supports regular player and true morph validation modes.
- Fixed Trickster (and Shiny) M2 stealth not fading first-person weapon models; alpha transitions use isolated AlphaPower with proper cleanup on weapon swap, death, or unmorph.
- Fixed CaptainAssShiny, HandyManShiny, SmokeBanditShiny, and TidalManiacShiny jumping to legacy state labels upon death causing `left without a state` errors.
- Added missing `NOMORPHLIMITATIONS` flag to Shiny variants, standardizing movement, pain audio, and portrait behavior upon morphing.
- Fixed HomingSeeker and other classes displaying normal portraits on HUD after activating True Power; Shiny static portraits now render via presentation tables.
- Added portrait registrations for all Shiny forms, fixing empty teammate portraits and scoreboard icons; preserved MegaManShiny skin fallbacks and EdenShiny inherited portraits.
- Added teammate bar and scoreboard portrait registrations for PlainDevilDemoneye, RichDevilDemoneye, ProtoManBadGuy, and WeakHorse.
- Added HUD ScoreIcon registrations for TyphoonDemoneye, BrickDemoneye, and MosquitoDemoneye.
- Fixed Boss and LMS music duplicate requests from client listeners causing repeated `Music "xxx" not found` warnings when music packs were missing.
- Added HUD ScoreIcon registrations for Berserker, SoccerRock, Floovy, SakikoTogawa, MakeAGoodZero, and BlueElephant.
- Fixed horizontal and vertical HUDs drawing Maestro behind portraits for Bosses, Demoneyes, and custom-portrait survivors.
- Fixed DecoyBot (and Shiny) attack HUD stuck on idle frames in online play.
- Improved DecoyBot attack animations when copying CloseCombatUnit.
- Added ReloadIcon for ShinNegaman.
- Improved weapon and projectile visuals for ShinNegaman CopyAttack1 (Nega Rolling Cutter).
- Fixed MeisterWahwee phase 1 M2 jumping to a non-existent state.
- Fixed Sampi unable to use Reload ability.
- Updated Sampi Reload icon.
- Ported Berserker Diehard ability, auto-triggering continuous health regeneration when falling to <= 35% HP (once per life).
- Adjusted GBeast energy costs: Heat and Elec consume full bar (100); Slash (W4) consumes half bar (50).
- Standardized weapon switch audio for GBeast and FBeast to MMBN cursor sounds.
- Adjusted GBeast Erase: M2 fires one shot consuming 10 energy; hold M2 for rapid fire; continuous 10 shots in rage phase fires a finishing laser beam; releasing M2 or swapping weapons resets counter.
- GBeast Heat and Elec block M2 when energy is insufficient, preventing M2 holding from blocking energy regeneration.
- FBeast Aqua can be cancelled early by releasing and pressing M2 again.
- Adjusted FBeast energy costs: Tomahawk and Ground consume half bar (50); Tengu and Dust consume full bar (100); blocks M2 when energy is insufficient.
- Added wing flap sound effects to FBeast double jump via `*airjump` mechanism.
- Refactored `core_weaponcolor`, separating audio playback from recoloring logic; `core_chargecolor` reuses translation logic directly.

## 4.0.0-beta.260929

- Fixed Ready state re-entrancy issues on certain bosses in online play.
- Removed debug effects from TimeStopper.
- Fixed DecoyBot not holstering weapons upon morphing into a Demoneye.
- Removed default movement slowdown from generic pain states.
- Restored Unholy item friendly fire protection (`ProtectUnholyItem`) for survivors upon round start and respawn.
- Adjusted render order of text-based teammate info so it is properly covered by SBARINFO status bars.
- Restored color translations for NegaBlackHoleBomb projectile variants.
- Corrected Typhoon Demoneye color palette.
- Corrected Brick Demoneye color palette mappings.
- Corrected weapon names for Typhoon Demoneye and Mosquito Demoneye.
- Zangief (and Shiny) can now body-slam teammates: retains animations, displacement, and visual effects without inflicting damage or clearing teammate protections.
- Restored KickChamp (and Shiny) ground slide knockback; sliding into teammates knocks them back without dealing damage.
- Improved LMS Event 12 (ChanceBox) banner text.
- Skullman4MI standard and enraged forms consume 100 ammo when throwing shield with M1 while holding shield with M2; enraged form requires full ammo to activate M2.
- Fixed and verified BGM and track metadata for combo bosses and special duel events.
- Health adjustments:
  - BalladeGB: `3000 + 400n` -> `10 + 1n`
  - Sampi: `4000 + 350n` -> `30000`
  - Pharaohman4MI: `2500 + 245n` -> `3500 + 295n`
  - TimemanC: `2539 + 500n` -> `4010 + 724n`

## 4.0.0-beta.260928.hotfix1

- Fixed `Out of bounds memory access in ACS VM` runtime crash.

## 4.0.0-beta.260928

- Initial release.
