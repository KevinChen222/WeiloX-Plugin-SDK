# Native ADB / 原生 ADB

Examples, not device certification. Run blocks separately. Replace SERIAL, package path and plugin ID. Use a fresh suffix in every new operation, persist it before sending and reuse it for lookups. Never paste this entire page into a shell.

以下为示例，实测范围见兼容矩阵。按段执行。替换设备、包路径和插件 ID。每次新操作换一组唯一后缀，发送前保存，查询沿用原编号。不要整页执行。

## Bash / zsh

```sh
adb devices -l
SERIAL='YOUR_SERIAL'
FILE='./out.zip'
D=content://com.amplayer.navidrome.debug
P=content://com.amplayer.navidrome.plugins/v1
ID=wx_sdk_standard
R=$(python3 -c 'import uuid;print(uuid.uuid4().hex)')
echo "$R"
umask 077
mkdir -p .weilox
adb -s "$SERIAL" shell content read --uri "$D/v1/capabilities"
adb -s "$SERIAL" shell content call --uri "$D" --method session_status
```

Only if inactive, explicitly authorized and preconfigured on device / 仅在无会话且已获授权并预先配置时启动。Remove unneeded scopes / 去掉不需要的权限。

```sh
adb -s "$SERIAL" shell content call --uri "$D" --method start_session --extra durationMin:s:15 --extra scopes:s:plugin_install,plugin_test_read
```

Discover and preview / 先发现，再预检。

```sh
adb -s "$SERIAL" shell content read --uri "$D/v1/tools" > ".weilox/$R-tools.json"
adb -s "$SERIAL" exec-in "content write --uri $P/preview/p-$R" < "$FILE"
adb -s "$SERIAL" shell content read --uri "$P/preview/p-$R/result"
```

Only after validated + approved / 仅在预检通过且已获安装授权后执行。Reread the last URI after confirmation / 手机确认后重读最后的 URI。

```sh
adb -s "$SERIAL" exec-in "content write --uri $P/install/i-$R" < "$FILE"
adb -s "$SERIAL" shell content read --uri "$P/install/i-$R/result"
```

Inspect, discover and run a reviewed plan / 核实安装，按目录核对计划后运行。Use simple IDs only / 变量仅填安全标识符。

```sh
invoke_plugin() {
  adb -s "$SERIAL" shell content call --uri "$D" --method invoke --arg "$@"
}
invoke_plugin plugin.list --extra requestId:s:l-$R
invoke_plugin plugin.inspect --extra requestId:s:x-$R --extra pluginId:s:$ID
invoke_plugin plugin.capabilities --extra requestId:s:c-$R --extra pluginId:s:$ID
invoke_plugin plugin.test.catalog --extra requestId:s:k-$R > ".weilox/$R-catalog.txt"
invoke_plugin plugin.test.schema --extra requestId:s:h-$R > ".weilox/$R-schema.txt"
```

```sh
python3 tools/device/plan.py "$SERIAL" "s-$R" tests/smoke/plan.json ".weilox/$R-raw.txt"
python3 tools/device/report.py ".weilox/$R-raw.txt" ".weilox/$R-safe" --step search --request "s-$R" --plan tests/smoke/plan.json
```

Optional alternative, host-defined suite / 可选的内置套件，先审核目录全部用例。

```sh
invoke_plugin plugin.test.suite --extra requestId:s:b-$R --extra pluginId:s:$ID --extra suite:s:smoke --extra query:s:Pulse --extra maxHttpRequests:s:12
```

Recover s-$R, new request ID per query / 恢复原 s-$R，每次查询使用新编号。

