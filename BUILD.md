# Building the offline tools · 构建离线工具

The complete distribution uses Python 3.10+ (standard library) and Java 17. Plugin authors can keep Android tooling off their machines. The following instructions rebuild that distribution from source.

完整包只需要 Python 3.10+ 标准库和 Java 17。下面的步骤用于从源码重建发行包。建议在一次性 Linux 编译环境中执行，避免占用日常 Android 工程的缓存。

## Rebuild / 从源码构建

Use a clean Linux checkout with Git, JDK 17, Python 3.10+, Android SDK Platform 36, Build Tools and access to Gradle and Maven repositories. Set ANDROID_HOME. Start at the SDK repository root, with an unused sibling directory for the upstream clone. No APK signing key is needed.

准备干净的 Linux 环境，安装 Git、JDK 17、Python 3.10+、Android SDK Platform 36 和 Build Tools，配置 ANDROID_HOME 并允许 Gradle 下载依赖。从 SDK 根目录执行，确保旁边没有同名宿主目录。无需签名密钥。

```bash
set -eu
SDK="$PWD"
PIN=$(python3 -c 'import json; print(json.load(open("sdk-manifest.json"))["upstreamCommit"])')
git clone --no-checkout https://github.com/KevinChen222/WeiloX.git ../WeiloX-build
git -C ../WeiloX-build checkout --detach "$PIN"
python3 tools/build/sync.py ../WeiloX-build
export SDK_INPUTS="$(mktemp)"
trap 'unlink "$SDK_INPUTS"' EXIT
(cd ../WeiloX-build && bash gradlew --no-daemon --console=plain -I "$SDK/tools/build/export.gradle" :core:plugin-runtime:exportSdkInputs)
python3 tools/build/runtime.py "$SDK_INPUTS"
python3 tools/sdk.py verify templates/standard/plugin
python3 tools/build/dist.py
(cd dist && sha256sum -c SHA256SUMS)
```

Use an empty tools/runtime directory for every build. The exporter reads the upstream verifier classpath, Java resources and QuickJS JVM artifact. Only production host classes, sandbox scripts and the allowlisted dependencies in [runtime.py](tools/build/runtime.py) enter the tool bundle. Java loads a specific native library for the detected architecture. Check [compatibility](compatibility.json) before relying on a platform. [Notices](NOTICE.md) list the corresponding source.

每次构建都使用空的 tools/runtime 目录。导出器读取宿主实际类路径和生成的沙箱脚本。发行包只选用宿主生产类、沙箱脚本和明确列出的依赖。工具清单逐项记录 SHA-256，来源见[许可声明](NOTICE.md)。发行脚本只收录 Git 跟踪的源码以及运行库清单中的文件，请使用干净的 SDK 提交构建。

## Maintainer checks / 维护者检查

```sh
python3 tools/build/sync.py
python3 -m unittest discover -s tests/agent
python3 -m unittest discover -s tests/device
python3 -m unittest discover -s tests/offline
node tests/templates/check.cjs
(cd templates/typescript && npm ci --ignore-scripts && npm run build)
git diff --exit-code -- templates/typescript/plugin
```

Node and npm are optional for plugin authors. TypeScript uses the pinned compiler from the lockfile. Verify the generated JS separately in QuickJS. Device tests require a compatible app and explicit device authorization. Neither CI nor the offline commands connect to a phone.

普通 JS 插件无需安装 Node。TypeScript 开发和样例行为检查需要 Node 和 npm。编译后的 JS 还需独立通过 QuickJS。自动构建流程不连接手机。真机联调见[中文指南](docs/zh-CN/device.md)。

## Synchronization and review / 契约同步

The SDK checks the public WeiloX main branch weekly. The sync workflow can also target a specific upstream branch or full SHA. It reads Git objects, skips builds without the test framework, and compares contract hashes plus the watched host trees. The sync job never runs upstream code. It can push a candidate branch and request a PR. If repository policy blocks PR creation, the job reports the review link and fails without updating main. Review the candidate and dispatch the validation workflow on that branch. Use the last successful published archive until a reviewed candidate passes.

SDK 每周读取一次上游 main，也可手动指定分支或完整提交。同步仅处理来源清单允许的契约文件，保留 SDK 手写内容。权限不足时工作流会保留候选分支并在摘要里给出创建 PR 的链接。审核上游构建脚本、接口变化和迁移说明后，在候选分支上手动运行验证工作流。只有维护者确认的候选包才可作为 Release 附件发布。构建或同步失败时继续使用上一份已验证的发行包。

To review locally, start from a clean SDK branch with the target object present in a separate host clone.

```sh
python3 tools/build/sync.py ../WeiloX-build --commit "$PIN" --write
git diff --stat
python3 tools/build/sync.py ../WeiloX-build
```

Compare upstream and SDK behavior before release. Run the same positive and negative inputs through the upstream Gradle verifier, the packaged SDK and authorized device preview. Track ID, version, capabilities, failure category and actual platform coverage. Do not infer device success from local verification. Treat incompatible changes as major releases, additive changes as minor and corrections as patches. Keep preview tags separate from stable tags.
