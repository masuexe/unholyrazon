# Identity registry contract

Use the functions in [UHADD](../../src/acs_source/_includes/mod_api/uhadd.acs)
from an addon. The existing `Define*` functions retain their id, failure and
duplicate-registration conventions. Identity edits return one of these codes.

| Result | Value | Meaning |
| --- | --- | --- |
| `UHDB_OK` | 0 | The change succeeded or the requested state was already in effect. |
| `UHDB_ERR_NOTFOUND` | 1 | The target is missing or removed. |
| `UHDB_ERR_CONFLICT` | 2 | A key or relationship conflicts with an existing row. |
| `UHDB_ERR_REFERENCED` | 3 | A live reference prevents removal. |
| `UHDB_ERR_CAPACITY` | 4 | The destination has no free slots. |
| `UHDB_ERR_BADARG` | 5 | The request contains an invalid argument. |

## Identity and lifetime

Boss, Survivor, Demoneye and Item definitions use fixed ids starting at zero.
Request `-1` for automatic allocation. The first returned addon id is `-1`,
followed by `-2`, and so on. Treat the documented failure sentinel separately.
Never assume that a missing id ends the range.

| State | Defined | Enabled | Effect |
| --- | --- | --- | --- |
| Active | Yes | Yes | Eligible for ordinary selection subject to the pool rules. |
| Disabled | Yes | No | Lookups, references and existing inventory remain valid. A forced Boss can still use this definition. |
| Removed | No | No | The old actor and id stay reserved until the map changes. Ordinary lookup fails. |

`GetDefined*Count` and `GetEnabled*Count` count rows in the corresponding
states. Neither count is an allocation limit. Internally, UHDT owns class
identities and `uhitemdb` owns items. Both store fixed rows before addon rows.
Only the owning library uses the storage offset.

## Edits and references

| Registry | Key | Editable fields | What can prevent removal |
| --- | --- | --- | --- |
| Boss | Actor | Display, rarity, HP | Players, current round, combos, EX children including reserved links, music and unmorph handlers |
| Survivor | Actor | Name and mugshot | Player actors and registered cleanup actions |
| Demoneye | Actor, or a fixed face slot | Name, prefix and mugshot | Player ids or actors, bonus events and morph pools |
| Item | Actor | Name, icon, mugshot and sound | Drop rows, coin spends, pending hat pickups and player inventory |
| LMS event | Stem | Messages, icons, flags and weight | Drop rows |
| Bonus event | Stem | Registration fields other than the stem | EX links and the current event |
| Music | Boss or global id, kind, phase and lump | Metadata | See the [music row contract](uhdt-music-row-contract.md) for removal and restoration by key. |

Changes to Boss rarity or availability update the random pools. Boxes and
Eternal D6 exclude disabled items from draws. Inventory operations still
process previously acquired copies. Presentation rows have their own actor
keys and survive removal of the associated identity. Removing a definition
leaves DECORATE classes, world objects and existing inventory in place.

## Registration and timing

Prefer actor and stem wrappers when possible. Apply the same stable-key changes
in the server `OPEN` and client `OPEN CLIENTSIDE` registrations. The two run
locally. ACS strings, storage slots and automatically assigned ids can differ
between peers. Use registration or preparation for the next round for edits.
Live display changes would need a separate delivery and replay mechanism for
connected and late-joining clients.

```acs
int id = UH_FindBossByActor("MyBoss");
if (id != UHBOSS_FAIL) {
    int status = SetBossEnabledByActor("MyBoss", 0);
    if (status == UHDB_OK && !IsBossEnabled(id)) {
        // The definition is still available for lookup.
    }
    SetBossEnabledByActor("MyBoss", 1);
}
```

If `RemoveBossByActor` returns `UHDB_ERR_REFERENCED`, check music and other
dependent rows, then retry when the round no longer uses that Boss. Built-in
combo members have permanent references.
