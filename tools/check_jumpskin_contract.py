#!/usr/bin/env python3
"""Verify the v6c JUMPSKIN shadow contract and DECORATE caller bindings.

Compiles and runs the actual JUMPSKIN.acs cache, inverted-gravity velocity,
and state-name resolver functions under C stubs, then statically checks that
ConstIntList_Uacsprops.dec constants match JUMPSKIN.acs and every
uh_skin_gotoIfAir / uh_skin_gotoIfGround caller targets an existing state label
on its actor.
"""
from __future__ import annotations

from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
JUMPSKIN = ROOT / "src/acs_source/v6b_overrides/corescripts/systems/JUMPSKIN.acs"
CONSTS = ROOT / "src/actors/ConstIntList_Uacsprops.dec"
MEGAMAN = ROOT / "src/actors/classes/survivors/MegaMan.dec"


def extract_function(source: str, name: str) -> str:
    match = re.search(
        rf"function\s+(?:void|int|bool|str)\s+{re.escape(name)}\s*\([^\n]*\n.*?\n\}}",
        source,
        re.M | re.S,
    )
    if not match:
        raise AssertionError(f"Could not locate function {name} in {JUMPSKIN}")
    body = match.group()
    return re.sub(r"^function\s+", "", body)


def parse_defines(text: str) -> dict[str, int]:
    return {
        m.group(1): int(m.group(2))
        for m in re.finditer(r"^#define\s+(UH_SKINST_\w+)\s+(\d+)", text, re.M)
    }


def parse_decorate_consts(text: str) -> dict[str, int]:
    return {
        m.group(1): int(m.group(2))
        for m in re.finditer(r"^const\s+int\s+(UH_SKINST_\w+)\s*=\s*(\d+)\s*;", text, re.M)
    }


