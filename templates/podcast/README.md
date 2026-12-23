# podcast

Choose a unique `plugin/plugin.json` ID before first install. Update `plan.json` pluginId to match and keep it stable across updates. Replace the display name and review allowed hosts for your own source.

首次安装前为 `plugin/plugin.json` 设独立 ID，同步改 `plan.json` 的 pluginId，更新时保持稳定。修改展示名并核对网络白名单。

Run from the SDK distribution root. Replace the template path with your copy.
在 SDK 发行包根目录执行，路径替换为自己的副本。

```sh
python3 tools/sdk.py verify templates/podcast/plugin
python3 tools/sdk.py pack templates/podcast/plugin podcast.wlxplugin
```

## Checks / 验收

Search for `Pulse Radio` in podcasts and open it. Newest first yields 3,2 then 1. Oldest first starts at 1. Episode 1 omits notes, and no artwork is supplied. Check the fallback UI. Play any episode at low volume. Each points to the same 12-second test clip.

在播客搜索 Pulse Radio 并打开。最新优先第一页为 3、2，第二页为 1，最早优先从 1 开始。检查缺封面和第 1 集缺简介时的展示。以低音量播放，三集共用一段 12 秒测试音。

Catalog tests run offline. Playback needs access to raw.githubusercontent.com. If unreachable, host the SDK’s examples/recipes/tone.wav on your own public HTTPS test server, change the URL and allowed host, and repeat preview.

目录测试可离线运行。播放依赖 raw.githubusercontent.com。若无法访问，可在受控公网 HTTPS 服务托管 SDK 内的 tone.wav，更新 URL 和允许域名后重新预检。

After authorized installation use `plan.json` with `plugin.test.run` on a compatible host. Verify playback separately.
授权安装后将 `plan.json` 交给支持的宿主运行 `plugin.test.run`，另行核对实际播放。
