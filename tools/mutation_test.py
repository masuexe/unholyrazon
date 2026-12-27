#!/usr/bin/env python3
"""Prove that the static gate checks actually catch the defects they claim to.

A checker that never fails is not a test.  This project has 20+ python checkers,
and every one of them is a hand-written parser: a regex that stops matching, a
path that moved, or an early "continue" silently turns a real guard into a
no-op.  Nothing else in the gate would notice.

This harness applies the same discipline to the checks themselves.  For each
case it:

  1. makes a hardlink copy of the read-only parts of the repository (fast: the
     copy shares inodes, so ~120 MB is not duplicated);
  2. confirms the target checker PASSES on the unmodified copy (baseline);
  3. breaks the hardlink and writes one known defect into the copy;
  4. runs the checker and requires a NON-ZERO exit.

A case passes only when step 2 is green and step 4 is red.  A baseline failure
means the copy is not a faithful tree, so the case is reported as an error
instead of a pass.

The defect list is data (MUTATIONS at the bottom), keyed to the failure modes
this mod has actually shipped.  Add a case whenever a new checker lands: a
checker without a mutation case is an unverified claim.

Usage:
  python3 tools/mutation_test.py                 # every case
  python3 tools/mutation_test.py --case NAME     # one case (repeatable)
  python3 tools/mutation_test.py --list
  python3 tools/mutation_test.py --json
  python3 tools/mutation_test.py --keep          # keep the scratch tree

Exit: 0 all cases caught, 1 a case was not caught, 2 usage or setup error.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = sys.executable

# Only the trees the static checkers read.  out/ is 1.6 GB and irrelevant here.
COPIED = ("src", "tools", "examples", "docs")

MUTATIONS = [
    {
        "name": "include-case",
        "checker": "tools/check_lump_integrity.py",
        "why": "a case-only mismatch breaks case-sensitive path traversal",
        "file": "src/actors/classes/survivors/qwant_copyweps/_copywepgeneral.dec",
        "replace": ("qwant_copyweps/Moonblast.dec", "qwant_copyweps/MoonBlast.dec"),
    },
    {
        "name": "registry-storage-import",
        "checker": "tools/check_lump_integrity.py",
        "why": "a direct variable read imports a map slot beside the registry API",
        "file": "src/acs_source/corescripts/api_handlers/uhaddr.acs",
        "replace": ("SetResultValue(GetCopyWepCount());", "SetResultValue(uh_copycount);"),
    },
    {
        "name": "registry-loaded-twice",
        "checker": "tools/check_lump_integrity.py",
        "why": "an import-only library has been added to LOADACS",
        "file": "src/LOADACS",
        "replace": ("uhdt\n", "uhdt\nuhitemdb\n"),
    },
    {
        "name": "wheel-cache-order",
        "checker": "tools/check_registry_contracts.py",
        "why": "held weapons need not follow metadata registration order",
        "file": "src/acs_source/compat/mods/uix/uh_uixfw_nega.acs",
        "replace": ("uhnega_cacheRow[i] = c;", "uhnega_cacheRow[i] = i;"),
    },
    {
        "name": "snapshot-stale-clear",
        "checker": "tools/check_team_visibility.py",
        "why": "an old clear discards a newer ammo revision",
        "file": "src/acs_source/_imports/uhteamrt.acs",
        "replace": ("if (ammo && ((revision - ammo)", "if (false && ammo && ((revision - ammo)"),
    },
    {
        "name": "identity-reuse",
        "checker": "tools/check_registry_contracts.py",
        "why": "removed survivor actors must stay reserved",
        "file": "src/acs_source/_imports/uhdt.acs",
        "replace": ("if (uh_survState[i] && StrICmp(actor, uh_survActor[i])",
                    "if (UH_RowDefined(uh_survState[i]) && StrICmp(actor, uh_survActor[i])"),
    },
    {
        "name": "identity-status-drift",
        "checker": "tools/check_addon_api_contract.py",
        "why": "a published edit result disagrees with the addon interface",
        "file": "docs/modding/uhdt-identity-crud-contract.md",
        "replace": ("| `UHDB_ERR_REFERENCED` | 3 |", "| `UHDB_ERR_REFERENCED` | 4 |"),
    },
    {
        "name": "item-removed-gap",
        "checker": "tools/check_registry_contracts.py",
        "why": "a removed addon item stops the penalty before later items",
        "file": "src/acs_source/unholy/uh_lifecycle.acs",
        "replace": ("str actor = GetItemActorBySlot(slot);",
                    "str actor = GetItemActorBySlot(slot); if (slot >= UH_MAX_VANILLA_ITEM && !IsItemSlotDefined(slot)) break;"),
    },
    {
        "name": "copy-pool-order",
        "checker": "tools/check_registry_contracts.py",
        "why": "a TRUE registration returns the main pool index instead of the alt index",
        "file": "src/acs_source/_imports/uhcopydb.acs",
        "replace": ("return UH_IndexMegaMove(UH_SHINYMEGA_M2, allrow);",
                    "return UH_IndexMegaMove(UH_SHINYMEGA_M1, allrow);"),
    },
    {
        "name": "bonus-live-draw",
        "checker": "tools/check_registry_contracts.py",
        "why": "a synchronous live diagnostic consumes gameplay RNG and risks runaway",
        "file": "src/acs_source/debug/rz_debug.acs",
        "replace": ("if (UH_BonusEligible(eventid, 4, -1))", "if (PickBonusEvent(4, -1) == eventid)"),
    },
    {
        "name": "lms-empty-penalty",
        "checker": "tools/check_registry_contracts.py",
        "why": "an intentionally empty penalty inherits the default drops",
        "file": "src/acs_source/_imports/uhlmsdb.acs",
        "replace": ("if (uh_lmsPenaltyFlags[id] == UHLMS_PENALTY_USE_DEFAULT)",
                    "if (!uh_lmsPenaltyFlags[id] || uh_lmsPenaltyFlags[id] == UHLMS_PENALTY_USE_DEFAULT)"),
    },
    {
        "name": "portrait-stage-priority",
        "checker": "tools/check_registry_contracts.py",
        "why": "a lower inventory stage overrides the highest active stage",
        "file": "src/acs_source/_imports/uhtipdb.acs",
        "replace": ("uh_phaseId[i] > phase", "uh_phaseId[i] > 0"),
    },
    {
        "name": "music-disabled-update",
        "checker": "tools/check_registry_contracts.py",
        "why": "updating metadata unexpectedly re-enables a disabled track",
        "file": "src/acs_source/_imports/uhmusdb.acs",
        "replace": ("if (uh_bossmusicstate[row] != UHDB_ROW_DISABLED)", "if (true)"),
    },
    {
        "name": "eye-morph-parked-reference",
        "checker": "tools/check_eye_morph_pools.py",
        "why": "an addon can remove an eye that a zero-weight row still references",
        "file": "src/acs_source/_imports/uhempool.acs",
        "replace": ("if (uh_eyemorphEyeId[i] == eyeid)",
                    "if (uh_eyemorphWeight[i] > 0 && uh_eyemorphEyeId[i] == eyeid)"),
    },
    {
        "name": "daily-ff-selection-ignored",
        "checker": "tools/test_daily_team_ff.py",
        "why": "unselected weapons hurt protected teammates",
        "file": "src/acs_source/classes/shared/copy_weapons/daily_team_ff.acs",
        "replace": ("&& UH_DailyFFAllowed(token)) terminate;", ") terminate;"),
    },
    {
        "name": "daily-ff-baseline-stale",
        "checker": "tools/test_daily_team_ff.py",
        "why": "the generated baseline immunity no longer matches its source",
        "file": "src/actors/player/TeamProtection.dec",
        "replace": ('damagefactor "Buster", 0.0', 'damagefactor "Buster", 1.0'),
    },
    {
        "name": "teamdamage-scale-ignored",
        "checker": "tools/test_teamdamage.py",
        "why": "logical teammates ignore the uh_sv_teamdamage setting",
        "file": "src/acs_source/unholy/uh_teamdamage.acs",
        "replace": ('SetResultValue(FixedMul(effective, max(0, GetCVar("uh_sv_teamdamage"))));',
                    'SetResultValue(effective);'),
    },
    {
        "name": "native-buster-restriction-removed",
        "checker": "tools/check_native_buster_policy.py",
        "why": "native buster weapons become usable by every UH class",
        "file": "src/actors/inventory/baseweaponedit.txt",
        "replace": ("  +INVENTORY.RESTRICTABSOLUTELY\n", ""),
    },
    {
        "name": "mega-buster-installer-mismatch",
        "checker": "tools/check_native_buster_policy.py",
        "why": "a Buster upgrade installs the wrong weapon",
        "file": "src/actors/inventory/assists/busterupgrade.txt",
        "replace": ('CallACS("uh_MegaInstallBuster", 6)', 'CallACS("uh_MegaInstallBuster", 2)'),
    },
    {
        "name": "ammo-saturation-lost",
        "checker": "tools/check_ammo_capacity_math.py",
        "why": "large ammo values wrap or disappear when the carry factor increases",
        "file": "src/acs_source/v6b_overrides/corescripts/systems/weapon_ammo_capacity_math.acs",
        "replace": ("if (whole > UH_AMMO_MAX / num) return UH_AMMO_MAX;", "if (whole > UH_AMMO_MAX / num) return 0;"),
    },
    {
        "name": "v6c-player-team-color-option-ignored",
        "checker": "tools/check_v6c_color_contract.py",
        "why": "the server cannot disable player team recoloring",
        "file": "src/acs_source/v6b_overrides/corescripts/systems/COLOTRNS.acs",
        "replace": (' && GetCVar("mm8bdm_sv_playerteamcolor")', ''),
    },
    {
        "name": "state-loop-same-line",
        "checker": "tools/check_state_loops.py",
        "why": "zero-duration loop in the 'States {' style (Half Press Hardman crash)",
        "file": "src/actors/__mutation_probe.dec",
        "content": (
            "actor MutationSameLine : DoomImp\n"
            "{\n"
            "  States {\n"
            "  Spawn:\n"
            "    TNT1 A 0 A_GiveInventory(\"Clip\", 1)\n"
            "    loop\n"
            "  }\n"
            "}\n"
        ),
    },
    {
        "name": "state-loop-next-line",
        "checker": "tools/check_state_loops.py",
        "why": "zero-duration loop in the 'States' + newline '{' style (52 blocks)",
        "file": "src/actors/__mutation_probe.dec",
        "content": (
            "actor MutationNextLine : DoomImp\n"
            "{\n"
            "  States\n"
            "  {\n"
            "  Spawn:\n"
            "    TNT1 A 0 A_GiveInventory(\"Clip\", 1)\n"
            "    loop\n"
            "  }\n"
            "}\n"
        ),
    },
    {
        "name": "state-loop-zero-tic-wait",
        "checker": "tools/check_state_loops.py",
        "why": "zero-duration A_Jump + wait freezes online clients in P_SetPsprite",
        "file": "src/actors/__mutation_probe.dec",
        "content": (
            "actor MutationZeroWait : DoomImp\n"
            "{\n"
            "  States {\n"
            "  Altfire:\n"
            "    TNT1 A 0 A_Jump(256, \"Fire\")\n"
            "    wait\n"
            "  }\n"
            "}\n"
        ),
    },
    {
        "name": "spawn-ref-missing-actor",
        "checker": "tools/check_actor_contracts.py",
        "why": "A_SpawnItemEx names an actor that does not exist",
        "file": "src/actors/__mutation_probe.dec",
        "content": (
            "actor MutationSpawnRef : DoomImp\n"
            "{\n"
            "  States {\n"
            "  Spawn:\n"
            "    TNT1 A 0 A_SpawnItemEx(\"ThisActorDoesNotExistAnywhere\", 0, 0, 0)\n"
            "    stop\n"
            "  }\n"
            "}\n"
        ),
    },
    {
        "name": "duplicate-actor-class",
        "checker": "tools/check_actor_contracts.py",
        "why": "the same actor class is declared twice (engine keeps one silently)",
        # Redefine a real actor that src/actors already declares.
        "file": "src/actors/classes/bosses/__mutation_probe.dec",
        "content": (
            "actor TidalTito\n"
            "{\n"
            "  States {\n"
            "  Spawn:\n"
            "    TNT1 A 0\n"
            "    stop\n"
            "  }\n"
            "}\n"
        ),
    },
    {
        "name": "miswired-eye-protection-slot",
        "checker": "tools/check_damage_types.py",
        "why": "the eye index loads slot 49 twice and skips slot 50",
        "file": "src/actors/player/eye_protection_slots/_UHEP.dec",
        "replace": ("UHEP50.dec", "UHEP49.dec"),
    },
    {
        "name": "bypassed-item-protection-slots",
        "checker": "tools/check_damage_types.py",
        "why": "the item power bypasses the entire addon chain",
        "file": "src/actors/player/TeamProtection.dec",
        "replace": ("PowerProtectUnholyItem : UH_ItemProtectionSlot50",
                    "PowerProtectUnholyItem : PowerProtection"),
    },
    {
        "name": "nonempty-item-protection-slot",
        "checker": "tools/check_damage_types.py",
        "why": "a built-in fractional factor would disappear when an addon replaces its slot",
        "file": "src/actors/player/item_protection_slots/UHIP17.dec",
        "replace": ("{}", '{ DamageFactor "SharpRocket", 0.25 }'),
    },
    {
        "name": "nonempty-boss-protection-slot",
        "checker": "tools/check_damage_types.py",
        "why": "an addon can overwrite built-in factors placed in its slot",
        "file": "src/actors/player/boss_protection_slots/UHBP1.dec",
        "replace": ("{}", '{ DamageFactor "GutsBuddyPunch", 0.0 }'),
    },
    {
        "name": "miswired-boss-protection-slot",
        "checker": "tools/check_damage_types.py",
        "why": "an existing slot file is skipped by the include list",
        "file": "src/actors/player/boss_protection_slots/_UHBP.dec",
        "replace": ("UHBP35.dec", "UHBP36.dec"),
    },
    {
        "name": "skipped-boss-protection-slot",
        "checker": "tools/check_damage_types.py",
        "why": "an addon slot is silently bypassed even though the built-in rules still work",
        "file": "src/actors/player/boss_protection_slots/UHBP25.dec",
        "replace": ("UH_BossProtectionSlot24", "UH_BossProtectionSlot23"),
    },
    {
        "name": "reused-unbound-damage",
        "checker": "tools/check_damage_types.py",
        "why": "a new Boss projectile reuses an exception intended for a different attack",
        "file": "src/actors/classes/bosses/__mutation_probe.dec",
        "content": "actor MutationProtoShot : BaddieProtoShot {}\n",
    },
    {
        "name": "removed-razon-damage-exception",
        "checker": "tools/check_damage_types.py",
        "why": "one variant drops its exception while its siblings still use the old type",
        "file": "src/actors/classes/bosses/BalladeGB_W.dec",
        "replace": ("actor BalladeGB_BCShot2 : BalladeGB_BCShot {",
                    'actor BalladeGB_BCShot2 : BalladeGB_BCShot {\n  DamageType "GutsBuddyPunch"'),
    },
    {
        "name": "inline-eye-damage",
        "checker": "tools/check_damage_types.py",
        "why": "an inline type after an obituary overrides the protected parent type",
        "file": "src/actors/classes/eyes/__mutation_probe.dec",
        "content": 'actor MutationEye : GhostD_Slap { Obituary "DamageType Ghosteye" DamageType "NewEyeHit" }\n',
    },
    {
        "name": "unprotected-boss-damage",
        "checker": "tools/check_damage_types.py",
        "why": "boss splash deals a damage type the protection table does not cover",
        # The checker scopes by tree directory: the probe must live under a boss
        # tree, not at src/actors root.
        "file": "src/actors/classes/bosses/__mutation_probe.dec",
        "content": (
            "actor MutationBossSplash : DoomImp\n"
            "{\n"
            "  DamageType \"MutationUnprotectedType\"\n"
            "  States {\n"
            "  Spawn:\n"
            "    TNT1 A 0 A_Explode(50, 50)\n"
            "    stop\n"
            "  }\n"
            "}\n"
        ),
    },
    {
        "name": "broken-decorate-include",
        "checker": "tools/check_lump_integrity.py",
        "why": "an #include names a file that does not exist (silent at load)",
        "file": "src/actors/__mutation_probe.dec",
        "content": '#include "actors/ThisFileDoesNotExist.dec"\n',
    },
    {
        "name": "loadacs-library-missing",
        "checker": "tools/check_lump_integrity.py",
        "why": "LOADACS lists a library that no source declares",
        "file": "src/LOADACS",
        "replace": ("uh_colors", "uh_colors\nMUTATION_MISSING_LIB"),
    },
    {
        "name": "loadacs-8char-collision",
        "checker": "tools/check_lump_integrity.py",
        "why": "two ACS libraries collide on their 8-char WAD lump name (silently shadows imports at runtime)",
        "file": "src/acs_source/_imports/uhmusrt.acs",
        "replace": ('#library "uhmusrt"', '#library "uh_music"'),
    },
    {
        "name": "music-row-state-drift",
        "checker": "tools/check_addon_api_contract.py",
        "why": "the music contract gives the wrong state for enabled rows",
        "file": "docs/modding/uhdt-music-row-contract.md",
        "replace": ("| `UHDB_ROW_ACTIVE` | 1 |", "| `UHDB_ROW_ACTIVE` | 2 |"),
    },
    {
        "name": "documented-api-removed",
        "checker": "tools/check_addon_api_contract.py",
        "why": "a documented public entry point disappears from the header",
        "file": "src/acs_source/_includes/mod_api/uhadd.acs",
        "replace": (
            "function int IsBossEnabledByActor(str actor) {",
            "function int IsBossEnabledByActorRenamed(str actor) {",
        ),
    },
    {
        # The symbol policy lives in the API-contract checker (rule 10), not in
        # the examples checker. The call must be valid ACS, or the case would
        # pass on a compile error instead of on the policy.
        "name": "example-uses-internal-symbol",
        "checker": "tools/check_addon_api_contract.py",
        "why": "an example calls a repo-internal function instead of the public API",
        "file": "examples/defineboss_addon/acs_source/uh_exaddon.acs",
        "replace": (
            "script ",
            "function void MutationInternalProbe(void) { UH_AddGuardFactor(0, 1); }\nscript ",
        ),
    },
    {
        "name": "example-broken-decorate-parent",
        "checker": "tools/check_addon_examples.py",
        "why": "an example inherits a class no DECORATE file defines (the ShinyMega bug)",
        "file": "examples/shinywep_addon/DECORATE",
        "replace": (
            "actor ShinyMega_UHExShot_P : CustomInventory {",
            "actor ShinyMega_UHExShot_P : ShinyMegaBase_P {",
        ),
    },
    {
        "name": "partyball-companion-actors",
        "checker": "tools/check_actor_contracts.py",
        "why": "PartyBallU falls back to the generic assist automap marker or loses respawn actors",
        "file": "src/actors/unepic/CoreItemReplace.dec",
        "replace": ("actor PartyBallU_MapMarker : PartyBall_MapMarker {}\n", ""),
    },
    {
        "name": "mujica-preserve-palette",
        "checker": "tools/check_sakiko_mujica.py",
        "why": "recruitment overrides the player's active weapon color",
        "file": "src/acs_source/classes/bosses/sakiko_mujica.acs",
        "replace": (
            "function int AssignMujicaRole(void) {",
            "function int AssignMujicaRole(void) {\n  Thing_SetTranslation(0, 31120);",
        ),
    },
    {
        "name": "mujica-leave-once",
        "checker": "tools/check_sakiko_mujica.py",
        "why": "a disconnect following a death vacates a second seat",
        "file": "src/acs_source/classes/bosses/sakiko_mujica.acs",
        "replace": (
            "pn >= MAX_PLAYERS || !mujicarole[pn]) return;",
            "pn >= MAX_PLAYERS) return;",
        ),
    },
    {
        "name": "xray-stealth-hides-target",
        "checker": "tools/check_team_visibility.py",
        "why": "stealthed or invisible targets remain visible to 3D X-Ray or X-Ray automap markers",
        "file": "src/acs_source/systems/shared/projectile_and_xray.acs",
        "replace": (
            "return targetStyle == STYLE_None || targetAlpha <= UH_XRAY_STEALTH_ALPHA_MAX || invisibleFlag;",
            "return false;",
        ),
    },
    {
        "name": "automap-xray-reveal-wired",
        "checker": "tools/check_team_visibility.py",
        "why": "opening the automap with X-Ray active fails to mark non-ally targets on the map",
        "file": "src/acs_source/v6b_overrides/corescripts/systems/MAUTOMAP.acs",
        "replace": (
            'else if (viewerHasXRay && ACS_NamedExecuteWithResult("uh_CanXRayRevealTarget", cpn, pln)) {\n                    revealed = true;',
            'else if (false) {\n                    revealed = true;',
        ),
    },
    {
        "name": "infinite-item-icon-contract",
        "checker": "tools/check_asset_references.py",
        "why": "infinite LMS items lose their dedicated red-bordered sprite icons or wheel grAb offsets",
        "file": "src/TEXTURES.items",
        "replace": ("Patch I_EVD0, 0, 0}", "Patch I_BAR0, 0, 0}"),
    },
    {
        "name": "mercy-prepare-banner-color",
        "checker": "tools/check_razon3_parity_contracts.py",
        "why": "Mercy rounds fail to recolor Prepare yourselves! to light blue",
        "file": "src/acs_source/unholy/uh_lifecycle.acs",
        "replace": (
            "return mercygiven ? CR_LIGHTBLUE : CR_YELLOW;",
            "return CR_YELLOW;",
        ),
    },
    {
        "name": "airstrike-spread-postdeath",
        "checker": "tools/check_razon3_parity_contracts.py",
        "why": "Spread AirStrike reverts to simultaneous meteors or stops on owner death",
        "file": "src/actors/items/pandora/AirStrike.dec",
        "replace": (
            '    TNT1 A 0 A_JumpIfInventory("PlayerPropertySpread", 1, "UseX_Spread")',
            '    TNT1 A 0',
        ),
    },
    {
        "name": "eden-damocles-death-drop",
        "checker": "tools/check_razon3_parity_contracts.py",
        "why": "EdenDamocles cleans up instead of dropping on Eden death",
        "file": "src/acs_source/classes/survivors/eden/eden_runtime.acs",
        "replace": (
            '    if ((CheckActorClass(0, "Eden") || CheckActorClass(0, "EdenShiny")) &&\n'
            '        CheckInventory("C577Flag") && CheckInventory("EdenDamoclesActive_F")) {\n'
            '      TakeInventory("EdenDamoclesActive_F", 1);\n'
            '      GiveInventory("EdenDamoclesSpent_F", 1);\n'
            '      return EDEN_DAMOCLES_DROP;\n'
            '    }',
            '    return EDEN_DAMOCLES_CLEANUP;',
        ),
    },
    {
        "name": "tracker-gate-guard-bypassed",
        "checker": "tools/test_tracker.py",
        "why": "tracker report accepts unverified or failing relay gates",
        "file": "tools/tracker.py",
        "replace": (
            '        if not gate or not gate.get("ok"):',
            '        if False:',
        ),
    },
    {
        "name": "info-menu-missing-color-prefix",
        "checker": "tools/check_info_menus.py",
        "why": "new info menu description omits Zandronum color code and mismatches vanilla style",
        "file": "src/MENUDEF.CHELP",
        "replace": (
            '60, "\\cdExplodes into crystal shards on death"//Crystrap',
            '60, "Explodes into crystal shards on death"//Crystrap',
        ),
    },
    {
        "name": "jumpskin-morph-cache",
        "checker": "tools/check_jumpskin_contract.py",
        "why": "omitting GetActorClass from JUMPSKIN cache returns stale jump/walk flags after Morph",
        "file": "src/acs_source/v6b_overrides/corescripts/systems/JUMPSKIN.acs",
        "replace": (
            "&& StrICmp(skinInfoCache[pln][SCACHE_SKIN_CLASS], cls) == 0)",
            ")",
        ),
    },
    {
        "name": "jumpskin-inverted-velz",
        "checker": "tools/check_jumpskin_contract.py",
        "why": "ignoring inverted gravity flips Jumping and Falling frames on ceilings",
        "file": "src/acs_source/v6b_overrides/corescripts/systems/JUMPSKIN.acs",
        "replace": (
            "if (UH_Skin_IsInvertedGravity())\n        return -vz;",
            "if (false && UH_Skin_IsInvertedGravity())\n        return -vz;",
        ),
    },
    {
        "name": "jumpskin-landing-moving-see",
        "checker": "tools/check_jumpskin_contract.py",
        "why": "returning moving players to Spawn on client landing leaves remote viewers gliding in idle frame",
        "file": "src/acs_source/v6b_overrides/corescripts/systems/JUMPSKIN.acs",
        "replace": (
            '        return "See";',
            '        return "Spawn";',
        ),
    },
    {
        "name": "docs-orphan-unindexed",
        "checker": "tools/check_docs_hygiene.py",
        "why": "adding a document under docs/ without indexing it in docs/README.md creates an orphan doc",
        "file": "docs/unindexed-mutation-probe.md",
        "content": "# Temporary orphan doc\n",
    },
    {
        "name": "docs-broken-relative-link",
        "checker": "tools/check_docs_hygiene.py",
        "why": "leaving a dead relative markdown link in docs/ silently breaks navigation",
        "file": "docs/README.md",
        "replace": (
            "(boss-api.md)",
            "(nonexistent-boss-api.md)",
        ),
    },
]


def copied_tree(dest: Path):
    """Hardlink-copy the source trees into dest, preserving structure."""
    dest.mkdir(parents=True, exist_ok=True)
    for name in COPIED:
        source = REPO / name
        if not source.is_dir():
            raise SystemExit(f"error: missing source tree {name}/")
        subprocess.run(["cp", "-al", str(source), str(dest / name)], check=True)


def write_mutation(root: Path, case) -> None:
    """Apply one mutation inside the copy.

    A case either writes a whole new file ("content") or edits an existing file
    ("replace": [old, new]).  Break the hardlink before writing, or the write
    would modify the real repository through the shared inode.
    """
    target = root / case["file"]
    if "replace" in case:
        text = target.read_text(encoding="utf-8")
        old, new = case["replace"]
        if old not in text:
            raise SystemExit(
                f"error: mutation {case['name']} cannot find its edit target in "
                f"{case['file']}; the source changed and the case must be updated")
        target.unlink()
        target.write_text(text.replace(old, new, 1), encoding="utf-8")
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        target.unlink()
    target.write_text(case["content"], encoding="utf-8")


def run_checker(root: Path, case) -> subprocess.CompletedProcess:
    return subprocess.run(
        [PY, str(root / case["checker"])],
        cwd=root, capture_output=True, text=True, timeout=300,
    )


def run_case(root: Path, case, baselines: dict):
    """Apply one mutation in the shared scratch tree, run it, then restore.

    One tree is reused for every case: a per-case copy costs more than the
    checkers themselves.  The tree is restored from the untouched source after
    each case, so a case can never inherit another case's mutation.
    """
    if case["checker"] not in baselines:
        baseline = run_checker(root, case)
        baselines[case["checker"]] = (
            baseline.returncode,
            (baseline.stdout + baseline.stderr)[-800:],
        )
    baseline_code, baseline_output = baselines[case["checker"]]
    if baseline_code != 0:
        return {
            "name": case["name"], "status": "error",
            "detail": "checker fails on the clean copy; the case proves nothing",
            "output": baseline_output,
        }

    target = root / case["file"]
    original = target.read_bytes() if target.exists() else None
    try:
        write_mutation(root, case)
        mutated = run_checker(root, case)
    finally:
        if original is None:
            target.unlink(missing_ok=True)
        else:
            target.unlink(missing_ok=True)
            target.write_bytes(original)

    caught = mutated.returncode != 0
    return {
        "name": case["name"],
        "status": "caught" if caught else "MISSED",
        "checker": case["checker"],
        "why": case["why"],
        "output": (mutated.stdout + mutated.stderr)[-800:],
    }


def main(argv) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--case", action="append", default=[], metavar="NAME")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--keep", action="store_true", help="keep the scratch tree")
    args = parser.parse_args(argv[1:])

    known = {case["name"]: case for case in MUTATIONS}
    if args.list:
        for case in MUTATIONS:
            print(f"{case['name']:26} {case['checker']:34} {case['why']}")
        return 0
    unknown = sorted(set(args.case) - set(known))
    if unknown:
        parser.error(f"unknown case(s): {', '.join(unknown)}")
    selected = [known[name] for name in args.case] if args.case else list(MUTATIONS)

    scratch = Path(tempfile.mkdtemp(prefix="uh-mutation-", dir=REPO / "tmp"))
    root = scratch / "tree"
    copied_tree(root)
    baselines: dict = {}
    results = []
    try:
        for case in selected:
            result = run_case(root, case, baselines)
            results.append(result)
            if not args.json:
                print(f"[{result['status'].upper():6}] {result['name']}")
                if result["status"] != "caught":
                    for line in result.get("output", "").splitlines()[-6:]:
                        print(f"         {line}")
    finally:
        if not args.keep:
            shutil.rmtree(scratch, ignore_errors=True)
        else:
            print(f"scratch kept at {scratch}")

    missed = [r for r in results if r["status"] != "caught"]
    ok = not missed
    if args.json:
        print(json.dumps({"ok": ok, "cases": results}, indent=2))
    else:
        caught = len(results) - len(missed)
        print(f"\nmutation cases: {caught} caught, {len(missed)} missed"
              f" ({len(results)} total)")
        if missed:
            print("a checker that does not fail on its own mutation is not a test")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
