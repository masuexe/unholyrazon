#!/usr/bin/env python3
"""Execute registry ACS against deterministic engine inputs, separately from ACC."""
from pathlib import Path
import re
import subprocess
import tempfile

from check_bonus_event_settings import translate

IMPORTS = Path(__file__).resolve().parents[1] / "src/acs_source/_imports"

STUBS = r'''
#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#include <strings.h>
typedef const char *str;
#define StrCmp strcmp
#define StrICmp strcasecmp
int expected_total, next_roll;
int acs_random(int lo, int hi) {
    assert(lo == 1 && hi == expected_total);
    assert(next_roll >= lo && next_roll <= hi);
    int result = next_roll;
    next_roll = 0;
    return result;
}
'''


def run(code):
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "registry"
        subprocess.run(["cc", "-std=c99", "-Wall", "-Wextra", "-Werror", "-x", "c",
                        "-", "-o", binary], input=STUBS + code, text=True, check=True)
        subprocess.run([binary], cwd=tmp, check=True)


def music():
    states = re.findall(r"^#libdefine UHDB_ROW_.*", (IMPORTS / "uhdt.acs").read_text(), re.M)
    code = translate("\n".join(states) + "\n" + (IMPORTS / "uhmusdb.acs").read_text())
    run(r'''
int allow_optional;
int GetCVar(str name) {
    assert(!strcmp(name, "uh_sv_optionalmusic"));
    return allow_optional;
}
bool IsBossDefined(int id) { return id == -1 || id == 0; }
''' + code + r'''
int main(void) {
    int spawn = UHMUS_KIND_SPAWN, win = UHMUS_KIND_WINNER;
    assert(!IsMusicRowEnabled(-1) && !IsMusicRowDefined(0));
    assert(AddBossMusicCore(1, spawn, 0, "A", "", "", "", 1, 0) == UHMUS_FAIL);
    assert(AddEventMusicCore(spawn, 0, "A", "", "", "", 1, 0, 0, 0) == UHMUS_FAIL);
    assert(RemoveEventMusicCore(win, 0, "*") == UHMUS_ERR_BADARG);
    assert(AddBossMusicCore(-1, spawn, 0, "A", "", "", "", 3, 0) == 0);
    assert(AddBossMusicCore(-1, spawn, 0, "a", "", "", "", 1, 1) == 1);
    assert(AddBossMusicCore(0, spawn, 0, "A", "", "", "", 99, 0) == 2);
    assert(AddEventMusicCore(win, 0, "A", "", "", "", 42, 0, 123, 7) == 3);
    assert(GetBossMusicDurationByRow(3) == 123 && GetBossMusicEmuFlagByRow(3) == 1);
    expected_total = next_roll = 3;
    assert(PickBossMusicRow(-1, spawn, 0) == 0 && !next_roll);
    allow_optional = 1;
    expected_total = next_roll = 4;
    assert(PickBossMusicRow(-1, spawn, 0) == 1 && !next_roll);
    assert(SetBossMusicEnabledCore(0, spawn, 0, "A", 0) == UHMUS_OK);
    assert(AddBossMusicCore(0, spawn, 0, "A", "new", "", "", 1, 1) == 2);
    assert(IsBossReferencedByMusic(0) && !IsMusicRowEnabled(2));
    assert(!strcmp(GetBossMusicTitleByRow(2), "new"));
    assert(RemoveBossMusicCore(0, spawn, 0, "A") == UHMUS_OK);
    assert(!IsBossReferencedByMusic(0) && !strcmp(GetBossMusicTitleByRow(2), ""));
    assert(SetMusicRowEnabled(2, 1) == UHMUS_ERR_NOTFOUND);
    assert(PickBossMusicRow(0, spawn, 0) == -1);
    assert(SetEventMusicEnabledCore(win, 0, "A", 0) == UHMUS_OK);
    assert(AddEventMusicCore(win, 0, "A", "", "", "", 9, 0, 234, 0) == 3);
    assert(GetBossMusicDurationByRow(3) == 234 && !GetBossMusicEmuFlagByRow(3));
    assert(GetDefinedMusicRowCount() == 3 && GetEnabledMusicRowCount() == 2);
    assert(PickEventMusicRow(win, 0) == -1);
    assert(RemoveEventMusicCore(win, 0, "A") == UHMUS_OK);
    for (int i = 4; i < UH_MAX_BOSS_MUSICS; i++)
        assert(AddEventMusicCore(win, i, "B", "", "", "", 1, 0, 0, 0) == i);
    assert(AddEventMusicCore(win, 0, "C", "", "", "", 1, 0, 0, 0) == UHMUS_FAIL);
    assert(AddEventMusicCore(win, 0, "A", "", "", "", 1000000, 0, 123, 0) == 3);
    assert(AddEventMusicCore(win, 0, "A", "", "", "", 1000001, 0, 456, 0) == UHMUS_FAIL);
    assert(GetBossMusicDurationByRow(3) == 123);
    expected_total = next_roll = 1000000;
    assert(PickEventMusicRow(win, 0) == 3 && !next_roll);
    return 0;
}
''')