```sh
Q=$(python3 -c 'import uuid;print(uuid.uuid4().hex)')
invoke_plugin plugin.test.status --extra requestId:s:u-$Q --extra targetRequestId:s:s-$R
invoke_plugin plugin.test.result --extra requestId:s:r-$Q --extra targetRequestId:s:s-$R > ".weilox/$Q-result.txt"
invoke_plugin plugin.test.report --extra requestId:s:m-$Q --extra targetRequestId:s:s-$R --extra format:s:both > ".weilox/$Q-report.txt"
python3 tools/device/report.py ".weilox/$Q-result.txt" ".weilox/$Q-safe" --request "s-$R" --plan tests/smoke/plan.json
```

Optional, set START and END to the step's logWindowStartMs and logWindowEndMs / 可选，先用步骤日志窗口的毫秒值设置 START 和 END。

```sh
invoke_plugin plugin.logs --extra requestId:s:g-$Q --extra pluginId:s:$ID --extra startMs:s:$START --extra endMs:s:$END --extra limit:s:20 > ".weilox/$Q-logs.txt"
```

Only to cancel your own active run / 仅取消本次正在执行的任务。

```sh
invoke_plugin plugin.test.cancel --extra requestId:s:a-$Q --extra targetRequestId:s:s-$R
```

Only for the same session you started / 确认当前会话仍是本次创建的会话后才关闭。

```sh
adb -s "$SERIAL" shell content call --uri "$D" --method stop_session
```

## Windows CMD

Interactive shell. For .bat use %%i. Use input redirection for bytes and exec-out for binary output. / 在交互式 CMD 使用，批处理改为 %%i。输入重定向传输原始字节，二进制输出使用 exec-out。

```bat
adb devices -l
set "SERIAL=YOUR_SERIAL"
set "FILE=out.zip"
for /f %i in ('py -3 -c "import uuid;print(uuid.uuid4().hex)"') do set "R=%i"
echo %R%
if not exist .weilox mkdir .weilox
set "D=content://com.amplayer.navidrome.debug"
set "P=content://com.amplayer.navidrome.plugins/v1"
adb -s "%SERIAL%" shell content read --uri %D%/v1/capabilities
adb -s "%SERIAL%" shell content call --uri %D% --method session_status
```

Inactive + pre-authorized only / 仅无会话且已经预授权。

```bat
adb -s "%SERIAL%" shell content call --uri %D% --method start_session --extra durationMin:s:15 --extra scopes:s:plugin_install,plugin_test_read
```

```bat
adb -s "%SERIAL%" shell content read --uri %D%/v1/tools
adb -s "%SERIAL%" exec-in "content write --uri %P%/preview/p-%R%" < "%FILE%"
adb -s "%SERIAL%" shell content read --uri %P%/preview/p-%R%/result
```

Validated + approved only / 仅预检通过且获安装授权。

```bat
adb -s "%SERIAL%" exec-in "content write --uri %P%/install/i-%R%" < "%FILE%"
adb -s "%SERIAL%" shell content read --uri %P%/install/i-%R%/result
```

After confirmation / 确认后核实并测试。

```bat
adb -s "%SERIAL%" shell content call --uri %D% --method invoke --arg plugin.inspect --extra requestId:s:x-%R% --extra pluginId:s:wx_sdk_standard
adb -s "%SERIAL%" shell content call --uri %D% --method invoke --arg plugin.test.catalog --extra requestId:s:k-%R% > ".weilox\%R%-catalog.txt"
py -3 tools/device/plan.py "%SERIAL%" s-%R% tests/smoke/plan.json ".weilox\%R%-raw.txt"
py -3 tools/device/report.py ".weilox\%R%-raw.txt" ".weilox\%R%-safe" --request "s-%R%" --plan tests/smoke/plan.json
adb -s "%SERIAL%" shell content call --uri %D% --method invoke --arg plugin.test.result --extra requestId:s:r-%R% --extra targetRequestId:s:s-%R%
```

## PowerShell

Use cmd for binary redirection across PowerShell versions. Set FILE to a trusted simple relative path. / 跨版本使用 cmd 处理字节流，FILE 设为可信简单相对路径。避免 Get-Content 或文本管道。

