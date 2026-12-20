# Damage protection slots

An addon can extend three protection powers. Each has 50 independent slots. A slot adds rules to its power when the game loads. Only actors carrying that power receive the effects.

| Power | Slot 17 example in the addon PK3 | When it applies |
|---|---|---|
| `PowerProtectBoss` | `actors/player/boss_protection_slots/UHBP17.dec` | [Allied Bosses](boss-api.md#9-protecting-boss-teammates) in cooperative multi-Boss rounds |
| `PowerProtectEye` | `actors/player/eye_protection_slots/UHEP17.dec` | Players explicitly given this power by an event or addon |
| `PowerProtectUnholyItem` | `actors/player/item_protection_slots/UHIP17.dec` | Survivors with item protection in LMS |

Load the addon after Razon. Pick a free number from 1 through 50 for each power you extend. Use the number in both the file and actor names and inherit from the preceding slot. Razon includes these files automatically. Do not include them a second time in your addon.

Two powers can use the same number. If two addons replace the same file, only the last loaded copy takes effect. Put all your rules for a given power in one file. The final power defines the built-in factors and takes precedence over slot entries.

## Demoneye events

For an allied eye event, put this definition in `actors/player/eye_protection_slots/UHEP17.dec`.

```cpp
actor UH_EyeProtectionSlot17 : UH_EyeProtectionSlot16 {
  DamageFactor "MyEyeBeam", 0.0
  DamageFactor "MyEyeSplash", 0.0
}
```

Ordinary eye morphs do not grant this power. During event setup, call `GiveActorInventory(tid, "PowerProtectEye", 1)` for each intended recipient. This also enables the built-in eye rules. Remove the power when the recipient leaves the allied side if your event granted it. Clone protection (`PowerProtectPDC`) remains separate.

## Item damage

To block a direct hit and halve its splash, put this definition in `actors/player/item_protection_slots/UHIP17.dec`.

```cpp
actor UH_ItemProtectionSlot17 : UH_ItemProtectionSlot16 {
  DamageFactor "MyItemHit", 0.0
  DamageFactor "MyItemSplash", 0.5
}
```

The round controller grants item protection on normal LMS entry and respawn. It removes the power for free-for-all events and on Boss or Demoneye morph. The slots do not change the durability of [shootable objects](shootable-actor-slots.md).

## Testing an addon

Use unique damage types for your attacks. A factor matches the incoming damage type regardless of the attacker. Check direct hits and splash separately. With no other modifiers, a 100-point hit should deal 0 at factor `0.0`, 50 at `0.5` and 100 at `1.0`. Remove the power and repeat the test to confirm full damage returns. When post-round friendly fire is enabled, the round controller removes all three powers during settlement.