def run_c_contracts(source: str) -> None:
    defines_block = "\n".join(
        line
        for line in source.splitlines()
        if line.startswith("#define UH_SKINST_")
        or line.startswith("#define SCACHE_SKIN_")
        or line.startswith("#define MAX_SKIN_FRAMES")
    )
    funcs = "\n\n".join(
        extract_function(source, fn)
        for fn in (
            "max",
            "min",
            "CheckForVar",
            "UH_Skin_IsInvertedGravity",
            "UH_Skin_RelativeVelZ",
            "UH_Skin_ResolveState",
            "checkPlayerMoving",
            "UH_Skin_ResolveGroundState",
            "cacheSkinInfoIfNotCached",
            "getNumberOfWalkFrames",
            "getNumberOfFramesPerWalk",
            "checkHasJumpFrames",
            "checkHasWalkShootFrames",
        )
    )
    # Translate ACS StrParam(s:"Prefix", i:expr) and StrParam(s:"Prefix", s:expr)
    # into a tiny ring-buffer C helper.
    funcs = re.sub(
        r'StrParam\(\s*s:("[^"]*")\s*,\s*i:([^)]+)\)',
        r'strparam_si(\1, \2)',
        funcs,
    )
    funcs = re.sub(
        r'StrParam\(\s*s:("[^"]*")\s*,\s*s:([^)]+)\)',
        r'strparam_ss(\1, \2)',
        funcs,
    )
    # In ACS, `int skinInfoCache[MAX_PLAYERS][10]` holds both ints and string
    # handles; store intptr_t in C so string pointers round-trip cleanly.
    funcs = funcs.replace("skinInfoCache[pln][SCACHE_SKIN_CLASS] = cls;",
                          "skinInfoCacheClass[pln] = cls;")
    funcs = funcs.replace("skinInfoCache[pln][SCACHE_SKIN_CLASS]",
                          "skinInfoCacheClass[pln]")
    # ACS `for (int i = ...)` has function scope; hoist `i` for C99.
    funcs = funcs.replace("for (int i = 0; i < MAX_SKIN_FRAMES; i++) {",
                          "int i;\n    for (i = 0; i < MAX_SKIN_FRAMES; i++) {")
    # Distinguish string-returning "name" property from int-returning properties in C.
    funcs = funcs.replace('GetSkinProperty(skin, "name")',
                          'GetSkinPropertyStr(skin, "name")')

    stubs = r'''
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <strings.h>

typedef const char *str;
#define MAX_PLAYERS 64
#define PLN_TID 1000
#define PLAYERSKIN_VISIBLE 3
#define SPROP_TYPE_INT 1
#define SPROP_TYPE_BOOL 2
#define APROP_Gravity 10

static char str_ring[32][128];
static int str_ring_idx = 0;

static str strparam_si(str prefix, int val) {
    char *buf = str_ring[str_ring_idx++ & 31];
    snprintf(buf, 128, "%s%d", prefix, val);
    return buf;
}

static str strparam_ss(str prefix, str suffix) {
    char *buf = str_ring[str_ring_idx++ & 31];
    snprintf(buf, 128, "%s%s", prefix, suffix);
    return buf;
}

static int StrICmp(str a, str b) { return strcasecmp(a ? a : "", b ? b : ""); }

// Mock player/world state
static int cur_pln = 0;
static int cur_skin = 0;
static str cur_class = "MegaManU";
static int cur_ceiling_flag = 0;
static int cur_no_walk_sprite = 0;
static int cur_gravity = 65536;
static int cur_velx = 0;
static int cur_vely = 0;
static int cur_velz = 0;
static int globalVector1 = 0;
static int globalVector2 = 0;
static int globalVector3 = 0;
static int globalVector4 = 0;
static int cur_user_walk = 0;
static int cur_user_jumps = 0;
static int cur_user_runandgun = 0;
static int walk_anim_calls = 0;
static int skin_prop_calls = 0;

static int PlayerNumber(void) { return cur_pln; }
static int GetPlayerSkin(int pln, int type) {
    (void)pln;
    assert(type == PLAYERSKIN_VISIBLE);
    return cur_skin;
}
static str GetActorClass(int tid) { (void)tid; return cur_class; }
static int CheckInventory(str item) {
    if (strcmp(item, "CeilingFlag") == 0) return cur_ceiling_flag;
    if (strcmp(item, "PlayerPropertyNoWalkSprite") == 0) return cur_no_walk_sprite;
    return 0;
}
static int GetActorProperty(int tid, int prop) {
    (void)tid;
    assert(prop == APROP_Gravity);
    return cur_gravity;
}
static int GetActorVelX(int tid) { (void)tid; return cur_velx; }
static int GetActorVelY(int tid) { (void)tid; return cur_vely; }
static int GetActorVelZ(int tid) { (void)tid; return cur_velz; }

static int user_var_state = 0;
static void SetUserVariable(int tid, str name, int val) {
    (void)tid;
    user_var_state = 0;
    if (strcmp(name, "user_customizedWalkAnimation") == 0 && cur_user_walk) user_var_state = val;
    if (strcmp(name, "user_jumpAnimations") == 0 && cur_user_jumps) user_var_state = val;
    if (strcmp(name, "user_runAndGunAnimations") == 0 && cur_user_runandgun) user_var_state = val;
}
static int GetUserVariable(int tid, str name) { (void)tid; (void)name; return user_var_state; }

static int ACS_NamedExecuteWithResult(str script, int arg0) {
    walk_anim_calls++;
    if (strcmp(script, "WalkAnimation_CustomWalkBoss") == 0) {
        if (arg0 == -1) return 2;
        return arg0 == 0 ? 3 : 7;
    }
    return 5;
}

static intptr_t GetSkinPropertyImpl(int skin, str prop, bool checkType) {
    skin_prop_calls++;
    if (skin == 0) {
        if (strcmp(prop, "name") == 0) return (intptr_t)"Base";
        return 0;
    }
    if (skin == 1) {
        if (strcmp(prop, "name") == 0) return (intptr_t)"JumpSkin";
        if (strcmp(prop, "walkingframes") == 0) return checkType ? SPROP_TYPE_INT : 3;
        if (strcmp(prop, "walkingframetime1") == 0) return checkType ? SPROP_TYPE_INT : 4;
        if (strcmp(prop, "walkingframetime2") == 0) return checkType ? SPROP_TYPE_INT : 6;
        if (strcmp(prop, "walkingframetime3") == 0) return checkType ? SPROP_TYPE_INT : 4;
        if (strcmp(prop, "jumps") == 0) return checkType ? SPROP_TYPE_BOOL : 1;
        if (strcmp(prop, "runandguns") == 0) return checkType ? SPROP_TYPE_BOOL : 1;
        return 0;
    }
    if (skin == 2) {
        if (strcmp(prop, "name") == 0) return (intptr_t)"PlainSkin";
        return 0;
    }
    return (intptr_t)"";
}

static str GetSkinPropertyStr(int skin, str prop) {
    return (str)GetSkinPropertyImpl(skin, prop, false);
}

#define GetSkinProperty2(s, p) ((int)GetSkinPropertyImpl((s), (p), false))
#define GetSkinProperty3(s, p, ct) ((int)GetSkinPropertyImpl((s), (p), (ct)))
#define GET_SP_MACRO(_1, _2, _3, NAME, ...) NAME
#define GetSkinProperty(...) GET_SP_MACRO(__VA_ARGS__, GetSkinProperty3, GetSkinProperty2)(__VA_ARGS__)

static int skinInfoCache[MAX_PLAYERS][10];
static str skinInfoCacheClass[MAX_PLAYERS];
'''

    tests = r'''
int main(void) {
    // 1. Base skin, survivor without jump user vars.
    cur_pln = 0; cur_skin = 0; cur_class = "Igniter";
    cur_user_walk = 0; cur_user_jumps = 0; cur_user_runandgun = 0;
    assert(!checkHasJumpFrames());
    assert(!checkHasWalkShootFrames());
    assert(getNumberOfWalkFrames() == 4);
    assert(getNumberOfFramesPerWalk(0) == 5);

    // 2. Morph into a Boss keeping the same Base skin index (0), now with jump/walk vars.
    cur_class = "CustomWalkBoss";
    cur_user_walk = 1; cur_user_jumps = 1; cur_user_runandgun = 1;
    walk_anim_calls = 0;
    assert(checkHasJumpFrames());
    assert(checkHasWalkShootFrames());
    assert(getNumberOfWalkFrames() == 2);
    assert(getNumberOfFramesPerWalk(0) == 3);
    assert(getNumberOfFramesPerWalk(1) == 7);
    assert(walk_anim_calls > 0);

    // Cache hit when neither skin nor class changed.
    int calls_before = walk_anim_calls;
    assert(checkHasJumpFrames());
    assert(walk_anim_calls == calls_before);

    // 3. Unmorph back to Igniter on the same Base skin index (0).
    cur_class = "Igniter";
    cur_user_walk = 0; cur_user_jumps = 0; cur_user_runandgun = 0;
    assert(!checkHasJumpFrames());
    assert(!checkHasWalkShootFrames());
    assert(getNumberOfWalkFrames() == 4);
    assert(getNumberOfFramesPerWalk(0) == 5);

    // 4. Custom SKININFO skin (JumpSkin -> PlainSkin -> Base).
    cur_class = "MegaManU";
    cur_skin = 1;
    assert(checkHasJumpFrames());
    assert(checkHasWalkShootFrames());
    assert(getNumberOfWalkFrames() == 3);
    assert(getNumberOfFramesPerWalk(0) == 4);
    assert(getNumberOfFramesPerWalk(1) == 6);
    assert(getNumberOfFramesPerWalk(2) == 4);

    cur_skin = 2;
    assert(!checkHasJumpFrames());
    assert(!checkHasWalkShootFrames());
    assert(getNumberOfWalkFrames() == 4);

    // 5. Out-of-range player numbers and negative skin indices stay safe.
    cur_pln = -1;
    assert(!checkHasJumpFrames());
    assert(!checkHasWalkShootFrames());
    assert(getNumberOfWalkFrames() == 4);
    assert(getNumberOfFramesPerWalk(0) == 5);
    cur_pln = 64;
    assert(!checkHasJumpFrames());
    cur_pln = 1; cur_skin = -1; cur_class = "CustomWalkBoss";
    cur_user_jumps = 1; cur_user_walk = 0; cur_user_runandgun = 0;
    assert(checkHasJumpFrames());

    // 6. Inverted gravity / CeilingFlag relative vertical velocity.
    cur_ceiling_flag = 0; cur_gravity = 65536;
    cur_velz = 12 * 65536;
    assert(!UH_Skin_IsInvertedGravity());
    assert(UH_Skin_RelativeVelZ() == 12 * 65536);
    cur_velz = -8 * 65536;
    assert(UH_Skin_RelativeVelZ() == -8 * 65536);

    cur_ceiling_flag = 1; cur_gravity = 65536;
    cur_velz = -12 * 65536; // rising away from ceiling
    assert(UH_Skin_IsInvertedGravity());
    assert(UH_Skin_RelativeVelZ() == 12 * 65536);
    cur_velz = 8 * 65536;   // falling toward ceiling
    assert(UH_Skin_RelativeVelZ() == -8 * 65536);

    cur_ceiling_flag = 0; cur_gravity = -65536;
    cur_velz = -6 * 65536;
    assert(UH_Skin_IsInvertedGravity());
    assert(UH_Skin_RelativeVelZ() == 6 * 65536);

    // 7. State-name resolver covers every selector and rejects unknown IDs.
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_SPAWN, 0), "Spawn") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_SPAWNFRAME, 0), "SpawnFrame") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_AIR, 0), "Air") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_JUMPING, 0), "Jumping") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MISSILE, 0), "Missile") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MISSILE, 4), "Missile_4") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MISSILE_AIR, 9), "Missile_Air_9") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MISSILE2, 17), "Missile2_17") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MISSILE2_AIR, 6), "Missile2_Air_6") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MISSILE3, 0), "Missile3") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MISSILE3, 2), "Missile3_2") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MISSILE3_AIR, 1), "Missile3_Air_1") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MISSILEFRAME, 0), "MissileFrame") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MISSILEFRAME, 8), "MissileFrame_8") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MISSILEFRAME_AIR, 3), "MissileFrame_Air_3") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MISSILECRACKER, 58), "MissileCracker_58") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MISSILECRACKER_AIR, 58), "MissileCracker_Air_58") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MELEE, 7), "Melee_7") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MELEE_AIR, 1), "Melee_Air_1") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_MISSILEF, 9), "MissileF9") == 0);
    assert(strcmp(UH_Skin_ResolveState(UH_SKINST_OJAIR, 1), "OJAir1") == 0);
    assert(strcmp(UH_Skin_ResolveState(999, 1), "") == 0);

    // 8. Ground landing target resumes See for moving players without breaking
    //    NoWalkSprite suppression or attack-sequence landings.
    cur_pln = 0;
    globalVector1 = 1 << 0;
    cur_velx = 5 * 65536; cur_vely = 0; cur_no_walk_sprite = 0;
    assert(strcmp(UH_Skin_ResolveGroundState(UH_SKINST_SPAWN, 0), "See") == 0);
    assert(strcmp(UH_Skin_ResolveGroundState(UH_SKINST_SPAWNFRAME, 0), "SpawnFrame") == 0);
    assert(strcmp(UH_Skin_ResolveGroundState(UH_SKINST_MISSILE, 2), "Missile_2") == 0);
    cur_no_walk_sprite = 1;
    assert(strcmp(UH_Skin_ResolveGroundState(UH_SKINST_SPAWN, 0), "Spawn") == 0);
    cur_no_walk_sprite = 0;
    globalVector1 = 0;
    assert(strcmp(UH_Skin_ResolveGroundState(UH_SKINST_SPAWN, 0), "Spawn") == 0);
    return 0;
}
'''
    with tempfile.TemporaryDirectory(prefix="uh-jumpskin-") as directory:
        path = Path(directory)
        (path / "test.c").write_text(
            stubs + "\n" + defines_block + "\n" + funcs + "\n" + tests,
            encoding="utf-8",
        )
        subprocess.run(
            ["cc", "-std=c99", "-Wall", "-Wextra", "-Werror",
             str(path / "test.c"), "-o", str(path / "test")],
            check=True,
        )
        subprocess.run([str(path / "test")], check=True)


