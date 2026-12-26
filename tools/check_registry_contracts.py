#!/usr/bin/env python3
"""Execute registry ACS against deterministic engine inputs, separately from ACC."""
from pathlib import Path
import re
import subprocess
import tempfile

from check_bonus_event_settings import function, translate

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


def copy_moves():
    db = (IMPORTS / "uhcopydb.acs").read_text()
    runtime = (IMPORTS.parent / "classes/shared/copy_weapons/shiny_mega_rolls.acs").read_text()
    code = translate(db[db.index("#libdefine UH_MAX_SHINYMOVES"):] + runtime.split('script "')[0])
    run(r'''
#define UHCOPY_FAIL -9999
#define StrLen strlen
#define GetChar(s, i) ((s)[i])
str StrLeft(str s, int n) {
    static char out[8][64];
    static int used;
    assert(n >= 0 && n < 64 && used < 8);
    return memcpy(out[used++], s, n);
}
int HasCustomNegaSlots(void);
int uh_shinymegawhich[1], player, coin = -1;
str given;
int PlayerNumber(void) { return player; }
void GiveInventory(str actor, int count) { assert(count == 1); given = actor; }
int roll0(int lo, int hi) {
    assert(lo == 0);
    if (!next_roll) {
        assert(hi == 1 && coin >= 0);
        int result = coin;
        coin = -1;
        return result;
    }
    return acs_random(1, hi + 1) - 1;
}
''' + code.replace("acs_random(", "roll0(") + r'''
int main(void) {
    assert(!UH_GiveShinyMegaRoll(1) && !given);
    assert(DefineShinyMegaCopyWepCore(1, "A", 2) == 0);
    assert(DefineShinyMegaCopyWepCore(2, "B", 0) == 0);
    assert(DefineShinyMegaCopyWepCore(3, "a", 3) == 1);
    assert(DefineShinyMegaCopyWepCore(3, "A", 99) == 1);
    assert(DefineShinyMegaCopyWepCore(3, "C", 4) == 2);
    assert(DefineShinyMegaCopyWepCore(2, "c", 5) == 2);
    // Reach every interval, including the first and last roll in each pool.
    const int rows[][15] = {{0,0,3,3,3,3}, {1,2,2,2,3,3,3,3},
                            {0,0,1,2,2,2,3,3,3,3,4,4,4,4,4}};
    int totals[] = {6, 8, 15};
    for (int mode = 1; mode <= 3; ++mode) {
        expected_total = totals[mode-1];
        for (int i = 0; i < expected_total; ++i) {
            next_roll = i + 1;
            assert(PickShinyMegaRow(mode) == rows[mode-1][i] && !next_roll);
        }
    }
    next_roll = 4; coin = 1;
    assert(UH_GiveShinyMegaRoll(3) && !strcmp(given, "a") && uh_shinymegawhich[0] == 2 && coin < 0);
    next_roll = expected_total = 6;
    assert(UH_GiveShinyMegaRoll(1) && !strcmp(given, "C") && uh_shinymegawhich[0] == 1);
    char names[UH_MAX_SHINYMOVES][16];
    for (int i = 5; i < UH_MAX_SHINYMOVES; i++) {
        sprintf(names[i], "Move%d", i);
        assert(DefineShinyMegaCopyWepCore(3, names[i], 1) == i-2);
    }
    assert(DefineShinyMegaCopyWepCore(3, "Full", 1) == UHCOPY_FAIL);
    assert(DefineShinyMegaCopyWepCore(3, "A", 1) == 1);

    assert(!strcmp(PickShinyQwantMove(), ""));
    assert(DefineShinyQwantMoveWepCore("X", 0) == 0);
    assert(DefineShinyQwantMoveWepCore("x", 9) == 0);
    assert(DefineShinyQwantMoveWepCore("Y", 2) == 1);
    expected_total = 3; next_roll = 1;
    assert(!strcmp(PickShinyQwantMove(), "X"));
    next_roll = 2;
    assert(!strcmp(PickShinyQwantMove(), "Y"));
    for (int i = 0; i < UH_SHINYNEGA_CYCLE_RESET; i++)
        uh_shinynegaslotwep[i][0] = "";
    assert(UH_ShinyNegaNextSlot(25) == 0);
    assert(DefineShinyNegaSlotWepCore(26, "N", "", "N3") == 26);
    assert(UH_ShinyNegaNextSlot(25) == 26 && UH_ShinyNegaNextSlot(26) == 0);
    assert(!strcmp(GetShinyNegaSlotWep(26, 2), "N") && !strcmp(GetShinyNegaSlotWep(26, 3), "N3"));

    assert(DefineDecoyBotShinyWepCore("Stem_W3", "S") == 0);
    assert(DefineDecoyBotMoveWepCore("stem_W") == 0 && CountDecoyBotSlots() == 1);
    assert(!strcmp(GetDecoyStem(0), "Stem") && !strcmp(GetDecoyShinyWep(0), "S"));
    assert(GetDecoyMinimum(0, 0, 1) == 1 && GetDecoyMinimum(0, 1, 0) == 1);
    assert(SetDecoyBotReadyRuleCore("Stem", 2, 3, "X", 0) == 0);
    assert(SetDecoyBotReadyRuleCore("Stem", 4, 5, "Y", 1) == 0);
    assert(GetDecoyMinimum(0, 0, 1) == 3 && GetDecoyMinimum(0, 1, 0) == 4);
    assert(!strcmp(GetDecoyBypass(0, 0), "X") && !strcmp(GetDecoyBypass(0, 1), "Y"));
    assert(SetDecoyBotReadyRuleCore("Stem", 1, 0, "", 0) == 0);
    assert(!GetDecoyMinimum(0, 1, 1) && !strcmp(GetDecoyBypass(0, 1), ""));
    return 0;
}
''')


