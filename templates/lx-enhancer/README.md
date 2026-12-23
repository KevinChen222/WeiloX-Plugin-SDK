# lx-enhancer

Choose a unique `plugin/plugin.json` ID before first install. Update `plan.json` pluginId to match and keep it stable across updates. Replace the display name and review allowed hosts for your own source.

首次安装前为 `plugin/plugin.json` 设独立 ID，同步改 `plan.json` 的 pluginId，更新时保持稳定。修改展示名并核对网络白名单。

Run from the SDK distribution root. Replace the template path with your copy.
在 SDK 发行包根目录执行，路径替换为自己的副本。

```sh
python3 tools/sdk.py verify templates/lx-enhancer/plugin
python3 tools/sdk.py pack templates/lx-enhancer/plugin lx-enhancer.wlxplugin
```

## Checks / 验收

Bind this enhancer to the standard template. Match `lxSource=pulse`, ID `tone`, action `musicUrl`, tier `128k`. Check the selected resolver in diagnostics because the test URL matches the primary source. Change the match ID in a private copy to force a miss and check primary playback. The plan checks declarations only. No lyrical or lossless enhancement.

将增强器绑定到 standard 模板，以 `pulse`、`tone`、`musicUrl` 和 `128k` 匹配。测试 URL 与主音源相同，请核对诊断中的解析来源。在自己的副本改匹配 ID，确认未命中时主音源仍可播放。计划只检查声明，无歌词或无损增强。

Catalog tests run offline. Playback needs access to raw.githubusercontent.com. If unreachable, host the SDK’s examples/recipes/tone.wav on your own public HTTPS test server, change the URL and allowed host, and repeat preview.

目录测试可离线运行。播放依赖 raw.githubusercontent.com。若无法访问，可在受控公网 HTTPS 服务托管 SDK 内的 tone.wav，更新 URL 和允许域名后重新预检。

After authorized installation use `plan.json` with `plugin.test.run` on a compatible host. Verify playback separately.
授权安装后将 `plan.json` 交给支持的宿主运行 `plugin.test.run`，另行核对实际播放。
