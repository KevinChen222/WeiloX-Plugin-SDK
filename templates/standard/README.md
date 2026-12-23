# standard

Choose a unique `plugin/plugin.json` ID before first install. Update `plan.json` pluginId to match and keep it stable across updates. Replace the display name and review allowed hosts for your own source.

首次安装前为 `plugin/plugin.json` 设独立 ID，同步改 `plan.json` 的 pluginId，更新时保持稳定。修改展示名并核对网络白名单。

Run from the SDK distribution root. Replace the template path with your copy.
在 SDK 发行包根目录执行，路径替换为自己的副本。

```sh
python3 tools/sdk.py verify templates/standard/plugin
python3 tools/sdk.py pack templates/standard/plugin standard.wlxplugin
```

## Checks / 验收

Search `Pulse` → Pulse Studio → Pulse Lab → Pulse One. Verify song ID `tone` and standard quality. Start playback at low volume. The three notes change at 4 and 8 seconds, matching First note / Higher / Highest. To test hot reload, change `First note` in `plugin/index.js`, repack, confirm the new digest and reopen lyrics. Check the Chinese and English names after switching languages.

搜索 `Pulse`，依次进入 Pulse Studio、Pulse Lab、Pulse One。核对曲目 ID `tone` 和标准音质。低音量起播，4 和 8 秒时音高变化，对应 First note、Higher、Highest。改 `plugin/index.js` 中的 `First note`，同版本重新打包安装，核对新摘要后再打开歌词。切换语言检查名称。

Catalog tests run offline. Playback needs access to raw.githubusercontent.com. If unreachable, host the SDK’s examples/recipes/tone.wav on your own public HTTPS test server, change the URL and allowed host, and repeat preview.

目录测试可离线运行。播放依赖 raw.githubusercontent.com。若无法访问，可在受控公网 HTTPS 服务托管 SDK 内的 tone.wav，更新 URL 和允许域名后重新预检。

After authorized installation use `plan.json` with `plugin.test.run` on a compatible host. Verify playback separately.
授权安装后将 `plan.json` 交给支持的宿主运行 `plugin.test.run`，另行核对实际播放。
