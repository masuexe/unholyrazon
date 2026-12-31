# 更新日志

[English](CHANGELOG.md) | **简体中文**

---

## 4.2.0

- 新增可游玩恶魔眼 **马屌眼（Horse mEYEtus）**：喷射加压粘液流，命中目标会累积随时间衰减的同化进度条，满 100% 后将其随机同化为 Boss 马（DLC Centaurman）、自机马（Green Elf）、弱马（Weak Horse）或两种马眼之一；向地面喷射还可从阵亡玩家池中复活一名玩家为弱马。同步新增 **Horse mEYEtus** 1vN 奖励事件（1 名超级洛克人对抗全场马屌眼及其子嗣；若超级洛克人被同化或击杀，下一局必定由另一名玩家变身超级洛克人 Boss 前来复仇）。
- 在 Cold Man Stage 获得 LMS 个人胜利的玩家，会在紧接着的下一局开场获得一个龍龍冰箱，奖励事件也照常发放。平局不发奖。
- 丰川祥子现在能在左下角看到乐队人数和四个席位的成员头像。入队时保留玩家原有配色。视野内的成员头顶会显示音符，切换武器后仍可辨认。成员掉线后会腾出席位，可以重新招募。
- 地晶男（Crystrap）和 Shiny 版的监视水晶命中玩家后，可以隔墙和在小地图上追踪目标。目标隐身时标记隐藏，按装弹键解除监视。
- Clownpiece 每阶段的血量提高，人数越多提升越明显。进入 W4、W6、W7 后的前 1.5 秒受到的伤害减半，期间可立即移动和攻击。缩短 W2、W8 倒计时所需的伤害不变。
- 在 **Unholy Menu → User Options → Round and Boss** 中，Boss 战和最后一名生还者的残局现在可以分别选择 Unholy 音乐或地图音乐。两项初始设置沿用原来的回合音乐偏好。
- 在同一菜单绑定 **Open All Boxes**，即可一键打开背包里已有的奖励箱。新开出的箱子留到下次按键，硬币、帽子和投掷类箱子不会被使用。
- A Random Maverick 新增了多条死亡提示，内容涉及 X9、Layer 和 Dual Override。
- 开局准备期间若回合已结束，会立即停止选取 Boss。玩家集体切换到旁观时，游戏也不会再因反复抽取 Boss 而卡住。
- 玩家在换图计分板期间离开后，新加入的玩家不会再继承其自选 Boss 的机会、Boss 排队位置或对决押注奖励。
- 道具和恶魔眼各新增 50 个保护扩展槽。附加包可以自定义道具伤害倍率，也可以在活动中按需开启恶魔眼保护。普通恶魔眼之间仍可互相伤害。
- 新增 50 个 Boss 队友保护扩展槽，附加包作者可用它们防止自定义攻击在多 Boss 合作时误伤队友。Boss 对决和回合结束后的友伤规则不变。
- PK3 现附有采用 MPL-2.0 的原创玩法文件清单和源码获取方式。修改这些文件后再分发时，请按 MPL-2.0 向接收者提供对应源码。公开的附加包接口头文件和示例仍采用 MIT。

## 4.1.0

- 新增可游玩恶魔眼 **马恶魔眼（Horse Demoneyeshole）**（被动持续向后散射，按住主火可收束弹道并延长射程），并同步加入 **Horse Eyes** 奖励事件。
- 新增 **Boss 对决下注玩法**：Boss 互殴开局 12 秒窗口内，幸存者可通过双击主火、副火或装弹分别押注 1 号 Boss、2 号 Boss 或平局（窗口结束前可改注），猜中后将在下一局常规回合获得额外道具奖励。
- 修复在共享基础皮肤的机体间变身或倒重力（天花板）状态下跳跃动画帧异常的问题，并将洛克人与其余 10 个机体的跳跃帧切换移至客户端以降低联机流量开销。
- 修复部分场景下 Shiny 幸存者形态识别失败及大小写敏感系统上的资源包含路径问题。
- 关闭“显示弃用警告”后，服务器和客户端都不再显示旧版 Addon 的弃用提示。开启时，无参数的具名脚本会正确显示名称。
- Addon 移除某件道具后，清空背包的 Bad LMS 事件现在也会清除在它之后注册的道具。
- 服主现在可以安全运行奖励事件自检，不会再因此重置地图、断开玩家连接或影响下一次事件抽取。

## 4.0.0

- 修复洛克人（`MegaManU`）通过 Reload 抽出的 v6c 辅助道具在幸存者使用 `TruePowerItem` 变身 Shiny 后消失的问题：`uh_StripSurvivorWeps` 新增 `keep_assists` 参数，`uh_shinyclassmorpher` 传入 `1` 以保留幸存者持有的辅助道具（Boss 与恶魔眼变身仍正常清理）。
- 修复未加载独立 UIX/PBSKINS 时触发 `P_StartScript: Unknown script "PBMug_Megaman"` 报错的问题：`PBMug_MegaManU`、`PBMug_MegaManUShiny` 及 `UH_PlayerAppearancePortrait` 现会先通过 `SpawnForced("PBMug_Megaman", ...)` 检查存在性，缺失时回退至统一的 UH 头像解析器／`UMUG_0`。
- 修复 v6c 洛克人 Buster 升级武器常驻友伤的问题：在 `PowerProtectSurvivorBaseline` 中补齐缺失的 8 个 v6c Buster `DamageType`（`RockKick`、`RushBike`、`PowerJab`、`PowerStraight`、`MegaArm`、`MegaArmHand`、`RollSwing`、`RollSwingSweep`）并重新生成 `daily_ff_data.acs`。
- 修复威利（`MeisterWahwee`）二形态在联机时无法切换武器（`Wahwee_W1` ↔ `Wahwee_W2`）的问题：将 `UnholyBossAmmo300` 与 `Wahwee_Cooldown` 的增减/清零统一改为服务端权威 ACS（[server_power.acs](src/acs_source/classes/shared/server_power.acs)），使联机客户端能正常同步切枪冷却并解除 `WRF_DISABLESWITCH`；同时在移除一形态武器前清理 `UH_PhaseResume_F`。
- 修复异变石（`WonderStone`）与小火人（`Minivile`）击杀缺少击杀／助攻文案并回退到默认文本的问题：修正 `WonderStoneShot1` 的 `DamageType` 拼写（`WanderStone` → `WonderStone`），为 `WonderStoneShot1..X` 补齐 `Obituary` 与 `SelfObituary`，并新增 `HazardTag_WonderStone` 与 `HazardTag_MiniVileFire`。
- 修复 1UP（`UnholyInsuranceItem`）等基于 `PlayerPropertyBuddha` 的免死保护在边界场景下失效的问题：`BuddhaRestore_P` 与 `BuddhaOff_P` 现会同时检查 `PlayerPropertyBuddha` 避免被旧逻辑清掉 `PROP_BUDDHA`，并在 `ClassBase_UH10_BaseDamageTypes` 补齐 `Pain.EclipsePunch` 适配器以正常进入 `Pain_Buddha`。
- 法老（`Pharaohman4MI`）在死亡或解除变身时现会清除全场玩家身上的所有诅咒（若场上仍有其他存活的 `Pharaohman4MI` 则保留）。
- 马 Boss（`DLCCentaurman`）改为类似 RaThor 的受击标记机制：玩家只要被 `DLCCent`／`DLCCentBomb` 命中即挂上 `DLCCentaurHitFlag`，之后无论以何种方式死亡都会在 `UH_ClassDeath_P` 掉落一次武器或浮游炮补给（直接击杀不重复掉落）。
- 自燃（`OnFire`）在受到任意冰属性有效伤害时现会减少 1 层 `OnFireItemFlag`（清零时同步解除 `SUDDENLYONFIRE` 并生成蒸汽特效，`uh_OnFireIceQuench`）。
- 补回 Unholy Unbound 中 `TreeHugger` 与 `TreeHuggerShiny` 在回血状态（`PowerTreeHuggerFlag`）下的动态武器条覆盖动画（`26_F_BAR`／`26_F_VAR` 及 Shiny 版 `26_FSBAR`／`26_FSVAR`）。
- 为三色霸天虎的红色主子弹（`DestronShotPurple`、`DestronShotBlue`、`DestronShotRed`）加入可被幸存者打掉的特性（`UH_ShootableActor` + `+SHOOTABLE` + `-NOBLOCKMAP`，免疫霸天虎自身与同阵营伤害）；2x2 小白点子弹（`DestronVeryVerySmallShot`）保持不可被打掉。
- 新增服务端 CVar `uh_sv_dickhead_revive_delay`（0–60 秒，默认 3 秒，已接入 `Unholy Server Options -> Game Rules` 菜单），支持主机自由调整几把头（`Dickhead`）落地生效与后续延迟复活的等待时间。
- 参照 `gondola-classtalents` 中 GyroMan 天赋（`GyromanRazorwing`）缩小蚊子眼（`MosquitoDemoneye`）的体型与碰撞箱（`Scale 0.6`、`Radius 8`、`Height 16`、`Player.ViewHeight 18`、`Player.AttackZOffset 6`），并同步下调 `MosquitoeyeGrabber`／`MosquitoeyeDamager` 的生成高度。
- 补全并更新 Unholy 菜单中的 `Class Information`、`Boss Information`、`Demoneye Information` 与图文版 `Item Information` 简介页面（`MENUDEF.CHELP`／`BossHelp`／`EyeHelp`／`ItemHelp`），同步全部新老幸存者／Boss／恶魔眼数值与机制、`BossHelp` Reload 提示、跳转到当前机体快捷方式，以及按 Unbound 顺序整理的 Razon 道具图文页。

## 4.0.0-beta.261122

- 优化多人 LMS 对局中客户端 HUD、队友栏及状态同步的高频开销，缓解客户端掉帧与卡顿：
  - **HUD 能量条清零（`UHBar_ClearAll`，[class_bars_generated.acs](src/acs_source/hud/class_bars_generated.acs) / [\_gen\_barpos.py](tools/_gen_barpos.py)）**：将每 tic 无条件遍历 145 个状态物品执行 `SetActorInventory(..., 0)` 改为脏槽位追踪与单次 `SetActivator` 下的 `TakeInventory` 清理。
  - **自定义 HUD 槽位清理（`core_DrawBar_Clear`，[BARCLEAR.acs](src/acs_source/v6b_overrides/corescripts/api_handlers/BARCLEAR.acs)）**：将旧版 256 个槽位标记名改为一次性静态预构建（消除每 tic 256 次 `StrParam` 拼接），并统一在同一 `SetActivator` 下改用 `TakeInventory` 清理。
  - **武器栏背包扫描（`updateSlotData`，[UIWEPBAR.acs](src/acs_source/v6b_overrides/corescripts/systems/ui/UIWEPBAR.acs)）**：将每 tic 遍历全部 Buster 与复制武器背包的扫描改为每 5 tic 刷新一次，在玩家、视角目标、当前武器、机体类名或注册数量变化时（以及开启武器轮盘时）立即重扫，并将绘制阶段对 `slotVals[slot][weap]--` 的原地改写替换为局部变量。
  - **队友显示** — 减少头像、生命值、护甲和弹药的重复刷新，修复原生队友栏的位置缓存问题。
  - **计分板头像与 TLMS 计数渲染（[MUGSHOTS.acs](src/acs_source/v6b_overrides/corescripts/systems/MUGSHOTS.acs)、[tlms_display.acs](src/acs_source/hud/tlms_display.acs)）**：LMS 模式下 `core_scoreboard_mugshots` 仅在按住计分板（`BT_SHOWSCORES`）或结算阶段刷新并将轮询间隔调整为 `5` tic；将 `UH_Tlms_Tick` 中的敌友人数统计与友军头顶标记更新合并为单趟遍历。

## 4.0.0-beta.261120

- 修复普通洛克人（`MegaManU`）及高血量机体使用 M 罐（`MTank`）、E 罐（`ETank`）与 W 罐（`WTank`）的多项异常：
  - 修复 [HELTHACS.acs](src/acs_source/v6b_overrides/corescripts/systems/HELTHACS.acs) 中 `PercentHeal` 在最大生命值 `>= 328` 时的 32 位有符号整数溢出问题（此前会导致 `ETank` / `MTank` 的 100% 百分比回血变为 `0`）。
  - 现无条件将 `MegaManU` 的复制武器（`*WepU`）注册进 `8BDT`（即使在单机或未加载 UIX 的客户端下），使 `MTank`、`WTank` 与能量平衡器能正常识别并回复复制武器弹药。
  - 为 `MegaManU` 补充 `CustWepCanHoldWTank` 标记，使拾取的 `WTank` 能正常收入道具栏而非立即消耗或在满弹时直接消失。