def items():
    codes = re.findall(r"^#libdefine UHDB_.*", (IMPORTS / "uhdt.acs").read_text(), re.M)
    identity = (IMPORTS / "uhdt.acs").read_text()
    codes.extend(function(identity, name) for name in ("UH_IdentitySlot", "UH_IdentityId", "UH_RowDefined"))
    db = (IMPORTS / "uhitemdb.acs").read_text()
    lifecycle = (IMPORTS.parent / "unholy/uh_lifecycle.acs").read_text()
    penalty = lifecycle.split("function void GrantBadLMSEventDrops", 1)[1].split("\n}", 1)[0]
    code = translate("\n".join(codes) + "\n" + db + "\nfunction void GrantBadLMSEventDrops" + penalty + "\n}\n")
    # Each player needs an independent instance while other stacks drain.
    assert '"pukename uh_OpenAllBoxes always"' in (IMPORTS.parents[1] / "KEYCONF").read_text()
    boxes = (IMPORTS.parent / "items/box_runtime.acs").read_text()
    batch = boxes[boxes.index("function bool UH_CanOpenBox"):boxes.index("// Addon path:")]
    batch = batch.replace('script "uh_OpenAllBoxes" (void) NET', "void OpenAllBoxes(void)")
    # ACS initializes script locals to zero. Advance the clock once per yield.
    batch = batch.replace("int counts[UH_ITEM_SLOTS];", "int counts[UH_ITEM_SLOTS] = {0};")
    batch = translate(batch.replace("Delay(1);", "tick++;"))
    run(r'''
#define StrLen strlen
#define StrRight(s,n) ((s) + strlen(s) - (n))
str StrMid(str s, int start, int n) {
    static char part[5];
    assert(start == 0 && n == 4);
    return memcpy(part, s, n);
}
int second_roll;
int draw(int lo, int hi) {
    int r = acs_random(lo, hi);
    next_roll = second_roll;
    second_roll = 0;
    return r;
}
int Random(int lo, int hi) { assert(!lo && hi == 1); return hi; }
#define MAX_PLAYERS 64
#define PLS_BOSS 1
#define UHLMS_PENALTY_CLEAR_ITEMS 1
#define UHLMS_PENALTY_SURVIVOR 0
#define UHLMS_PENALTY_BOSSES 1
int playerlifestatusarr[MAX_PLAYERS], taken;
int PlayerInGame(int p) { return !p; }
int CheckActorInventory(int tid, str actor) { return tid == 1000 && !strcmp(actor, "Held"); }
int GetLMSEventPenaltyFlags(int id) { return id; }
void GrantLMSEventPenaltyDrops(int tid, int id, int target) { assert(tid == 1000 && id == 1 && !target); }
void TakeActorInventory(int tid, str actor, int n) {
    assert(tid == 1000 && n == 9999);
    assert(!strcmp(actor, taken ? "After" : "Box"));
    taken++;
}
''' + code.replace("acs_random(", "draw(") + r'''
#define APROP_Health 0
#define GAMESTATE_INRESULTSEQUENCE 3
int tick, frozen, gameover, opened, extra;
int ACS_NamedExecuteWithResult(str name) {
    assert(!strcmp(name, "uh_GetGameOverState"));
    return gameover;
}
int Timer(void) { return tick; }
int PlayerNumber(void) { return 0; }
int PlayerIsSpectator(int pn) { assert(!pn); return 0; }
int GetGameModeState(void) { return 2; }
int GetActorProperty(int tid, int prop) { assert(!tid && !prop); return 100; }
int CheckInventory(str actor) {
    if (!strcmp(actor, "PlayerPropertyFrozen")) return frozen;
    if (!strcmp(actor, "IsDead") || !strcmp(actor, "TimeStoppedCounter")) return 0;
    if (!strcmp(actor, "After")) return 1 + extra;
    return 2;
}
int UseInventory(str actor) {
    // Infinite inventory with a nested reward in a later box stack.
    assert(opened < 5 && tick == opened);
    if (opened < 2) assert(!strcmp(actor, "MistressCopyVisedBoxItem"));
    else if (opened < 4) { assert(!strcmp(actor, "Box")); extra++; }
    else assert(!strcmp(actor, "After"));
    opened++;
    return 1;
}
''' + batch + r'''
#define ADD(id, name) DefineUnholyItemCore(id, name, name, "icon", 1, "mug", "sting")
int main(void) {
    assert(ADD(255, "Box") == 255 && ADD(256, "Invalid") == UHITEM_FAIL);
    assert(ADD(-1, "Before") == -1 && ADD(-1, "After") == -2);
    assert(RemoveItemCore(-1) == UHDB_OK && !IsItemDefined(-1));
    assert(ADD(-1, "before") == UHITEM_FAIL && FindItemByActor("Before") == UHITEM_FAIL);
    assert(SetItemEnabledCore(-2, 0) == UHDB_OK && IsItemDefined(-2) && !IsItemEnabled(-2));
    GrantBadLMSEventDrops(1000, 1);
    assert(taken == 2);
    assert(SetItemEnabledCore(-2, 1) == UHDB_OK && FindItemByActor("after") == -2);
    assert(GetUnholyItemCount() == 2 && GetEnabledItemCount() == 2);
    assert(UpdateItemDisplayCore(-2, "N", "I", "M", "S") == UHDB_OK);
    assert(!strcmp(GetItemName(-2),"N") && !strcmp(GetItemIcon(-2),"I"));
    assert(!strcmp(GetItemMugshot(-2),"M") && !strcmp(GetItemSound(-2),"S"));
    assert(SetUnholyBoxCore(255,"open","eye") == 255);
    assert(!strcmp(GetBoxOpenSound(255),"open") && !strcmp(GetBoxEyedropSound(255),"eye"));
    assert(ADD(0, "Other") == 0 && ADD(1, "DLC_CoinItem") == 1);
    assert(AddUnholyItemDropCore(255,-2,1,1,"","") == 0);
    assert(AddUnholyItemDropCore(255,-2,2,1,"ignored","") == 0);
    assert(AddUnholyItemDropCore(255,-2,1,2,"custom","Alt") == 1);
    assert(AddUnholyItemDropCore(255,0,1,1,"","AutoOther") == 2);
    assert(AddUnholyItemDropCore(255,1,1,1,"","") == 3);
    assert(GetItemDropWeight(255,-2) == 3 && !strcmp(GetItemDropStingByRow(0),"S"));
    assert(!strcmp(GetItemDropGiveOverride(0),"") && !strcmp(GetItemDropGiveActorByRow(0),"After"));
    assert(!strcmp(GetItemDropStingByRow(2),""));
    expected_total = 6; next_roll = 1; second_roll = 4;
    int row = PickProsperityDropRow(255);
    assert(row == 1 && next_roll == 0);
    next_roll = 5; second_roll = 6;
    assert(PickProsperityDropRow(255) == 2);
    assert(GetItemDropAmtByRow(row) == 2 && !strcmp(GetItemDropGiveActorByRow(row),"Alt"));
    assert(!strcmp(GetItemDropStingByRow(row),"custom"));
    assert(PickItemHomeBoxEdenD6(-2) == 255 && ItemBoxWeightSumEdenD6(255,-2) == 1);
    next_roll = expected_total = 1;
    assert(RandomItemFromBoxEdenD6(255,-2) == 0);
    assert(SetItemEnabledCore(0,0) == UHDB_OK && RandomItemFromBoxEdenD6(255,-2) == UHITEM_FAIL);
    assert(RemoveItemCore(-2) == UHDB_ERR_REFERENCED && RemoveItemCore(255) == UHDB_ERR_REFERENCED);
    assert(ADD(2, "Hat") == 2 && AssHatPendingAlloc(7,"Hat") == 0);
    assert(RemoveItemCore(2) == UHDB_ERR_REFERENCED && !strcmp(AssHatPendingPeek(7),"Hat"));
    assert(!strcmp(AssHatPendingTake(7),"Hat") && RemoveItemCore(2) == UHDB_OK);
    assert(ADD(2, "Reuse") == UHITEM_FAIL && ADD(3, "Held") == 3 && RemoveItemCore(3) == UHDB_ERR_REFERENCED);
    assert(ADD(4, "CoinPrize") == 4 && DefineUnholyCoinSpendCore(2, 0, "CoinPrize","") == 0);
    assert(DefineUnholyCoinSpendCore(5, 3, "A","") == 1 && DefineUnholyCoinSpendCore(5, 1, "B","coin") == 2);
    assert(RemoveItemCore(4) == UHDB_ERR_REFERENCED && FindCoinSpendRow(5) == 2);
    assert(GetCoinSpendTake(2) == 1 && !strcmp(GetCoinSpendGive(2),"B") && !strcmp(GetCoinSpendSound(2),"coin"));
    char names[UH_MAX_CUSTOM_ITEM][16];
    for (int i = 2; i < UH_MAX_CUSTOM_ITEM; i++) {
        sprintf(names[i], "Item%d", i);
        assert(ADD(-1,names[i]) == -1-i);
    }
    assert(ADD(-1,"Full") == UHITEM_FAIL && !IsItemDefined(-257));
    assert(!strcmp(GetItemActor(-256),"Item255") && !strcmp(GetItemActor(255),"Box"));
    assert(ADD(6, "MistressCopyVisedBoxItem") == 6);
    assert(ADD(7, "AssHatItem") == 7 && ADD(8, "DickHatItem") == 8);
    assert(SetUnholyBoxCore(1,"","") == 1 && SetUnholyBoxCore(7,"","") == 7);
    assert(SetUnholyBoxCore(8,"","") == 8 && SetUnholyBoxCore(-2,"","") == -2);
    frozen = 1; OpenAllBoxes(); assert(!opened);
    frozen = 0; gameover = 1; OpenAllBoxes(); assert(!opened);
    gameover = 0; OpenAllBoxes(); assert(opened == 5 && extra == 2);
    return 0;
}
''')


