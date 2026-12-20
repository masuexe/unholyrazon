#!/usr/bin/env python3
"""Guard the boss friendly-fire damage-type contract.

PowerProtectBoss blocks specific damage types in cooperative multi-boss rounds.
Razon deliberately preserves some gaps from Unbound and earlier Razon releases.
A new gap can still cause friendly fire. Before commit 3b1ec3b3,
TidalTitoExplosion had no DamageType, so its A_Explode splash ignored
PowerProtectBoss and damaged Boss teammates in multi-boss rounds. The fix gave
the explosion DamageType "TidalMaster" and the jet wave "TidalMasterThrust",
both already present in PowerProtectBoss.

For Demoneyes the check covers the opt-in PowerProtectEye table and separate
PowerProtectPDC clone rule. It does not assume that every eye carries them.
Item protection includes fractional and full damage, so only its slot wiring
is checked here.

This checker parses the protection tables out of the actor DECORATE (it does not
trust a hand-copied list), resolves each boss/eye-tree actor's damage type
through its in-src inheritance chain, and fails on:

  A. a boss/eye-tree actor that deals damage (A_Explode, or a non-zero Damage /
     ExplosionDamage / RangeDamage / MeleeDamage literal) but resolves no
     DamageType through its in-src chain - the Tidal Tito shape;
  B. a boss/eye-tree damage type that its protection table does not cover;
  C. a protection-table entry that no actor in src/actors assigns, i.e. a rule
     that outlived a damage-type rename.

Each exception for rule B pairs an actor with its resolved damage type. A new
attack using the same type still needs review. --list-gaps includes the origin
of each exception. Unexpected additions and removals both fail the check.

Run:  python3 tools/check_damage_types.py [--list-gaps] [--root PATH]
Exit: 0 clean, 1 findings, 2 usage/parse error.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SUFFIXES = {".dec", ".txt"}
PROTECTION_BASE = "powerprotection"
# Protection tables applied to each actor tree.
TREE_TABLES = {
    "src/actors/classes/bosses": ("PowerProtectBoss",),
    "src/actors/classes/eyes": ("PowerProtectEye", "PowerProtectPDC"),
}

ACTOR_RE = re.compile(
    r"(?im)^[ \t]*actor\s+([A-Za-z0-9_]+)(?:\s*:\s*([A-Za-z0-9_]+))?"
)
STATES_RE = re.compile(r"(?im)^[ \t]*States\s*\{")
DAMAGEFACTOR_RE = re.compile(r'(?i)damagefactor\s+"([^"]+)"')
# DECORATE properties may follow the opening brace or other properties on
# the same line. Skip quoted text such as obituaries when looking for them.
QUOTED = r'"(?:[^"\\]|\\.)*"'
DAMAGETYPE_RE = re.compile(QUOTED + r'|\bDamageType\s+"?([A-Za-z0-9_]+)"?', re.I)
DAMAGE_LITERAL_RE = re.compile(
    r"(?im)^[ \t]*(?:Damage|ExplosionDamage|RangeDamage|MeleeDamage)\s*\(?\s*(-?\d+)"
)
EXPLODE_RE = re.compile(r"\bA_Explode\s*\(", re.IGNORECASE)

# Preserve the original omissions only for these attacks. In particular,
# WindDemoneyeFling existed on an Unbound item before Razon reused it on Typhoon.
UNBOUND_EXCEPTIONS = {
    "AlienJrTimeStop": "ASPFlashTimeStopJr",
    "ASPBlindJr": "ASPFlashBlindJr",
    "ASPFlingJr": "ASPFlashFlingJr",
    "ASPMagicJr": "ASPPewPew",
    "ASPStunJr": "ASPFlashShockerJr",
    "EyelentoEyeBaton": "EyelentoD_Puff",
    "GenericCash": "PlainDevil_Moola EyelentoMajor_MoolaB RichDevil_Moola",
    "Kamikazeeye": "Kamikaze_Blast Kamikaze_Blast_X",
    "MajorGasm": ("EyelentoMajorD_Puff EyelentoMajorD_Grenade "
                  "EyelentoMajorD_GrenadeBoom EyelentoMajorD_GrenadeBoom_X"),
    "Plaineye": "PlainD_Slap",
    "ProtoBuster": "BaddieProtoShot",
    "ProtoBuster2": "BaddieProtoShot2",
    "ProtoBuster3": "BaddieProtoShot3",
    "Richeye": "RichE_Boom",
    "RichGasm": "RichDevil_Boom",
    "Tankeye": "TankE_Shot DTank_ShotBoom",
}
RAZON_EXCEPTIONS = {
    "BalladeGB_Mine": "BalladeGB_BCMine BalladeGB_BCMineBoom BalladeGB_BCMine2",
    "BalladeGB_Shot": "BalladeGB_BCShot BalladeGB_BCShot2 BalladeGB_BCShot3 BalladeGB_BCShot4",
    "BalladeGB_UltimateExplode": "BalladeGB_FinalMotherfuckingExplosion",
    "Mosquitoeye": "MosquitoeyeDamager",
    "WindDemoneyeFling": "TyphoonE_Tornado",
}
KNOWN_UNPROTECTED = {
    (actor.lower(), damage.lower()): source
    for source, exceptions in (
        ("Unbound v7b PB1", UNBOUND_EXCEPTIONS),
        ("Razon 3.11.1", RAZON_EXCEPTIONS),
    )
    for damage, actors in exceptions.items()
    for actor in actors.split()
}
# Pinned gaps: boss/eye actors that deal damage but resolve no DamageType.
KNOWN_NO_DAMAGETYPE = frozenset(
    word.lower()
    for word in """
    ccbyourmates floovydiesformelink floovystandwatcher gbeast_heateruptionflamepulse_p
    mgzerozapdriveshot pharaoh4midesperateshotexplosion sftricrystalfireball1pulse_p sovietchill_radiuspulse_p
    sovietcoldbomberpulse_p sue_chillingbreezepulse_p veryfunorb wahweeshockexplosion
    weakhorse