- 修复 `MegaManU` 阵亡时不掉落所持 v6c 辅助道具的问题：`UH_DropItemsOnDeath` 现会一并掉落其持有的全部 `uh_megaassistactors` 辅助道具（含 4 个被动道具的 `UH_MegaDrop*` 包装）。
- 将备用身体（`SpareBodyItem`）重做适配为 Unholy LMS 机制：激活后给予一次 `ELP_SPAREBODY` 额外生命并持续记录最后安全坐标，受到致命伤害时原地保命满血并传送回安全坐标，不再依赖无法在 LMS 中触发的 `RESPAWN`。
- 将 `TimemanC` 的 `Player.SoundClass` 及对应 `$playersound` 条目重命名为 `UHTimemanC`，避免加载 CBM 嘲讽包时覆盖 Unholy 的 `TimemanC` 嘲讽语音。
- 大幅降低了 SuperMegaman、ShinHellbot、ZankokunaHellbot 与 SovietFrostBite 释放终极技，以及 BlueSpeciman 冲刺碎冰齐射时引发的联机网络拥塞与服务端／客户端卡顿，同时完整保留原有伤害、视觉表现、冰冻死亡效果与击杀提示。
- 修复了服务端 ACS／Watcher 与客户端预测 DECORATE 状态混改同一弹药能量条导致的联机不同步与卡满条问题（[server_power.acs](src/acs_source/classes/shared/server_power.acs)）：
  - **CXAirMan（`UnholyBossAmmo200`）**：将 `Fire`、`Altfire2` 与 `CXAirMan_Ready0_P` 中的 Reload 条充能统一收口为服务端权威的 `uh_CXAirMan_ReloadRegen`，与 `uh_CXAirMan_ReloadSpend` 对齐，修复联机时客户端 Reload 条卡死满蓝的问题。
  - **Neru（`UnholyPower500` / `UnholyPower1500`）**：将 `Neru_W_Ready_P`、`Neru_W_NotSo_P` 与 `WrathManifest_P` 的充能改为服务端权威的 `uh_Neru_PowerRegen`，避免与仅在服务端执行的 Watcher 扣减产生漂移。
  - **Lim / LimShiny（`DireEnergyAmmo`）**：将 `Ready` 回能、Bot 的 `random(...)` 回能以及 `Lim_AltFlash_P` 消耗统一收口为 `uh_DireEnergy_Give`、`uh_DireEnergy_GiveRandom` 与 `uh_DireEnergy_Spend`，消除 DECORATE 独立随机数及 `uc_LimHealth` 导致的两端偏差。
  - **PlasmaSpark（`Voltage_Stocker`）**：将 `Fire` 分支中的清零操作改为服务端权威的 `uh_PlasmaSpark_ClearCharge`，与 `uh_PlasmaSparkChargeTick` 保持一致。
  - **Qwant（`MoveRelearnAmmo`）**：将 `Qwant_W` 及各 `qwant_copyweps` 中的 `A_GiveInventory("MoveRelearnAmmo", ...)` 统一替换为服务端权威的 `uh_Qwant_MoveRelearnGive`，与 `copy_weapon_regen.acs` / `copy_weapon_runtime.acs` 对齐。

## 4.0.0-beta.261119.hotfix1

- 修复普通洛克人（`MegaManU`）使用 `Bass Buster`、`Rush Bike` 或 `Treble Boost` 按下 M2，或在任意 Buster 升级武器上完成 M2 重抽／Reload 投掷时导致联机客户端无响应的问题：将 `MegaManUBuster` 中会导致客户端 `P_SetPsprite` 无限循环的 0-tic `A_Jump(256, ...) + wait` 帧修正为 1-tic，并为 `BassBuster`、`RushBikeWep` 与 `TrebleBoost` 补充显式 `Altfire` 状态以支持客户端直接预测开火。

## 4.0.0-beta.261119

- 普通洛克人现在可以拾取并装备 v6c 原版的全部 13 种 Buster 升级。升级后的攻击按原版伤害的 10 倍计算，以适配 Unholy 的 1000 HP 基准。共用冷却期间，M2 使用当前 Buster 的副攻击，没有副攻击时则使用主攻击。充满后重新按下 M2 会重抽复制武器，按 Reload 会扔出道具。切换 Buster 会保留剩余冷却。
- 普通洛克人的 Reload 道具池包含 v6c 原版注册的全部 55 种道具。边跑边扔时，道具也会在落地片刻后才开放拾取。Power Generator、Damage Absorber、Exchanger 和 Energy Balancer Neo 在拾取时立即生效。
- SuperSpeciman 的 Reload 治疗现在可以超出最大生命值。
- 自爆眼（Kamikaze Demoneye）新增一条备用嘲讽语音。
- `The Luser` 阵亡提示池新增一条语录。

## 4.0.0-beta.261117

- 优化 Qwant 的 `Ice Beam`（`IceBeamWep` / `QwantShiny_IceBeam_W`）与 Morshu（南蛮大布）大招（`Morshu_W`）联机时的网络流量与服务端/客户端 CPU 占用，缓解多人卡顿：
  - 将 `Ice Beam` 的纯视觉尾迹（`ICELAZORTrail1`、`ICELAZORTrail2`、`S_IceBeamTrail1`、`S_IceBeamTrail2`）改为客户端生成（`BasicClientSide`）并在生成时直接计算缩放速度，同时为 `ICEBEAM` / `S_IceBeam` 补回专属击杀播报（Obituary），修复此前回退显示 `BasicFastProjectile` 缺省提示的问题。
  - 将南蛮大布大招炸弹/碎片的爆炸特效与音效（`MorshuBombLiteExplosionFX`、`MorshuBombDebrisExplodeFX`）及拖尾粒子 `MorshuBombDebrisFX` 改为 `BasicClientSide` 客户端生成，剥离大招弹幕不需要的 `+USESPAWNEVENTSCRIPT` 钩子、隐形 `ForcedNegotiationHitbox` 上多余的 `Scale 5.5` 同步及死亡帧冗余的 `ThrustThingZ`/`A_ChangeFlag("NOGRAVITY", 1)` 网络广播，同时完整保留伤害、节奏与各伤害体专属击杀播报。

## 4.0.0-beta.261116

- 修复在未手动修改 Zandronum 原生 `teamdamage`（引擎默认为 `0`）的服务器上，Unholy LMS 赛前、局内（包括每日友伤池与无队友免伤的道具攻击）及赛后结算均无法造成友伤的问题：Unholy LMS 的友伤倍率现改由独立的服务器设置 `uh_sv_teamdamage`（菜单 **Unholy Server Options → Game Rules → Friendly Fire Scalar**）控制，默认值为 `1.0`（设为 `0` 关闭 Unholy 友伤伤害、`0.5` 为半额、`1.0` 为正常伤害，同时作用于局内与赛后结算），且不再影响原生团队模式的 `teamdamage` 设置。
- 修复小地图（Automap）中派对球（Party Ball）错误显示为通用辅助道具图标而非派对球专属图标的问题，并补全派对球的刷新冷却指示（Respawn / Shadow）定义。
- 拥有透视（X-Ray，如残局双人透视、Lin 或特殊回合透视）时，打开小地图（Automap）现在会自动在地图上标出目标位置；当目标处于隐身状态时，X-Ray 透视标记与小地图上的透视标记均会自动消失。
- 修复无限火箭（Infinite Rocket）、无限橡皮筋（Infinite Rubber Band）和无限橄榄球（Infinite Football）缺少红色边框的问题：其物品栏图标、道具轮盘图标、地面掉落物及小地图标记现均改为独立的红框贴图。
- 修复杀人眼（Killer Box Demoneye）与金色杀人眼（Golden Killer Box Demoneye）图标在道具轮盘中显示偏移的问题。
- 连败触发怜悯（Mercy）加成局时，开局 `"Prepare yourselves!"` 提示文本的颜色现由黄色改为浅蓝色。
- 持有散射符文（Spread Rune）时使用空袭信标（Air Strike Beacon），三发陨石现改为依次延迟落下而非同时砸下；若使用者在中途阵亡，剩余陨石仍会在其阵亡位置继续落下。
- 修复伊甸（Eden）在持有达摩克利斯之剑（Damocles）期间阵亡时达摩剑直接消失的问题：现在阵亡时达摩剑会正常落下插在地面并持续造成范围伤害。

## 4.0.0-beta.261115

- 将第一人称武器 HUD 手部、脚踢鞋部、手持武器及剑系贴图全面同步至 MM8BDM v6c 规格：新增 18 张适配 v6c 比例的基础手部、鞋部与手持武器贴图（`BasicHandV6C` 的 12 张 `W_HV*` 手型 + `6V00W0`/`6V00X0` 鞋部 + 4 张手持武器贴图 `V_HVV0`/`V_HVX0`/`V_HVY0`/`V_HVZ0`（分别基于 v6c 规格的 Rolling Cutter `BUSHS0`、Metal Blade `BUINA0`/`BUSHJ0`、Shadow Blade `BUSHA0` 与 Screw Crusher `SCRHA0`），以及双持合成帧 `W_HYA0..J0`）、更新 `BasicSword`（`U_HDA0..O0`）剑系贴图，并对全部适配的生还者、强化生还者与 Boss 职业套件完成整套对齐（共新增 15 条、更新 849 条 `TEXTURES` 合成，现已包含 `Kate_W`/`KateShiny_W`、`CaptainBlitzkrieg_W` 与 `JoeOfDuty_W`，含 Zangief 解耦的 `6G51`/`7G50`（保留 `6G50D0`/`E0` 供 `TEXTURES.bars` 使用）与 [Eden_W.dec](src/actors/classes/survivors/Eden_W.dec) 张臂攻击分帧 `6H59 Q/R/S`）；同时将包含自定义手势或不可兼容原版手型的套件（`PartyBomber_W*`、`Raider_W*`、`Electrician_W*`、`Rogue_W*`、`MegaMan`/`megaman_copyweps`、`FinalSampi` `8L02`、`ScrotoStuntDouble` `9I13`）完整保留在原版套件。
- 将统一配色的 v6c 手部与手持武器 HUD 套件（共 `89` 条 `TEXTURES` 合成）中的腕部接缝色号 `8` 重映射至各套件袖口高光色号（`192`）目标，以获得自然连贯的腕部高光过渡，同时保留双色手套/袖口套件的独立接缝着色。
- 将全部 31 张 v6c 手部、手持武器与剑系基础贴图（`16` 张 `BasicHandV6C` 的 `W_HV*`/`V_HV*` + `15` 张 `BasicSword` 的 `U_HDA0..O0`）的腕环接缝从单色 `195` 更新为 MM8BDM v6c 的双阶 `195`/`204` 过渡着色（保留现有 `TEXTURES` `Translation` 不变，使未重映射的 `204` 直接呈现高光环细节）。
- 同步 Qwant 复制武器的 v6c HUD 动画帧：将 `Bullet Seed` 的 `Select`/`Deselect` 状态帧切换为 `6H1E A`，将 `Rapid Spin` 的起手旋转动画更新为 `TOPH BBCCD 1` / `TOPH E 1` 帧序列，并将 `Flame Tackle`（`FTAT*`）对齐至 `SCLA*` 的尺寸与偏移。
- 击破 Zako Box 后现在会迸发出弹跳能量球，并在落地后化为敌人；能量球可从狭窄墙角或拥挤位置弹开（空间局促时必要时会改出体型较小的敌人），确保全部 5 名敌人稳定出现，不再在贴墙处或多箱子／敌人堆叠时漏刷。
- 将普通洛克人（`MegaManU`）的复制武器抽取与辅助道具抽取分离：现在 M2 仅重抽复制武器并保留当前已持有的辅助道具（移除 `Assists Per M2` / `rz_sv_mega_m2_item_count`）；Reload 则播放手抛动画将抽出的 v6c `+INVBAR` 辅助道具抛投至前方地面（通过 `Assists Per Reload` / `rz_sv_mega_reload_item_count` 配置），同时保留已持有的复制武器与辅助道具。所有未达携带上限的玩家（包括生还者、强化生还者、Boss 与恶魔眼）均可拾取，未被拾取的道具将在最后 3 秒闪烁并于 30 秒（`1050` tics）后消失。

## 4.0.0-beta.261113

- 修复 Mosquito Demoneye 变身后无法获得飞行能力的问题（通过 `uh_EyeFlightPit` 将 Demoneye 悬停监控与 Boss 监控分离），并确保悬停飞行与耐力状态在死亡、解除变身及复活时正确清理。
- 优化 v6c 下 Boss 终极技能与高频弹幕生成时的联机 UDP 流量峰值：在 `DTADDR` / `uh_corereplace` 中将 v6c `HF_PROJ` 生成钩子的 `Thing_ChangeTID` 调用替换为无 TID 的指针/投射物判定，将 `SuperMegaman`（无尽光束）、`ShinHellBot`（熔岩火球/火浪）及 `ColonelKachidonga`（蓄力枪/炮）大招的纯视觉/淡出特效改为客户端生成（`+CLIENTSIDEONLY`），并将 `VoidWalker` 的 `Razing Ray` 逐格服务端生成链重做为客户端光束配合单发高速射线弹。
- 普通洛克人（`MegaManU`）现在可通过 M2 和 Reload 抽取 MM8BDM v6c 精选 `+INVBAR` 辅助道具：M2 在抽取复制武器的同时附加抽取辅助道具（默认 1 个，通过 `rz_sv_mega_m2_item_count` / `Assists Per M2` 配置），Reload 在保留当前复制武器的前提下单独重抽辅助道具（默认 2 个，通过 `rz_sv_mega_reload_item_count` / `Assists Per Reload` 配置）；道具按机动/脱身（14 种）与战斗/召唤/防御（6 种）双桶水桶均衡分配、优先未持有项，设为 `0` 可关闭对应抽取或 Reload 动作。当 `rz_sv_mega_reload_item_count > 0` 时 `MegaManU_W` 会显示 Reload HUD 图标（设为 `0` 时隐藏），同时 7 个具伤害的 v6c 辅助弹丸（`BeatSupportProjectile`、`EddieBomberBomb` 直击与爆炸、`ReggaeCan`、`TrebleShot`、`TangoAttack`、`SuperArrow`、`WireAdaptorHook`）已按 Unholy 1000 HP 基准进行了 10 倍伤害缩放。

