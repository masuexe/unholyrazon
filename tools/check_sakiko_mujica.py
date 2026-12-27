#!/usr/bin/env python3
"""Run the actual Mujica roster and disband ACS under C stubs.

Checks member selection, protection removal, finisher cancellation and the
Sakiko-only DEATH hook. Does not simulate the engine scheduler/network.
"""
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    source = (ROOT / "src/acs_source/classes/bosses/sakiko_mujica.acs").read_text()
    recruit = source[source.index("function int AssignMujicaRole"):
                     source.index('script "rz_SoraNoMusica"')]
    assert not re.search(r'\b(?:Thing_)?SetTranslation\s*\(|"core_weaponcolor"', recruit, re.I), (
        "Recruitment must leave the player's weapon palette alone"
    )
    assert 'GiveInventory(StrParam(s:"PowerMujicaColor"' in recruit
    assert 'GiveInventory("MortisBlessing_P", 1)' in recruit
    source = source[source.index("#define MUJICA_MEMBER_LIMIT"):
                    source.index("function void ClearMujicaState")]
    source = source.replace('script "uh_MujicaSnapshot"', 'void Snapshot')
    lifecycle = (ROOT / "src/acs_source/unholy/uh_lifecycle.acs").read_text()
    death = lifecycle.split('script "ub_Death_ChangeIsAlive" DEATH {')[1]
    death, disconnect = death.split('script "ub_Disconnect_ChangeIsAlive"')
    assert 'ACS_NamedExecuteWithResult("rz_MujicaFallen", pn)' in death
    assert 'ACS_NamedExecuteWithResult("rz_MujicaFallen", playernum)' in disconnect
    hook = re.search(r'if \(!StrICmp\(GetActorClass\(0\), "SakikoTogawa"\)\)\s+'
                     r'ACS_NamedExecuteWithResult\("uh_DisbandMujica"\);', death)
    assert hook, "Sakiko DEATH hook must disband the group"
    bosses = (ROOT / "src/acs_source/classes/bosses/uh_bosses.acs").read_text()
    assert '#include "sakiko_mujica.acs"' in bosses
    code = STUBS + source.replace("function ", "")
    code += "void DeathHook(void) { " + hook.group() + " }\n" + TESTS
    with tempfile.TemporaryDirectory(prefix="uh-mujica-") as directory:
        path = Path(directory)
        (path / "test.c").write_text(code)
        subprocess.run(["cc", "-std=c99", "-Wall", "-Wextra", "-Werror",
                        str(path / "test.c"), "-o", str(path / "test")], check=True)
        subprocess.run([str(path / "test")], check=True)


STUBS = r'''
#include <assert.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#include <strings.h>
#define APROP_Health 0
#define MAX_PLAYERS 64
int seatsSeen[64], panel[64], deliveries[64];
bool PlayerInGame(int pn) { return pn != 6 && pn != 7; }
bool PlayerIsSpectator(int pn) { return pn == 6; }
bool PlayerIsBot(int pn) { return pn == 8; }
void NamedExecuteClientScript(const char *name, int viewer, int seats, int count) {
  assert(!strcmp(name, "uh_MujicaRoster"));
  assert(viewer >= 0 && viewer < MAX_PLAYERS);
  seatsSeen[viewer] = seats;
  panel[viewer] = count;
  deliveries[viewer]++;
}
int hp[64], member[64], protected[64], damagecalls[64], cancels;
const char *actorclass;
void DisbandMujica(void);
const char *GetActorClass(int tid) { assert(tid == 0); return actorclass; }
int StrICmp(const char *a, const char *b) { return strcasecmp(a, b); }
int slot(int tid) { assert(tid >= 1000 && tid < 1064); return tid - 1000; }
int GetActorProperty(int tid, int prop) {
  assert(prop == APROP_Health); return hp[slot(tid)];
}
int CheckActorInventory(int tid, const char *name) {
  assert(!strcmp(name, "IsAMujicaMember")); return member[slot(tid)];
}
void ACS_NamedExecuteWithResult(const char *name, ...) {
  va_list ap;
  va_start(ap, name);
  if (!strcmp(name, "uh_DisbandMujica")) {
    va_end(ap);
    DisbandMujica();
    return;
  }
  int mode = va_arg(ap, int);
  va_end(ap);
  assert(!strcmp(name, "rz_SoraNoMusicaCancel") && mode == 1); cancels++;
}
void GiveActorInventory(int tid, const char *name, int count) {
  assert(!strcmp(name, "AntiInvincibleBuddha_P") && count == 1);
  protected[slot(tid)] = 0;
}
void Thing_Damage(int tid, int damage, int type) {
  int p = slot(tid);
  assert(cancels > 0 && member[p] && hp[p] > 0 && !protected[p]);
  assert(damage >= 1000000 && type == 5);
  hp[p] = 0; damagecalls[p]++;
}
'''

TESTS = r'''
int main(void) {
  for (int i = 0; i < 64; i++) hp[i] = 100;
  member[0] = 1; hp[0] = 0;  /* dead Sakiko */
  member[1] = member[63] = 1; protected[1] = protected[63] = 1;
  member[2] = 1; hp[2] = 0;  /* already dead recruit */
  protected[3] = 1;          /* unrelated protected player */
  actorclass = "MegaManU";
  DeathHook();               /* recruit death must not disband */
  assert(!cancels && hp[1] == 100 && hp[63] == 100);
  actorclass = "sAKIKOtOGAWA";
  DeathHook();
  assert(cancels == 1 && hp[1] == 0 && hp[63] == 0);
  assert(damagecalls[1] == 1 && damagecalls[63] == 1);
  for (int i = 0; i < 64; i++) {
    if (i != 1 && i != 63) assert(damagecalls[i] == 0);
    if (!member[i]) assert(hp[i] == 100);
  }
  assert(protected[3] == 1);
  DeathHook();               /* no damage to corpses on a repeated call */
  assert(damagecalls[1] == 1 && damagecalls[63] == 1);
  cancels = 0;
  mujicarole[2] = MUJICA_LEADER;
  mujicamembers = 1;
  SyncMujica(-1);
  assert(panel[2] == 1 && !seatsSeen[2]);
  mujicarole[0] = 1; mujicarole[1] = 2;
  mujicarole[4] = 3; mujicarole[63] = 4;
  mujicamembers = 5;
  SyncMujica(-1);
  int full = 1 | (2 << 7) | (5 << 14) | (64 << 21);
  assert(panel[2] == 5 && seatsSeen[2] == full);
  assert(!panel[0] && !panel[6] && seatsSeen[0] == full && seatsSeen[6] == full);
  assert(!deliveries[7] && !deliveries[8]);
  Snapshot(6);
  assert(deliveries[6] == 3 && deliveries[2] == 2);
  LeaveMujica(63);
  LeaveMujica(63);  /* death followed by disconnect */
  assert(cancels == 1 && mujicamembers == 4 && panel[2] == 4);
  assert(seatsSeen[2] == (full & ((1 << 21) - 1)));
  mujicarole[3] = 4; mujicamembers++;
  SyncMujica(-1);
  assert(panel[2] == 5 && (seatsSeen[2] >> 21) == 4);
  LeaveMujica(2);  /* no markers after the leader leaves */
  assert(!panel[2] && !seatsSeen[6] && !seatsSeen[0]);
  puts("Sakiko Mujica checks passed (disband, roster, late join, slot reuse).");
  return 0;
}
'''

if __name__ == "__main__":
    main()
