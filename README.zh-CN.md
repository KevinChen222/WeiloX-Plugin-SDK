# WeiloX 插件开发工具包

[English](README.md) · [快速入门](docs/zh-CN/quickstart.md) · [真机联调](docs/zh-CN/device.md) · [兼容矩阵](compatibility.json)

从一首 12 秒的示例曲开始，完成搜索、进入专辑、播放和逐行歌词。样例无需账号。目录和歌词来自本地数据，真机起播会请求仓库里的合成音频。

[下载 0.2.0](https://github.com/KevinChen222/WeiloX-Plugin-SDK/releases/tag/v0.2.0)，契约取自 [WeiloX 2.0.74 的 b53b4ecb 提交](https://github.com/KevinChen222/WeiloX/tree/b53b4ecbdae7d356ecb005c0b05ad9b9e6d00d47)。[查看 #41 的交付与验收进度](https://github.com/KevinChen222/WeiloX/issues/41)。

[先做音源能力映射](docs/zh-CN/agent.md#coverage) · [脱敏返回示例](examples/recipes/source.json)

## 创建第一个插件

在 SDK 根目录运行。使用 Python 3.10 及以上版本，Windows 可将 `python3` 换成 `py -3`。把示例 ID 换成自己的唯一标识，首次安装后保持不变。

```sh
python3 tools/sdk.py new standard ../pulse --id org.example.pulse
python3 tools/task.py topic lyrics --lang zh-CN
```

打开 `../pulse/plugin/index.js`，把第二句歌词换成自己的内容，保留 4000 毫秒的起始时间。

克隆源码即可生成项目、查阅文档和使用模板。以下命令还需要 Java 17 和匹配的 QuickJS 运行库。从 [Releases](https://github.com/KevinChen222/WeiloX-Plugin-SDK/releases) 下载带工具的 ZIP，或按[构建说明](BUILD.md)自行生成。GitHub 自动生成的 Source code 压缩包不含运行库。

```sh
python3 tools/sdk.py verify ../pulse/plugin
python3 tools/sdk.py contract ../pulse/plugin --json
python3 tools/sdk.py pack ../pulse/plugin
# 默认输出 ../pulse/org-example-pulse-v1.0.0.wlxplugin（含插件版本号）
```

## 按任务查资料

| 任务 | 从这里开始 |
| --- | --- |
| 选模板 | [标准 ZIP](templates/standard) · [精简搜索](templates/minimal) · [认证与分页](templates/advanced) · [TypeScript](templates/typescript) · [播客](templates/podcast) · [LX 增强](templates/lx-enhancer) |
| 实现一项能力 | [专项示例](examples/recipes) · [Navidrome 示例](examples/upstream/navidrome) · [完整 Demo](examples/upstream/demo-plugin-pkg) · [类型](types/weilox-plugin.d.ts) · [清单](schemas/plugin.manifest.schema.json) · [入门与核心指南](docs/upstream/PLUGIN_DEVELOPMENT_GUIDE.md) · [进阶契约](docs/upstream/PLUGIN_DEVELOPMENT_ADVANCED.md) |
| 安装和排障 | [原生 ADB 联调](docs/zh-CN/device.md) · [64 项接口矩阵](docs/device/hooks.md) · [测试指南](docs/upstream/PLUGIN_TESTING_GUIDE.md) · [测试参考](docs/upstream/PLUGIN_TESTING_REFERENCE.md) |
| 中断后继续 | [短入口](AGENTS.md) · [检查点手册](docs/zh-CN/agent.md) · [任务索引](docs/index.json) |

## 给 Agent 的起手提示

> 先读 AGENTS.md 和我的最新要求。有检查点就核对后继续，否则在独立目录从 standard 模板开始。先按 coverage 主题盘点音源 API 与返回字段，尽量实现全部有数据支持的能力，逐项说明未利用的数据和原因。先离线验证并打包。仅在我指定的设备和授权范围内联调。遇到中断先查原请求，避免重复安装或写入。交付安装包、验证证据和未覆盖项。

[GPL-3.0-or-later](LICENSE) · [许可与来源](NOTICE.md) · [变更记录](CHANGELOG.md)