def resolve_state_py(kind: int, step: int) -> str:
    table = {
        0: lambda s: "Spawn",
        1: lambda s: "SpawnFrame",
        2: lambda s: "Air",
        3: lambda s: "Jumping",
        4: lambda s: f"Missile_{s}" if s > 0 else "Missile",
        5: lambda s: f"Missile_Air_{s}",
        6: lambda s: f"Missile2_{s}",
        7: lambda s: f"Missile2_Air_{s}",
        8: lambda s: f"Missile3_{s}" if s > 0 else "Missile3",
        9: lambda s: f"Missile3_Air_{s}",
        10: lambda s: f"MissileFrame_{s}" if s > 0 else "MissileFrame",
        11: lambda s: f"MissileFrame_Air_{s}",
        12: lambda s: f"MissileCracker_{s}",
        13: lambda s: f"MissileCracker_Air_{s}",
        14: lambda s: f"Melee_{s}",
        15: lambda s: f"Melee_Air_{s}",
        16: lambda s: f"MissileF{s}",
        17: lambda s: f"OJAir{s}",
    }
    return table[kind](step)


def check_decorate_callers(consts: dict[str, int]) -> int:
    call_re = re.compile(
        r'A_ClientsideACSExecute\(\s*"(uh_skin_gotoIf(?:Air|Ground))"\s*,\s*(UH_SKINST_\w+)(?:\s*,\s*(\d+))?\s*\)',
        re.I,
    )
    actor_re = re.compile(r"^\s*actor\s+(\w+)", re.I)
    label_re = re.compile(r"^\s*([A-Za-z0-9_.]+):")

    checked = 0
    for dec in sorted((ROOT / "src/actors").rglob("*.dec")):
        text = dec.read_text(encoding="utf-8", errors="ignore")
        if "uh_skin_gotoIf" not in text:
            continue
        actor = None
        in_states = False
        labels: dict[str, set[str]] = {}
        calls: list[tuple[str, int, str, int]] = []
        for lineno, line in enumerate(text.splitlines(), 1):
            m = actor_re.match(line)
            if m:
                actor = m.group(1)
                labels.setdefault(actor, set())
                in_states = False
                continue
            if re.match(r"^\s*States\s*(?:\{|$)", line, re.I):
                in_states = True
                continue
            if in_states and line.strip() == "}":
                in_states = False
                continue
            if not in_states or actor is None:
                continue
            lm = label_re.match(line)
            if lm:
                labels[actor].add(lm.group(1))
            for cm in call_re.finditer(line):
                const_name = cm.group(2)
                step = int(cm.group(3)) if cm.group(3) else 0
                calls.append((actor, lineno, const_name, step))
        for actor, lineno, const_name, step in calls:
            if const_name not in consts:
                raise AssertionError(f"{dec}:{lineno}: unknown constant {const_name}")
            target = resolve_state_py(consts[const_name], step)
            if target not in labels[actor]:
                raise AssertionError(
                    f"{dec}:{lineno}: actor {actor} targets missing state {target!r}"
                )
            checked += 1
    assert checked >= 300, f"expected >= 300 migrated caller checks, got {checked}"
    return checked


