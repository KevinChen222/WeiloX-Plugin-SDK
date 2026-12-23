# typescript

Choose a unique `plugin/plugin.json` ID before first install. Update `plan.json` pluginId to match and keep it stable across updates. Replace the display name and review allowed hosts for your own source.

首次安装前为 `plugin/plugin.json` 设独立 ID，同步改 `plan.json` 的 pluginId，更新时保持稳定。修改展示名并核对网络白名单。

Run from the SDK distribution root. Replace the template path with your copy.
在 SDK 发行包根目录执行，路径替换为自己的副本。

```sh
python3 tools/sdk.py verify templates/typescript/plugin
python3 tools/sdk.py pack templates/typescript/plugin typescript.wlxplugin
```

## Checks / 验收

Search `Pulse` for Pulse TS. Browsing only. The emitted `plugin/index.js` works without Node. For edits use Node 22 and npm in this template directory. Run `npm ci --ignore-scripts` once with registry access, then `npm run build` to check and emit `src/index.ts`. The sandbox supplies `querystring`. The SDK types come from `../../types` or a project-local `types/weilox-plugin.d.ts` when copied elsewhere. Only the small URL interfaces used by those types are declared in `src/url.d.ts`.

搜索 Pulse 返回 Pulse TS，仅演示浏览。插件运行不需要 Node。修改时在模板目录使用 Node 22，首次联网执行 `npm ci --ignore-scripts`，之后用 `npm run build` 检查源码并生成 JS。querystring 由宿主提供。若手动复制到独立项目，需复制 SDK 的 types 目录至项目根。

After authorized installation use `plan.json` with `plugin.test.run` on a compatible host. Verify playback separately.
授权安装后将 `plan.json` 交给支持的宿主运行 `plugin.test.run`，另行核对实际播放。
