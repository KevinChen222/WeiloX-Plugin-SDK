# 从安装到真机回归

[分步命令（Bash、zsh、CMD、PowerShell）](../device/commands.md) · [64 项钩子矩阵](../device/hooks.md) · [English](../en/device.md)

<a id="install"></a>
## 连接、预检、热更新

手动授权时先在「ADB 测试会话」页顶部选择时长，点「启动会话」，再向下打开需要的权限。会话未启动时开关为灰色。重新启动会话会重置为仅「界面读取与导航」。

1. 在 SDK 根目录操作，离线复检成品。示例用 standard、包名 out.zip、插件 ID wx_sdk_standard。创建过独立 ID 时，同步改本地计划副本和命令。记录包 SHA-256、版本、源文件变化、设备别名和原有会话、播放状态。把原始输出放进私有的 .weilox 目录。
2. 安装 Platform Tools。USB 在手机授权这一台电脑。无线用配对界面给出的地址执行 `adb pair IP:配对端口`，交互输入配对码，然后 `adb connect IP:连接端口`。从 `adb devices -l` 选唯一指定、状态为 device 的目标。emulator、USB、无线连接分别记录，两条连接也可能是同一台手机。目标不明则停下。
3. 用普通 shell UID 2000。读取 capabilities 和 session_status，核对版本与协议。提供器缺失时核对包名和已装构建，仍无则仅离线校验、手动导入。设备锁定、应用不在前台或缺登录时等用户操作。复用有效会话；需要时在设置 → 系统 → ADB 测试会话授权。自动开启要求已手动预授权、在前台、解锁且范围和插件 ID 均获准。安装需要 plugin_install。测试需要 plugin_test_read。拒绝时不要扩大范围或代点。
4. 先保存预检编号 p-… 和结果 URI，上传后读取同一 URI 的 /result。仅 ok=true、validated 且 ID、版本、安全变化符合预期才继续。对同一份文件以独立 i-… 安装。confirmation_required 时等待手机确认并重查原请求。rejected_by_user、failed 停止，request_expired 或断线先查原结果和 plugin.inspect，无法判断则标记待核实，禁止重发。
5. 只有 installed、updated 或 unchanged 加成功回执才进入核查。对比 enabled、contentSha256、plugin.capabilities 和实际搜索结果。宿主内容摘要和包文件摘要分开记录。保持 ID、版本与权限不变，把 Pulse One 依次改为 Pulse Amber 和 Pulse Violet，每次重新打包、预检、更新、查询新标题且旧标题返回空，再提交一次完全相同的包验证 unchanged。每轮换新编号，比较账号状态、变量是否仍存在和无关插件列表，不导出变量值。分别在授权的 USB 和无线连接重复。

<a id="test"></a>
## 三层证据

先查 /v1/tools、plugin.test.catalog 和 plugin.test.schema。对照 [计划结构](../../schemas/test-plan.schema.json)，由宿主校验已注册 caseId、权限和引用。目录缺项、插件未导出、缺测试数据、权限不足分别记录。新增能力先核对签名和副作用，再用原生 invoke。套件名 smoke、regression 由宿主展开，与下列显式计划不同。写操作仅在单独授权的隔离测试账号使用，歌单另需 playlist_write 及账号授权。完整套件也必须先审查，跳过无授权的写入、退出和扫码。

- contract 只验证加载、清单或导出。[基础计划](../../tests/smoke/plan.json) 另有运行时搜索断言。按命令页调用 plan.py，助手仅使用 adb，限制在示例用例，不代开会话。每次指定新的请求和输出文件。系统若无法保留 planJson 的引号或冒号，改用单例参数 `--arg plugin.test.run --extra requestId:s:NEW_ID --extra pluginId:s:wx_sdk_standard --extra caseId:s:contract.manifest`，多步链标为未验证。
- runtime 用 [专辑计划](../../tests/regression/plan.json) 替换命令里的计划路径。搜 Pulse Lab，取首个专辑引用，读取 Pulse One、解析 standard 地址及歌词。别名只绑定第一个结果，引用失效就从搜索重建，不跨插件、账号或运行复用。用 page 指定每页，参数值均为字符串。复制搜索步骤改页码为 2，断言 entityCount eq 0。故意把目录数据的 title 字段改错并复测，定位 search 的期望和实际条数，修复后同一计划换编号复测。普通拒绝或限流不做故障注入，见 [模拟场景](../../tests/regression/faults.json)。
- [实际播放](../../tests/regression/playback.json) 需人工授予 plugin_test_playback 并在 plan.py 末尾加 `--allow-playback`。此用例在协议中属于 runtime，会联网下载示例 WAV 并改变播放状态。核实 0、4、8 秒歌词、暂停恢复和原队列还原。integration 另外需要 ui_read_nav。按实时目录选 integration.ui.plugin_browse、integration.ui.search_consistency、integration.ui.playback_sync，最后一项还需播放权限。单独核对界面与播放器，无法验证的像素或声音不标为通过。

<a id="diagnostics"></a>
## 报告与故障定位

- 默认每计划 40 个 HTTP 请求，上限 200，最多 64 步。stopOnFirstFailure 与 continueOnFailure 控制普通失败。429、认证过期或验证挑战立即停，遵守完整冷却时间。v1 不含计划级采集或超时字段。此基线 ADB invoke 提供器等待约 15 秒，超时先查原请求 plugin.test.status/result，必要时取消自己的活动运行。
- report.py 接受 UTF-8 的 Bundle、含 report 的响应或[内部报告](../../schemas/test-report.schema.json)，生成新的 report.json 和 report.md。退出 0 表示报告内全部通过，1 表示失败或不完整，2 表示不可核实或文件错误。按步骤核对原计划和真实回执。保留 ID、计数、耗时、命中及日志窗口，省去自由文本、实体引用和授权数据。标识符仅用非敏感值，发布前再次审阅。原始 JSON 只在本地按步骤查字段。
- 用 plugin.logs 按窗口缩小范围。额外诊断从 capabilities 发现源，优先 trace（diagnostics），布局用 shots（screenshots），连续变化才用 video（screenrecord）。导航还需 ui_read_nav。见 [采集与可选 MCP](../upstream/ADB_AUTOMATION_GUIDE.md) 和 [测试协议](../upstream/PLUGIN_TESTING_GUIDE.md)。记录覆盖时间、标记误差、缺帧与缺失证据。MCP 需人工开启 mcp_loopback，共用目录与授权。结束时只清理自己创建的临时文件、端口和会话，确认播放恢复。交付包、脱敏摘要、未验证项分别保存。