def identity():
    db = (IMPORTS / "uhdt.acs").read_text()
    db = re.sub(r'^script "(\w+)" OPEN(?: CLIENTSIDE)?', r'void \1(void)', db, flags=re.M)
    code = translate(db).replace(r'\c', r'\\c')
    run(r'''
#include <stdarg.h>
#define StrLen strlen
#define StrRight(s,n) ((s) + strlen(s) - (n))
str StrLeft(str s, int n) {
    static char left[64];
    assert(n >= 0 && n < 64);
    left[n] = 0;
    return memcpy(left,s,n);
}
str number(int n) { static char buf[16]; sprintf(buf, "%d", n); return buf; }
str concat(int count, ...) {
    static char buf[256];
    buf[0] = 0;
    va_list args;
    va_start(args,count);
    while (count--) strcat(buf,va_arg(args,str));
    va_end(args);
    return buf;
}
int PlayerInGame(int p) { return !p; }
str GetActorClass(int tid) { assert(tid == 1000); return "Playing"; }
int ACS_NamedExecuteWithResult(str script, int id) {
    assert(!strcmp(script,"uh_IsBossRegistryReferenced"));
    return id == 1;
}
''' + code + r'''
#define B(id, actor, pool, base) UH_DefineBossCore(id,actor,actor,pool,100,20,base,"M","","","","")
int main(void) {
    uh_BossIdStorageInit();
    uh_MorphIdStorageInit();
    uh_EyeIdStorageInit();
    assert(B(0,"Early",1,"Base") == 0 && B(-1,"Base",1,"") == -1);
    assert(GetBossBaseId(0) == -1 && GetBossExId(-1) == 0);
    assert(B(-1,"Later",1,"Base") == -2 && GetBossExId(-1) == -2);
    assert(GetBossPoolCount(1) == 3 && GetBossPoolId(1,1) == -1);
    assert(!SetBossEnabledCore(-1,0) && IsBossDefined(-1) && !IsBossEnabled(-1));
    assert(GetBossPoolCount(1) == 2 && GetBossPoolId(1,1) == -2);
    assert(!UpdateBossStatsCore(-1,2,200,42) && GetBossPoolCount(2) == 0);
    assert(!SetBossEnabledCore(-1,1) && GetBossPoolId(2,0) == -1);
    assert(GetBossHPBase(-1) == 200 && GetBossHPAdd(-1) == 42);
    assert(RemoveBossCore(-1,0) == UHDB_ERR_REFERENCED);
    assert(RemoveBossCore(-2,1) == UHDB_ERR_REFERENCED);
    assert(!RemoveBossCore(-2,0) && GetBossExId(-1) == 0);
    assert(!RemoveBossCore(0,0) && GetBossExId(-1) == UHBOSS_FAIL);
    assert(RemoveBossCore(-1,0) == UHDB_ERR_REFERENCED);
    assert(B(-1,"early",1,"") == UHBOSS_FAIL && B(0,"Reuse",1,"") == UHBOSS_FAIL);
    assert(B(1,"InRound",1,"") == 1 && RemoveBossCore(1,0) == UHDB_ERR_REFERENCED);
    assert(B(999,"Last",1,"") == 999 && B(1000,"Invalid",0,"") == UHBOSS_FAIL);
    SetPlayerBossId(0,999);
    assert(RemoveBossCore(999,0) == UHDB_ERR_REFERENCED);
    assert(!strcmp(GetBossActor(999),"Last") && !strcmp(GetBossActor(-1),"Base"));
    assert(DefineSurvivorCore(0,"Playing","N","") == 0);
    assert(!strcmp(GetSurvivorMugshot(0),"UMUG_0") && !strcmp(GetSurvivorMugshotRaw(0),""));
    assert(RemoveSurvivorCore(0) == UHDB_ERR_REFERENCED);
    assert(DefineSurvivorCore(-1,"Custom","N","") == -1 && !strcmp(GetSurvivorMugshot(-1),""));
    assert(!SetSurvivorEnabledCore(-1,0) && FindSurvivorByActor("custom") == -1);
    assert(!RemoveSurvivorCore(-1) && DefineSurvivorCore(-1,"Custom","N","") == UHSURV_FAIL);
    assert(DefineSurvivorCore(-1,"Next","N","M") == -2 && GetSurvivorCustomCount() == 2);
    assert(SurvCleanupRegister("Next","Cleanup") >= 0 && !strcmp(GetSurvCleanupFor("NextShiny"),"Cleanup"));
    assert(RemoveSurvivorCore(-2) == UHDB_ERR_REFERENCED);
    assert(DefineDemoneyeCore(0,"","Face","",0,"M","event") == 0);
    assert(DefineDemoneyeCore(-1,"","Face","",0,"M","event") == UHEYE_FAIL);
    assert(DefineDemoneyeCore(-1,"Eye","E","",1,"M","event") == -1);
    assert(RemoveEyeCore(-1,1) == UHDB_ERR_REFERENCED);
    assert(!SetEyeEnabledCore(-1,0) && !IsEyeEnabled(-1) && IsEyeDefined(-1));
    assert(!RemoveEyeCore(-1,0) && FindEyeByActor("Eye") == UHEYE_FAIL);
    assert(GetEyeFlags(-1) == 0 && GetDefinedEyeCount() == 1);
    return 0;
}
''')


def wheels():
    """Paint Qwant and NegaMan wheels with cache order different from wheel order."""
    uix = IMPORTS.parent / "compat/mods/uix"
    parts = []
    for kind in ("Qwant", "Nega"):
        source = (uix / f"uh_uixfw_{kind.lower()}.acs").read_text()
        parts.extend(re.findall(r"^#define UHFW_.*|^(?:int|str) uh(?:qw|nega)\w+[^\n]*;$", source, re.M))
        for suffix in ("CacheFind", "SnapClear", "SnapFind", "ReadAmmo", "SnapPush",
                       "PaintItems", "Tick", "Select"):
            parts.append(function(source, "UHFW_" + kind + suffix))
    code = translate("\n".join(parts))
    fixture = Path(__file__).with_name("fixtures") / "copy_wheels.c"
    run(fixture.read_text().replace("/* ACS */", code))


if __name__ == "__main__":
    music()
    presentation()
    lms()
    bonus()
    copy_moves()
    items()
    identity()
    wheels()
    print("ok: registry lifecycle, weighted draws and capacity")
