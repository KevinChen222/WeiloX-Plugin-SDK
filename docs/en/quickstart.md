# From a search result to a hot update

[中文](../zh-CN/quickstart.md) · [SDK home](../../README.md)

## 1. Create a project

Run from the SDK root with Python 3.10 or newer. Use `py -3` on Windows. Pick a unique ID before the first install and keep it stable across updates. Existing directories are protected.

```sh
python3 tools/sdk.py new standard ../pulse --id org.example.pulse
```

The generated folder contains a test plan, agent instructions and a separate installable source directory named `plugin/`. Customize the localized name, description and allowed hosts. For a single JS file choose minimal with 3–24 lowercase letters, digits and single separating underscores. The derived ID starts with `mf_`. Compare plan.json with device preview.

## 2. Follow a track through the hooks

| File | Function or data | Expected result |
| --- | --- | --- |
| [catalog.js](../../templates/standard/plugin/catalog.js) | IDs and pageOf | Pulse matches Pulse One on page 1. Page 2 is empty. |
| [index.js](../../templates/standard/plugin/index.js) | search, getAlbumInfo | Search for the album Pulse Lab and open lab to obtain track tone. |
| Same module | getAvailableQualities, getMediaSource | Standard quality resolves to the original WAV in this repository. Only playback requires network access. |
| Same module | getLyric | Three lines start at 0, 4000 and 8000 ms. Edit the second line while keeping the timestamp. |

When replacing fixture data with an authorized service, check the [types](../../types/weilox-plugin.d.ts) and [recipes](../../examples/recipes) for paging, empty results, expired authentication and rate limits. Keep credentials out of source.

## 3. Validate and package offline

Use the complete SDK ZIP with Java 17 or [build the runtime](../../BUILD.md) in a source checkout. Verification, contract checks, packing and archive inspection use the same pinned host QuickJS implementation.

```sh
python3 tools/sdk.py verify ../pulse/plugin
python3 tools/sdk.py contract ../pulse/plugin --json > ../pulse/contract.json
python3 tools/sdk.py pack ../pulse/plugin ../pulse/pulse.wlxplugin
python3 tools/sdk.py verify ../pulse/pulse.wlxplugin --json
```

Check each exit code before continuing. Review ID, version, capabilities, warnings, skipped hooks and archive SHA-256. Keep output outside the input directory. An older output can survive a failed build. For minimal, verify and import plugin.js directly. Keep full reports private and inspect them before sharing.

## 4. Install and iterate

Follow the [device guide](device.md). Select a device, discover its tools, preview the package, install and query the original receipt. Use the generated plan.json. Replace the template ID in copies of any additional test plans. Verify search, album, playback and lyrics. Rename Pulse One to Pulse Amber. Repack under the same ID and version, preview and update using fresh request IDs. Confirm the digest changed and the old search result disappeared. Query missing receipts by their original ID before considering another write.

## Exit codes

| Code | Next action |
| --- | --- |
| 0 | Review skipped steps and device coverage separately. |
| 1 | Plugin or contract failed. Check --json for errors, fields or failed steps. |
| 2 | Check arguments, files, Java, architecture and runtime integrity. |
| 3 | Check minHostVersion and the pinned SDK baseline. |
| 4 | Inspect top-level code for a load timeout. |

Use [local checkpoints](agent.md) for handoff. Deliver source, plugin, digest, sanitized evidence and outstanding checks separately from private data.
