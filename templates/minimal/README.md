# minimal

Set the same unique ID in plugin/plugin.json and plan.json. Keep the ID for future updates. Package only the plugin directory.

在 plugin/plugin.json 和 plan.json 中设置同一个唯一 ID，更新时保持不变。仅打包 plugin 目录。

Run from the SDK distribution root. Replace the template path with your copy.
在 SDK 发行包根目录执行，路径替换为自己的副本。

```sh
python3 tools/sdk.py verify templates/minimal/plugin
python3 tools/sdk.py pack templates/minimal/plugin minimal.zip
```

## Checks / 验收

Search for `Pulse` and expect one `Pulse Signal`. Page 2 is empty. Calling with page 0 throws `INVALID_RESPONSE`. Browsing only, so a missing media source warning is expected.

搜索 `Pulse` 应得一条 `Pulse Signal`，第 2 页为空。第 0 页触发 `INVALID_RESPONSE`。只演示搜索，缺少播放源的警告符合预期。

After authorized installation use `plan.json` with `plugin.test.run` on a compatible host. Verify playback separately.
授权安装后将 `plan.json` 交给支持的宿主运行 `plugin.test.run`，另行核对实际播放。
