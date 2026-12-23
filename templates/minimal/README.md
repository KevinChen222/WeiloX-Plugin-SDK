# minimal

Before first install, choose a unique `platform` (3–24 lowercase ASCII letters or digits) in `plugin.js`. Use the verifier’s derived ID in `plan.json`. Keep the platform unchanged on updates. Import the verified file directly.

首次安装前修改 `plugin.js` 的 platform，按校验结果修改计划中的 pluginId。后续保持身份稳定，直接导入 JS 文件。

Run from the SDK distribution root. Replace the template path with your copy.
在 SDK 发行包根目录执行，路径替换为自己的副本。

```sh
python3 tools/sdk.py verify templates/minimal/plugin.js
```

## Checks / 验收

Search for `Pulse` and expect one `Pulse Signal`. Page 2 is empty. Calling with page 0 throws `INVALID_RESPONSE`. Browsing only, so a missing media source warning is expected.

搜索 `Pulse` 应得一条 `Pulse Signal`，第 2 页为空。第 0 页触发 `INVALID_RESPONSE`。只演示搜索，缺少播放源的警告符合预期。

After authorized installation use `plan.json` with `plugin.test.run` on a compatible host. Verify playback separately.
授权安装后将 `plan.json` 交给支持的宿主运行 `plugin.test.run`，另行核对实际播放。
