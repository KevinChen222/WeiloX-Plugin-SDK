# WeiloX Plugin SDK · Notices / 许可与来源

## SDK and upstream source / 软件和源码

WeiloX Plugin SDK contributors distribute the SDK under the [GNU GPL version 3 or later](LICENSE) (`GPL-3.0-or-later`), following [WeiloX](https://github.com/KevinChen222/WeiloX). This includes the SDK templates, the original Pulse icon in [standard](templates/standard/plugin/icon.png), and the synthesized [test recording](examples/recipes/tone.wav) and [generator](examples/recipes/tone.py). The dependencies below retain their own notices.

SDK 沿用 WeiloX 的 GPL-3.0-or-later 许可，涵盖模板、自制 Pulse 图标、测试音及生成脚本。官方示例、示例图标、类型、清单和上游文档来自 [WeiloX 的对应提交](https://github.com/KevinChen222/WeiloX/tree/99f594891241713e0cfc50b1933d0bbb9a1d2a0f)。[来源清单](sdk-manifest.json) 记录具体文件、原始摘要和 SDK 摘要。同步工具调整了文档链接、示例类型引用和清单路径。

The [SDK release tags](https://github.com/KevinChen222/WeiloX-Plugin-SDK/tags) include the SDK source, [snapshot adapter](tools/build/sync.py), [Gradle export script](tools/build/export.gradle) and [runtime assembly script](tools/build/runtime.py). The corresponding [WeiloX source archive](https://github.com/KevinChen222/WeiloX/archive/99f594891241713e0cfc50b1933d0bbb9a1d2a0f.zip) includes the verifier, contract tester, packer, Gradle build logic, sandbox scripts and the common, model, source and plugin-runtime classes used in `weilox.jar`. The assembly script selects compiled classes and JS resources and repackages them for desktop use. Synced guides and demo files include path adjustments for the SDK directory structure.

发行包中 `tools/runtime/runtime.json` 列出 JAR 坐标、原生库和文件校验值。以下链接提供对应源码，许可原文随包放在 [third-party](third-party)。只有从源码重建工具才需要宿主的 Android 编译环境。

## JVM artifacts / JVM 依赖

The links in the first column point to Maven Central source archives for the versions bundled with this release. The build copies the seven Maven JARs unchanged.

| Component and source | Attribution | License and notices |
| --- | --- | --- |
| [jsoup 1.24.1](https://repo.maven.apache.org/maven2/org/jsoup/jsoup/1.24.1/jsoup-1.24.1-sources.jar) | Jonathan Hedley | [MIT, from META-INF/jsoup/LICENSE](third-party/jsoup-LICENSE.txt) |
| [kotlin-stdlib 2.3.21](https://repo.maven.apache.org/maven2/org/jetbrains/kotlin/kotlin-stdlib/2.3.21/kotlin-stdlib-2.3.21-sources.jar) | JetBrains and Kotlin contributors | [Apache-2.0](third-party/Kotlin-LICENSE.txt), [copyright](third-party/Kotlin-COPYRIGHT.txt), [upstream compiler notice](third-party/Kotlin-NOTICE.txt) |
| [kotlinx-collections-immutable-jvm 0.5.2](https://repo.maven.apache.org/maven2/org/jetbrains/kotlinx/kotlinx-collections-immutable-jvm/0.5.2/kotlinx-collections-immutable-jvm-0.5.2-sources.jar) | JetBrains and contributors | [Apache-2.0](third-party/Kotlin-LICENSE.txt) |
| [kotlinx-coroutines-core-jvm 1.10.2](https://repo.maven.apache.org/maven2/org/jetbrains/kotlinx/kotlinx-coroutines-core-jvm/1.10.2/kotlinx-coroutines-core-jvm-1.10.2-sources.jar) | JetBrains and contributors | [Apache-2.0](third-party/Kotlin-LICENSE.txt), [notice](third-party/kotlinx.coroutines-NOTICE.txt) |
| [kotlinx-serialization-core-jvm 1.10.0](https://repo.maven.apache.org/maven2/org/jetbrains/kotlinx/kotlinx-serialization-core-jvm/1.10.0/kotlinx-serialization-core-jvm-1.10.0-sources.jar) | JetBrains and contributors | [Apache-2.0](third-party/Kotlin-LICENSE.txt), [notice](third-party/kotlinx.serialization-NOTICE.txt) |
| [kotlinx-serialization-json-jvm 1.10.0](https://repo.maven.apache.org/maven2/org/jetbrains/kotlinx/kotlinx-serialization-json-jvm/1.10.0/kotlinx-serialization-json-jvm-1.10.0-sources.jar) | JetBrains and contributors | [Apache-2.0](third-party/Kotlin-LICENSE.txt), [notice](third-party/kotlinx.serialization-NOTICE.txt) |
| [quickjs-kt-jvm 1.0.5](https://repo.maven.apache.org/maven2/io/github/dokar3/quickjs-kt-jvm/1.0.5/quickjs-kt-jvm-1.0.5-sources.jar) | Copyright 2024 dokar3 | [Apache-2.0](third-party/quickjs-kt-LICENSE.txt) |

[Kotlin’s source inventory](https://github.com/JetBrains/kotlin/blob/v2.3.21/license/README.md) attributes parts of the common and JVM standard library to GWT (© 2007–08 Google Inc.) and Guava (© 2011 The Guava Authors), both under [Apache-2.0](third-party/Kotlin-LICENSE.txt), [ThreeTen backport](third-party/threetenbp_license.txt) (Stephen Colebourne and Michael Nascimento Santos, BSD-3-Clause) and [Boost math functions](third-party/boost_LICENSE.txt) (Copyright Eric Ford & Hubert Holin 2001, BSL-1.0). The SDK includes the JVM standard library. The Kotlin compiler is a build dependency.

## Native code / 原生库

The runtime extracts the Linux x64/arm64, macOS x64/arm64 and Windows x64 JNI libraries from the same quickjs-kt-jvm JAR. The [native build](https://github.com/dokar3/quickjs-kt/blob/v1.0.5/quickjs/native/CMakeLists.txt) uses the following sources. To obtain the bindings with both submodules, run `git clone --branch v1.0.5 --recurse-submodules https://github.com/dokar3/quickjs-kt.git`.

- [QuickJS 2025-09-13](https://github.com/bellard/quickjs/tree/f1139494d18a2053630c5ed3384a42bb70db3c53) · [MIT](third-party/QuickJS-LICENSE.txt). Copyright (c) 2017–2025 Fabrice Bellard and Charlie Gordon. The dtoa implementation is copyright (c) 2024 Fabrice Bellard.
- [c-vector](https://github.com/eteran/c-vector/tree/774773d4cb1e66dd736e90e7f482d4f22af464c6) · [MIT](third-party/c-vector-LICENSE.txt), Copyright (c) 2015 Evan Teran.
- [Windows winpthreads](https://github.com/dokar3/quickjs-kt/tree/v1.0.5/quickjs/native/winpthreads) · [mingw-w64 and Lockless Inc. notices](third-party/winpthreads-COPYING.txt).

## Rebuild / 从源码构建工具

Use a clean SDK source checkout and the corresponding WeiloX source tree, JDK 17 and the [host build prerequisites](https://github.com/KevinChen222/WeiloX/blob/99f594891241713e0cfc50b1933d0bbb9a1d2a0f/DEVELOPER_GUIDE.md). From the SDK root, set `HOST` to the absolute path of the extracted WeiloX source. The output directory `tools/runtime` must be empty or absent.

在独立的 SDK 源码目录执行以下 Bash 命令。将 HOST 设为上文宿主源码解压目录的绝对路径。Gradle 解析依赖需要联网或已经准备好缓存。

```bash
SDK="$PWD"
export SDK_INPUTS="$(mktemp)"
(
  cd "$HOST" &&
  bash ./gradlew --no-configuration-cache -I "$SDK/tools/build/export.gradle" :core:plugin-runtime:exportSdkInputs
) && python3 tools/build/runtime.py "$SDK_INPUTS"
```
