# WeiloX Plugin SDK

[简体中文](README.zh-CN.md) · [Quickstart](docs/en/quickstart.md) · [Device guide](docs/en/device.md) · [Compatibility](compatibility.json)

Build a WeiloX source plugin from a working example. Search a small catalog, open an album and play a 12-second synthetic tune with timed lyrics. No account is needed for the sample.

[Download 0.3.0](https://github.com/KevinChen222/WeiloX-Plugin-SDK/releases/tag/v0.3.0) · [WeiloX 2.0.75, build 5a8efcdf](https://github.com/KevinChen222/WeiloX/tree/5a8efcdf5cd8ac97d331fc986942ffda398b0260) · [Roadmap and validation](https://github.com/KevinChen222/WeiloX/issues/41)

[Map source capabilities](docs/en/agent.md#coverage) · [Example response](examples/recipes/source.json)

## Start here

Use Python 3.10+ from the SDK root. On Windows substitute `py -3` for `python3`. Choose your own stable ID.

```sh
python3 tools/sdk.py new standard ../pulse --id org.example.pulse
python3 tools/task.py topic lyrics --lang en
```

Edit `../pulse/plugin/index.js`. For example, change the second lyric and keep its 4,000 ms timestamp.

A source checkout includes the project generator, guides, type definitions, examples and tests. QuickJS commands need Java 17 and the matching runtime. Use the complete ZIP from [Releases](https://github.com/KevinChen222/WeiloX-Plugin-SDK/releases) or [build the runtime](BUILD.md). GitHub’s automated source archives omit the binaries.

```sh
python3 tools/sdk.py verify ../pulse/plugin
python3 tools/sdk.py contract ../pulse/plugin --json
python3 tools/sdk.py pack ../pulse/plugin
# Writes ../pulse/org-example-pulse-v1.0.0.wlxplugin (<id>-v<version>.wlxplugin)
```

## Find what you need

| Task | Start with |
| --- | --- |
| Pick a starting point | [Standard ZIP](templates/standard) · [Search only](templates/minimal) · [Login and paging](templates/advanced) · [TypeScript](templates/typescript) · [Podcast](templates/podcast) · [LX](templates/lx-enhancer) |
| Implement one capability | [Recipes](examples/recipes) · [Navidrome example](examples/upstream/navidrome) · [Demo package](examples/upstream/demo-plugin-pkg) · [Types](types/weilox-plugin.d.ts) · [Manifest](schemas/plugin.manifest.schema.json) · [Core guide](docs/upstream/PLUGIN_DEVELOPMENT_GUIDE.en.md) · [Advanced](docs/upstream/PLUGIN_DEVELOPMENT_ADVANCED.en.md) |
| Test and debug | [Native ADB](docs/en/device.md) · [Hook coverage](docs/device/hooks.md) · [Test guide](docs/upstream/PLUGIN_TESTING_GUIDE.md) · [Reference](docs/upstream/PLUGIN_TESTING_REFERENCE.md) |
| Resume a task | [Short entry](AGENTS.md) · [Checkpoint guide](docs/en/agent.md) · [Topic index](docs/index.json) |

### Give this to your agent

> Start with AGENTS.md and my latest instructions. Resume the project if a checkpoint exists. Otherwise create a standard plugin in its own directory. Use the coverage topic to map source APIs and fields. Implement supported features and explain omissions. Verify and package offline. Only use the device and permissions I specify. Check any pending request before sending another one. Deliver the installable package and evidence, and identify anything unverified.

[GPL-3.0-or-later](LICENSE) · [Attributions and sources](NOTICE.md) · [Change log](CHANGELOG.md)
