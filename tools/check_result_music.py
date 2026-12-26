#!/usr/bin/env python3
"""Exercise result-music ACS with C stubs; ACC checks language compatibility.

Checks one-pass stops, stale timers, screen holds for short/long themes and the
ownership guard on delayed restores (a finished round or a newer selection must
keep playback). Delay injects replacement playback, including selecting the same
lump again. Startup stubs model native OPEN resets, two-player music, and v6c's
timer-handler result tail. This does not emulate network or audio-device timing.
"""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def _assert_guarded_restores(script_text, label, expected):
    """A delayed restore must sit under an ownership/dead-round guard."""
    restore_lines = script_text.splitlines()
    guarded = 0
    for index, line in enumerate(restore_lines):
        if line.strip() != "UH_RestoreMusic();":
            continue
        previous = next((candidate.strip() for candidate in reversed(restore_lines[:index]) if candidate.strip()), "")
        assert previous.startswith("if ("), f"{label}: unguarded restore after {previous!r}"
        assert "UH_MusicRestoreOwned(" in previous or "!gameover" in previous, (
            f"{label}: restore guard lacks ownership/gameover check: {previous!r}")
        guarded += 1
    assert guarded == expected, f"{label}: expected {expected} guarded restore(s), found {guarded}"


def check_delayed_restores():
    """The wish and rage cancels may only restore music they still own."""
    arena = (ROOT / "src/acs_source/unholy/uh_arena_fx.acs").read_text()
    wish = arena[arena.index('script "uh_WishingStar"'):]
    wish = wish[:wish.index("\n}\n")]
    _assert_guarded_restores(wish, "uh_WishingStar", 3)
    # The generation must be captured after the wish's own last PlayMusic call,
    # otherwise the guard could never match.
    case1 = wish[wish.index("    case 1:"):wish.index("    case 6:")]
    assert case1.index('PlayMusic("*");') < case1.index("int wishmusicgen = UH_MusicGeneration();")
    assert case1.index("int wishmusicgen") < case1.index("Delay(35 * 10);")
    case6 = wish[wish.index("    case 6:"):wish.index("    case 7:")]
    assert case6.index('PlayMusic("");') < case6.index("int exemusicgen = UH_MusicGeneration();")
    assert case6.index("int exemusicgen") < case6.index("UH_MusicRestoreOwned(exemusicgen)")
    rage = arena[arena.index('script "uh_StopZankokunaRage"'):]
    _assert_guarded_restores(rage[:rage.index("\n}\n")], "uh_StopZankokunaRage", 1)


def check_restore_default():
    """The MusicCodeVar-compatible selection code must survive to the restore."""
    music = (ROOT / "src/acs_source/_imports/uhmusrt.acs").read_text()
    assert 'str currentmusiclump = "*";' in music, (
        "music selection code must start as the map's own music, not silence")
    bossselect = (ROOT / "src/acs_source/unholy/uh_bossselect.acs").read_text()
    variant = bossselect[bossselect.index('script "ub_PlayVariantMusic"'):
                         bossselect.index('script "ub_UnMorphThisTID"')]
    clear = variant.index("UH_ClearPublishedMusic(1);")
    assert 'UH_SetCurrentMusicLump("*")' in variant[clear:], (
        "clearing the map-music card must keep the map-default selection code")


