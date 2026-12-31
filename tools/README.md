# Project Tools

Stable, repeatable project automation lives here. One-off experiments belong in `/tmp`; promote a script only after a second use and a clear interface.

## Unified gate & mutation tests

[`tools/gate.py`](gate.py) is the single deterministic verification entry point across harnesses:

```bash
python3 tools/gate.py --fast        # repo-static checks (~25s, no engine/WADs)
python3 tools/gate.py --smoke       # + env, ACS compile, PK3 validation, MCP dry-run
python3 tools/gate.py --full        # + real engine MCP tests (minutes)
python3 tools/gate.py --meta        # + fast, then prove every static check catches defects
python3 tools/gate.py --list        # checker inventory (name, group, requirements, timeout)
python3 tools/gate.py --fast --json --report tmp/gate.json
```

- Exit codes: `0` pass, `1` failure, `2` usage error. Skipped checks count as failures unless `--allow-skip` is passed. Use `--strict` to fail on preflight warnings, `--only`/`--skip` for comma-separated subsets, and `--timeout-scale N` to scale timeouts.
- Building `out/build.pk3` stays manual; the gate validates the existing archive.
- **Mutation layer** ([`tools/mutation_test.py`](mutation_test.py)): copies the repo with hardlinks, confirms clean pass, injects one defect per case, and requires a non-zero exit (`python3 tools/mutation_test.py [--list | --case NAME]`). Pair every new static checker with a mutation case.
- **Agent config check** ([`tools/check_agent_config.py`](check_agent_config.py), part of `--fast`): flags divergence in machine-local harness configs (`.mcp.json`, `.agents/mcp_config.json`, `~/.bashrc`, `~/.profile`); absent files are skipped.
- **Launch profiles**: `tools/mm8bdm-v6c.launch.json` resolves base WADs from `../../../wads/` (`mm8bdm-v6c-smoke` for minimal checks, `mm8bdm-v6c-single-player` matching `.vscode/zandronum.json` TRAINING, `mm8bdm-v6c-full` with optional music/addons).

## Agent relay & SmartSheet tracker

[`tools/relay.py`](relay.py) maintains gitignored cross-harness handoff state in `.relay/` (protocol: [docs/agent-relay.md](../docs/agent-relay.md)):

```bash
python3 tools/relay.py resume
python3 tools/relay.py init --title "..." --acceptance "..." --scope "src/...,tools/..."
python3 tools/relay.py verify --gate smoke
python3 tools/relay.py checkpoint --phase CODE --summary "..." --next "..." [--gate fast|smoke|full|none]
python3 tools/relay.py check-scope [--strict]
python3 tools/relay.py commit-body
python3 tools/relay.py status | clear
python3 tools/lesson_review.py [--mark-reviewed]
```

[`tools/tracker.py`](tracker.py) + [`tools/smartsheet.schema.json`](smartsheet.schema.json) bridge `.relay/` with the Tencent Docs SmartSheet (`cEKBFqxnQJoB` / `t00i2h`). All writes preview diffs by default and require `--apply`; deletion is intentionally absent (`tools/test_tracker.py` verifies the contract in `--fast`):

```bash
python3 tools/tracker.py sync
python3 tools/tracker.py list [--view open|closed|all] [--offline]
python3 tools/tracker.py show <record_id_or_#num>
python3 tools/tracker.py start <id> [--scope "..."] --apply
python3 tools/tracker.py report <id> --summary "..." --apply   # requires passing relay gate
python3 tools/tracker.py close <id> --as completed --version <ver> --apply
python3 tools/tracker.py reopen <id> --note "..." --apply
python3 tools/tracker.py audit [--since <git_ref>]
```

## Environment & external references

See [REFERENCES.md](REFERENCES.md) for the reference catalog and download links; copy `tools/paths.json.example` to `tools/paths.local.json` for local overrides.

```bash
python3 tools/check_environment.py [--json]
python3 tools/unpack_references.py [--include-legacy] [--all]
```

## Rebuilding ACS and `out/build.pk3`

