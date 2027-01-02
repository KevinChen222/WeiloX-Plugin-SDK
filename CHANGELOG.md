# Change log

## 0.4.0

- Synced upstream contracts, verifier runtime, TypeScript types, manifest schema, and guides to WeiloX 2.0.95 at `392cb39e`.
- Expanded host contracts to 66 total hooks (64 primary + 2 LX enhancer), adding `getAnimatedArtwork` (with square/portrait URL alias fallbacks `squareUrl`/`square_url`/`uri` and `tallUrl`/`url_tall`/`tall_url`/`portraitVideoUrl`), `getPlaybackContinuation`, `MusicItem.expandAlbumOnSinglePlay`, and declarative manifest `scrobblePolicy`.
- Added rich album & track metadata contracts (#83) across `types/weilox-plugin.d.ts`, `PLUGIN_DEVELOPMENT_GUIDE*.md`, `demo-plugin.js`, and `demo-plugin-pkg/src/data.json`: tri-state explicit flags (`isExplicit`/`explicit`/`explicitStatus`/`contentRating`), `editorialNotes`/`description`, verbatim `copyright`/`pLine`/`cLine`, `recordLabel`/`recordLabels`, `catalogNumber`, `releaseVersion`, `musicBrainzId`, `durationSec`, `genres`, `discNumber`, `discTitles`, `isCompilation`, `albumArtists`, and `AlbumInfoResult.total`/`album` aliases.
- Rebuilt `tools/runtime` with WeiloX 2.0.95 `PluginAlbumMetadataParser`, `PluginAnimatedArtworkParser` alias support, and `IsolatedSandboxPluginJsEngine` task-cancellation race fix.
- Updated `types/weilox-plugin.d.ts` and `schemas/plugin.manifest.schema.json` with per-word lyric ruby/furigana and romanization fields, encrypted-ciphertext-only DRM HLS segment caching (`audioByteCachePolicy` / `allowPreload` / `cacheIdentityKey`), and host-managed per-(plugin, account) read-only HTTP caching.
- Synced ADB automation and testing references for 28 built-in tools, `scrobble` scope decoupling (`plugin_test_playback`), `runtime.playback.scrobble_e2e`, `scrobble.{status,flush,outbox.clear}`, `playback.control`, `muteDuringTest`, `plugin.test.entity_meta`, `source.activate`, `argsJsonB64`, `plugin.logs` filters, `edge_back` predictive-back verification, `syncMarker` 120Hz alignment, phase-isolated diagnostics metrics, and `steps.jsonl` vs `video-index.jsonl` media clock guidance.
- Updated `examples/upstream/navidrome/` to `v1.2.0` (with configurable same-origin/sidecar `animatedArtwork.js` resolution and offline regression tests `tests/offline/test_navidrome_animated_artwork.py`), `examples/upstream/demo-plugin-pkg/` to all 64 primary hooks, and `tools/source_map.py` / `docs/device/hooks.md` for 66-hook coverage.

## 0.3.0

- Synced upstream contracts, verifier runtime, TypeScript types, manifest schema, and guides to WeiloX 2.0.75 at `5a8efcdf`.
- Added the full-parity multi-instance Navidrome / OpenSubsonic plugin under `examples/upstream/navidrome/` (`minHostVersion: "2.0.73"`, `supportsMultiInstance: true`, `deriveHostsFromEndpointVariables: true`, 41 exported hooks).
- Expanded host contracts to 64 total hooks (62 primary + 2 LX enhancer), including `CatalogSyncFacet` (`supportsFullCatalogSync`), native `ENDPOINT_LIST` routing, multi-instance storage isolation, rich structured lyrics, and Backup v6.
- Updated `tools/sdk.py pack` default output filename to `<id-slug>-v<version>.wlxplugin` so packaged archives always carry their plugin version.

## 0.2.0

- Synced upstream contracts, verifier runtime, types, and `demo-plugin-pkg` to WeiloX 2.0.73 at `4499a0d3`.
- Added declarative artist page hooks `getArtistSections` and `getArtistSectionItems` (51 primary hooks + 2 LX enhancer actions = 53 total), extended `ArtistInfoResult` contracts, and synced the split upstream development, testing, and ADB guides.
- Removed macOS runtime packaging and CI runners (`macos-latest`, `macos-15-intel`). Offline tools now target Linux (`x64`, `aarch64`) and Windows (`x64`).
- On-device smoke evidence remains from WeiloX `2.0.69 (134)`; `2.0.73` device verification is pending.

## 0.1.0

- First release targeting WeiloX 2.0.69 at `b1d87e47`. SDK versions are independent of the app version.
- Six templates, the upstream contract snapshot, JVM QuickJS packaging, ADB plans, local report summaries and resumable agent workflows.
- Existing plugin authors can keep their source and ID. Run verify on a copy, review warnings and compare the installed identity before updating.
- Check [compatibility](compatibility.json) for the current platform and device evidence. Builds with the same version name may expose different tools.