def presentation():
    code = translate((IMPORTS / "uhtipdb.acs").read_text())
    run(r'''
#define StrLen strlen
#define UHSURV_FAIL -9999
#define UHBOSS_FAIL -9999
#define UHEYE_FAIL -9999
str GetActorClass(int tid) { assert(tid == 1); return "probe"; }
int CheckActorInventory(int tid, str trigger) { return tid == 1 && !strcmp(trigger, "active"); }
int GetCVar(str name) { assert(*name); return 0; }
int FindSurvivorByActor(str name) { return !strcmp(name,"multi") ? -1 : UHSURV_FAIL; }
int FindBossByActor(str name) { return !strcmp(name,"multi") ? 0 : UHBOSS_FAIL; }
int FindEyeByActor(str name) { return !strcmp(name,"eye") ? 1 : UHEYE_FAIL; }
str GetSurvivorName(int id) { assert(id == -1); return "Survivor"; }
str GetBossName(int id) { assert(id == 0); return "Boss"; }
str GetEyeHudName(int id) { assert(id == 1); return "Eye"; }
''' + code + r'''
int main(void) {
    assert(UH_FindPlayerDefinition("multi") == UH_PLDEF_SURVIVOR);
    assert(!strcmp(UH_PlayerDisplayName("multi"), "Survivor"));
    assert(!strcmp(UH_PlayerDisplayName("eye"), "Eye"));
    assert(TeamPresentationRegister("Probe", "A", "face", "score", 91) == 0);
    assert(UH_FindPlayerDefinition("probe") == UH_PLDEF_PRESENTATION);
    assert(TeamPhasePresentationRegister("Probe", 0, "active", "", "", "") == UHTIP_NONE);
    assert(TeamPhasePresentationRegister("Probe", 256, "active", "", "", "") == UHTIP_NONE);
    assert(TeamPhasePresentationRegister("Probe", 255, "off", "", "", "") == 512);
    assert(TeamPhasePresentationRegister("Probe", 3, "active", "alt", "", "raw") == 513);
    assert(TeamPhasePresentationRegister("Probe", 2, "active", "", "icon", "") == 514);
    assert(UH_PlayerPresentationPhase(1) == 3);
    assert(!strcmp(UH_PlayerPhaseScoreIcon("probe", 3), "alt"));
    assert(!strcmp(UH_PlayerPhaseBossMug("probe", 3), "raw"));
    assert(!strcmp(UH_PlayerPhasePortrait("probe", 2), "face"));
    assert(!strcmp(UH_PlayerPhaseScoreIcon("probe", 2), "icon"));
    assert(!strcmp(UH_PlayerPhaseScoreIcon("probe", 4), "score"));
    assert(TeamPhasePresentationRegister("PROBE", 255, "active", "", "", "") == 512);
    assert(UH_PlayerPresentationPhase(1) == 255);
    assert(GetTeamPresentationCount() == 1 && GetTeamPresentationFlags(0) == 91);
    assert(GetTeamPhasePresentationCount() == 3);
    char names[512][16];
    for (int i = 1; i < 512; i++) {
        snprintf(names[i], sizeof names[i], "class%d", i);
        assert(TeamPresentationRegister(names[i], "", "base", "", i) == i);
        if (i <= 125)
            assert(TeamPhasePresentationRegister(names[i], 1, "off", "", "", "") == 514+i);
    }
    assert(TeamPresentationRegister("full", "", "", "", 0) == UHTIP_TABLE_FULL);
    assert(TeamPhasePresentationRegister("full", 1, "off", "", "", "") == UHTIP_TABLE_FULL);
    assert(TeamPresentationRegister("probe", "B", "other", "", 0) == 0);
    assert(!strcmp(UH_PlayerPhaseScoreIcon("probe", 255), "other"));
    assert(GetTeamPresentationFlags(511) == 511 && GetTeamPhasePresentationCount() == 128);
    return 0;
}
''')