def main():
    source = (ROOT / "src/acs_source/_imports/uhmusrt.acs").read_text()
    clientmode = source[source.index("function int UH_ClientMusicMode("):
                        source.index("function void UH_ClientApplyRoundMusic(")]
    genmatch = source[source.index("function bool UH_MusicGenerationMatches("):
                      source.index("// This records whatever")]
    play = source[source.index("function void PlayMusic(str music)"):
                  source.index("function int UH_MusicLumpPublishable")]
    savefunc = source[source.index("function void MusicSaveFunc(void)"):
                      source.index("function void UH_ClearPublishedMusic")]
    playtrack = source[source.index("function void UH_PlayTrack("):
                       source.index("function void UH_RestoreMusic")]
    restore = source[source.index("function void UH_RestoreMusic(void)"):
                     source.index("function void UH_PlayBossRow")]
    result = source[source.index("function int UH_PlayResultMusic"):
                    source.index("function int PlayMusic_Winner")]
    result = result.replace('script "uh_StopResultMusic"', 'void StopResultMusic')
    arena = (ROOT / "src/acs_source/unholy/uh_arena_fx.acs").read_text()
    guard = arena[arena.index("function bool UH_MusicRestoreOwned"):
                  arena.index("// HellBot Script")]
    check_delayed_restores()
    check_restore_default()
    mapmusic = source[source.index("function int UH_ResultLivingPlayers"):
                      source.index("function int FindSpace")]
    mapmusic = mapmusic.replace('script "uh_WatchResultMapMusic"', 'void WatchResultMapMusic')
    lifecycle = (ROOT / "src/acs_source/unholy/uh_lifecycle.acs").read_text()
    mapmusic_wrap = lifecycle[lifecycle.index("function void UH_StartResultMapMusic("):
                              lifecycle.index('script "ub_Death_ChangeIsAlive"')]
    startup = lifecycle.split('script "ub_StartUpSettings" OPEN {', 1)[1]
    startup = startup.split('script "ub_ValidateBossCombosDeferred"', 1)[0]
    # Execute the production startup tail after its last background-task launch.
    claim = startup.split('ACS_NamedExecute("uh_BackgroundTimer", 0);', 1)[1]
    claim = claim[:claim.index("\n}")]
    code = (STUBS + clientmode.replace("function ", "") + genmatch.replace("function ", "")
            + play.replace("function ", "")
            + savefunc.replace("function ", "") + playtrack.replace("function ", "")
            + restore.replace("function ", "")
            + result.replace("function ", "")
            + guard.replace("function ", "")
            + mapmusic.replace("function ", "")
            + mapmusic_wrap.replace("function ", "")
            + "void FinishStartup(void) {" + claim + "\n}\n" + TESTS)
    with tempfile.TemporaryDirectory(prefix="uh-result-music-") as directory:
        path = Path(directory)
        (path / "test.c").write_text(code)
        subprocess.run(["cc", "-std=c99", "-Wall", "-Wextra", "-Werror",
                        str(path / "test.c"), "-o", str(path / "test")], check=True)
        subprocess.run([str(path / "test")], check=True)