""".split()
)
# Pinned gaps: protection-table entries that no src/actors actor assigns.
KNOWN_STALE_ENTRIES = frozenset(
    word.lower()
    for word in """
    aspelecmagicstun balrog_toss blackdevilgasm bombereyefire
    businesseye demoneye explosiveeye
    fbeaststun majorgrenadepoison richeyecash
    sfmadfire shadowbossmelee shadowmanslicedice sutokastun
    zankokunahell
""".split()
)


COMMENT_RE = re.compile(QUOTED + r"|//[^\n]*|/\*.*?(?:\*/|\Z)", re.DOTALL)


def strip_comments(text: str) -> str:
    """Remove // and /* */ comments, keep line numbering, keep strings."""

    def replace(match):
        token = match.group(0)
        if token.startswith('"'):
            return token
        return "\n" * token.count("\n")

    return COMMENT_RE.sub(replace, text)


def iter_actor_files(actor_root: Path):
    for path in sorted(actor_root.rglob("*")):
        if path.suffix.lower() in SUFFIXES:
            yield path


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def matching_brace(text: str, start: int) -> int:
    """Index just past the brace block that starts at or after 'start'."""
    depth = 0
    index = start
    while index < len(text):
        char = text[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return index + 1
        index += 1
    return len(text)


def actor_bodies(text: str):
    """Yield (name, parent, line, body) for every actor declaration in text."""
    matches = list(ACTOR_RE.finditer(text))
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        yield (
            match.group(1),
            match.group(2),
            text.count("\n", 0, match.start()) + 1,
            text[match.end() : end],
        )


def parse_actors(actor_root: Path):
    """Return declarations by name and (declaration, own damage type) pairs."""
    decls = {}
    order = []
    for path in iter_actor_files(actor_root):
        text = strip_comments(read_text(path))
        for name, parent, line, body in actor_bodies(text):
            damage_type = next((m[1] for m in DAMAGETYPE_RE.finditer(body) if m[1]), None)
            decl = {
                "name": name,
                "parent": parent,
                "path": path,
                "line": line,
                "body": body,
            }
            decls.setdefault(name.lower(), decl)
            order.append((decl, damage_type))
    return decls, order


def chain(decls, name: str):
    out = []
    current = name.lower()
    guard = 0
    while current and current in decls and guard < 64:
        out.append(current)
        parent = decls[current]["parent"]
        current = parent.lower() if parent else ""
        guard += 1
    if current:
        out.append(current)
    return out


def own_damage_type(decl, declared: dict):
    declared_type = declared.get(decl["name"].lower())
    return declared_type


def resolve_damage_type(decls, declared, name: str):
    for ancestor in chain(decls, name):
        if ancestor in declared:
            return declared[ancestor]
    return None


def deals_damage(body: str) -> bool:
    for match in DAMAGE_LITERAL_RE.finditer(body):
        if int(match.group(1)) != 0:
            return True
    return bool(EXPLODE_RE.search(body))


def tree_for(path: Path, root: Path):
    try:
        relative = path.relative_to(root).as_posix()
    except ValueError:
        return None
    for prefix in TREE_TABLES:
        if relative.startswith(prefix + "/"):
            return prefix
    return None


def check_protection_slots(actor_root: Path, decls: dict) -> None:
    """Check the files an addon can replace and the order the engine loads them."""
    def source(path):
        return strip_comments(read_text(path))

    include = re.compile(r'(?m)^\s*#include\s+"([^"]+)"')
    root = source(actor_root / "UH_Root.dec")
    if include.findall(root).count("actors/player/TeamProtection.dec") != 1:
        raise ValueError("UH_Root.dec must include TeamProtection.dec exactly once")
    text = source(actor_root / "player/TeamProtection.dec")
    for kind, prefix, power in (
        ("Boss", "UHBP", "PowerProtectBoss"),
        ("Eye", "UHEP", "PowerProtectEye"),
        ("Item", "UHIP", "PowerProtectUnholyItem"),
    ):
        slot = f"UH_{kind}ProtectionSlot"
        directory = f"actors/player/{kind.lower()}_protection_slots"
        index = f"{directory}/_{prefix}.dec"
        expected = [f"{slot}{i}".lower() for i in range(50, -1, -1)]
        if chain(decls, power)[1:] != expected + [PROTECTION_BASE]:
            raise ValueError(f"{power} must inherit slots 50 through 0 and PowerProtection")

        # Keep built-in factors on the final class, outside replaceable slots.
        start = re.search(rf"(?im)^\s*actor\s+{slot}0\s*:\s*PowerProtection\s*\{{\s*\}}", text)
        end = re.search(rf"(?im)^\s*actor\s+{power}\b", text)
        if (not start or not end or include.findall(text).count(index) != 1
                or include.findall(text[start.end():end.start()]) != [index]):
            raise ValueError(f"TeamProtection.dec needs empty {slot}0, {index}, then {power}")
        files = [f"{directory}/{prefix}{i}.dec" for i in range(1, 51)]
        if include.findall(source(actor_root.parent / index)) != files:
            raise ValueError(f"{index} must include slots 1 through 50 once in order")
        for i, filename in enumerate(files, 1):
            empty = rf"actor\s+{slot}{i}\s*:\s*{slot}{i-1}\s*\{{\s*\}}"
            if not re.fullmatch(empty, source(actor_root.parent / filename).strip(), re.I):
                raise ValueError(f"{filename} must contain only empty slot {i} inheriting slot {i-1}")


def main(argv) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root")
    parser.add_argument(
        "--list-gaps",
        action="store_true",
        help="print every pinned pre-existing gap (baseline audit)",
    )
    args = parser.parse_args(argv[1:])

    root = args.root.resolve()
    actor_root = root / "src" / "actors"
    if not actor_root.is_dir():
        print(f"error: missing {actor_root}", file=sys.stderr)
        return 2

    decls, order = parse_actors(actor_root)
    try:
        check_protection_slots(actor_root, decls)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    covered = {}
    for name in sorted({name for names in TREE_TABLES.values() for name in names}):
        lineage = chain(decls, name)
        if lineage[-1] != PROTECTION_BASE:
            print(f"error: {name} must inherit PowerProtection", file=sys.stderr)
            return 2
        covered[name] = {
            match.group(1).lower()
            for match in DAMAGEFACTOR_RE.finditer(decls[name.lower()]["body"])
        }

    declared = {}
    for decl, damage_type in order:
        if damage_type:
            declared.setdefault(decl["name"].lower(), damage_type)
    if not declared:
        print("error: no DamageType assignments found", file=sys.stderr)
        return 2

    assigned_everywhere = {item.lower() for item in declared.values()}

    findings = 0
    no_type = []
    uncovered = []
    stale = []
    damage_actors = 0
    tree_actors = 0

    for decl, _damage_type in order:
        tree = tree_for(decl["path"], root)
        if tree is None:
            continue
        tree_actors += 1
        damages = deals_damage(decl["body"])
        if damages:
            damage_actors += 1
        resolved = resolve_damage_type(decls, declared, decl["name"])
        if resolved is None:
            # Guard A shape: it delivers damage itself but names no type, so no
            # protection rule can ever match its splash.
            if damages:
                no_type.append(decl)
            continue
        protection = set()
        for table in TREE_TABLES[tree]:
            protection |= covered[table]
        if resolved.lower() not in protection:
            uncovered.append((decl, resolved))

    # Guard A: damage dealer without a damage type.
    new_no_type = [
        decl for decl in no_type if decl["name"].lower() not in KNOWN_NO_DAMAGETYPE
    ]
    for decl in new_no_type:
        findings += 1
        print(
            f"{decl['path'].relative_to(root)}:{decl['line']}: {decl['name']}: "
            f"damage dealer resolves no DamageType in the mod actor tree"
        )

    # Guard B: damage type the protection table does not cover.
    new_uncovered = [
        (decl, resolved)
        for decl, resolved in uncovered
        if (decl["name"].lower(), resolved.lower()) not in KNOWN_UNPROTECTED
    ]
    for decl, resolved in new_uncovered:
        findings += 1
        print(
            f"{decl['path'].relative_to(root)}:{decl['line']}: {decl['name']}: "
            f"DamageType '{resolved}' is not in the boss/eye protection table"
        )

    # Guard C: protection entry that no actor assigns any more.
    for display, types in covered.items():
        decl = decls[display.lower()]
        path, line = decl["path"], decl["line"]
        for entry in sorted(types):
            if entry in assigned_everywhere:
                continue
            if entry in KNOWN_STALE_ENTRIES:
                stale.append((display, entry, path, line))
                continue
            findings += 1
            print(
                f"{path.relative_to(root)}:{line}: {display}: damagefactor "
                f"'{entry}' matches no DamageType in src/actors"
            )

    # Guard D: a pinned gap that no longer exists means the baseline is stale.
    active_no_type = {decl["name"].lower() for decl in no_type}
    for name in sorted(KNOWN_NO_DAMAGETYPE - active_no_type):
        findings += 1
        print(f"baseline is stale: '{name}' now resolves a DamageType; "
              f"remove it from KNOWN_NO_DAMAGETYPE")
    active_uncovered = {(decl["name"].lower(), kind.lower()) for decl, kind in uncovered}
    for actor, kind in sorted(KNOWN_UNPROTECTED.keys() - active_uncovered):
        findings += 1
        print(f"baseline changed: {actor} no longer has unprotected '{kind}' "
              f"({KNOWN_UNPROTECTED[actor, kind]}). Verify the gameplay change.")
    table_entries = set().union(*covered.values())
    for name in sorted(KNOWN_STALE_ENTRIES):
        if name not in table_entries:
            findings += 1
            print(f"baseline is stale: '{name}' is no longer a protection-table "
                  f"entry; remove it from KNOWN_STALE_ENTRIES")
        elif name in assigned_everywhere:
            findings += 1
            print(f"baseline is stale: '{name}' is assigned now; "
                  f"remove it from KNOWN_STALE_ENTRIES")

    if args.list_gaps:
        print("\npinned pre-existing gaps:")
        print("  no DamageType (boss damage dealer):")
        for decl in sorted(no_type, key=lambda item: item["name"].lower()):
            print(f"    {decl['name']:34} "
                  f"{decl['path'].relative_to(root)}:{decl['line']}")
        print("  damage type not covered by the protection table:")
        for decl, resolved in sorted(uncovered, key=lambda item: item[1].lower()):
            origin = KNOWN_UNPROTECTED.get((decl["name"].lower(), resolved.lower()), "NEW")
            print(f"    [{origin}] {resolved:34} {decl['name']:30} "
                  f"{decl['path'].relative_to(root)}:{decl['line']}")
        print("  protection entries that no actor assigns:")
        for display, entry, path, line in stale:
            print(f"    {entry:34} {display} at {path.relative_to(root)}:{line}")

    print(
        "damage types: "
        f"{len(covered)} protection table(s), {len(declared)} assigned type(s), "
        f"{tree_actors} boss/eye actor(s), {damage_actors} damage dealer(s), "
        f"known gaps: {len(KNOWN_NO_DAMAGETYPE)} no-type / "
        f"{len(UNBOUND_EXCEPTIONS)} Unbound + {len(RAZON_EXCEPTIONS)} Razon "
        f"uncovered types ({len(KNOWN_UNPROTECTED)} actors) / {len(KNOWN_STALE_ENTRIES)} stale"
    )
    if findings:
        print(f"\n{findings} damage-type contract finding(s)")
        return 1
    print("ok: boss/eye damage types honour the friendly-fire protection tables")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
