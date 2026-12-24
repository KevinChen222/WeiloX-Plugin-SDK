# Change log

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