def lms():
    codes = re.findall(r"^#libdefine UHDB_.*", (IMPORTS / "uhdt.acs").read_text(), re.M)
    code = translate("\n".join(codes) + "\n" + (IMPORTS / "uhlmsdb.acs").read_text())
    run(r'''
int grants;
void GiveActorInventory(int tid, str actor, int amt) {
    assert(!strcmp(actor, "Item") && tid == amt);
    grants++;
}
''' + code + r'''
int main(void) {
    assert(SetLMSEventPenaltyCore(-1, "default", "P", 1) == -1);
    assert(SetLMSEventPenaltyCore(-1, "", "", 2) == UHLMS_FAIL);
    assert(DefineLMSEventCore(0, "zero", "a", "b", "", "c", "d", "", 5, 0, 0) == 0);
    assert(DefineLMSEventCore(255, "last", "e", "f", "unused", "g", "h", "i", 7, 2, 3) == 255);
    assert(FindLMSEventByStem("LAST") == 255);
    assert(!strcmp(GetLMSEventPenaltyMessage(0), ""));
    assert(!strcmp(GetLMSEventPenaltyMessage(255), "default"));
    assert(!strcmp(GetLMSEventPenaltyIcon(-1), "P"));
    assert(!strcmp(GetLMSEventIcon(255), "g") && GetLMSEventFlags(255) == 7);
    assert(GetLMSEventPenaltyFlags(255) == 1 && GetLMSEventPenaltyFlags(0) == 0);
    assert(SetLMSEventEnabledCore(255, 0) == UHDB_OK);
    assert(PickLMSEvent() == UHLMS_FAIL);
    assert(UpdateLMSEventCore(255, "", "", "", "", "", "", 0, 3, 1) == UHDB_ERR_BADARG);
    assert(!strcmp(GetLMSEventMessage(255), "e"));
    assert(SetLMSEventEnabledCore(255, 1) == UHDB_OK);
    expected_total = next_roll = 3;
    assert(PickLMSEvent() == 255 && !next_roll);
    assert(AddLMSEventDropCore(255, "Item", 1, 0) == 0);
    assert(AddLMSEventDropCore(255, "item", 1, 0) == 0);
    assert(AddLMSEventDropCore(255, "Item", 2, 7) == 1);
    assert(AddLMSEventPenaltyDropCore(-1, "Item", 3, 0) == 2);
    assert(AddLMSEventPenaltyDropCore(255, "Item", 4, 1) == 3);
    assert(AddLMSEventPenaltyDropCore(255, "ITEM", 4, 1) == 3);
    assert(AddLMSEventPenaltyDropCore(255, "Item", 4, 2) == UHLMS_FAIL);
    GrantLMSEventDrops(1, 255, 0);
    GrantLMSEventDrops(2, 255, -1);
    GrantLMSEventPenaltyDrops(3, 255, 0);
    GrantLMSEventPenaltyDrops(0, 255, 1);
    GrantLMSEventPenaltyDrops(0, 0, 0);
    assert(grants == 3);
    assert(UpdateLMSEventCore(255, "a", "b", "custom", "", "", "Z", 0, 0, 1) == UHDB_OK);
    GrantLMSEventPenaltyDrops(4, 255, 1);
    assert(grants == 4 && !strcmp(GetLMSEventPenaltyIcon(255), "Z"));
    assert(RemoveLMSEventCore(255) == UHDB_ERR_REFERENCED);
    assert(RemoveLMSEventCore(0) == UHDB_OK);
    assert(DefineLMSEventCore(1, "ZERO", "", "", "", "", "", "", 0, 0, 0) == UHLMS_FAIL);
    assert(GetDefinedLMSEventCount() == 1 && GetEnabledLMSEventCount() == 1);
    for (int i = 4; i < 512; i++)
        assert(AddLMSEventDropCore(255, "other", i, 0) == i);
    assert(AddLMSEventPenaltyDropCore(-1, "overflow", 1, 0) == UHLMS_FAIL);
    assert(AddLMSEventPenaltyDropCore(-1, "Item", 3, 0) == 2);
    return 0;
}
''')


