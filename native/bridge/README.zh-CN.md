# 二进制文件桥接
[English](README.md)

原生引擎声明 `DiminaServiceBridge.fileBinarySupported`。Service 文件适配器随后直接传递 ArrayBuffer，包括类型化数组或 DataView 中选定的字节范围。较旧的引擎在共享原生编解码器可用时，继续接收现有的 Base64 载荷。

Android 在结构化的 `JSONObject` 消息和 `JSValue.NATIVE` 返回值中使用 `ByteArray`。Harmony 将文件操作保留在 ArkTS Worker 中，并通过 N-API 转换消息。两者使用相同的 QuickJS 转换和直接的 `onMessage` 调用。iOS 使用 `Data` 以及带有自有原生分配的 JavaScriptCore ArrayBuffer。

桥接通过复制字节来确立所有权。排队的消息包含原生值，从不包含 JS 运行时句柄；每个目的地都在持有该 JS 线程的一侧创建自己的 ArrayBuffer。文件数据不经过 Base64、JSON 或生成的回调源码。现有的脚本队列和回调队列保持原来的顺序。

在仓库根目录运行共享的 QuickJS 测试：

```sh
cmake -S native/bridge/tests -B /tmp/dimina-bridge-tests -DCMAKE_BUILD_TYPE=Release
cmake --build /tmp/dimina-bridge-tests -j
ctest --test-dir /tmp/dimina-bridge-tests --output-on-failure
```

若要纳入宿主 N-API 集成测试，配置时加上 `-DNODE_INCLUDE_DIR=/path/to/node/include/node`。这会通过 Node 和 QuickJS 演练生产环境的 N-API 转换；它不能代替 Harmony SDK 构建或真机运行。

测试覆盖 8 MiB 载荷、相互独立的字节所有权、嵌套缓冲区与空缓冲区、UTF-16 字符串、直接回调以及转换错误。平台回归测试位于 `DMPFileSystemCacheTests`、`QuickJSEngineTest`、`FileSystemCacheTest` 和 `harmony/scripts/file-binary.test.mjs`。
