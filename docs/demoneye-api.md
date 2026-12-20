# Demoneye and Eye Morph Pool API

Unholy Razon provides a modder-facing API to define custom **Demoneye** classes and configure weighted **Eye Morph Pools** (such as Money Bait bags, Money Bombs, or custom polymorph items).

The public API functions live in [`uhadd.acs`](../src/acs_source/_includes/mod_api/uhadd.acs). A working example addon package is provided in [`examples/eyemorph_addon`](../examples/eyemorph_addon).

Ordinary Demoneyes can hurt each other. For events with allied eyes, see [opt-in Demoneye protection](damage-protection-slots.md#demoneye-events).

---

## 1. Registering a Demoneye

Custom Demoneyes register using `DefineDemoneye`. Like other player definitions, register in **both** an `OPEN` script (server) and an `OPEN CLIENTSIDE` script (client).

```c
#library "MY_EYES"
#include "zcommon.acs"
#import "uh_log.acs"   // Required: UHADD calls UH_Log()
#include "uhadd.acs"   // Case-sensitive include path

function void MyRegisterEyes(void) {
  int eyeId = DefineDemoneye(
    -1,                   // id (-1 for auto-allocated custom ID)
    "MyDemoneyeActor",    // actor (DECORATE player class)
    "\ctSpectral",        // name (colored eye name)
    "a ",                 // prefix (grammatical article: "a ", "an ", or "")
    0,                    // flags (0, or UHEYE_FLAG_NOSUFFIX)
    "EYE_F0",             // mugshot font or lump
    "Spectral"            // eventStem (used to construct {stem}_MoolaGiver)
  );

  if (eyeId == UHEYE_FAIL) return;
  // Optional presentation data for the teammate bar and scoreboard
  DefineTeamPresentation(
    "MyDemoneyeActor",
    "Spectral Eye",
    "EYEMUG",
    "EYEICON",
    0
  );
}

script "my_define_eyes" OPEN {
  if (!UHInPlay()) terminate;
  Delay(1); // Let the built-in OPEN script register Ghost and the default pools.
  MyRegisterEyes();
}

script "my_define_eyes_cs" OPEN CLIENTSIDE {
  // Do NOT check UHInPlay() on clients
  Delay(1);
  MyRegisterEyes();
}
```

---

## 2. DefineDemoneye Specifications

```c
function int DefineDemoneye(
  int id,
  str actor,
  str name,
  str prefix,
  int flags,
  str mugshot,
  str eventStem)
```

| Parameter | Type | Description |
|---|---|---|
| `id` | `int` | Slot ID. Pass `-1` to auto-allocate a custom ID (`-1, -2, …`). Nonnegative IDs are reserved for vanilla Demoneyes. |
| `actor` | `str` | DECORATE player actor class name. Pass `""` for bonus face-only definitions. |
| `name` | `str` | Display name of the Demoneye. Supports ACS color codes (e.g. `\ct`). |
| `prefix` | `str` | Grammatical article prefix (e.g. `"a "`, `"an "`, or `""`). Formats the broadcast: `"\cjYou are now " + prefix + name + " Demoneye!"`. |
| `flags` | `int` | Pass `0` for default formatting, or `UHEYE_FLAG_NOSUFFIX` (`1`) to omit the trailing `" Demoneye"` in announcement lines. |
| `mugshot` | `str` | HUD mugshot font or graphic lump name (e.g. `"EYE_F0"`). Mandatory. |
| `eventStem` | `str` | Stem used to construct the Moola/Item giver actor `{eventStem}_MoolaGiver`. |

- Returns the assigned `eyeId` on success.
- Returns `UHEYE_FAIL` (`-9999`) on failure.

> [!NOTE]
> Do not register boss-team eyes (such as `ArenaDemoneye`) using `DefineDemoneye`; register them via [`DefineBoss`](boss-api.md) instead.

---

## 3. Weighted Eye Morph Pools

Because Zandronum requires `MorphProjectile.PlayerClass` and `PowerMorph.PlayerClass` to be static DECORATE properties that cannot be modified at runtime, morph items (such as Money Bait or Money Bomb) select from pools of pre-defined concrete morph actors.

The pool API supports three delivery modes.

| Mode Constant | Value | Description |
|---|---|---|
| `UHEM_SHOT` | `0` | Direct projectile actor (inherits `EyeMorphShot`). |
| `UHEM_BURST` | `1` | Area-of-effect blast actor (inherits `EyeMorphShotB`). |
| `UHEM_GIVER` | `2` | Direct inventory giver actor (inherits `EyeMorphGiver`). |

---

## 4. Pool API Functions

### Creating and Modifying Pools

Built-ins and addons share a limit of 64 pools and 1024 entries per map.
Register entries on both the server and clients. Use pool names for lookups
because numeric indexes depend on registration order.

```c
function int DefineEyeMorphPool(str pool)
function int SetEyeMorphPoolEntry(str pool, int eyeid, str shotactor, str burstactor, str giveractor, int weight)
```

1. **`DefineEyeMorphPool(pool)`**
   - Returns the existing index for a known name or creates a new pool. Names are case-insensitive.
   - Built-in pools include `"MoneyBait"` and `"MoneyBomb"`.
2. **`SetEyeMorphPoolEntry(...)`**
   - Register the pool and the Demoneye first. Pass the signed ID returned by `DefineDemoneye`.
   - Selection weight (`0..1000000`). A zero-weight entry stays registered and blocks `RemoveEye` until the map ends.
   - At least one actor field must be non-empty. Empty fields are skipped when rolling for that specific delivery mode.
   - Repeating the same `(pool, eyeid)` replaces the actors and weight in place, even at capacity.

Both functions return an index on success or `UHEM_FAIL` (`-9999`) on invalid input or capacity exhaustion.

### Querying and Drawing from Pools
```c
function int FindEyeMorphPool(str pool)
function int GetEyeMorphPoolWeight(str pool, int eyeid)
function str GetEyeMorphPoolActor(str pool, int eyeid, int mode)
function str PickEyeMorphActor(str pool, int mode)
```

- `FindEyeMorphPool` and `GetEyeMorphPoolWeight` return `UHEM_FAIL` for a missing pool or entry.
- `GetEyeMorphPoolActor` returns `""` for a missing entry, an empty actor field or an invalid mode.
- `PickEyeMorphActor` draws from positive-weight entries with an actor for the requested mode. It returns `""` without drawing a random number when no entry qualifies.

---

## 5. Custom Pool Example

Add this block at the end of `MyRegisterEyes` from section 1. It gives your
custom Demoneye three chances for every one Ghost. The `My_*` actors must
exist in your addon's DECORATE. The Ghost actors ship with Unholy.

```c
  int ghostEye = FindEyeByActor("GhostDemoneye");
  if (ghostEye == UHEYE_FAIL) return;

  DefineEyeMorphPool("MyPotionPool");

  SetEyeMorphPoolEntry("MyPotionPool", eyeId,
    "My_MorphShot", "My_MorphBurst", "My_MorphGiver", 3);

  SetEyeMorphPoolEntry("MyPotionPool", ghostEye,
    "Ghost_Moola", "Ghost_MoolaB32", "Ghost_MoolaGiver", 1);
```

Use `PickEyeMorphActor` in the item's server script. The
[working example](../examples/eyemorph_addon/acs_source/uh_exeyemorph.acs)
shows how to preserve the source actor when spawning the selected effect.

```c
script "use_custom_potion" (void) {
  str shotActor = PickEyeMorphActor("MyPotionPool", UHEM_SHOT);
  if (StrLen(shotActor) > 0) {
    SpawnProjectile(0, shotActor, 0, 0, 0, 1, 0);
  }
}
```

---

## 6. Modifying Built-In Pools

To add the custom eye to Money Bomb, place this block in `MyRegisterEyes`
after defining the eye. The example addon uses a bounded wait for built-ins
when registration order varies across libraries.

```c
  if (FindEyeMorphPool("MoneyBomb") != UHEM_FAIL) {
    SetEyeMorphPoolEntry("MoneyBomb", eyeId,
      "", "My_MoneyBombBurst", "My_MoneyBombGiver", 2);
  }
```