## 4.0.0-beta.261109

- 修复旁观时剩余敌我人数与跟随玩家提示重叠的问题。
- 可持续飞行的 Boss（紫/蓝/红 Destron、Higlur）以及 Mosquito Demoneye 现在会像 Misery 一样在危险坑上消耗悬浮耐力：悬停在坑上时耐力下降，耗尽后关闭飞行并掉落；离开坑后耐力恢复。不限制飞行高度。
- 全面重做与优化 Void Walker 二阶段（致敬《超级马力欧 RPG》及 Switch 重制版 Culex 3D）：二阶段本体切换为 3D 立体体素外观，招式播报与击杀提示更新为重制版译名（`Hot Shot`、`Fire Saber`、`Flare`、`Light Bubble`、`Static Electricity`），新增四色水晶被击破时的临终强化机制（`Nimble Force`、`Valor Force`、`Magic Force`、`Vigor Force`）与水晶受击音效，并全面重做及优化了二阶段各招式（`Blast`、`Boulder`、`Storm`、`Water Blast`、`Sand Storm`、`Crystal`、`Ice Rock`、`Solidify`、`Blizzard`、`Petal Blast` 与蘑菇形态、`Hot Shot`、`Fire Saber`、`Flame`、`Flame Wall`、`Flare`、`Flame Stone`、`Dark Star`、`Shredder`、`Meteor Blast`、`Final Claw`）的攻击机制、视觉特效与音效。

## 4.0.0-beta.261105

- 将 Mihato 图片及无限橡皮筋、足球、火箭接入道具轮；道具栏选中这些道具时，现在可以通过道具轮正常切换到其他道具。
- 底部 HUD 现在按 TLMS 风格显示敌我人数，例如“3 enemies 7 allies left”。Unholy 的队友不再被算作敌人；没有存活的队友时显示“allies dead”。死亡玩家、观战者和空位都不计入。
- 队友头顶现在显示 ALLY 图标，与 TLMS 一致。图标跟随头部移动，在死亡或阵营变化时消失，并遵循引擎的图标设置。
- 两处显示与队友栏使用同一套阵营判定。用户选项菜单的“Teammate Bar”页面新增“TLMS Counters”和“ALLY Icons”两项，且两者都不依赖队友栏开关。
- 支持 addon 将普通生还者加入每日职业友伤池；truepower / shitpower 等强化形态仍保持免伤。

- 普通版 Qwant、Nega Man、Decoy Bot 现在每天各抽取 6～10 把可友伤武器，其余普通生还者每天抽取 3 个可友伤机体。服主可以调整数量或分别关闭两类抽选，伤害遵循 `teamdamage`；原有队友无伤抓取、投掷和滑铲继续保持无伤。
- Unholy LMS 的友伤伤害现在遵循 Zandronum 的 `teamdamage` 倍率，包括每日友伤武器。设为 `0` 禁止友伤伤害、`0.5` 为半额、`1` 为正常伤害；引擎默认值为 `0`。每日友伤名单和队友无伤互动规则继续生效。
- 小地图 S／B／E 标识现在跟随玩家实际配色，可通过图标颜色辨认 Boss 配色。
- 玩家小地图标记改用 v6c 原版方向箭头，主体保留 Unholy 的 S／B／E 标识；移除可能遮挡主体图标的多点方向线，并遵循原版小地图显示选项。
- 修复 F-Beast 受到伤害时无法积攒怒气、导致 Primal Beast-Over 大招无法充能的问题。
- 杀人眼（Killer Box Demoneye）与金色杀人眼（Golden Killer Box Demoneye）在道具轮和背包中现在会正确显示专属红眼图标，不再回退显示为普通箱子眼图标。
- 修复迁移到 v6c 后地图胜利音乐抢占 Unholy 结算曲的问题，包括未设置时间限制的对局；后续切换地图音乐仍遵守存活人数和剩余结算时间规则
- 修复观战 Morshu（南蛮大布）时，大招结束后视角仍持续抽搐、原地旋转的问题。
- 修复 MLG 眼小游戏中通过几把头复活后变成普通眼的问题；全员恶魔眼小游戏复活后现在会保留该小游戏指定的眼种与专属效果。

## 4.0.0-beta.261104

- 修复骑乘 Oil Slider 时出现两个辅助 HUD 图标的问题，现在只显示一个剩余燃料指示。
- 尿瓶现在会对生还者队友造成半额伤害，并附加易伤效果；Boss 投出的尿瓶对生还者造成全额伤害。
- Boss 使用圣水时，现在也会获得与生还者相同的 6 秒加速，包括拾取后自动使用的圣水。
- Boss 使用 Mountain Dew 时，现在也会获得 6 秒反向加速，包括拾取后自动使用的 Mountain Dew。
- Deadly Firearms 的辅助 HUD 图标恢复为 v7a 的小机枪图标。
- Void Walker 首次受到致命伤害后进入二阶段，恢复四个元素球并解锁第五槽位的本体武器。
- Void Walker 风元素球（绿色）的 Lightning Orb 改为发射单发高速电球（使用 Spark Shock 动画），命中目标后在其身上生成跟随位移的电网囚笼（持续约 1.5 秒），电网随目标移动并周期性造成电击伤害。
- Void Walker 风元素球的 Light Beam 改为一个大型半透明泡泡向前漂浮一小段距离后爆裂。被爆裂波及的敌方生还者受到 30 点伤害并被封进泡泡中 2.5 秒：在泡泡破裂或到期之前无法移动、攻击或转动视角。
- 移除 Void Walker 风元素球主攻击与副攻击蓄力时的亮色电火花特效。该特效在蓄力期间每个 tic 都会闪烁，存在光敏性风险；蓄力阶段仍可通过武器帧和 HUD 蓄力图示辨别。
- Void Walker 风元素球的 Static E!（90 蓝量满蓄力）不再是向四周散射的火花弹幕，改为全屏静电放电：对 4096 码内所有敌方生还者造成 3 次、每次 18 点的伤害，且不进行视线判定，墙体和掩体无法阻挡。施放时 Boss 位置出现放电闪光，每个被命中的目标身上标记电火花。
- Void Walker 风元素球的 Electroshock（M1 蓄力）改为锁定 1024 码内最近且可见的敌方生还者：目标头顶首先降落火花进行短暂预警，随后降下一道天雷直击目标（70 伤害），并在其周围生成跟随位移的电球包裹目标约 1.1 秒，造成 4 次每次 15 伤害的脉冲冲击（总计 130 伤害）；若范围内无可见敌人，则降落在前方 400 码定点。
- 补齐 Void Walker 二阶段完整招式：主攻击不耗蓝，副攻击消耗 Boss 蓝量，Reload 消耗怒气：
  - 绿色：Lightning Orb／蓄力 Electroshock；副攻击按蓄力等级依次释放 Bolt／Light Beam／Static E!，消耗 30／60／90 蓝量；大招 Petal Blast 将命中的生还者变成蘑菇三秒。
  - 黄色：Blast／蓄力 Boulder；Storm／蓄力 Water Blast；大招 Sand Storm。
  - 蓝色：主攻击按蓄力等级依次释放 Crystal／Ice Rock／Solidify；副攻击 Diamond Saw；大招 Blizzard。
  - 红色：Drain／蓄力 Mega Drain；Flame／蓄力 Flame Wall；大招 Corona。Drain 和 Mega Drain 只造成伤害，不给 Boss 吸血。
  - 本体：Flame Stone／蓄力 Dark Star；Shredder／蓄力 Meteor Blast；大招 Final Claw，消耗全部 1000 怒气。元素球大招消耗 500 怒气。
- Diamond Saw 先向左右前方 45 度射出两片飞锯，再从 Boss 前方视野内随机选中的生还者两侧生成两片汇聚飞锯；没有可见目标时使用准星方向的定点。飞锯可穿墙移动，持续切割附近目标后消失。
- Sand Storm 附加持续五秒的 SMRPG 恐惧：造成伤害减半，受到伤害增加 50%。冰系攻击可减速目标，Solidify 会短暂冻结目标。
- Shredder 驱散临时护盾与战斗增益，不造成直接伤害，也不移除阵营保护。倒计时 Meteor 最多将玩家打到一血，不会致死；Meteor Blast 仍可击杀。
- 二阶段全部招式施放时都有技能名称报幕，五个武器槽位均可查看怒气条。
- 修复 Void Walker 手持第五槽位武器时缺少元素球血量监测的问题，二阶段也能正常查看。

## 4.0.0-beta.261031

- 加强 Keep on Fire 的沸水效果：烫伤覆盖同一水域内的所有玩家，不再受距离和墙体遮挡限制；热源与目标仍需身体至少一半浸水，伤害数值和队友半伤规则保持不变。
- 为 Void Walker 的 HUD 新增元素球实时血量百分比监控：以元素专属色彩紧凑呈现 4 颗球的剩余血量百分比矩阵，手持球增加高亮方括号，低血量（<=25%）红字警示，阵亡球置灰显示；UIX/v6c 轮盘副计量槽也会显示球的实时血量。
- Void Walker 的四个元素球现在可分别被摧毁，每球基础 4750 HP，人数增量为 385（与 Void Walker 本体基础血量及增量对齐），并按本轮 Boss 数分摊增量；血量在生成时确定，不随之后的人数变化调整。球被摧毁后，本次变身期间失去对应武器；四球全灭后保留基础攻击 Void Shot。球隐藏期间免伤，己方攻击不会伤害元素球。
- 修复 Void Walker 副攻击的招式报幕和提示音在联机时未向其他玩家及旁观者正常显示、播放的问题。
- 修复升级到 MM8BDM v6c 后 Decoy Bot、Nega Man 及相关 Shiny 职业的投射物专属配色失效的问题，关闭投射物团队着色时也能正常显示。

## 4.0.0-beta.261030

- 核心运行环境正式迁移至 MM8BDM v6c。重构底层 ClassBase 继承链以对接原生 ClassBase1，并补齐 Unholy 专属受击与死亡适配器，确保免伤与续命机制稳定。
- 恢复 v6c 原生武器判定与命中特性（包括 Skull Barrier 反击与 Roll Swing 扫击击退、Rock Kick 与 Roll Swing 命中音效、Rush Bike 命中减速等）。
- 洛克人（Mega Man）复制武器全面对齐 v6c 机制与基础数值。建立解耦分层架构：新建 CoreDamageReplace 承载原版 10 倍静态核心伤害放大（供地图机关与通用环境使用），并将复制武器转为纯 _U 独立链以稳定保留每日伤害随机倍率。
- Break Dash 在满蓄力冲刺命中玩家后保留蓄力等级，可直接衔接下一次冲刺。
- 恢复 LMS 模式下的局内奖牌奖励（依托 MM8BDM v6c 底层对高频 Accuracy/Precision 奖牌的自动拦截以及专属 8-bit 像素表现风格）。
- Unholy 的辅助计时条现在与 v6c 原生辅助条共用同一队列并使用小图标；多段跳等状态与 Deadly Firearms 等 Unholy 计时条不再相互覆盖。
- 修复空气男（CXAirMan）联机对局中释放大招或瞬移后能量条偶现未同步扣除的问题。

## 4.0.0-beta.261024

- 修复 Tidal Tito（海王）的主射击光束轨迹与被动波浪护盾爆炸会误伤 Boss 队友的问题，多 Boss 对局中 Boss 队友现在对其范围伤害正常免疫。
- 修复 Zangief 等抓取／投掷技能未造成伤害、却把队友扔入坑中后，死亡提示漏掉投掷者的问题；持续搬运期间保留归属，释放后沿用服务器原有的归属时限
- 修复联机旁观 Boss 时血条停留在初始血量、不随实际血量变化的问题，覆盖死亡后旁观及断线重连，关闭队友栏时也能正常更新
- 紫色、蓝色、红色 Destron 现在只有头顶的小三角会受到伤害。命中身体仍会显示命中特效，但不造成伤害，弹丸会直接穿过身体。命中头部的伤害仍保留原有伤害类型、护甲和击杀归属

## 4.0.0-beta.261023