STUBS = r'''
#include <assert.h>
#include <stdio.h>
#include <string.h>
typedef const char *str;
typedef int bool;
#define UH_MUSIC_CONTEXT 0
#define UH_MUSIC_GENERATION 1
#define BMSF_SETVAL 1
#define MAX_PLAYERS 4
#define APROP_HEALTH 0
#define AAPTR_NULL 0
int uh_musicstate[2], duration, emulated, selections, stops, scheduled, waitticks;
int gameover;
int scheduledticks, scheduledgeneration, replacement;
int startup, native_state, native_pending, native_timer_pending, native_changes;
int connected[4], spectator[4], health[4], tick;
int isbonuseventactive, versusfightevent, watch_active, watch_deadline, watch_initial;
int watch_running, death_tick1, death_tick2, boss_tick, victory_tick;
str playing = "";
str currentmusiclump = "", currentmusictitle = "", currentmusicalbum = "", currentmusicartist = "";
str savedmusiclump = "", savedmusictitle = "", savedmusicalbum = "", savedmusicartist = "";
int savedmusiccontext = 0;
int bossmode, lmsmode;
int GetCVar(str key) {
    if (!strcmp(key, "uh_cl_MusicMode")) return bossmode;
    assert(!strcmp(key, "uh_cl_LMSMusicMode"));
    return lmsmode;
}
int PlayerInGame(int p) { return connected[p]; }
int PlayerIsSpectator(int p) { return spectator[p]; }
int GetActorProperty(int tid, int prop) { assert(prop == APROP_HEALTH); return health[tid-1000]; }
int Timer(void) { return tick; }
void SetActivator(int tid, int pointer) { assert(tid == 0 && pointer == AAPTR_NULL); }
void PlayMusic(str music);
int StrLen(str s) { return strlen(s); }
int FindSpace(str s, int n) { (void)s; (void)n; return -1; }
str StrLeft(str s, int n) { (void)n; return s; }
str StrRight(str s, int n) { (void)n; return s; }
int StringToInt(str s, int n) { (void)s; (void)n; return 0; }
int StrCmp(str a, str b) { return strcmp(a, b); }
/* ACS SetMusic's optional order argument is irrelevant to timer ownership. */
void SetMusic(str s, ...) { playing = s; selections++; if (!*s) stops++; }
int UH_MusicLumpPublishable(str s) { return *s && strcmp(s, "*"); }
/* Mirrors the production card clear: the published snapshot becomes empty. */
void UH_ClearPublishedMusic(int context) {
    (void)context;
    currentmusiclump = ""; currentmusictitle = ""; currentmusicalbum = ""; currentmusicartist = "";
}
void UH_PublishMusic(str lump, str title, str album, str artist, int context, int announce) {
    (void)title; (void)album; (void)artist; (void)context; (void)announce;
    if (UH_MusicLumpPublishable(lump)) currentmusiclump = lump;
}
void UH_PingRoundMusicMode(int context) { (void)context; }
void UH_PlayBossRow(int row, int context, int announce) {
    assert(row == 0 && context == 0 && announce == 0); PlayMusic("RESULT");
}
int GetBossMusicDurationByRow(int row) { assert(row == 0); return duration; }
int GetBossMusicEmuFlagByRow(int row) { assert(row == 0); return emulated; }
int Max(int a, int b) { return a > b ? a : b; }
int RoundFixedToInt(int x) { return (x + 32768) >> 16; }
void ACS_NamedExecuteAlways(str name, int map, int ticks, int generation) {
    if (!strcmp(name, "uh_WatchResultMapMusic")) {
        assert(map == 0);
        watch_active = 1; watch_deadline = ticks; watch_initial = generation;
        return;
    }
    assert(!strcmp(name, "uh_StopResultMusic") && map == 0);
    scheduled++; scheduledticks = ticks; scheduledgeneration = generation;
}
void ACS_NamedTerminate(str name, int map) {
    assert(map == 0);
    if (!strcmp(name, "uh_WatchResultMapMusic")) { watch_active = 0; return; }
    if (!strcmp(name, "uh_StopResultMusic")) return;
    if (!strcmp(name, "core_timer_musichandler")) { native_timer_pending = 0; return; }
    assert(!strcmp(name, "core_musichandler") && map == 0);
    native_pending = 0;
}
void ACS_NamedExecuteWithResult(str name, int mode, int value) {
    assert(!strcmp(name, "core_bossmusicstate"));
    if (mode == 2) {
        assert(value == 1 || value == 2);
        if (value == 1) boss_tick = tick;
        else victory_tick = tick;
        SetMusic(value == 1 ? "MAPBOSS" : "MAPVICTORY");
    } else assert(mode == BMSF_SETVAL);
    native_state = value;
}
/* v6b MUSSYS returns immediately above state 2; otherwise 2 living players
   in LMS trigger map boss music from state 0, bypassing UH's generation. */
void NativeDeathMusic(int living) {
    if (native_state > 2) return;
    if (living <= 2 && native_state == 0) {
        native_state = 1;
        native_changes++;
        SetMusic("MAPBOSS");
    }
}
/* v6c core_timer_musichandler keeps its cached currentState when timelimit=0,
   then runs this tail on entering results without checking disabled state. */
void NativeTimerResults(int timelimit, int cachedstate) {
    if (native_timer_pending && cachedstate < 2 && tick >= timelimit * 60 * 35)
        ACS_NamedExecuteWithResult("core_bossmusicstate", 2, 2);
}
void Delay(int ticks) {
    waitticks = ticks;
    if (watch_running) {
        assert(ticks == 1);
        tick++;
        if (tick == death_tick1) health[2] = 0;
        if (tick == death_tick2) health[1] = 0;
    }
    /* MUSSYS/MAPCARDS reset this state during OPEN, after UH's first writes. */
    if (startup) { assert(ticks == 1); native_state = 0; }
    if (replacement == 1) PlayMusic("BATTLE");
    if (replacement == 2) PlayMusic("RESULT");
    if (replacement == 3) PlayMusic("*");
}
'''

