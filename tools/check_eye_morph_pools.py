#!/usr/bin/env python3
"""Run the actual pool ACS with deterministic rolls and the built-in definitions."""
from pathlib import Path
import subprocess
import tempfile

from check_bonus_event_settings import function, translate

ACS = Path(__file__).resolve().parents[1] / "src/acs_source"

STUBS = r'''
#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#include <strings.h>
typedef const char *str;
#define StrCmp strcmp
#define StrICmp strcasecmp
#define DefineEyeMorphPool DefineEyeMorphPoolCore
#define SetEyeMorphPoolEntry SetEyeMorphPoolEntryCore

// Treat every slot in both ID ranges as defined.
bool IsEyeDefined(int id) { return id >= -256 && id < 200; }

int next_roll, expected_total;
int acs_random(int lo, int hi) {
    assert(lo == 1 && hi == expected_total);
    assert(next_roll >= lo && next_roll <= hi);
    int result = next_roll;
    next_roll = 0;
    return result;
}
'''

TESTS = r'''
void draw(str pool, int mode, int total, int roll, str actor) {
    // A zero roll forbids any RNG call. A positive roll requires exactly one.
    expected_total = total;
    next_roll = roll;
    assert(!strcmp(PickEyeMorphActorCore(pool, mode), actor));
    assert(next_roll == 0);
}

void test_builtin(void) {
    RegisterVanillaEyeMorphPools();
    draw("MoneyBait", UHEM_MODE_SHOT, 1377477, 420523, "Plain_Moola");
    draw("moneybait", UHEM_MODE_SHOT, 1377477, 420524, "MLG_Moola");
    draw("MoneyBait", UHEM_MODE_GIVER, 1377477, 1377477, "Furry_MoolaGiver");
    draw("MoneyBomb", UHEM_MODE_BURST, 1214870, 1, "Ghost_MoolaB");
    draw("MoneyBomb", UHEM_MODE_SHOT, 0, 0, "");
    assert(GetEyeMorphPoolWeightCore("MoneyBomb", 14) == UHEM_FAIL);
    assert(!strcmp(GetEyeMorphPoolActorCore("MoneyBait", 2, UHEM_MODE_BURST), "Ghost_MoolaB32"));
    assert(!strcmp(GetEyeMorphPoolActorCore("MoneyBomb", 2, UHEM_MODE_BURST), "Ghost_MoolaB"));
}

void test_addon(void) {
    assert(DefineEyeMorphPool("") == UHEM_FAIL);
    assert(SetEyeMorphPoolEntry("Missing", 0, "a", "", "", 1) == UHEM_FAIL);
    draw("Missing", UHEM_MODE_SHOT, 0, 0, "");
    int pool = DefineEyeMorphPool("Potion");
    assert(pool >= 0 && DefineEyeMorphPool("potion") == pool);
    assert(SetEyeMorphPoolEntry("Potion", -257, "a", "", "", 1) == UHEM_FAIL);
    assert(SetEyeMorphPoolEntry("Potion", 0, "", "", "", 1) == UHEM_FAIL);
    assert(SetEyeMorphPoolEntry("Potion", 0, "a", "", "", -1) == UHEM_FAIL);
    assert(SetEyeMorphPoolEntry("Potion", 0, "a", "", "", 1000001) == UHEM_FAIL);
    assert(!IsEyeReferencedByMorphPool(0));

    int row = SetEyeMorphPoolEntry("Potion", -256, "old", "", "", 0);
    assert(row >= 0 && IsEyeReferencedByMorphPool(-256));
    assert(GetEyeMorphPoolWeightCore("Potion", -256) == 0);
    draw("Potion", UHEM_MODE_SHOT, 0, 0, "");
    assert(SetEyeMorphPoolEntry("Potion", -1, "", "burst", "", 1000000) >= 0);
    assert(SetEyeMorphPoolEntry("Potion", 199, "parked", "", "", 0) >= 0);
    assert(SetEyeMorphPoolEntry("Potion", 0, "b", "", "", 1) >= 0);
    assert(SetEyeMorphPoolEntry("POTION", -256, "a", "", "", 3) == row);
    assert(GetEyeMorphPoolWeightCore("Potion", -256) == 3);
    for (int roll = 1; roll <= 4; roll++)
        draw("Potion", UHEM_MODE_SHOT, 4, roll, roll <= 3 ? "a" : "b");
    draw("Potion", UHEM_MODE_BURST, 1000000, 1000000, "burst");
    draw("Potion", UHEM_MODE_GIVER, 0, 0, "");
    draw("Potion", -1, 0, 0, "");
    draw("Potion", 3, 0, 0, "");
    assert(!strcmp(GetEyeMorphPoolActorCore("Potion", -256, 3), ""));
}

void test_capacity(void) {
    char names[64][16];
    for (int pool = 0; pool < 64; pool++) {
        snprintf(names[pool], sizeof names[pool], "pool%d", pool);
        assert(DefineEyeMorphPool(names[pool]) == pool);
        for (int eye = 0; eye < 16; eye++)
            assert(SetEyeMorphPoolEntry(names[pool], eye, "a", "", "", 1) == pool*16 + eye);
    }
    assert(DefineEyeMorphPool("overflow") == UHEM_FAIL);
    assert(DefineEyeMorphPool("POOL63") == 63);
    assert(SetEyeMorphPoolEntry("pool63", 16, "b", "", "", 1) == UHEM_FAIL);
    assert(SetEyeMorphPoolEntry("pool63", 15, "b", "", "", 2) == 1023);
    draw("pool63", UHEM_MODE_SHOT, 17, 17, "b");
    draw("pool0", UHEM_MODE_SHOT, 16, 16, "a");
}

int main(int argc, char **argv) {
    assert(argc == 2);
    if (!strcmp(argv[1], "builtin")) test_builtin();
    else if (!strcmp(argv[1], "addon")) test_addon();
    else test_capacity();
    return 0;
}
'''


def main():
    pool = (ACS / "_imports/uhempool.acs").read_text()
    eyes = (ACS / "classes/demoneyes/definitions/uh_eyedefs.acs").read_text()
    code = translate(pool + "\n" + function(eyes, "RegisterVanillaEyeMorphPools"))
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "pool"
        subprocess.run(["cc", "-std=c99", "-Wall", "-Wextra", "-Werror", "-x", "c",
                        "-", "-o", binary], input=STUBS + code + TESTS, text=True, check=True)
        # Each scenario starts with a fresh registry, as on a new map.
        for scenario in ("builtin", "addon", "capacity"):
            subprocess.run([binary, scenario], cwd=tmp, check=True)
    print("ok: eye morph pools, built-in weights, addon updates and capacity")


if __name__ == "__main__":
    main()
