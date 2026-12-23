# 第一首歌，从搜索到热更新

[English](../en/quickstart.md) · [中文入口](../../README.zh-CN.md)

## 1. 创建独立项目

在 SDK 根目录执行。第一次选择自己的唯一 ID。插件更新、账号状态和用户变量都依赖稳定身份。不要复用示例插件的 ID。

```sh
python3 tools/sdk.py new standard ../pulse --id org.example.pulse
```

用 Python 3.10+。Windows 可用 `py -3`。项目目录已存在时工具会停止。生成的项目内 `plugin/` 是实际安装内容，旁边有测试计划和 Agent 短入口。先改本地化名称与描述，再检查网络白名单。单文件插件改用 `minimal` 和 3 到 24 位小写字母、数字、分隔下划线组成的标识。单文件的最终 ID 带 `mf_` 前缀，检查生成的 plan.json 和宿主预检结果。

## 2. 跟着一首歌读代码

| 打开 | 找到 | 用样例检查 |
| --- | --- | --- |
| [catalog.js](../../templates/standard/plugin/catalog.js) | 歌手、专辑和曲目之间的 ID | 搜 Pulse，第 1 页返回一首 Pulse One，第 2 页结束 |
| [index.js](../../templates/standard/plugin/index.js) | search、getAlbumInfo | 搜专辑 Pulse Lab，再用专辑 ID lab 取到单曲 tone |
| 同一文件 | getAvailableQualities、getMediaSource | standard 对应仓库自制 WAV。仅实际播放需要联网 |
| 同一文件 | getLyric | 0、4000、8000 毫秒出现三行文本。改第二句时保留时间戳 |

接入真实平台时，把样例数据换成有权使用的数据。参考[类型](../../types/weilox-plugin.d.ts)和[专项示例](../../examples/recipes)处理分页、空数据、登录过期和限流。不要将账号凭据写进源码。

## 3. 离线验收

使用带工具的完整发行包和 Java 17。源码版按[构建说明](../../BUILD.md)补齐运行库。校验、契约检查、打包及成品复检都使用同一宿主提交的 QuickJS。

```sh
python3 tools/sdk.py verify ../pulse/plugin --lang zh-CN
python3 tools/sdk.py contract ../pulse/plugin --json > ../pulse/contract.json
python3 tools/sdk.py pack ../pulse/plugin ../pulse/pulse.wlxplugin
python3 tools/sdk.py verify ../pulse/pulse.wlxplugin --json
```

每步成功后再继续。检查返回的 ID、版本、能力、警告、跳过项和归档 SHA-256。输出文件必须放在源码目录外。打包失败时旧成品可能仍在，按退出码和本次摘要判断。单文件直接校验并导入 plugin.js。完整报告仅保存在本地，发布前检查文本是否包含隐私信息。

## 4. 安装与修改

按[真机手册](device.md)选定设备、查询工具目录、预检、安装并查回执。替换样例命令的插件 ID 和路径，先用项目生成的 plan.json。仓库内其他计划使用模板原始 ID，复制到项目后同步替换。依次验证搜索、进入专辑、起播、歌词。再将 Pulse One 改为 Pulse Amber，保留 ID 和版本重新打包。用新请求预检与安装，确认摘要改变且旧搜索结果消失。若回执丢失，先按旧编号读取，禁止重复写入。

## 错误处理

| 退出码 | 处理 |
| --- | --- |
| 0 | 当前命令完成。跳过的钩子和真机能力另看报告 |
| 1 | 插件或契约失败。用 --json 查看 errors、field 或失败步骤 |
| 2 | 参数、文件、Java、原生库或工具异常。核对运行库版本和架构 |
| 3 | 宿主版本不匹配。核对 minHostVersion 和 SDK 基线 |
| 4 | 校验超时。检查模块顶层逻辑和加载过程 |

可用 [task.py](agent.md) 保存交接进度。交付源码、安装包、摘要、脱敏证据与未验证项，分开保管个人数据。
