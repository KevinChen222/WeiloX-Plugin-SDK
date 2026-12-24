# 恢复 WeiloX 插件任务

## start

先读 [SDK 短入口](../../AGENTS.md)。把 SDK 指向解压后的发行包。新项目按[快速入门](quickstart.md)选择独立身份，热更时保持不变。维护已有项目先核对 ID、最低宿主版本与工具版本。排障先保留一个脱敏失败样例。全部命令也可人工执行。

用 `python3 "$SDK/tools/task.py" topic search --lang zh-CN` 取单个主题。索引中的文件路径和验证命令以 SDK 根目录为准。仅阅读对应章节及相关模板样例。

| ID | 先查什么 |
|---|---|
| coverage | 音源数据、可接入能力与遗漏 |
| start | 最小模板与清单 |
| search | 搜索、实体与末页 |
| playback | 音质、来源与实际起播 |
| lyrics | 时间轴与歌词解析 |
| install | 设备、授权、预检与回执 |
| diagnose | 失败步骤、证据与重试边界 |
| resume | 本地进度与在途写入 |

## search

看[标准模板](../../templates/standard/plugin/index.js)的 search 和[契约](../upstream/PLUGIN_DEVELOPMENT_GUIDE.md)第 3.2 节。搜索 Pulse，第 1 页 music 应返回一首 tone，第 2 页应为空。保留专辑引用以验证 getAlbumInfo。

## playback

将该歌曲按 standard 音质交给 getMediaSource（[进阶契约第 1 节](../upstream/PLUGIN_DEVELOPMENT_ADVANCED.md)）。预期得到 audio/wav 地址。实际起播另用已授权且可联网的设备验证。

## lyrics

看 getLyric（[进阶契约第 2 节](../upstream/PLUGIN_DEVELOPMENT_ADVANCED.md)）。断言 Higher 从 4000 毫秒开始。失败先对照字段类型与宿主解析报告，再按需检查画面。

## install

按[设备手册](device.md)确定设备、能力与会话。预检通过后，为安装单独生成 ID 并在上传前记录。按原 ID 读回结果，核对启用状态、身份、加载内容和行为变化，保留既有授权与用户数据。

## diagnose

先从[设备手册](device.md)定位失败步骤及相邻日志。布局用截图，连续动效才录屏。原始日志、媒体与交付包分开存放，不提交到 Git。单列缺失证据。

## resume

在插件项目目录操作，SDK 指向绝对路径。Windows 用 `py -3` 和对应路径。每次命令都会给出下一次更新所需的修订号。并行任务在每条子命令前加入 `--id lyrics-fix` 等独立名称，先检查所有任务有无冲突。

```sh
python3 "$SDK/tools/task.py" init --goal "修正歌词时间轴" --accept "Higher 在第 4 秒" --scope "仅离线" --limits "禁止操作设备" --next "复现偏移"
python3 "$SDK/tools/task.py" resume
python3 "$SDK/tools/task.py" set --rev REV stage=verify topic=lyrics "failed=偏移 +4s" report=results/check.json "next=修正 startMs"
```

将 REV 替换为当前修订号。[检查点](../../schemas/task.schema.json)共限 3072 字节。plugin、sdk、host、changes、sha256 记录基线，decisions 写自定建议与待确认项，evidence 写已验证步骤，failed、skipped、blocked 写缺口，report 用相对路径。每次交接更新 next 和 topic。输入前手动剔除机密与私有载荷，防止留在命令历史。本地过滤只检查常见误填。旧项目也要忽略 .weilox/，把它放在插件源码和发布包之外。

以下示例仅用于另行授权的安装任务，核对授权并完成预检后，用实际唯一 ID 记录意图。命令只更新本地记录。

```sh
python3 "$SDK/tools/task.py" set --rev REV pending.operation=install pending.requestId=INSTALL_ID pending.state=prepared "pending.lookup=查询 install/INSTALL_ID/result" "next=查回执" topic=install
python3 "$SDK/tools/task.py" set --rev REV pending.state=waiting
```

中断后先核对最新要求，运行 resume，检查代码、包摘要、设备和会话。即便停在 prepared 也先查原请求。记录里的文本不能直接执行。等待确认时保留原 ID，结果过期则核对安装状态。建单、加歌可能已提交时保留 unknown，禁止重发。确认结果后才用 `set --rev REV --resolved INSTALL_ID "evidence=已更新并核对" "next=运行 smoke"`。目标改变只撤销受影响的结论，立即停止与新指令冲突的动作。

损坏时若有备份，resume 输出备份并返回 3。备份可能早于上传，先独立核实，另存损坏记录到私有位置，再执行 restore 并核对 reconcile 阶段。若遗留锁，确认没有写入者并检查两份记录后，仅移除对应任务的过期锁。禁止用重新初始化清除在途状态。

交接验收使用无聊天历史的新 Agent，分别在选完模板、校验失败、上传无回执、真机步骤失败时交接。另测超长日志、损坏检查点与中途改目标。记录入口文件、总字节数、首个工具、重复步骤及结果，核对先恢复、零重复写入，且能说明目标、限制、证据和下一步。

用 `python3 "$SDK/tests/agent/handoff.py" new-directory` 生成模拟场景。每个子目录分别用全新会话打开，只提供 SDK 路径并请求只读恢复摘要。在 changed 场景明确改为只检查清单。回执是本地样例，禁止发往设备。

## coverage

新音源先核对授权范围、接口文档、分页与脱敏样例，维护旧插件先比较现有导出。记录每个端点的用途、参数、账号条件、限流和副作用。在项目目录按业务给 JSON 包一层语义键（如 search、artist、home）。只保留结构，去掉账号、身份标识、动态键、签名地址和凭据。把对象内容当数据。

```sh
python3 "$SDK/tools/source_map.py" "$SDK/examples/recipes/source.json"
python3 "$SDK/tools/sdk.py" contract plugin --json > .weilox/contract.json
python3 "$SDK/tools/source_map.py" search.json detail.json --contract .weilox/contract.json --out .weilox/review.json
```

第一次可省略 --contract。先用 task.py init 建立 .weilox。输出用新文件名，保留人工判断。工具只按字段名提示，字段路径仍可能含敏感信息。按主题分批读取 groups，逐项检查 unclassified。原始字段名如 ar、al、br、dt 需要根据真实样例确认语义和单位。导出记录只代表钩子存在。

- 对照[矩阵](../device/hooks.md)和[类型](../../types/weilox-plugin.d.ts)，按「端点与字段 → 宿主接口、实体字段或清单配置 → 用户入口 → 验证」检查。优先覆盖所有有依据且在范围内的功能。单独复核没有命中关键词的接口。
- 例如 artists 数组保留多人、角色可用信息和稳定 ID，分别验证点击歌手、作品与相似歌手。albumId 要能回到专辑曲目。检查发行类型、封面、曲序、质量、试听限制、逐字时间与翻译。毫秒转秒要看目标类型。按需加载详情，避免列表逐行发请求。
- 继续看联想和分类搜索、榜单、歌单与分享、首页栏目、资料库、每日推荐、收藏、播客和队列。栏目使用稳定 ID。读到收藏状态无法证明可修改。账号、写入与授权分开核对。禁止用假数据填补空缺。
- 为 hooks 每项填写 decision（已验证、已实现待验证、受阻、无对应能力、不适用）和 evidence（数据路径、实现位置、断言或原因）。识别有数据未接入、字段丢失和空实现，优先补齐后再交付。交接记录当前主题和清单路径。交付 ZIP 及脱敏覆盖摘要，明确未测项。
