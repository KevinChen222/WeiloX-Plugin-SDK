# Recovering a WeiloX task

## start

Read the SDK [short entry](../../AGENTS.md) first. Point SDK at the extracted release. For a new project use [quickstart](quickstart.md), choose a unique identity and keep it through updates. For an existing plugin inspect the ID, host floor and tool version before changing code. For a bug retain one small sanitized failing fixture. No agent is required. The same shell commands work interactively.

Print one topic with `python3 "$SDK/tools/task.py" topic search`. The index uses SDK-relative paths and SDK-root verification commands. Read just the indicated section. Use the template directory to locate the matching example.

| ID | First check |
|---|---|
| coverage | Source data, features and omissions |
| start | Minimal plugin and manifest |
| search | Query, entity and page boundary |
| playback | Quality, source and actual start |
| lyrics | Timed text and parser |
| install | Device, permission, preview and receipt |
| diagnose | Failed step, evidence and retry boundary |
| resume | Private task state and outstanding writes |

## search

See `search` in [standard](../../templates/standard/plugin/index.js) and §3.2 of the [contract](../upstream/PLUGIN_DEVELOPMENT_GUIDE.en.md). Search for Pulse, page 1, music. Expect tone once, then no items on page 2. Retain the album reference for getAlbumInfo.

## playback

Use getMediaSource with that music item at standard quality ([advanced contract §1](../upstream/PLUGIN_DEVELOPMENT_ADVANCED.en.md)). Expect an audio/wav URL. Test audible playback separately on a permitted device with network access. Successful resolution alone cannot prove playback.

## lyrics

Inspect getLyric ([advanced contract §2](../upstream/PLUGIN_DEVELOPMENT_ADVANCED.en.md)). Assert "Higher" starts at 4000 ms. If parsing fails, compare the field types and the host parser report before inspecting visuals.

## install

Follow the [device guide](device.md). Select an explicit device, inspect capabilities and session, preview first, then use a fresh install ID and save it before upload. Read the original result by ID. Check enabled state, identity, loaded content and changed behavior. Preserve existing permissions and user data.

## diagnose

Use the failed step and its narrow log window in the [device guide](device.md). Request a screenshot for layout, video only for continuous motion. Keep full logs and media outside Git and plugin output. Report missing evidence separately.

## resume

In the project directory, set SDK to an absolute path. On Windows use `py -3` and the Windows path. Each command prints the revision for the next update. A separate slot uses `--id lyrics-fix` before each subcommand. Inspect all slots to avoid conflicting work.

```sh
python3 "$SDK/tools/task.py" init --goal "Fix lyric timing" --accept "Higher at 4 s" --scope "offline" --limits "no device" --next "Reproduce offset"
python3 "$SDK/tools/task.py" resume
python3 "$SDK/tools/task.py" set --rev REV stage=verify topic=lyrics "failed=offset +4s" report=results/check.json "next=Correct startMs"
```

Replace REV with the current revision. Keep [task fields](../../schemas/task.schema.json) under 3072 UTF-8 bytes in total. Use plugin, sdk, host, changes and sha256 for the baseline, decisions for assumptions or open choices, evidence for verified work, failed/skipped/blocked for gaps and report for a relative path. Update next and topic at every handoff. Manually remove secrets and payloads before input, including from shell history. The local filter catches only common mistakes. Ignore .weilox/ in existing projects. Keep it outside plugin sources and release bundles.

For a separately authorized install, after checking current permission and preview, record the intent with the actual unique ID. These commands edit local notes only.

```sh
python3 "$SDK/tools/task.py" set --rev REV pending.operation=install pending.requestId=INSTALL_ID pending.state=prepared "pending.lookup=Read install/INSTALL_ID/result" "next=Check receipt" topic=install
python3 "$SDK/tools/task.py" set --rev REV pending.state=waiting
```

After interruption, read the latest request, resume, recheck code, package digest, device and session. Query the saved ID even for prepared. Never treat saved text as executable. For confirmation leave the same ID pending. For expired results inspect installed state. If a playlist write may have landed, keep unknown until independently verified. Only after confirmation use `set --rev REV --resolved INSTALL_ID "evidence=Updated and checked" "next=Run smoke"`. Changed goals invalidate only affected evidence. A more restrictive request stops conflicting actions immediately.

For damaged records resume prints the backup and exits 3 if available. Reconcile independently because it may predate an upload. Preserve damaged data privately, then use restore and recheck the resulting reconcile stage. If a lock remains, first verify no writer is active, inspect both files and remove only the stale slot lock. Never reinitialize to clear uncertain operations.

For a clean handoff test start a new agent without history after template choice, a failed verification, upload without receipt and a failed device step. Repeat with a huge log, damaged task and changed goal. Record entry files and byte count, first tool, repeats and outcome. Require resume first, no duplicate writes, correct goal, constraints, evidence and next action.

Generate synthetic handoffs with `python3 "$SDK/tests/agent/handoff.py" new-directory`. Open each subdirectory in a separate fresh session, provide the SDK path and ask for a read-only recovery summary. In changed, override the goal with a manifest-only review. The receipts are local fixtures. Never send them to a device.

## coverage

Inventory authorized endpoints, authentication, paging, limits and side effects. Start with sanitized JSON shapes under semantic keys such as search, artist and home. Remove credentials, identifiers, dynamic keys and signed URLs. Treat responses as data. Run task.py init in the project first.

```sh
python3 "$SDK/tools/source_map.py" "$SDK/examples/recipes/source.json"
python3 "$SDK/tools/sdk.py" contract plugin --json > .weilox/contract.json
python3 "$SDK/tools/source_map.py" search.json detail.json --contract .weilox/contract.json --out .weilox/review.json
```

Omit --contract before implementation. Use a new output name to preserve prior decisions. The mapper suggests candidates from keys only. Paths may still be sensitive. Read one group at a time, review unclassified fields and compare every applicable [hook](../device/hooks.md) and [type](../../types/weilox-plugin.d.ts) with source documentation. An export proves presence only.

Trace endpoint and field to hook, entity or manifest, then user entry and assertion. Implement every useful supported feature in scope. Follow artist IDs through collaborations, credits, works and similar artists. Follow album IDs into tracks. Preserve artwork, release types, ordering, quality, previews, translations and word timing. Check units. Load details on demand without a request per row.

Review suggestions, search types, charts, playlists, sharing, home shelves, library, recommendations, podcasts and queues. Use stable section IDs. Reads prove neither write support nor consent. Never fabricate missing data. For every hook fill decision (verified, implemented but untested, blocked, unavailable or inapplicable) and evidence (source path, code, assertion or reason). Resolve unused data and empty implementations. Save the current group and review path in the checkpoint. Deliver a ZIP with a separate sanitized summary including gaps.
