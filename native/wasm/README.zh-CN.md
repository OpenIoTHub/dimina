# 原生 Wasm 绑定
[English](README.md)

`dimina_wasm.cpp` 把随仓库提供的 WAMR 解释器桥接到 QuickJS 和 JavaScriptCore。`dimina_wasm_install` 在 Service SDK 加载之前运行，`dimina_wasm_dispose` 在同一条 JS 线程上、于其上下文销毁之前运行。公开的 JS 封装是 `fe/packages/service/src/core/webassembly.js`；支持的契约和集成示例见 [WXWebAssembly](../../docs/WXWebAssembly.md)。

在仓库根目录使用 CMake 3.22+、C/C++ 工具链和 Node.js 构建并运行：

```sh
cmake -S native/wasm/tests -B /tmp/dimina-wasm-tests -DCMAKE_BUILD_TYPE=Release
cmake --build /tmp/dimina-wasm-tests -j 8
node native/wasm/tests/run.mjs /tmp/dimina-wasm-tests
```

测试执行真实的 QuickJS 上下文，在 macOS 上还会执行 JavaScriptCore 上下文。每个可执行文件并发运行两个上下文，并释放这两个上下文。夹具覆盖仍然存活的共享内存、在 JS import 之前的增长与分离、函数表、trap 恢复、原始回调异常、包含 i64 的数值、多值返回结果以及可变全局变量。宿主增长回归使用导出的内存，且没有 Wasm 的 `memory.grow` 或 `memory.size` 操作码，包括那些否则会触发内存收缩的链接器辅助全局变量。它校验声明的限制、内容、零初始化、分离以及失败行为。原生加载器的布局检查还会确认：针对私有且不增长的内存，现有优化仍然启用。transfer 回归会拒绝以直接调用、原型调用和 `Reflect.apply` 对 Wasm 缓冲区调用 `transfer` 和 `transferToFixedLength`，包括增长之后重新创建的缓冲区。它还检查校验之后的普通 ArrayBuffer transfer、校验或编译之后的 Wasm 缓冲区切片与增长、应用对 WeakSet 原型的修改，以及拆除时最终的缓冲区分离。`fixtures/*.wat` 是已检入二进制的可读源码；编辑它们时用 WABT 的 `wat2wasm` 重新生成。

要测试完整的 libpag 包，把确切版本下载到临时目录，并传入解压后的包目录：

```sh
mkdir -p /tmp/dimina-libpag
npm pack libpag-miniprogram@4.5.85 --pack-destination /tmp/dimina-libpag
tar -xzf /tmp/dimina-libpag/libpag-miniprogram-4.5.85.tgz -C /tmp/dimina-libpag
node native/wasm/tests/run.mjs /tmp/dimina-wasm-tests /tmp/dimina-libpag/package
```

可选的第三个参数是已构建的 Service SDK `service.js`。这会走它真实的 `modDefine` / `modRequire` 导入路径，在导入 libpag 之前检查能力，然后初始化 PAG、解析红色 PAG 夹具，并强制进行 48 MiB 的堆增长。原生 I/O 和浏览器渲染不在这个宿主测试的范围内：它的文件适配器从包内实际的 Brotli 文件提供字节，并对照未压缩的二进制进行校验。不会把任何 WebGL 调用或视频解码模拟成一次成功的渲染。

`fixtures/red.pag` 来自 [Tencent/libpag assets/red.pag](https://github.com/Tencent/libpag/blob/main/assets/red.pag)，许可证为 [Apache-2.0](https://github.com/Tencent/libpag/blob/main/LICENSE.txt)。小型 Wasm 夹具是为 Dimina 编写的。libpag 的 JS 与 Wasm 包是外部测试输入，并未随本仓库提供。

可以用下面的命令检查 Harmony 实际的 ArkTS 包解析器 / 文件桥接：

```sh
node --test harmony/scripts/wasm-package.test.mjs
```

Android 和 iOS 的包读取测试位于各自现有的 `FileSystemCacheTest` / `DMPFileSystemCacheTests` 套件中。目标设备上的 WebGL 渲染和视频播放需要单独的集成验证；宿主测试成功并不能确立那些结果。

启动检查要求在 Service SDK 之前安装原生引擎。缓冲区检查要求在 JS import 之前，以及应用拆除期间，在 QuickJS 和 JavaScriptCore 中都完成分离。包加载必须对 `/utils/module.wasm.br` 使用包解析器，而编译器资源检查要求业务 Wasm 文件和 npm Wasm 文件都作为二进制资源保留下来。

原生 transfer 防护必须以 `TypeError` 拒绝转移 Wasm 内存缓冲区。校验和编译会取得相互独立的输入快照，因此普通缓冲区仍然可以转移，Wasm 内存在此之后仍然可以增长。输入检查会拒绝无效的模块字节，并且不会查阅源缓冲区的 constructor 或 species。

加载器必须保留导出内存所声明的初始大小和最大大小，包括带有链接器辅助全局变量的模块。宿主增长夹具声明的初始大小为 1 页、最大为 4 页；即使没有 Wasm 内存指令，增长也必须仍然可用。私有夹具对不增长的内存保留 128 字节、单页的优化。