1. **Compile all ACS libraries** (and view per-library map-variable usage out of ACC's 128-var cap):
   ```bash
   ACC=${ACC:-acc} bash tools/compile-acs.sh
   ```
   - Import-only registries are listed in [`acs-registries.txt`](acs-registries.txt) (compiled into `src/acs/`, kept **out of `LOADACS`**). `UHCOMBDB` and `UHBESET` are handled explicitly by `compile-acs.sh`.
   - `v6b_overrides/_imports/8BDT.acs` declares `#library "CORE8BDT"` and **must** compile to `src/acs/CORE8BDT.o` (never `8BDT.o`).
   - `v6b_overrides/_imports/UICOMMON.acs` is a compile-only stub and must never produce `UICOMMON.o` in `out/build.pk3`.
   - Optional compat shadows (`UIXTEAM.o`, `PNGBUTTN.o`) stay out of `LOADACS`; load UIX / PingButton before Unholy so the shadow activates.
   - For a partial compile, include `v6b_overrides/_includes/{mod_api,common}` **before** `_includes/mod_api`, and compile the owning aggregator (`uh_classes.o`, `unholy.o`, `uh_bars.o`, `uhteamrt.o`, `uhmusrt.o`, etc.).

2. **Pack `src/` into a fresh archive** (never update a ZIP in place) and **validate**:
   ```bash
   cd src && find . -type f ! -path "./acs_source/*" ! -name "*.err" ! -name ".*" ! -name "*.md" \
     | sed 's|^\./||' > /tmp/pk3files.txt
   rm -f /tmp/build.pk3 && zip -X -9 -q /tmp/build.pk3 -@ < /tmp/pk3files.txt
   cp /tmp/build.pk3 ../out/build.pk3 && cd .. && ./tools/validate-build-pk3.sh
   ```

For a release, keep `LICENSE.txt` and `licenses/` in the PK3. Check that the
matching release tag offers the source used for the build, including
`src/acs_source/`. For builds distributed outside GitHub Releases, provide
the matching source or a direct link alongside the PK3 and update the source
location in `src/LICENSE.txt` when necessary.

**Diagnostic log levels**: `UH_Log` uses `0=OFF`, `1=ERROR`, `2=+WARN`, `3=+INFO` (default), `4=+DEBUG`. Set `uh_cl_LogLevel 4` (local/player context) or `uh_sv_loglevel 4` (server context).

## Build/test loop traps

- **Never repackage `out/build.pk3` while an MCP instance is running.** Zandronum reads ZIPs lazily and will spam `Corrupt zlib stream` / `Missing string`. Kill the instance, repack, then relaunch.
- **ACS loads only at startup; DECORATE reloads on `load_map`.** Recompile ACS *and* restart the engine after editing `src/acs_source/`.
- **`launch_instance`'s `extraArgs` replaces the profile's `extraArgs`** (it does not append). Repeat `-nosound`, `vid_renderer 0`, `sv_cheats 1` when overriding; use dedicated-server scripts rather than `-host` for multiplayer checks.
- **Bridge startup flakiness in batch `--full` runs**: The project MCP adapter allows 120s startup (`UH_ZANDRONUM_STARTUP_TIMEOUT_MS` 42000–600000). If a check fails in a batch run with `bridge port never opened`, check for leftover `zandronum`/`server-runner` processes and re-run that check isolated (`--full --only <name>`) before reporting a regression.

## Code generators & static validators

| Script | Purpose |
|---|---|
| `validate-build-pk3.sh [--json]` | ZIP integrity, no duplicate paths or forbidden/stub `.o` lumps, required roots & registries. |
| `_gen_barpos.py [--check]` / `test_gen_barpos.py` | Regenerate `SBARINFO.{h,v}.uhappend`, TOML-marked `UH_BarFX.dec`, and `class_bars_generated.acs` from `tools/bars.toml` (see [docs/custom-bars.md](../docs/custom-bars.md)). |
| `gen_team_presentation.py [--check]` / `check_team_presentation.py` | Regenerate and verify `DefineTeamPresentation` fragments against frozen baselines. |
| `gen_item_automap.py [--check]` | Regenerate `TEXTURES.automap`, `AutomapMarkers.generated.dec`, and `item_automap_frames.generated.acs` (see [docs/automap-items.md](../docs/automap-items.md)). |
| `gen_daily_ff_data.py [--check]` / `test_daily_team_ff.py` / `test_teamdamage.py` | Regenerate and C-stub-test daily friendly-fire tables (see [docs/daily-friendly-fire.md](../docs/daily-friendly-fire.md)). |
| `gen_decoy_moves.py [--check]` / `gen_shiny_moves.py` | Regenerate checked-in DecoyBot W1/W2/W3 and Shiny move DECORATE fragments. |
| `gen_voidwalker_voxels.py <v6c.pk3>` / `test_voidwalker_voxels.py` | Regenerate Void Walker phase-2 `ASTV` KVX frames, `TEXTURES.voidwalker`, and `MODELDEF.voidwalker` (requires Pillow). |
| `check_batch_d.py [--source-only] [--json]` / `batch-d-acceptance.sh <quick\|runtime\|full>` | Verify frozen boss-combo baseline (`tools/fixtures/boss_combos_v1.json`) and optional music archive. |
| `check_round_settlement.py`, `check_boss_stats.py`, `check_bonus_event_settings.py`, `check_eye_morph_pools.py`, `check_v6c_color_contract.py`, `check_ammo_capacity_math.py`, `check_jumpskin_contract.py`, `check_boss_defs.py` | Focused C-stub / static contract validators wired into `gate.py --fast` / `--smoke` (see `gate.py --list`). |

## MCP smoke & engine regression scripts

Set `ZANDRONUM_EXE` and `ZANDRONUM_MCP_DIR` (optional overrides: `ZANDRONUM_NODE`, `ZANDRONUM_MCP_SERVER`, `ZANDRONUM_LAUNCH_PROFILES`, `ZANDRONUM_BRIDGE_PORT`).

Core gate runners (wired into `gate.py --smoke` / `--full`):

```bash
./tools/mcp/smoke-test.sh [--profile mm8bdm-v6c-full] [--json] [--dry-run]
node tools/mcp/network-test.mjs [--json] [--dry-run]
node tools/mcp/team-info-sync-test.mjs [--stress] [--json] [--dry-run]
node tools/mcp/team-presentation-test.mjs [--profile mm8bdm-v6c-teampres-addon --addon] [--json]
node tools/mcp/lms-round-test.mjs [--json]
```

Additional focused regression scripts live under `tools/mcp/*.mjs` and `tools/mcp/*.py` — run any script with `--help` for its scope and options (never pack temporary diagnostic probes into `out/build.pk3`).

## Canary operations

The Canary workflow runs on pushes to master except documentation-only changes and commits marked `[skip canary]`. You can also run it manually on master. It compiles pinned ACC, runs the fast checks, compiles ACS and validates the PK3. Each build has an immutable eight-character filename on the rolling GitHub prerelease. The stable release stays separate. Use the full commit in the workflow run to retrieve that build's source.

On the game host, install the Linux 3.3-alpha-r260925-2352 server, its runtime libraries, engine PK3, megagame.wad and mm8bdm-v6c.pk3 in `/opt/unholy-canary`. For delta updates, install the zstd CLI as `/opt/unholy-canary/zstd` and the unchanged GitHub release asset `unholyrazon-v4.2.0.pk3` as `/opt/unholy-canary/v4.2.0.pk3`. The runner sends a delta against this fixed reference. The receiver verifies the reconstructed PK3 against the complete release asset digest. Install the Python scripts and server.cfg from `tools/canary` there as root. Install the systemd service from the same directory. These host files are updated manually. Allow public UDP 10666 only for the live instance. Keep the preflight port 10667 private.

- Run the service as `uhcanary` with home `/var/lib/uhcanary`. Use setgid directories with mode 2750 for `/var/lib/uhdrop/inbox` (owner uhdrop, group uhcanary) and `/var/lib/uh-canary-state` (owner uhcanary, group uhdrop).
- The upload account has a root-owned home and authorized_keys. Restrict the dedicated public key with `restrict,command="/usr/bin/python3 -IB /opt/unholy-canary/receive.py"`. Put the private key, host and pinned known_hosts line in the repository secrets `CANARY_DEPLOY_KEY`, `CANARY_HOST` and `CANARY_KNOWN_HOSTS`.
- Follow `journalctl -u uh-canary` and check `active` in the state directory. An occupied server announces an update and reports `waiting` to Actions. Check the journal after the map changes. A failed preflight leaves the current game running. A failed startup restores the last working package. To retry a failed deployment after correcting a host problem, clear the matching `failed` marker. The inbox retains ten recent packages and the active one.
- To roll back a gameplay change, revert it on master and push the new commit. Older workflow runs cannot overwrite a newer deployment.