- 新增服主可实时调整的 MegaMan 复制武器每日伤害与队伤随机参数：Unholy Server Options → Rules → MegaMan Weapons → Advanced Tuning 下的 14 个 server CVar（洗牌/计数盐、步长、RNG 与哈希常数）；日期种子不变，默认值保持现有每日结果，修改后立即生效，无需重启
- 新增独立的 NegaMan 复制武器每日耗蓝随机参数，可在 NegaMan Weapons → Advanced Tuning 下实时调整：`rz_sv_nega_ammo_salt`、`rz_sv_nega_rng_a`、`rz_sv_nega_rng_b`、`rz_sv_nega_hash_base`，默认值保持现有耗蓝
- 生还者重复使用 TruePower 时，增加 2000 血上限并回复 2000 血，回复不超过新的血上限；最大血量仍封顶 30000
- 修复 Strongman 倒计时强敌预告漏显示后不再恢复、倒计时中重新加入看不到预告的问题
- 修复启用服务器坑伤害设置后，未点燃的油池也会造成伤害的问题
- 恢复 Unholy Book 的 Razon3 效果：12.5% 概率在蓄力时触发全图吸，其余保持普通吸引范围
- 吃到几把头时现在会播放 MM8BDM 原版获得道具的音效
- 修复 Shiny 生还者头像未显示在 UIX 击杀栏中的问题
- 修复联机对局中剩余两人时 X-Ray 偶尔不显示目标名和距离的问题，包括中途加入地图后的漏显示
- 修复 Rogue 破盾后保险续命失效、下一次致命伤害直接死亡而没有救护车的问题
- 修复 Half Press Hardman 在场时可能崩溃的问题：能量条填满后补给逻辑可能卡住并耗尽内存
- 修复 Tropical MWS 的椰子弹贴天花板爆炸时可能卡死或崩溃的问题

## 4.0.0-beta.261022

- 生还者首次使用 True Power 后可以继续使用；后续每次只增加 2000 HP 上限，不回血、不重复变身或叠加强化效果，沿用 30000 HP 上限
- 恢复 Higlur（元首）使用 True Power 后变成 Ballade GB 的效果
- 恢复 Gem Banker 的头像变色；在 User Options → Round and Boss 新增本地“关闭／慢速／快速”选项，默认慢速，覆盖 HUD、Boss 信息、计分板和 UIX 头像，与原有武器彩虹选项分别控制
- 修复 Shiny Aero Unit 死亡后反复释放亡语的问题
- 修复 FFA 对手出现在原生及 UIX 队友栏中、泄露血量、护甲、武器和弹药信息的问题
- 修复旧状态更新可能使小地图阵营与可见范围退回旧值的问题，并防止复活后因残留死亡状态而看到对手位置
- 补回小红（Red Warrior）六个武器档位缺失的 Reload HUD 图标
- 修复 DecoyBot 联机出生或重生后偶尔空手、需要滚轮切换才能拿起已持有武器的问题
- 修复打拳勇者联机二段跳可能不耗蓝的问题
- 补回无限橡皮筋使用时缺失的音效
- 修复茎输人 Boss（Captain Blitzkrieg）与绿坦克（Iron Curtain）蓄力条停在单帧的问题
- 修复飞弹荡妇的箱子未显示在 UIX 道具轮盘中、无法通过轮盘选择使用的问题
- 恢复发育眼（Business Eye）在 Razon 3 时期的撒钱 M2：能量条满时消耗整条，撒出大量高面值硬币；能量条现在会自行回复，未满时无法使用 M2

## 4.0.0-beta.261019

- True Power 的物品栏图标现在会像 Unbound 一样循环变色
- 修复 Mortis 额外生命无法正常触发的问题，并重做续命效果：受到致命伤害时消耗一条命，身体消散并无敌等待 1 秒，随后在随机出生点回血重现；重现后获得约 0.5 秒保护，按下开火即结束。直接吃下 Dickhead 现在也获得这种额外生命，不再触发保险卡车
- 麦芽店汉堡吃下时，现在有几率播放“龙汉堡”语音
- 修复生还者在技能施放期间因变身（如变成恶魔眼）或切换形态打断动作后，持续无法移动、完全冻结或残留状态效果的问题：
  - **移动锁定与冻结**：修复 Miu（W1 M2）、Juggernaut（冲刺）、Archivist（蓄力）、DecoyBot（摔投）被打断后无法移动的问题，一并处理受影响的 Bot 动作及 Shiny 形态切换。
  - **复制武器卡住**：修复 Astro Crush、Lightning Bolt、Tengu Blade、Break Dash、Super Arm、Hard Knuckle、Charge Kick、Leaf Blade 和 Rapid Spin 在变身打断后人物被锁定的问题。
  - **滞空与状态残留**：修复变身打断技能后遗留悬浮、无重力、禁用空跳，以及 Lim（及 DecoyBot 复制体）普攻减速永久残留的问题（保留其他来源的正常限制）。
  - **特例说明**：Nega Super Arm 抱持与 MegaMan Time Stopper 的变身后行为暂时维持现有设计。

## 4.0.0-beta.261018

- 新增 Unholy 道具的小地图图标，覆盖 88 种道具及其拾取变体，包括箱子、帽子、食物和特殊拾取物；拾取后图标消失，掉落及中途加入时也能正常显示，玩家和服主均可关闭显示
- True Power 的小地图图标现在会像 Unbound 一样循环变色
- 移植 Razon 3 中伊甸（Eden）的 Damocles 持续伤害效果：剑在下落途中可造成伤害，落地后会一直插在地上，持续伤害碰到它的玩家
- 新增 Boss 胜率统计，便于平衡调试。所有玩家都可以在控制台用 `uh_bossstats` 查看整体及各 Boss 的胜负数据；服主可用 `uh_bossstats_reset` 单独清空统计，不影响 Boss 选人历史
- MM4DIV 的 Moby 现在会在短暂延迟后，从若干随机位置之一刷出一个伪装成道具的小火人（移植自 Unbound）
- 补回小火人（MiniVile）缺失的音效
- 修复倒计时强制结束（全屏秒杀，含许愿与 EXE 结局）后，胜负结算音乐在接近换图时被上一首战斗音乐顶掉、较长曲目被提前掐断的问题：延迟恢复的战斗音乐现在只在仍由它掌管播放时生效，回合结束后不再覆盖结算音乐
- 修复服务器只有一名玩家等待时，倒计时强制全屏秒杀后恢复的地图音乐约十秒后被切掉的问题：延迟恢复现在会像 Unbound 原版一样回到地图默认音乐，而不是静音

## 4.0.0-beta.261017

- 修复绿坦克和金硬人在联机中按住 M2 时蓝条不再回复的问题
- 普通 LMS 结算期间，后续减员至两人或一人时可切换地图 Boss 曲或胜利曲，且切换后的音乐不再被提前掐断。切换分别要求距离换图至少还有 3 秒或 2 秒，不延长结算；结算起初只有两人时跳过 Boss 曲，起初只有一人时仅播放 Unholy 结算曲
- 进一步修复红箱子和白箱子在 UIX Item Wheel 中的图标显示问题，解决此前修复后仍存在的颜色、尺寸及位置异常
- 修复残酷地狱机器人（Zankokuna Hellbot）的怒气大招在蓄力途中被打断后，场景光线停在黑暗状态无法恢复的问题
- 修复丰川祥子的终结技「Sora no Musica」在准备途中被取消（祥子阵亡、成员减少等）后场景光线同样停留在黑暗状态的问题

## 4.0.0-beta.261016

- Zero Boss 二阶段现在会随所选芯片切换为对应能量条配色，三阶段使用作弊版配色
- 更正 Zero Boss 二阶段音乐时序：隐身转阶段期间停乐，重新显形后再播放二阶段音乐
- 修复 Zero Boss 联机进入第二阶段后只有默认芯片可用的问题
- 恢复 Shadow Tricks 揭晓抽选规则，修复 AbePenny 等特殊 Boss 出场过于罕见的问题
- Slugger 的 M2 空投现在可以伤害生还者队友
- Clownpiece 最后一符现在进入阶段后立即发动月亮攻击，无需再按一次 M1
- 修复伊甸蓝苍蝇命中后的伤害未归属伊甸、导致非致死伤害可能未计入玩家伤害统计的问题
- 新增服主自动 Boss 数量设置，可在 **Boss Setup → Automatic Boss Count** 中按 Enter 直接输入允许 2／3／4／5 个 Boss 所需的最少人数，修改从下一次选 Boss 起持续生效；各档逐级解锁，设为 0 会停用本档及更高档
- 补齐稀有 LMS 事件「Invalid LMS Event」的奖励效果
- Void Walker 施放 M2 时现在会显示技能名横幅
- 修复狂战士下落砸击击杀时显示圣骑士击杀文本的问题
- 修复变成恶魔眼时会清掉开局 “Prepare yourselves!” 提示的问题，身份提示改到横幅下方
- 胜负结算现在会按已登记的曲长延后进入下一局，避免较长曲目被提前截断；短曲仍在播放一遍后停止，防止重复循环
- 修复乐高眼同时显示回合计时和自己的倒计时的问题，现在只保留乐高眼倒计时
- 修复库王特火焰轮蓄力条被能量条盖住的问题
- 修复战斧 Boss 蓄力条停在单帧的问题
- 修复伊甸属性数值被队友信息挡住的问题
- 更正无限火箭和无限橡皮筋的道具图标
- 无限橄榄球现在使用红色边框
- 修复被 Gutsman 类 Boss 压死时不显示屁股图的问题
- 树哥光环治疗量 20 → 30，shiny 形态 30 → 90
- 紫 hero 血量第一次降到一半时，会给一个 survivor box

## 4.0.0-beta.261015

- 修复较短的结算音乐（包括 NSF、MIDI 等格式）在结算等待期间重复循环的问题
- 修复 Top Fiend 放出的陀螺卡住后滞留并越积越多的问题
- Sutoka 满怒时现在自动打开 4 个潘多拉箱，直接获得随机道具
- 为普通 DecoyBot 加入 UIX 武器轮盘与武器栏支持
- 新增“非正规品（A Random Maverick）”死亡提示分组，收录社区语录与迷惑暴论，并在杂项分类中追加了名新语录

## 4.0.0-beta.261014

- 为 coop 杂兵加入 50 个 addon 扩展槽，可统一扩展伤害抗性和受击反应
- 为可破坏墙体、地雷等支持的可攻击物体加入 50 个 addon 扩展槽，可统一扩展伤害抗性和受击反应
- 修复结算等待期间 Battle Time 比胜负和连胜提示提前消失的问题
- 红箱子现在会在 UIX Item Wheel 中显示正确的道具图标
- 修复超级洛克人（SuperMegaman）的大招击杀玩家时没有冰冻死亡特效的问题
- 修复 DecoyBot 偶尔开局空手、需要滚轮切换才能拿起武器的问题
- 修复丰川祥子死亡后，已招募的 Ave Mujica 成员没有随之死亡的问题；现在祥子死亡会使仍存活的已招募成员一起死亡，并取消正在准备的终结技
- 为以撒（Eden）新增原版以撒风格的属性变动提示：当属性发生变化时（如开局生成随到被动、拾取被动道具、虚空吸取属性或使用 D8 重掷属性），数值旁会显示为期 2 秒的红绿变动提示（绿色 `+` 代表增益，红色 `-` 代表减益）
- 调整以撒在竖条血条模式下的属性面板位置至血量与能量条右侧
- 修复 SadFaceToadMan 普通雨攻击被转阶段打断后，二阶段持续无法移动的问题
- 修复最后一名生还者死亡、断线或角色消失时，`ub_LMS_EventTime` 陷入奖励发放重试死循环，触发 `Runaway script`／`Bad script definition` 报错并导致玩家断开连接的问题
- 修复原版 MM2 Telly 敌人在旋转时会显示异常错误帧的视觉问题

## 4.0.0-beta.261013

