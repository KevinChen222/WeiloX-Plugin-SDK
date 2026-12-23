# Recipes / 专项示例

Copy the function and its dependencies into your own plugin. Run `node tests/templates/check.cjs` at the SDK root to check the original fixtures without an account, network or device. These checks exercise JavaScript behavior. Verify the package separately with QuickJS and check actual playback on a phone.

复制所需函数及依赖到自己的插件。在 SDK 根目录运行 `node tests/templates/check.cjs` 离线检查样例行为。打包后另用 QuickJS 校验，实际播放由手机验证。

| Task / 任务 | Code / 源码 | Try / 验证 |
| --- | --- | --- |
| Pagination / 搜索分页 | [advanced](../../templates/advanced/plugin/index.js) · search, paginate | active + Pulse → 2, 1, 0 |
| Artist and album / 歌手专辑 | [standard](../../templates/standard/plugin/index.js) · getArtistWorks, getAlbumInfo | studio → lab → tone |
| Stream and tier / 播放音质 | [standard](../../templates/standard/plugin/index.js) · getMediaSource, [LX](../../templates/lx-enhancer/plugin/index.js) | standard → 128k |
| Lyrics / 歌词时间轴 | [standard](../../templates/standard/plugin/index.js) · getLyric | 0, 4000, 8000 ms |
| Account / 登录过期 | [advanced](../../templates/advanced/plugin/index.js) · getAuthStatus, songs | expired → AUTH_EXPIRED |
| Errors / 结构化错误 | [advanced](../../templates/advanced/plugin/index.js) · songs | limited → RATE_LIMITED, 30000 ms |
| Shelves / 自定义栏目 | [advanced](../../templates/advanced/plugin/index.js) · sections, items | reverse → all_signals |
| Localization / 国际化 | [manifest](../../templates/standard/plugin/plugin.json), [en](../../templates/standard/plugin/locales/en.json), [zh-CN](../../templates/standard/plugin/locales/zh-CN.json) | Pulse Lab ↔ 脉冲实验室 |
| Local playlist / 本地歌单 | [playlist.js](playlist.js) | add twice → 1, remove → 0 |

## Local playlist / 本地歌单

Copy `playlist.js` alongside the standard template’s `catalog.js`. Add this to the end of `plugin/index.js` in your own copy. With permission, add the fixture track to Practice twice, then remove it. This uses one plugin-local storage key and never calls a remote playlist API.

将 playlist.js 放在 standard 副本的 catalog.js 旁，在 plugin/index.js 末尾加入下行。经授权后对 Practice 重复添加同一首曲目，再移除。只写插件本地存储中的一个键，无远端歌单操作。

```js
Object.assign(module.exports, require("./playlist")(env.storage, [music]));
```

## Audio fixture / 测试音

[This original PCM file](tone.wav) contains three synthetic tones at 330, 440 and 550 Hz. Rebuild from the SDK root with `python3 examples/recipes/tone.py`. Playback templates fetch the published copy over HTTPS. Only the catalog, resolution and fixture checks work offline.

[测试文件](tone.wav)由三段 330、440、550 Hz 合成音组成。从 SDK 根目录执行 `python3 examples/recipes/tone.py` 可重建。在线播放通过 HTTPS 请求公开副本，目录、地址解析和样例检查可离线完成。