```powershell
adb devices -l
$env:SERIAL='YOUR_SERIAL'
$env:FILE='out.zip'
$env:R=[guid]::NewGuid().ToString('N')
$env:R
New-Item -ItemType Directory .weilox -Force | Out-Null
$D='content://com.amplayer.navidrome.debug'
$env:P='content://com.amplayer.navidrome.plugins/v1'
adb -s $env:SERIAL shell content read --uri "$D/v1/capabilities"
adb -s $env:SERIAL shell content call --uri $D --method session_status
```

Inactive + pre-authorized only / 仅无会话且已经预授权。

```powershell
adb -s $env:SERIAL shell content call --uri $D --method start_session --extra durationMin:s:15 --extra 'scopes:s:plugin_install,plugin_test_read'
```

```powershell
adb -s $env:SERIAL shell content read --uri "$D/v1/tools"
cmd /d /c 'adb -s "%SERIAL%" exec-in "content write --uri %P%/preview/p-%R%" < "%FILE%"'
adb -s $env:SERIAL shell content read --uri "$env:P/preview/p-$env:R/result"
```

Validated + approved only / 仅预检通过且获安装授权。

```powershell
cmd /d /c 'adb -s "%SERIAL%" exec-in "content write --uri %P%/install/i-%R%" < "%FILE%"'
adb -s $env:SERIAL shell content read --uri "$env:P/install/i-$env:R/result"
```

After confirmation / 确认后核实并测试。

```powershell
adb -s $env:SERIAL shell content call --uri $D --method invoke --arg plugin.inspect --extra "requestId:s:x-$env:R" --extra pluginId:s:wx_sdk_standard
adb -s $env:SERIAL shell content call --uri $D --method invoke --arg plugin.test.catalog --extra "requestId:s:k-$env:R" > ".weilox/$env:R-catalog.txt"
py -3 tools/device/plan.py $env:SERIAL "s-$env:R" tests/smoke/plan.json ".weilox/$env:R-raw.txt"
py -3 tools/device/report.py ".weilox/$env:R-raw.txt" ".weilox/$env:R-safe" --request "s-$env:R" --plan tests/smoke/plan.json
adb -s $env:SERIAL shell content call --uri $D --method invoke --arg plugin.test.result --extra "requestId:s:r-$env:R" --extra "targetRequestId:s:s-$env:R"
```

## Android rejecting planJson / Android 拒绝 JSON 参数

On SM-S926U, content call returned “Binding not well formed” for unescaped colons. Use tools/device/plan.py to escape them. Both multi-step plans passed with escaping. Check the original request first. The standard ZIP also exposes the album through its home hero. From Bash or zsh with D, SERIAL and ID set above, issue each step separately. Use fresh request IDs and replace ALBUM_REF and SONG_REF with the corresponding emittedEntityRefs from this session. Do not reuse references across plugins or accounts.

三星实测用 tools/device/plan.py 转义冒号后多步计划通过。出现上述错误时先查原请求。按下面的顺序单独调用，使用新的请求编号。确认首页首项是专辑后，取其引用替换 ALBUM_REF。专辑应为 lab 且有一首曲目，再取该曲目引用替换 SONG_REF。不要把搜索到的歌曲引用当成专辑。每次检查步骤状态和实际条数。最后一行会真实播放，须另外授权。

```sh
run_case() {
  adb -s "$SERIAL" shell content call --uri "$D" --method invoke --arg plugin.test.run \
    --extra "requestId:s:$1" --extra "pluginId:s:$ID" --extra "caseId:s:$2" --extra "$3"
}
run_case "search-$R" runtime.hook.search query:s:Pulse
run_case "home-$R" runtime.hook.getHomeSections query:s:Pulse
run_case "album-$R" runtime.hook.getAlbumInfo entityRef:s:ALBUM_REF
run_case "lyrics-$R" runtime.lyrics.parse entityRef:s:SONG_REF
run_case "play-$R" runtime.playback.e2e entityRef:s:SONG_REF
```