def check_megaman_template() -> None:
    text = MEGAMAN.read_text(encoding="utf-8")
    m = re.search(r"actor\s+MegaManU\b.*?\n\}", text, re.S)
    assert m, "MegaManU actor not found"
    body = m.group()
    labels = set(re.findall(r"^\s*([A-Za-z0-9_.]+):", body, re.M))
    required = {
        "Spawn", "SpawnNoJump", "See", "See1", "See2", "See3", "See4",
        "Jumping", "Falling", "Missile", "GetWeapon",
        "JumpMissile", "FallingMissile",
    }
    for i in range(9):
        required.add(f"Missile{i}")
        required.add(f"JumpMissile{i}")
        required.add(f"FallingMissile{i}")
        for w in range(1, 5):
            required.add(f"See{w}Missile{i}")
    missing = sorted(required - labels)
    assert not missing, f"MegaManU missing v6c JUMPSKIN labels: {missing}"
    assert 'A_JumpIfInventory("VivifyDelay3", 1, "GetWeapon")' in body
    for script in (
        "core_skin_checkGotoJumping",
        "core_skin_checkGotoWalk",
        "core_skin_gotoSpawn",
        "core_skin_clearWalkingAnimation",
        "core_skin_checkGotoSpawnRising",
        "core_skin_checkGotoSpawnFalling",
        "core_skin_checkGotoJumpMissile",
        "core_skin_checkGotoWalkingMissile",
        "core_skin_checkGotoMissileRising",
        "core_skin_checkGotoMissileFalling",
    ):
        assert f'A_ClientsideACSExecute("{script}"' in body, f"MegaManU missing {script}"
    # Keep a 20-tic server See sequence so PlayRunning does not broadcast
    # STATE_PLAYER_SEE every tic on dedicated servers.
    see_match = re.search(r"^\s*See:\n(.*?)(?=^\s*[A-Za-z0-9_.]+:)", body, re.M | re.S)
    assert see_match, "MegaManU See state not found"
    see_tics = sum(
        int(m.group(1))
        for m in re.finditer(r"^\s*\S+\s+\S+\s+(\d+)\b", see_match.group(1), re.M)
    )
    assert see_tics >= 20, f"MegaManU See sequence too short on server ({see_tics} tics)"
    # BalladeGB AltFire (VivifyDelay8) must target server-exiting Missile_Air, not client-only Air.
    ballade = (ROOT / "src/actors/classes/bosses/BalladeGB.dec").read_text(encoding="utf-8")
    assert 'A_JumpIfInventory("VivifyDelay8", 1, "Missile_Air")' in ballade
    assert 'Missile_Air:\n    8A68 Y 1 A_JumpIf(CallACS("core_CheckFooting"), "Spawn")' in ballade


def main() -> None:
    source = JUMPSKIN.read_text(encoding="utf-8")
    acs_defs = parse_defines(source)
    dec_consts = parse_decorate_consts(CONSTS.read_text(encoding="utf-8"))
    assert acs_defs == dec_consts, (
        f"UH_SKINST_* drift between JUMPSKIN.acs and ConstIntList_Uacsprops.dec: "
        f"{acs_defs} != {dec_consts}"
    )
    run_c_contracts(source)
    checked = check_decorate_callers(dec_consts)
    check_megaman_template()
    print(
        f"JUMPSKIN contract passed: Morph cache, inverted gravity, "
        f"{len(dec_consts)} selectors, {checked} DECORATE callers, and MegaManU v6c template"
    )


if __name__ == "__main__":
    main()