def bonus():
    debug = (IMPORTS.parent / "debug/rz_debug.acs").read_text()
    probe = debug.split('script "rz_debug_BonusEventDBCheck"', 1)[1].split('\n}', 1)[0]
    assert "UH_BonusEligible(" in probe
    for call in ("PickBonusEvent(", "DefineBonusEventCore(", "random(", "Delay("):
        assert call not in probe, f"live diagnostic must stay synchronous and read-only: {call}"
    codes = re.findall(r"^#libdefine UHDB_.*", (IMPORTS / "uhdt.acs").read_text(), re.M)
    codes += re.findall(r"^#libdefine UH_ER_.*", (IMPORTS / "uhbeset.acs").read_text(), re.M)
    code = translate("\n".join(codes) + "\n" + (IMPORTS / "uhbedb.acs").read_text())
    run(r'''
#define StrLen strlen
#define UH_ER_Get(stem, field) (-1)
#define UH_ER_Target(stem) ""
#define CheckScript(cb, flag) true
#define GetCVar(name) 0
int active = -1;
#define ACS_NamedExecuteWithResult(name) active
void ACS_NamedExecuteAlways(str name, int map, int id, int a, int b) {
    (void)name; (void)map; (void)id; (void)a; (void)b;
}
int GetBonusEventEXTarget(int);
int GetBonusEventMode(int);
str GetBonusEventStem(int);
bool BonusEventMeetsPlayerLimits(int, int);
''' + code + r'''
int define_event(int id, str stem, int weight, int minimum) {
    return DefineBonusEventCore(id, stem, "N", "", "", "", "", "", "", "", "Start", "", "",
                                0, 0, 0, 0, weight, minimum, 0);
}
int main(void) {
    assert(define_event(0, "ffa", 2, 0) == 0);
    assert(define_event(-1, "FFA", 2, 0) == 0);
    assert(define_event(250, "ffa", 2, 0) == UHBE_FAIL);
    assert(define_event(0, "other", 2, 0) == UHBE_FAIL);
    assert(define_event(1, "tier", 1, 12) == 1);
    assert(define_event(-1, "custom", 0, 0) == 200);
    assert(GetDefinedBonusEventCount() == 3 && !IsBonusEventDefined(250));
    expected_total = next_roll = 2;
    assert(PickBonusEvent(4, 0) == 0 && !next_roll);
    expected_total = next_roll = 3;
    assert(PickBonusEvent(12, -1) == 1 && !next_roll);
    expected_total = next_roll = 1;
    assert(PickBonusEvent(12, 0) == 1 && !next_roll);
    active = 200;
    assert(RemoveBonusEventCore(200) == UHDB_ERR_REFERENCED);
    active = -1;
    assert(UpdateBonusEventCore(200, "new", "M", "T", "A", "artist", "S", "H1", "H2",
                  "start", "rebuild", "end", 1, 2, 3, 5, 6, 7, 8) == UHDB_OK);
    assert(!strcmp(GetBonusEventName(200), "new") && !strcmp(GetBonusEventMusicTitle(200), "T"));
    assert(!strcmp(GetBonusEventEndCallback(200), "end") && GetBonusEventArg3(200) == 3);
    assert(GetBonusEventFlags(200) == 5 && GetBonusEventRegisteredWeight(200) == 6);
    assert(GetBonusEventMinPlayers(200) == 7 && GetBonusEventMaxPlayers(200) == 8);
    assert(RemoveBonusEventCore(200) == UHDB_OK);
    assert(define_event(-1, "CUSTOM", 1, 0) == UHBE_FAIL);
    assert(SetBonusEventEnabledCore(0, 0) == UHDB_OK);
    assert(PickBonusEvent(4, -1) == UHBE_FAIL);
    return 0;
}
''')


if __name__ == "__main__":
    music()
    presentation()
    lms()
    bonus()
    print("ok: registry lifecycle, weighted draws and capacity")