TESTS = r'''
int main(void) {
    for (bossmode = 0; bossmode <= 1; bossmode++) {
        for (lmsmode = 0; lmsmode <= 2; lmsmode++) {
            assert(UH_ClientMusicMode(1) == bossmode);
            assert(UH_ClientMusicMode(2) == (lmsmode == 2 ? bossmode : lmsmode));
        }
    }
    assert(UH_PlayResultMusic(-1) == 0 && selections == 0 && scheduled == 0);
    duration = -65536;
    assert(UH_PlayResultMusic(0) == 0 && scheduled == 0 && selections == 1);
    duration = 0;
    assert(UH_PlayResultMusic(0) == 0 && scheduled == 0);
    duration = 2 * 65536;
    assert(UH_PlayResultMusic(0) == 70 && scheduled == 1);
    StopResultMusic(scheduledticks, scheduledgeneration);
    assert(waitticks == 70 && stops == 1);
    /* Re-running an expired instance cannot stop subsequent playback. */
    PlayMusic("BATTLE");
    StopResultMusic(scheduledticks, scheduledgeneration);
    assert(stops == 1);
    for (replacement = 1; replacement <= 3; replacement++) {
        assert(UH_PlayResultMusic(0) == 70);
        StopResultMusic(scheduledticks, scheduledgeneration);
        assert(stops == 1);
    }
    replacement = 0;
    emulated = 1;
    assert(UH_PlayResultMusic(0) == 82);
    StopResultMusic(scheduledticks, scheduledgeneration);
    assert(waitticks == 82 && stops == 2);
    /* Screen hold is independent of the one-pass stop, with a map-change tail. */
    assert(UH_CoverResultMusic(315, 70) == 315);
    assert(UH_CoverResultMusic(315, 420) == 432);
    assert(UH_CoverResultMusic(315, 0) == 315);
    assert(UH_CoverResultMusic(70, 82) == 94);
    duration = 1; emulated = 0;
    assert(UH_PlayResultMusic(0) == 1);

    /* Reproduce the report before the startup claim: three living players,
       defeat jingle, then another death starts native boss music. */
    duration = 4 * 65536;
    native_state = 0;
    NativeDeathMusic(3);
    UH_PlayResultMusic(0);
    NativeDeathMusic(2);
    assert(!strcmp(playing, "MAPBOSS"));
    int previous_stops = stops;
    StopResultMusic(scheduledticks, scheduledgeneration);
    assert(stops == previous_stops + 1 && !*playing);

    /* Exact thresholds, late deaths, double deaths and starting populations. */
    assert(UH_ResultMapMusicChoice(3, 3, 2, 0, 105) == 1);
    assert(UH_ResultMapMusicChoice(3, 3, 2, 0, 104) == 0);
    assert(UH_ResultMapMusicChoice(3, 2, 1, 1, 70) == 2);
    assert(UH_ResultMapMusicChoice(3, 2, 1, 1, 69) == 0);
    assert(UH_ResultMapMusicChoice(3, 3, 1, 0, 105) == 2);
    assert(UH_ResultMapMusicChoice(3, 3, 0, 0, 105) == 0);
    assert(UH_ResultMapMusicChoice(2, 3, 2, 0, 105) == 0);
    assert(UH_ResultMapMusicChoice(2, 2, 1, 0, 70) == 2);
    assert(UH_ResultMapMusicChoice(1, 2, 1, 0, 105) == 0);
    assert(UH_ResultMapMusicChoice(3, 2, 3, 1, 105) == 0);
    assert(UH_ResultMapMusicChoice(3, 3, 2, 1, 105) == 0);
    assert(UH_ResultMapMusicChoice(3, 2, 1, 2, 105) == 0);

    connected[0] = connected[1] = connected[2] = 1;
    health[0] = health[1] = health[2] = 100;
    /* Spectators, disconnected pawns and corpses do not count. */
    spectator[2] = 1;
    assert(UH_ResultLivingPlayers() == 2);
    spectator[2] = 0; connected[3] = 0; health[3] = 100;
    assert(UH_ResultLivingPlayers() == 3);
    tick = 200;
    UH_PlayResultMusic(0);
    UH_StartResultMapMusic(315);
    assert(watch_active && watch_deadline == 515 && watch_initial == 3);
    /* Natural jingle completion must still permit a subsequent map request. */
    StopResultMusic(scheduledticks, scheduledgeneration);
    assert(watch_active);
    UH_PlayResultMusic(0);
    UH_StartResultMapMusic(315);
    int old_generation = scheduledgeneration;
    UH_PlayResultMapMusic(1);
    previous_stops = stops;
    StopResultMusic(scheduledticks, old_generation);
    assert(stops == previous_stops && !strcmp(playing, "MAPBOSS"));
    assert(native_state > 2); /* Native delayed stage restores remain disabled. */
    UH_PlayResultMapMusic(2);
    StopResultMusic(scheduledticks, old_generation);
    assert(stops == previous_stops && !strcmp(playing, "MAPVICTORY"));
    PlayMusic("BATTLE"); /* Revival/replacement cancels result population watch. */
    assert(!watch_active && !strcmp(playing, "BATTLE"));
    UH_StartResultMapMusic(315);
    assert(watch_active);
    isbonuseventactive = 1;
    UH_StartResultMapMusic(315);
    assert(!watch_active);
    isbonuseventactive = 0;
    /* Execute the real watcher: deaths at 20 and 50 tics cause one boss and
       one victory selection; it keeps the original 350-tic exit deadline. */
    health[0] = health[1] = health[2] = 100;
    tick = 0; death_tick1 = 20; death_tick2 = 50;
    boss_tick = victory_tick = -1;
    UH_PlayResultMusic(0);
    watch_running = 1;
    WatchResultMapMusic(350, 3);
    watch_running = 0;
    assert(tick == 350 && boss_tick == 20 && victory_tick == 50);
    assert(!strcmp(playing, "MAPVICTORY") && native_state > 2);
    health[0] = health[1] = health[2] = 100;
    tick = 0; death_tick1 = 300; death_tick2 = 310;
    boss_tick = victory_tick = -1;
    UH_PlayResultMusic(0);
    watch_running = 1;
    WatchResultMapMusic(350, 3);
    watch_running = 0;
    assert(tick == 350 && boss_tick == -1 && victory_tick == -1);
    assert(!strcmp(playing, "RESULT"));
    isbonuseventactive = 0; versusfightevent = 1;
    UH_StartResultMapMusic(315);
    assert(!watch_active);
    versusfightevent = 0; health[1] = health[2] = 0;
    UH_StartResultMapMusic(315);
    assert(!watch_active);

    /* Even if UH initially disabled native music, OPEN resets used to undo it.
       The deferred production claim also cancels a pending native restore. */
    /* v6c regression: timelimit=0 skips the timer loop's state read. Its
       cached state stays 0 and forces MAPVICTORY, even with state disabled. */
    native_timer_pending = 1; native_state = 100;
    UH_PlayResultMusic(0);
    NativeTimerResults(0, 0);
    assert(!strcmp(playing, "MAPVICTORY"));

    startup = 1; native_state = 100; native_pending = 1; native_timer_pending = 1;
    FinishStartup();
    startup = 0;
    assert(native_state > 2 && native_pending == 0 && native_timer_pending == 0);
    int previous_changes = native_changes;
    UH_PlayResultMusic(0);
    NativeDeathMusic(2);
    NativeDeathMusic(1);
    NativeTimerResults(0, 0);
    int previous_tick = tick;
    tick = 5 * 60 * 35;
    NativeTimerResults(5, 0);
    tick = previous_tick;
    assert(native_changes == previous_changes && !strcmp(playing, "RESULT"));
    previous_stops = stops;
    StopResultMusic(scheduledticks, scheduledgeneration);
    assert(stops == previous_stops + 1 && !*playing);

    /* Delayed restores only touch playback they still own: a newer selection
       (result theme, enrage, map music) or a finished round wins, so a timeout
       InstaKill's result theme can no longer be replaced by the old battle track. */
    uh_musicstate[UH_MUSIC_GENERATION] = 7;
    gameover = 0;
    assert(UH_MusicRestoreOwned(7));
    assert(!UH_MusicRestoreOwned(6));
    gameover = 1;
    assert(!UH_MusicRestoreOwned(7));
    gameover = 0;

    /* Delayed restore returns the recorded selection code (legacy MusicCodeVar).
       A server still waiting for players has no Unholy track: the wish must
       save and return the map's own music "*", so the map music that comes back
       after the massacre is not cut off ten seconds later. Deliberate silence
       still restores silence, and a published battle track still returns. */
    currentmusiclump = "*"; currentmusictitle = ""; currentmusicalbum = ""; currentmusicartist = "";
    PlayMusic("*");                     /* map-default playback is a selection, not a clear */
    assert(!strcmp(currentmusiclump, "*"));
    MusicSaveFunc();
    assert(!strcmp(savedmusiclump, "*"));
    PlayMusic("");                      /* wish start: silence */
    PlayMusic("*");                     /* InstaKill massacre: map music back */
    UH_RestoreMusic();                  /* +350 tics */
    assert(!strcmp(playing, "*"));      /* map music stays, matching unbound */

    currentmusiclump = "M_UB042"; currentmusictitle = "Boss"; currentmusicalbum = "Album"; currentmusicartist = "Artist";
    MusicSaveFunc();
    PlayMusic(""); PlayMusic("*");
    UH_RestoreMusic();
    assert(!strcmp(playing, "M_UB042")); /* battle track returns */

    PlayMusic(""); MusicSaveFunc();      /* ability silenced the music before saving */
    PlayMusic("*");
    UH_RestoreMusic();
    assert(!strcmp(playing, ""));        /* deliberate silence stays silence */

    puts("Result music: one-pass stops, stale timers, map transitions, thresholds, fixed exit deadline, delayed-restore ownership and MusicCodeVar-compatible restore passed.");
    return 0;
}
'''


if __name__ == "__main__":
    main()
