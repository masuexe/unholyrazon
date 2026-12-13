# Music rows

The shared music registry covers Boss and event tracks. Addons identify a track by
its key. Only the local registry uses row numbers.

## Keys and lifetime

- Boss keys are `(bossId, kind, phase, lump)`. Event keys are
  `(UHMUS_GLOBAL, kind, phase, lump)`. Lump comparisons use case-sensitive `StrCmp`.
- `uh_bossmusiccount` is the number of allocated rows on this map. Removing a
  row reserves its index for the same key. Other rows keep their indices.
- `GetDefinedMusicRowCount` counts defined rows, including disabled ones.
  `GetEnabledMusicRowCount` counts enabled rows. UHADD exposes these counts
  through `GetDefinedMusicCount` and `GetEnabledMusicCount`.
- Apply the same keyed registrations in `OPEN` and `OPEN CLIENTSIDE`. A listen
  host may run both. Adding the same key again updates the existing row.
- Playback copies the selected lump and credits immediately and reads the
  result duration before any delay. Disabling or removing a track affects
  subsequent draws. It leaves the current selection playing.

The registry holds 512 keys per map. Each row has a separate optional flag
and one lifecycle state. The optional music setting only affects draws.

| State | Value |
|---|---:|
| `UHDB_ROW_ACTIVE` | 1 |
| `UHDB_ROW_DISABLED` | 2 |
| `UHDB_ROW_REMOVED` | 3 |

## Operations

| Operation | Defined row | Removed row | Unknown key |
|---|---|---|---|
| `Add*` | Update metadata, weight and optional flag, preserving enabled state | Rewrite and enable in place | Append and enable if space permits |
| `Set*Enabled`, `Disable*`, `Enable*` | Change only the enabled flag | `UHMUS_ERR_NOTFOUND` | `UHMUS_ERR_NOTFOUND` |
| `Remove*` | Mark removed | `UHMUS_ERR_NOTFOUND` | `UHMUS_ERR_NOTFOUND` |
| `Is*Defined`, `Find*`, `Get*ByRow` | Visible even when disabled | Hidden | Hidden |
| `Pick*MusicRow` | Eligible if enabled and allowed by the optional music setting | Excluded | Excluded |

`Add*` returns `UHMUS_FAIL` (-9999) on failure, including capacity exhaustion.
Enable and remove operations return `UHMUS_OK` (0), `UHMUS_ERR_NOTFOUND` or
`UHMUS_ERR_BADARG`. Invalid keys include empty lumps, `*`, a kind for the wrong
entry point, negative phases and the global ID on a Boss call. Failed key
mailbox writes return `UHMUS_FAIL` without calling the mutation handler.
`UHMUS_ERR_CONFLICT`, `UHMUS_ERR_REFERENCED` and `UHMUS_ERR_CAPACITY` are reserved.

## Ownership

Under `src/acs_source/`, the import-only `_imports/uhmusdb.acs` owns music rows.
Both passes of weighted selection use `UH_MusicPickWeight`. The Boss removal
check in `corescripts/api_handlers/uhaddr.acs` calls `IsBossReferencedByMusic`.
Playback in `_imports/uhmusrt.acs` and LMS selection in `unholy/uh_bossselect.acs`
use `PickBossMusicRow`, `PickEventMusicRow` and the `GetBossMusic*ByRow` getters.

## Addon entry points

- Boss tracks use `SetBossMusicEnabled`, `DisableBossMusic`, `EnableBossMusic`,
  `RemoveBossMusic`, `IsBossMusicDefined`, `IsBossMusicEnabled` and their
  `*ByActor` variants.
- Event tracks use `SetEventMusicEnabled`, `DisableEventMusic`, `EnableEventMusic`,
  `RemoveEventMusic`, `IsEventMusicDefined` and `IsEventMusicEnabled`.
  LMS also supports `SetLMSMusicEnabledByStem` and `RemoveLMSMusicByStem`,
  with the event ID as the phase.
