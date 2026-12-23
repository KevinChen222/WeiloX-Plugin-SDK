# advanced

Choose a unique `plugin/plugin.json` ID before first install. Update `plan.json` pluginId to match and keep it stable across updates. Replace the display name and review allowed hosts for your own source.

首次安装前为 `plugin/plugin.json` 设独立 ID，同步改 `plan.json` 的 pluginId，更新时保持稳定。修改展示名并核对网络白名单。

Run from the SDK distribution root. Replace the template path with your copy.
在 SDK 发行包根目录执行，路径替换为自己的副本。

```sh
python3 tools/sdk.py verify templates/advanced/plugin
python3 tools/sdk.py pack templates/advanced/plugin advanced.wlxplugin
```

## Checks / 验收

The Fixture session selector simulates an account. Leave it unset for `AUTH_REQUIRED`, choose `expired` for `AUTH_EXPIRED`, then `active` before the plan. Search `Pulse` for pages of 2, 1, 0 items. Reverse shelves changes the position and title of `all_signals` while its ID and content stay fixed. `limited` throws `RATE_LIMITED` with a 30s cooldown. Switch back to active and respect the cooldown. Only synthetic rows are cached for 60s. No streaming or secrets.

Fixture session 用选项模拟账号。默认未登录，选 expired 验证过期，再选 active 运行计划。搜索 Pulse 各页应有 2、1、0 条。切换 Reverse shelves 后用相同栏目 ID 取数据。limited 会触发 30 秒限流，恢复 active 后遵守冷却时间。仅缓存 60 秒样例数据，无播放和真实凭据。

After authorized installation use `plan.json` with `plugin.test.run` on a compatible host. Verify playback separately.
授权安装后将 `plan.json` 交给支持的宿主运行 `plugin.test.run`，另行核对实际播放。
