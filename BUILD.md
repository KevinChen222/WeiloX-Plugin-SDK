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