- 修复 Redead Guts、GutsBuddy 和 Russian Guts 联机跳跃后能量条仍显示满条的问题；Flash 状态和服务器控制的武器跳转入口扣除弹药后，现在同步实际余额，并一并处理其他受影响 Boss、普通／Shiny 生还者及复制武器的同类显示不同步，保留原有消耗量、充能时序和无限弹药规则
- 新增 NegaMan 每日复制武器耗蓝倍率上下限设置 `rz_sv_nega_ammo_mul_min` / `rz_sv_nega_ammo_mul_max`，可在 **Unholy Server Options → Rules → NegaMan Weapons** 中输入；默认保留 0～2 倍，支持小数、固定倍率与零耗蓝，修改即时生效并适用于已注册的 addon 武器；保留原有随机开关，关闭后恢复原始耗蓝。配置说明见 [NegaMan 每日耗蓝](docs/server-gameplay-cvars.md#negaman-daily-ammo-cost)。
- 修复以第一人称旁观 Plasma Spark 时严重闪屏的问题
- 修复以撒（Eden）的 Ipecac 泪弹在联机中不显示爆炸特效的问题
- 新增默认开启的结算友伤开关 `uh_sv_postroundfriendlyfire`，可在 Unholy Server Options → Game Rules → Friendly Fire After Round End 切换；统一覆盖结算等待、正式结束和原生 LMS 胜利序列中的生还者、Boss 与恶魔眼，包括 Bonus Event 的特殊友伤保护
- 开放结算友伤时不再给予结算用全员无敌，保留角色自身防御能力；撤销结算继续战斗或关闭开关时恢复已移除的友伤保护，死亡、复活、变身及离场时丢弃旧机体快照，避免错误恢复
- 修复 Zangief 抓取期间变身（如恶魔眼）后无法使用物品的问题，变身时解除抓取产生的道具限制，保留其他来源的限制
- 移植 Razon3 的 Zangief 蓄力副攻击吸人效果，普通版最大吸力 25、Shiny 版 50，范围 250，吸力随距离衰减；新增默认开启的服务器开关 `uh_sv_zangiefpull`，可在 Unholy Server Options → Game Rules → Zangief Charge Pull 切换，修改从下一次吸力脉冲立即生效；说明见 [Zangief 蓄力吸人](docs/class-mechanics.md#1-zangief-charge-pull-altfire2)

## 4.0.0-beta.261012

- 移植 Razon3 automap 玩家位置、朝向点阵和 5 秒死亡标记，复用客户端 marker 与现有阵营快照；普通回合存活时显示自己及队友，特殊事件只显示自己，死亡／旁观时显示所有存活玩家；支持单机及远程独立客户端（注：listen server 房主本地不显示）
- 为 SinfulBusterExpert 新增服主解锁设置 `uh_sv_sbe_unlockmode`：默认 `0` 使用 Unbound 规则，开局获得 W1～W7，剩余血量降至最大血量的 40% 时解锁 W8；设为 `1` 保留现有随掉血逐步解锁方式。可在 Unholy Server Options → Boss Setup → Weapon Unlocks 切换，每次变身时读取，中途修改从下一次变身生效；保留现有八个武器槽及两套解锁实现，说明见 [SinfulBusterExpert 解锁设置](docs/server-gameplay-cvars.md#3-sinfulbusterexpert-weapon-unlock-policy)
- 新增普通 Survivor 对 Boss／Demoneye 回合的可取消结算：结算等待期间敌对双方重新存活时，取消本次结果并继续战斗，恢复战斗音乐及剩余计时，明确提示结算已取消；原生 LMS 胜利序列、特殊事件及强制结束保持原流程
- 胜负及连胜次数在结算开始时立即显示，取消结算时回滚连胜并清除原提示；连胜奖励及其他结算奖励在最终确认后只发放一次
- 新增服主开关 `uh_sv_resumeonrevive`，默认开启；可在 Unholy Server Options → Game Rules → Resume Battle If Enemies Return 切换，关闭后恢复原有结束行为，结算等待期间修改从下一次胜负判定生效；说明见 [可取消的回合结算](docs/round-settlement.md)
- 修复 Dickhead 等 9 个主动道具因误归为被动而不显示在 UIX 道具轮盘的问题：
  - Super Mystic Tank、Unholy Insurance、Dickhead 改为恢复类
  - On Fire、Ztar、Demoneye.exe Wishing Star、Ass Counter Device 改为攻击类
  - Periwinkle Tank 改为武器增益类、Invincible Candy 改为避险类，两者显示在轮盘杂项区
- 修复 Lim（含 Shiny）在 M2 站立施放期间变成恶魔眼后无法移动的问题
- 优化对局剩余 1 分钟及强制结束提示的配色（由原本容易混淆的暗红字改为更醒目的黄/橙白配色），避免在暗色地图下难以看清或误认成 Boss 狂暴预警

## 4.0.0-beta.261011

- 简化流星洛克人（WarRockStelar）Boss 操作：M1 固定为手炮、M2 按住拉盾、Reload 按顺序使用战斗卡，长按可在当前卡片动作及冷却结束后连续出牌，松开停止后续出牌；默认滚轮上在槽满时抽取六张卡并替换剩余手牌，滚轮下开关 Lockon，无需额外绑键或切换战斗模式；两个滚轮入口自动返回主武器，并加入短冷却减少连续触发；操作说明见 [流星洛克人操作](docs/class-mechanics.md#2-star-force-mega-man-controls--battle-cards)
- 为流星洛克人加入 Lockon 状态 HUD 提示
- 将流星洛克人的 Ammo2 抽卡槽改为 2 代原版图块拼装的 Custom Gauge
- 修复流星洛克人六张卡片队列前移时读取第七个位置的问题，手牌用尽后正确清空并停止连续出牌，不自动抽取新手牌
- 修复 Dickhead 投掷物会被盾牌挡住的问题
- 修复 Boss FFA 中 Boss 受伤无法积攒怒气的问题

## 4.0.0-beta.261010

- 优化 Shin Negaman、Alpha 和 AlphaEX 在资源充足时持续按住 M1 无法使用 Reload、必须松开主攻的问题；恢复 Alpha／AlphaEX 原版三连斩起手、衔接和收尾及普通副攻击收招期间的升龙响应窗口
- 修复 MegaMan 的 Gyro Attack、Black Hole Bomb 和 Spread Drill 不会自动回蓝的问题
- 修复地图加载、Boss 转换及阶段头像查询时的 `strlen called with invalid string argument` 警告：队友栏在接收同步前初始化缓存，Decoy 武器清理跳过未赋值的记录，阶段头像查询先检查记录是否存在；同时覆盖必需修复包的 WEPHIDE 字符串检查，避免对数值 0 调用 `StrLen`，无需修改外部修复包
- 优化单 Boss 规则存储 `uh_sv_bossrules`：长配置自动使用多行 INI 格式保存，避免 256 字节单行截断并保留 256 条规则和 16384 字符容量，兼容此前保存的单行 INI 配置（已截断的历史数据需从完整备份恢复）；`uh_boss_export` 改为分段追加命令输出以兼容 4096 字节 `exec` 行限制，支持直接将全部导出内容复制到 `.cfg` 文件并由服主 `exec` 导入；配置说明见 [Boss Selection settings](docs/boss-selection-settings.md)
- 现在 Morshu 举炸弹、投掷及收招期间也可按 Reload 释放绳索，不中断当前武器动作
- 现在 TropicalMWS 滑板、射击及收招期间也可按 Reload 释放大招
- 修复自动随机触发 Boss Event 时误显示 `RCON set …` 的问题，仅在强制指定 Boss Combo 或设置事件计数器时显示该提示
- 移除 Clownpiece 转阶段完成后额外的 3 秒无敌，仅保留回血和切换武器期间的保护；下一阶段开始后可立即攻击，W2／W8 继续使用时符伤害取消与攻击缩短倒计时机制
- 为 Clownpiece 六阶段加入回合剩余时间适配：每段开始时按剩余阶段的基础时长分配计时预算，预留收尾和转阶段时间，阶段内倒计时保持固定；新增服主设置 `uh_sv_clownpiece_autotime`（默认开启）、`uh_sv_clownpiece_w2_time`／`uh_sv_clownpiece_w8_time`（默认各 30 秒，范围 1～300 秒），可在 Server Options → Boss Setup 调整；关闭适配或回合计时后使用基础时长
- 调整 Clownpiece 的 W2／W8 时符：Boss 不扣血，生还者攻击转化为倒计时缩短；累计相当于阶段最大血量的伤害可缩短进入该阶段时长的 50%，上限为 50%，小伤害累计有效，两张时符分别重置；HUD 显示累计缩短秒数，队友与环境伤害不计收益，保留期间无生还者死亡的符卡奖励条件
- 加强 Mosquito Demoneye：附着吸血的单次基础伤害与单次回血均由 25 提升至 40；附着期间新增 80% 减伤，到期或提前脱离时解除
- 修复 KickChamp Shiny 蓝条固定、不显示滑踢／俯冲耗能的问题
- 修复发布构建包遗漏 PingButton 兼容覆盖字节码导致普通 LMS 中只能看见自己标记的问题


## 4.0.0-beta.261009

- 新增 Boss 抽取服务器只读诊断命令 `uh_boss_check <actor>` 与 `uh_boss_pool [tier]`：支持查看特定 Boss 或各等级池（common/rare/special/ultra/ex 或 1～5，默认 all）的选择资格、人数门槛、历史次数、同回合计数、重复排除、最低次数候选、权重及空池回退状态；查询仅反映当前快照，不调用随机数、不消耗指定请求或修改历史；指定请求、胜者自选与 Boss Combo 可影响最终抽取结果；配置说明见 [Boss Selection settings](docs/boss-selection-settings.md)
- 新增按 Boss Actor 类名配置单 Boss 规则的服主命令与本地归档存储 `uh_sv_bossrules`（服主本地字符串，保留 16384 字符上限同时避免引擎网络广播 2048 字节限制导致客户端断开）：支持覆盖 `mode`（random/forced/disabled/inherit）、`weight`（1～1000000）、`minplayers` 与 `maxplayers`（0～64）；提供设置（`uh_boss_set`）、查看有效值与资格（`uh_boss_show`）、重置（`uh_boss_reset`）、列表（`uh_boss_list`）、导出（`uh_boss_export`）、重载（`uh_boss_reload`）、保存（`uh_boss_save` 提示 `writeini`）及加载提示（`uh_boss_load`）；Actor 键大小写不敏感，支持保存未加载 addon 的待用规则；覆盖值深度接入普通池与全池抽取，disabled 彻底排除指定与随机，无等级池的 Boss 覆盖 random 不会强行入池；已通过全量 ACS 编译与配置/抽选逻辑回归测试；配置说明见 [Boss Selection settings](docs/boss-selection-settings.md)
- 新增 Boss 抽取策略与概率控制服务器 CVAR：支持配置抽选模式 `uh_sv_bossselectmode`（0 最少出现优先且同次数按权重抽选／1 纯权重随机）、跨回合重复排除 `uh_sv_bossavoidrepeat` 与同回合多 Boss 重复排除 `uh_sv_bossavoidduplicates`；新增 `uh_sv_bossforcedplayerlimits`（控制普通指定、Strongman 与胜者选择是否执行人数限制）；支持配置普通槽位 Rare 保底门槛 `uh_sv_bossrarelimit`（0 暂停晋级并保留进度）与 Shadow 转化几率 `uh_sv_bossshadowchance`；支持配置全池抽取条件概率 `uh_sv_bossfullultrachance`、`uh_sv_bossfullspecialchance`、`uh_sv_bossfullexchance` 与 `uh_sv_bossfullrarechance`（按 Ultra→Special→EX→Rare 顺序逐级判定，均失败落入 Common）；候选池为空时自动放宽可选重复限制，合法回退仍无候选时安全结束回合；Fixed Combo 成员规则保持独立；已通过全量 ACS 编译与选择逻辑回归测试；配置说明见 [Boss Selection settings](docs/boss-selection-settings.md)
- 新增 Bonus Event 服务器只读诊断命令 `uh_event_check <stem>` 与 `uh_event_pool`：支持查看事件有效设置、出现历史、随机阻挡原因、强制资格及 EX 进度与暂停原因，支持查看当前人数下的合格池、抽选候选、数量与总权重；查询不调用抽选、不修改历史或 EX 进度、不消耗强制请求，目标变更未同步时分别展示存储进度与预测进度；未加载 addon、待验证 EX 覆盖与缺失启动脚本均提供明确提示，配置说明见 [Bonus Event settings](docs/bonus-event-settings.md)
- 新增 Bonus Event 抽取策略与人数门槛限制的服务器 CVAR 及查询命令：支持配置抽选模式 `uh_sv_bonusselectmode`（0 最少出现优先／1 纯权重随机）、上一场排除 `uh_sv_bonusavoidrepeat`、强制事件人数门槛限制 `uh_sv_bonusforcedplayerlimits` 与 EX 目标人数限制 `uh_sv_bonusexplayerlimits`（不满足时暂停升级并保留进度）；新增控制台查询命令 `uh_event_policy`，`uh_event_list` 与菜单配置输出一并展示当前策略；策略切换不清除历史与 EX 进度；配置说明见 [Bonus Event settings](docs/bonus-event-settings.md)
- 新增单事件 EX 升级次数（ex_count）与 EX 目标（ex_target）配置命令：支持分别覆盖升级阈值（0 暂停升级并保留进度）与升级目标事件；提供 EX 目标自指与循环引用校验，支持延迟验证未加载的 addon 目标；修改次数保留当前进度，有效目标变更时重置该基础事件的 EX 进度；支持在控制台查询有效设置、来源及当前 EX 进度，导出格式兼容旧版四字段配置；配置说明见 [Bonus Event settings](docs/bonus-event-settings.md)
- 新增按事件 stem 配置 Bonus Event 的服主命令与本地归档存储 `uh_sv_eventrules`（服主本地字符串，保留 16384 字符上限同时避免引擎网络广播 2048 字节限制导致客户端断开）：分别覆盖随机／仅指定／禁用模式、权重及人数上下限，提供有效值与来源查询、字段／事件重置、配置保存与加载（`uh_event_save` 队列完成后提示 `writeini` 写盘，`uh_event_load` 提示 `exec` 与重载）；长配置自动使用多行 INI 格式保存以避免 256 字节单行截断，并兼容旧版单行配置；`uh_event_export` 采用分段追加命令输出以兼容 4096 字节 `exec` 行限制；`uh_event_list` 采用逐行分帧输出防止 ACS 指令超限；本地服主菜单显示完整覆盖，远程客户端菜单显示同步策略并提示服主查询；覆盖跨地图保存并支持延迟注册的 addon，重置不清除历史次数，随机池为空时使用普通 Boss 回合；配置说明见 [Bonus Event settings](docs/bonus-event-settings.md)
- 新增 Bonus Event 全局人数门槛和 EX 升级次数设置，支持在 Server Options → Events 中直接输入并保存：默认 12 人／3 次，0 分别表示取消人数门槛／关闭 EX；每次抽选时读取最新值，关闭 EX 时暂停计数并保留进度，addon 保留自身注册规则；配置说明见 [Bonus Event settings](docs/bonus-event-settings.md)
- 重分 Bonus Event 随机池：Boss FFA、Football FFA 加入无人数门槛池，仅 Parade、Darkness、Brick、Mosquito 保留 12 人门槛；Satan Seal FFA 改为无人数门槛的 Boss FFA EX 版，Boss FFA 随机抽中三次后第四次升级，沿用低频优先选择及 EX 家族计数
- 修复变身恶魔眼后仍保留原角色多段跳和蹬墙跳的问题：开局 Bonus Event、钱袋及钱炸弹变身统一清除继承的跳跃次数、无限跳标记和旧跳跃高度，仅在首次初始化时清理，保留后续恶魔眼自身能力的发放
- 修复 Clownpiece 符卡名、倒计时和奖励状态在联机远端玩家及旁观者处不显示的问题：客户端绘制不再受 Boss 激活者限制，并防止旧阶段的清除、失败通知或计时脚本覆盖新阶段 HUD
- 调整 MegaMan Noise Crush 二阶段声波：碰到地板后立即检查回收，使近距离射地板也能回收充能并接三阶段
- 将 Oil Slider 油坑改为所有职业均可骑乘：自己和队友可直接上板，敌人碰到油坑后先结算伤害再上板；滑行独立于当前武器，重复踩油可补充时间，死亡或变身时解除滑行；将剩余滑行条移至 assist 显示
  - 滑行时按 M1 跳起下板的 v6b 行为，不耗弹；M2 可继续射油补充滑行时间

## 4.0.0-beta.261008

- 将以下敌人改为 coop 杂兵：
  - Biribaree
  - Blader
  - ScrewBomber
  - Metrenger
  - KillerBullet：先沿原朝向飞行，发现玩家后加速直线冲向目标；穿过玩家，撞墙或被击毁时爆炸
- 修复 Zangief（含 Shiny）死亡时出现两个尸体的问题
- 修复 DLC Centaurman 的 Option 在联机客户端提前消失、不可见及朝向不同步的问题；左右 Option 按玩家独立生成和补齐，多个 DLC Centaurman 不再互相占用名额；关闭 Option、减少数量或主人离场时正确回收，并修复两个 Option 同时清理时遗留一个的问题
- 修复 DLC Centaurman 的 Reload 不能造成隐身的问题
- 调整普通 Time Stopper 定身：目标再次受到护甲结算后的正伤害时提前解除，下一 tic 恢复移动；首次定身命中不触发解除，后续 Time Stopper 伤害不立即重新定身；全局时停分支保持原有规则
- 将 MegaMan Noise Crush 第三阶声波的单次爆炸基础伤害由 314 降为 50，与 Razon 3 一致；保留每日伤害倍率、现有爆炸频率和范围
- 修复 Sad Toadman 二阶段 MadFire、StormFlush 与 Toadgasso 大招期间无法转向的问题：改为只锁定移动（`uh_stopplayer`），恢复原版施放时可转向及 Toadgasso 冲刺方向随视角变化；施放期间禁用跳跃，与原版一致
- 修复联机时 Captain Blitzkrieg 大招能量条两端不同步的问题：在能量将满时按 R，服务器和客户端可能一边放了大、另一边没放，导致用完大后条仍显示已满，或条已清空但大没有放出；现在回能、扣能和是否放大都由服务器决定并同步给客户端（新增通用辅助 `classes/shared/server_power.acs`）
- 补全 ColdDragoon 黑漆效果的 `FISHBLACKPAINT_DYE = 19999` 全黑色表，并移除未使用的 ACS 配色常量 `POWERFLIGHT = 10680`
- `tools/compile-acs.sh` 现在会一并编译 `UHCOMBDB`，干净构建不再需要手动编译

## 4.0.0-beta.261007

- 为生还者失败画面补充对局用时，胜利与失败画面的用时统一四舍五入并显示小数点后两位（如 `Battle Time: 12.34s`），保留原有速杀奖励判定规则
- 新增 Keep on Fire（On Fire）入水烧开水效果：身体至少一半浸水后约半秒进入沸腾，普通水域共享温度并在热源离开后逐渐冷却，全局水域仅影响热源周围 128 单位且视线可达的水中玩家；每约半秒造成 `80 × 火焰层数` 的烫伤，队友伤害减半，多热源按队友伤害倍率取最强的一份并保留击杀归属；水中以烫伤替换原火焰范围伤害，保留自身烧血，加入气泡、水面蒸汽与声音
- 新增 trill-pingbutton-v5h 兼容覆盖：Unholy LMS 中所有玩家与旁观者均可看见各阵营的 ping，包含死亡标记和定位结果，支持死亡及第三人称视角，保留个人显示、静音和声音设置；定位目标接入 Unholy 队友关系，头像接入统一职业展示接口；需将 PingButton 加载在 Unholy 之前
- 将 TidalManiac（含 Shiny）的水雷 M1 合并到主武器的 Reload，保留原有耗能、动画和护盾分支；移除独立水雷武器及其初始装备、武器槽、变身发放和多武器注册，补充普通／Shiny 的 Reload 图标；Bot 改为直接发射水雷，特殊攻击使用地雷散射与 Torrent，不再切换武器
- 优化 TidalManiac 的武器 HUD 动画
- 补齐 Razon 3 的服主自定义阈值：连胜、连败、Hell Mark、Speciman 击杀、Gauntlet 宝藏兑换、Bad LMS 次数及 Bonus Event 回合间隔，支持在 Server Options → Game Rules → Round Thresholds 中直接输入 1～100 并保存配置；保留当前默认值，宝藏兑换只扣除设定数量并保留余数；配置说明见 [回合阈值](docs/server-gameplay-cvars.md#1-round-threshold-limits)
- 将 Bonus Event 随机选择接入与 Boss 相同的低频优先机制：优先抽取出现次数最少的合格事件，同次数时按原权重随机；保留人数限制、上一场排除、强制指定及 EX 升级规则，仅在事件实际启动时计数，EX 计入对应基础事件的次数，记录跨回合与地图保留
- 优化玩家旁观时按 Enter 打开的选人与加入界面：支持通过 TextField 手动输入职业名加入游戏
- 补齐 Unbound 遗漏的自定义文本颜色定义：在 `TEXTCOLO` 中恢复 `w Ice`、`x Fire`、`y Sapphire` 及 `z Teal`，使 `\c[Teal]` 与 `\c[Sapphire]` 在界面和提示中正常渲染
- 修复 Nega Super Arm（含 Shiny）投掷后抓取时限条仍闪烁的问题
- Bonus Event 胜者确认自选 Boss 后，若在开战分配前旁观或掉线，保留所选 Boss 并强制交给另一名随机的在场存活玩家；胜者在倒计时内重新加入也不会取回选择
- 按用途重新划分 Qwant 招式：2 远程、3 连射、4 近战、5 强力、6 范围／控制、7 防御／辅助；UIX weaponbar 与 wheel 同步使用实际槽位，保留元素属性、弹药和开局抽选规则
- 解除 Qwant 开局招式数量的四招上限，支持全部注册招式及 addon；招式重学改为替换当前招式并排除所有已持有招式，持有全部招式时不消耗重学资源；Pharaoh Roulette、UIX 武器条和轮盘改为读取完整持有列表，轮盘支持完整招式列表和可滚动分组
- 新增 Qwant／NegaMan 开局复制武器数量的服务器设置，支持在 Server Options → Rules 中直接输入：Qwant 默认 4 招；NegaMan 默认 3 把，达到或超过注册武器池总数时发放全部复制武器；保留基础武器，抽选不重复，并同步适配 Qwant 空招式槽的招式重学及 UIX 武器轮盘；配置说明见 [开局复制武器数量](docs/server-gameplay-cvars.md#2-opening-copy-weapon-counts-qwant--negaman)
- 修复 MegaMan 的 GyroAttack 旋转辅助弹、FireStorm 火圈、ChillSpike 初始弹／落地首击、OilSlider 燃烧油池、PharaohShot 头顶蓄力球和 TenguBlade 冲刺／斩击绕过每日随机友伤名单的问题，将各自的辅助伤害类型映射到对应复制武器
- 补齐关闭随机复制武器友伤时对 `GyroChopper` 和 `WheelCutterSaw` 的保护；保留 NapalmBomb 核爆原有的友伤行为

## 4.0.0-beta.261006

- 将以下敌人改为 coop 杂兵：
  - SpaceMetall
  - FireTelly
- 将 MegaMan 的 3、4 阶蓄力从多发改为单发；清理 MegaMan 四档洛克炮的重复射击分支和遗留 NoWeaponsBusterOnlyFinalFlag 标记，移除单发改动后失效的相对跳转
- 修复 BreakDash M2 和 CopyVision 洛克炮仍发射原版 10 点伤害子弹的问题，统一改用 100 点伤害的 MegaShotU；同时修复 BlackHole、TimeStopper、SkullBarrier 和 FlashStopper 的机器人洛克炮分支
- 新增 MegaMan 每次 M2 获取复制武器数量的服务器设置 `rz_sv_mega_m2_weapon_count`，支持直接输入正整数，默认由 6 把减少为 3 把；不足 6 把时随机选择不同槽，达到 6 把后尽量均分到六槽，余数随机分配，槽内武器不足时由其他槽补足，数量达到或超过武器池总数时发放全部武器；再次 M2 替换整套复制武器，保留基础 Buster，并补全 Pharaoh Roulette 对每槽多把武器的识别
- 移植 Razon 3 的挂机惩罚，支持着火、GUHU、Super GUHU、Money Bait、Money Bomb 及随机模式；新增服务器菜单设置 `rz_sv_noafk_item`／`rz_sv_noafk_delay`，默认关闭、延迟 60 秒，支持 30～300 秒
- 挂机检测计入按钮、视角和三个移动轴输入，原地转动视角搜敌不会被判为挂机；仅对正式回合中的存活真人玩家计时，死亡、复活及换机体后清零，惩罚前 10 秒警告
- 模组挂机惩罚与引擎 `sv_afk2spec` 同时开启时，每张地图提示服主一次；使用模组惩罚替代强制观战时需设置 `sv_afk2spec 0`，配置说明见 [挂机惩罚](docs/afk-penalties.md)
- 禁止 coop 杂兵因误伤而互相攻击，在共用 GenericRobot 基类中加入 NOINFIGHTING；保留攻击玩家及原有伤害
- 将 Razon 3 的 TopFiend 移植为 coop 杂兵，包含普通版及 3BC 弹跳陀螺变种，补齐攻击精灵与伤害归属，并恢复杂兵箱的 TopFiend 随机生成
- 为洛克人的复制武器增加皮肤豁免：NeedleMan 皮肤使用 Needle Cannon 不会被强制观战，DustMan 皮肤使用 Dust Crusher 不会变成 YustMan
- 修复 Slugger 变成 Boss 后仍保留手枪及武器箱枪械的问题，将这些武器接入共用变身清理注册表
- 更正 EyelentoMajor 的手榴弹投掷动画
- 加强 RedBaron 导弹爆炸：主爆炸伤害由 35～50 提升至 120～150，五次次级爆炸伤害由 35～50 提升至 80～120；两类爆炸半径由 50 扩大至 100，次级爆炸的随机生成距离由 0～32 扩大至 0～200
- Napalm Bomb 的核爆概率 1/32 -> 1/128
- 现在被冰墙类子弹杀死时会播放特殊音效
- 修复 GUHU、Super GUHU、Fortune Coin、OnFire 最终自燃和 Damocles 在被其他玩家攻击后致死时回退到通用 hazard 死亡提示的问题；为其他可自伤的道具、角色爆炸及其变体补充对应 HazardTag，提示保留最近攻击者的击杀归属，定义放在各自的 DECORATE 文件中；通用 Normal／Item 伤害继续使用默认提示
- 将 Dickhead 复活爆炸改为专用 `DickheadRevive` 伤害类型并添加对应 HazardTag；沿用原 Telefrag 保护倍率和死亡效果，保留 Eden Holy Mantle 对该伤害的排除规则
- 更正 SniperArmorShotU_Exile 的爆炸颜色
- 更正 TropicalMWS_W 的 Reload 图标

## 4.0.0-beta.261005

- 常规 LMS 中 Boss 胜利时，在设置 gameover 的同时立即移除 Boss 友伤保护，使存活 Boss 可在回合结束后互相伤害
- 调整 Atomic Fire 弹药条：WeaponCharge 30／40 档使用 Unbound 双色闪动，50 档使用 v7a 彩虹动画，横／竖 HUD 同步；拆分弹药特效与蓄力进度层，修复特效被覆盖的问题
- 将 MegaMan 的 Homing Sniper 随机池分类更新为 v6b 原版槽 4，Centaur Flash 更新为槽 7，同步更新 UIX 的 DTADD 武器注册，统一随机池、UIX 显示、数字键选择与滚轮切换的槽位；保留两把武器的每日随机固定 ID
- 修复 BlackHoleWepU 弹药条变灰期间仍自动回蓝的问题；灰条结束后恢复回蓝，期间不累计回蓝计时
- 参考 CBM Mega Man，使用蓄力值和客户端计时驱动 MegaManU_W 弹药条与 base 皮肤头像的蓄力闪烁，关闭 chargebar 设置时保留原有显示
- 修复 Commando Bomb 的 M2 导弹仍使用 v6b 原版 20 点直击伤害的问题，将直击基准伤害修正为 200 并接入每日伤害倍率
- 为 Slugger Flame Shot 的子火焰补充油池点燃，并使用 SluggerFire 伤害类型触发火焰死亡效果
- 削弱 Slugger Flame Shot：每个火焰由三次伤害改为一次，伤害从 15～35 降至 15～25
- Slugger 空投落地后直接显示抽中的武器字母图标，拾取时发放对应武器；抽取时机从拾取改为落地
- 将 Typhoon Bonus 移入与普通 FFA 相同的无额外人数门槛随机池；其余高人数 Bonus 使用 Unbound v7b 的 12 人门槛
- 修复 Typhoon Bonus 启动时误将事件编号 16 作为 Demoneye 机体编号、导致转换失效的问题，改为机体编号 13，并为全员 Demoneye 事件加入启动参数校验
- 修复 C-Section 的 M1 武器 HUD 在联机中等待服务器跳转后才开始播放的问题，为其提供可本地预测的直接开火入口，保留 Bob’s Rotten Head 投掷分支和原有动画、射击时序
- 补齐 Razon 3 Eden 已启用道具池中的 Holy Mantle、Soy Milk、The Bible、Guppy’s Head 和 Free Lemonade，接入共享道具注册表、HUD 图标及主动道具充能；Shiny Eden 的天使道具改为从注册池抽取 Holy Mantle／Godhead
- 修复 Eden 达摩克利斯之剑在远程客户端因库存跳转不执行而提前删除、导致头顶剑及线条特效无法持续显示的问题
- 清理 Unbound／CBM 遗留且未使用的 `CopyNerfGiver_P`、`WeaknessBase_P`、`BasicPain_SlamHit` actor 和 DecoyBot 的旧 `P_CheckOld` 状态，移除对四个缺失 ACS 脚本的调用
- 修复 Sutoka 鞭子命中时调用已改名的 `uc_istracerenemy` 导致 Unknown Script 报错、无法进入偷取判定的问题；排查其他 actor 并修复雷电爪挂点的缺失脚本调用，补回 Wonder Stone 的出现提示及联机客户端广播；Eyelento Major 的抓取改为直接调用当前 tracer 检查，避免旧接口告警
- 将 Bonus Stage 音乐接入与 Boss 音乐共用的加权曲池，通过 `AddBonusEventMusic`／`AddBonusEventMusicByStem` 注册曲目；MLG、Sumo、Kamikaze 和 Business eyes 在原曲与 Unbound 旧版曲目间等概率随机播放，音频由独立音乐包提供
- 修复 Boss Combo 静态基线检查遗漏已有音乐及曲名调整导致的误报，保留冻结基线并逐字段列出预期差异
- 为 CrowNest 的四种鸟炮台启用重力，使其生成后自然落地
- 修复 GBeast 的 EraseCross 在联机客户端错误进入 Claws 动画、导致 HUD 抖动的问题
- 将 Slugger 武器箱改为动态注册数据库，统一管理武器、抽取权重、语音和图标，并由共用逻辑清理旧武器、发放及切枪；保留原有抽取比例
- 还原并优化 Slugger（含 Shiny）的 DrawBar 与武器弹药显示
- 重做 Slugger 的副攻击（M2）：从手动投掷木箱改为定点呼叫空投，一段时间后空投箱从天而降砸向地面，落地引发爆炸范围伤害并生成武器箱补给
- 将 Slugger Shotgun 的武器 HUD 替换为 Razon 3 的素材与开火／换弹动画
- 为 Slugger 的手枪、重机枪、火箭筒和霰弹枪加入自动近战：首次按下 M1 时，瞄准线前方 48 单位内有敌人则使用不耗弹的刺刀
- 为 Slugger Rocket Launcher 加入轻微跟踪
- 移植 Razon 3 的 Slugger Flame Shot、Enemy Chaser、Drop Shot 和 Two Machine Guns，接入武器箱、弹药 HUD、武器语音及共用刺刀动作；保留原版弹药量、伤害和抽取比例，Enemy Chaser 使用强跟踪并按 Unholy 阵营规则重新搜敌
- 修复 BirdNest（Crow Nest）速射弹／散射弹命中时缺少伤害归属 actor，导致 `core_damageactor` 报错且归属伤害未生效的问题
- 修复 Floovy 大招保命触发后，开火打断受伤状态可能残留永久无敌的问题
- 修复 Floovy 普通 M1 命中敌人后，受伤状态提前发放脱体保护导致弹丸跳过摄像机生成、无法切换到脱体视角的问题
- 调整 Floovy 大招自身保命触发后的回血：立即回满当前最大 HP，不再按被标记敌人的剩余 HP 回血；包括 Pit 等环境伤害触发时，反杀目标仍为被标记敌人，并保留其无敌、护盾及额外生命等保命效果

## 4.0.0-beta.261004.hotfix1

- 修复 GBeast／FBeast 死亡爆炸动画中的 0 tic 循环导致联机客户端直接退出的问题，并修正两者共用的死亡闪白色表编号
- 修复 GBeast 在 Beast Out 状态下再次按 M2 取消 ChargeCross 冲刺后残留无敌的问题
- 修复 KFCDragon756 进入二阶段后颜色被恢复为一阶段的问题，将二阶段色表保存为持久武器颜色，并在再次进入 Ready 时恢复二阶段颜色

## 4.0.0-beta.261004

- 修复 Rogue 的 M1 三段拳击被 Survivor 保护归零的问题
- 将 Rogue 的三段拳击判定从 Radius 5／Height 5 扩大至 Radius 24／Height 32，提高连击命中容错
- 将 Rogue 连击踢击的范围从 80 扩大至 160，保留原有伤害及 80 的全伤害范围
- 为 CXAirMan 增加 M2 隐身叠加期间的持续吹风：第 1～5 层持续吹飞前方 512 距离、90° 扇形内的敌人，不穿墙、不影响队友、不造成伤害；第 6 层完全隐身或解除隐身时停止
- 修复 CXAirMan 的 Reload 在传送目标位于墙角时可能传送到地图外的问题
- 修复 CXAirMan 在第 6 次 M2 完全隐身后使用 Reload 会重复叠加隐身属性、导致永久隐身的问题
- 调整 CXAirMan 的 Reload 音效：起手和传送后现形各播放一次 `weapon/airshooter`，消除起手特效造成的重复叠音
- 调整 CXAirMan 的现形时序：`CXAirManTeleportFX` 最后一帧播放结束时才解除隐身或恢复 Alpha，避免旧特效误清除重新开启的隐身状态
- 为 CXAirMan 增加与 Misery 相同的常驻浮空能力
- CXAirMan 的 M1 子弹现在可以被打掉
- 将 Misery 与 CXAirMan 的浮空逻辑封装为共用控制器，统一高度限制、体力消耗及飞行状态管理，保留各自库存标记、HUD 和死亡／解除变身时的清理，原有数值不变
- 为 Nega Super Arm（含 Shiny）增加 5 秒抓取时限，到时自动投掷
- 为 RNC Clashman 的 Reload 隐身增加 5 秒时限，到时自动解除并进入原有冷却
- 修复超过 32 人时队友信息同步可能触发 ACS 执行超限并导致服务器报错的问题
- 修复 MosquitoEye 将持有 Survivor 保护的敌人误判为队友，导致无法抓住并吸血的问题
- 移除 Survivor 保护中的 EdenBomb 免伤，使 Eden 炸弹（含 Troll Bomb／Mega Troll Bomb）可伤害自己、队友及敌人
- 将 TimeStopperUFlag 上限从 560 调整为 2240，保持每 tic 恢复 1 点，使充满时间恢复为 Unbound 原版的 64 秒
- 修复 FFA 小游戏将敌人误判为队友，导致 Zangief 抓取／摔投不造成伤害、KickChamp 滑踢给予敌人免伤的问题（含 Shiny）
- 将 KamikazeEye 长按 M1 爆炸接入 v7a 版爆炸后回血：每 2 tic 恢复 2 点生命，总计 250 点
- 修复 GhostEye 事件隐身与 M2 隐身叠加时，事件隐身到期会提前解除仍有弹药的 M2 隐身的问题
- 调整 Spark Shock 等带冷却的复制武器：冷却期间暂停自动回蓝，冷却结束后恢复，期间不累计回蓝计时
- 移植 Razon 3 的 Death Shitting 机制到 Bonus Stage
- 新增 Bonus Stage Death Shitting 服务器开关（`uh_sv_bonusdeathshitting`），默认开启，可在 Server Options → Events 中调整，修改立即影响后续死亡；普通 Boss 回合不触发
- 移植 Razon 3 的 Bonus Event 胜者自选 Boss 机制：下一局倒计时提供 3 个普通 Boss 和 1 个稀有 Boss，通过左右移动／主攻击／副攻击选择；确认后进入单 Boss 回合，胜者优先成为所选 Boss
- 重做 MegaMan 每日复制武器随机：服主可分别设置普通武器、小神装和大神装的倍率区间，小／大神装独立开关，并可设置两档神装及友伤武器每日随机数量的 min／max；两档神装不重复，友伤名单独立抽选，同一天相同配置下结果固定，配置修改即时生效
- 移除 MegaMan 原先 40–60 倍及 80–120 倍超稀有神装档；默认普通倍率为 0.75–1.25，小神装每天 2–4 把、2–3 倍，大神装每天 0–1 把、4–6 倍，友伤武器每天 6–10 把（数量指整个官方武器池，不保证单个玩家获得）
- 新增 MegaMan Daily Weapons 服务器设置菜单，数值支持直接输入；关闭每日伤害随机时相关设置置灰，友伤数量由独立友伤开关控制；配置说明见 [MegaMan 每日武器](docs/megaman-daily-weapons.md)
- 更新 Napalm Bomb 的核爆特效

## 4.0.0-beta.261003

- 补全 Neru 的弹匣、技能及怒气进度条和 Rage／Wrath 层数显示
- 修复 Neru 子弹调用缺失的 `neru_countinv_acs` 导致报错刷屏、无法读取射手 Rage／Wrath 层数的问题，保留原有伤害数值
- 修复 Zangief Shiny 空摔后半段将方向值误作被抓玩家 ID 的迁移错误
- 修复 Zangief 抓住队友后再次 M1 只放下、不扔出的问题；普通版和 Shiny 版均补上与敌人相同的水平推力，保留队友免伤
- 修复 Shiny／True Power 攻击链误用普通版定义的问题，恢复已有强化数值：
  - Kate 刺击
  - RageUnit 高怒气爆发
  - HandyMan 下落攻击
  - Trickster 分裂弹
  - Igniter 碎片及死亡攻击
  - GloryGuster 漩涡及死亡旋风
  - Tristana 爆炸装药
  - HeavyBomber 子弹
  - TidalManiac 波浪及死亡水柱
  - PartyBomber 冲撞及死亡爆炸
  - Quickster 死亡弹
  - DecoyBot 摔投及死亡攻击
  - GreenElf／KickChamp／SumoWrestler 的 Bot 攻击
- 修复 Electrician Shiny 残留弹继承普通爆炸链时伤害未强化的问题，在最终爆炸 actor 按射手机体判定，普通版保持 100，Shiny 为 150（含 DecoyBot Shiny 复制武器）
- 修复 Kate／TidalManiac Shiny 的 Bot 选择普通武器、YellowWizard Shiny 的 Bot 尝试切换不存在的备用武器，以及 Nega Shiny SearchSnake 跳跃后回到普通子弹链的问题
- 修复普通 Juggernaut 冲刺误用 Shiny 版爆炸的问题：普通版恢复 200 基础伤害，Shiny 版保留 300
- 移植 HarpStrumm 幸运值系统；幸运值改用玩家类专属变量，预防共享变量冲突问题
- 将 Razon 3 的特有道具接入对应箱子池中
- 将 1UP LMS 事件改为发放一个 Dickhead
- 将 LMS 惩罚的提示、图标和效果迁移到动态数据库，统一由 `DefineLMSEvent` 定义普通／稀有／惩罚信息，并按事件编号整理奖励与惩罚注册；新增 addon 接口与示例，用法见 [LMS Event API](docs/lms-event-api.md)
- 将 Deadly Firearms 的 assist 图标替换为 v7a 版本
- 修复 Cobe 变身后未装配武器、无法攻击的问题
- 调整 Cobe 武器条：使用 M1 掷出斧头后才填满，斧头返回或收回后清空，与 Unbound 原版一致
- 优化 Cobe 的武器条特效
- Cobe 攻击和嘲讽语音现在会随机播放四种语言的 dadadadada
- 修复在线 Boss 对决的名称与 VS 图标显示
- 修复 Clownpiece 符卡名称、奖励状态及倒计时在联机客户端不显示的问题，并修正阶段切换后的计时器重启和中途加入同步
- 补全以下机体的 Reload 图标定义
  - BlackDevilEye
  - ThomasTheTrain
  - Magnetismo
  - Elitist Sue
  - MakeAGoodZero 二阶段武器
  - TorontoCalifornia
- 修复 LMS 惩罚自动触发 Super GUHU 后，因玩家未持有普通道具而在倒计时结束时计算出零爆炸伤害的问题；自动触发至少按一份道具计算，保留正常道具的叠加伤害倍率
- 移除 X-Ray 剩两人时的 30 秒限制
- 移除 Clownpiece 的后面两个非符阶段
- 修复 BlueElephant 击杀没有跳脸的问题，补全相关音效
- 将 Nega 其余复制武器共用的 Mega 伤害类型改为专用类型（含 Shiny、Search Snake 和 Chill Shot 的继承类型），补齐队友保护及受伤／死亡映射，移除每日随机友伤
- 弹簧眼的存活时间 61 -> 600
- Misery 的移动速度 1.2 -> 1.0

## 4.0.0-beta.261002

- 优化 RedeadGuts_W_Pissed（复活暴怒阶段）的奔跑与爬墙 HUD 动画表现，按住 M1 时交替展示攀爬抓扒动作
- 修复 PlasmaSpark 满能量护盾在远端客户端提前消失的问题
- 修复 Scrotoman 开大下车后无敌的问题
- 修复 Scrotoman 开大没有切换开车贴图的问题
- 补全 Scrotoman 的开大音效
- 优化 Scrotoman M2：现在可以举盾冲刺，并优化 Sprite 和武器 HUD 动画
- 为 Nega Napalm Bomb、Needle Cannon 和 Ice Wave（含 Shiny）使用独立伤害类型，移除每日随机友伤
- 补全 Pharaohman4MI 的 Unknown 诅咒
- 修复 NegaMan_W 和 Shiny NegaMan 在横屏模式下 M2 蓝条缺失的问题
- 调整 Shiny NegaMan 的骷髅盾：未蓄力／中蓄力激活后再次按 M1 可立即中断；满蓄力释放期间不再允许 M1 中断，完整释放后切换至下一武器
- 修复两个 Astromancer 的 M1 护盾缺失持续接触伤害的问题
- 修复 Handyman（含 Shiny）M2 后下落时无法按 M1 向上推进的问题
- 补全 Shiny NegaMan 蓄力切换的所有武器 Tag 定义
- 优化 X-Ray 视觉体验：视线无遮挡且敌人完全可见时自动隐藏提示，避免遮挡准星与目标；透视信息改为基于敌方头顶 3D 坐标定位并启用半透明渲染，解决近距离直视遮挡模型容易马枪的问题
- 补全 Berserker 的死亡和受伤音效，以及 WarRockStelar 和 MeguhMang 的死亡音效
- 恢复 TimemanC 和 KFCDragon756 转阶段时的头像切换，统一更新 Boss 血条框、UIX 队友栏、计分板及横／竖 HUD 的 ScoreIcon；支持联机阶段同步、中途加入及死亡头像保留
- 新增阶段头像注册接口 `DefineTeamPhasePresentation`，供其他 Boss／addon 扩展；用法见 [Boss 阶段头像](docs/boss-phase-portraits.md)
- 更新 Misery 的皮肤（by Soundwave）
- 更新 Misery 的武器 HUD，优化攻击动画

## 4.0.0-beta.261001

- 修复 Redead Gutsman 二阶段未自动扣血的问题
- 将 Boss Combo 的阵容、人数限制、权重及音乐配置迁移到运行时注册表，新增 addon 注册与查询 API，支持固定阵容和候选池；用法见 [Boss Combo API](docs/boss-combo-api.md)
- 修复 Three Destrons 播放错误音乐的问题，改为沿用 Destron 的登场音乐
- 将 Final Speciman 和 Speciman DX 加入 Speciman Rush 候选池，从八种成员中选出五个 Boss
- 调整 Shadow Tricks Duel：假身份首次变身后即可移动、攻击，并显示 Boss VS 名称、头像和血量；真实身份沿用普通 Shadow 的稀有度权重及历史出场次数抽选，保留双方目标不同的限制
- Shadow 假 Boss 在揭露身份前死亡时取消换身，remorph 前再次检查存活状态，避免重新生成已死亡的 Boss
- 将 Misery 的多段空中跳跃改为常驻悬浮：离地达到 160 时关闭飞行，降至 152 后恢复；危险坑上按 CBM Alien 规则消耗悬浮耐力，耗尽后下落，离开危险坑后恢复
- KickChamp 的 Ammo 上限 200 -> 300
- 修复 Destron 击杀玩家时死亡音效缺失的问题
- 新增 Destron 的受伤音效
- 修复 BlackDevileye 的弹体异常的问题
- 补齐 classbase 缺失的冰系／火系伤害死亡映射，触发对应冰冻／燃烧死亡效果；保留已有特殊死亡定义，MakeAGoodZero 暂不调整；共用伤害类型的其他攻击也使用对应效果
- 补齐冰／火攻击的场景交互
- 恢复 Unbound 的 Boss／恶魔眼 True Power 效果：有怒气条时只补满怒气；无怒气条时增加最大血量并回血 2000，可重复使用
- 修复 Eden 在线游戏中道具图标不显示的问题
- 补充 Eden 泪弹的 +FORCEXYBILLBOARD 属性
- 移除 ShinNegaman 的 Reload 的调试功能
- 优化 ShinNegaman 的攻击 HUD 动画与音效表现
- 优化 ShinNegaman 的 Obituary 文案
- 为 ShinNegaman 的 Nega Astro Wave 与 Nega Flame Sword 补充 SpreadRune 兼容
- 恢复 Miu W1 M2（含 Shiny）的 Unbound 连续冲刺：停顿期间可再次按 M2 转向冲刺，普通状态满能量可连续三次；修复连续激活造成属性层数累积，并补齐无重力及切武器／死亡／Shiny 变身清理
- 优化 Miu 的部分 HUD
- Nega Super Arm（含 Shiny）现在可以抓取队友
- 修复变成 MosquitoDemoneye 瞬间执行特定操作会使游戏崩溃的问题
- 修复 DecoyBot 的警告刷屏
- 修复 Dawnbreaker 普通弹绕过友伤随机池、关闭随机友伤后仍能伤害队友的问题；普通弹与蓄力攻击统一按当日随机池判定友伤
- 补齐 Dawnbreaker 的 BlastRuneB／D／M 直接命中伤害，统一与 BlastRuneA 使用基础伤害 50 及每日伤害倍率

## 4.0.0-beta.260930

- 修复 Misery reload 后未满蓝期间客户端可连续 M2 的问题
- 修复 Misery 的 reload 联机时只出现传送特效的问题
- 修复准备阶段显示 “A powerful foe approaches!” 提示时未同步播放音效的问题
- 修复仅剩两名玩家时及 Lin 半血触发的 X-ray 在线游戏中不显示的问题
- 按 Unbound 原版逻辑修复 Balrog 抓人后的速度恢复：抓取成功时解除冲刺减速，投掷与摔地共用清理流程，避免摔人后残留速度效果导致持续减速
- 恢复 Balrog M2 摔地对幸存者的 root 效果（80 tic）：修复共用定身 watcher 误要求受击者为变身 Boss 而立即退出的问题，保留死亡、掉线及 Boss 解除变身时的清理
- 统一玩家指针有效性检查：`uh_PointerExists` 支持普通玩家／真实变身两种检查模式，保留旧接口兼容；Boss 效果解除变身后仍按原检查要求停止
- 修复 Trickster（含 Shiny）M2 隐身时第一人称武器未渐隐的问题；共用渐变使用独立 AlphaPower，并补全重叠取消、切武器、死亡及变身／解除变身时的清理，避免透明效果残留或影响其他技能；TricksterGiovanni 同步接入
- 修复 CaptainAssShiny、HandyManShiny、SmokeBanditShiny、TidalManiacShiny 死亡时跳转到旧状态标签，导致 `left without a state` 报错的问题
- 补齐 Shiny 机体缺少的 NOMORPHLIMITATIONS，统一变身后的移动、受伤音效及头像行为
- 修复 HomingSeeker 等机体使用 TruePower 后 HUD 仍显示普通头像的问题；Shiny 静态头像改由 presentation 绘制，保留磁极头像叠层
- 补全 Shiny 形态的头像登记，修复变身后计分板仍显示原头像及 UIX 队友栏头像为空的问题；保留 MegaManShiny 的皮肤回退和 EdenShiny 的继承头像
- 补全 PlainDevilDemoneye、RichDevilDemoneye、ProtoManBadGuy、WeakHorse 的队友栏／计分板头像登记
- 补全 TyphoonDemoneye、BrickDemoneye、MosquitoDemoneye 的 HUD 头像（ScoreIcon）
- 修复 Boss／LMS 音乐被客户端监听器重复请求播放、未加载音乐包时同一曲目提示两次 `Music "xxx" not found` 的问题；保留音乐模式切换及中途加入时的地图音乐覆盖
- 补全 Berserker、SoccerRock、Floovy、SakikoTogawa、MakeAGoodZero、BlueElephant 的 HUD 头像（ScoreIcon）
- 修复横版、竖版 HUD 在 Boss／恶魔眼及使用独立头像的幸存者头像背后仍绘制 Maestro 的问题；保留 MegaMan 的默认头像与皮肤回退
- 修复 DecoyBot（含 Shiny）在线游戏中攻击 HUD 卡在待机帧、无法播放攻击动画的问题
- 优化 DecoyBot 复制 CloseCombatUnit 的攻击动画
- 补全 ShinNegaman 的 ReloadIcon
- 优化 ShinNegaman 的 CopyAttack1（Nega Rolling Cutter）武器与弹道表现
- 修复 MeisterWahwee 一阶段 M2 跳转到不存在的状态而报错的问题
- 修复 Sampi 无法使用 Reload 技能的问题
- 更新 Sampi 的 Reload 图标
- 移植 Berserker 的 Diehard 技能，并改为血量降至 35% 及以下时自动触发持续回血（单条生命周期限触发一次）
- 调整 GBeast 的蓝耗：Heat、Elec 每次消耗整条蓝（100），Slash（W4）每次消耗半条蓝（50）
- GBeast、FBeast 的武器切换音统一改为 MMBN 光标音效
- GBeast 的 Erase 改为每次 M2 发射一颗、每颗消耗 10 蓝，按住 M2 可按原射速连射；暴怒阶段连续发射满 10 颗后追加结尾光束，松开 M2 或切换武器重置计数
- GBeast 的 Heat、Elec 在蓝未满时屏蔽 M2，修复按住 M2 导致无法回蓝的问题
- FBeast 的 Aqua 激活后松开再按 M2 可提前取消
- 调整 FBeast 的蓝耗：Tomahawk、Ground 每次消耗半条蓝（50），Tengu、Dust 每次消耗整条蓝（100）；蓝不足时屏蔽对应 M2，避免按住导致无法回蓝
- 补全 FBeast 的二段跳振翅音效，统一通过现有 `*airjump` 机制播放
- 重构 `core_weaponcolor`，分离声音播放与染色处理；`core_chargecolor` 直接复用染色函数

## 4.0.0-beta.260929

- 修复在线游戏中部分 Boss 的 Ready 重入问题
- 移除 TimeStopper 的调试用效果
- 修复 DecoyBot 变成恶魔眼武器不收回的问题
- 取消通用受伤状态的默认减速
- 恢复幸存者开局及重生时的 Unholy 道具友伤保护（ProtectUnholyItem），修复队友道具造成全额友伤的问题
- 调整文本版（非 UIX）队友信息的绘制层级，使其被 SBARINFO 状态栏覆盖
- 恢复 NegaBlackHoleBomb 各子弹变体的配色
- 更正台风眼的配色
- 修复砖块眼的配色对应关系
- 更正台风眼和蚊子眼的武器名
- Zangief（含 Shiny）现在可以抱摔队友；抱摔队友保留动作、位移和特效，不造成抓取或落地伤害，也不会移除队友的保护效果
- 恢复 KickChamp（含 Shiny）地面滑铲的击飞效果；踢中队友只击飞、不造成伤害
- 优化 LMS 事件 12（ChanceBox）的横幅文本
- Skullman4MI 普通及暴怒形态在 M2 持盾期间按 M1 丢盾时统一消耗 100 ammo；暴怒形态也需满弹药才能发动 M2，限制连续丢盾
- 修复并校对部分组合 Boss 及特殊对决事件的 BGM 与曲目元数据
- 血量更改：
  - BalladeGB 3000+400n -> 10+1n
  - Sampi 4000+350n -> 30000
  - Pharaohman4MI 2500+245n -> 3500+295n
  - TimemanC 2539+500n -> 4010+724n

## 4.0.0-beta.260928.hotfix1

- 修复 `Out of bounds memory access in ACS VM` 报错问题

## 4.0.0-beta.260928

- initial release
