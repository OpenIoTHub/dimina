# @dimina/benchmark
[English](README.md)

Dimina 端到端渲染器基准测试。

本包预期位于：

```text
fe/packages/benchmark
```

当前的 `fe/pnpm-workspace.yaml` 已经包含 `packages/*`，因此不需要修改工作区配置。

## 测量内容

对于更新类用例，计时器运行在基准小程序的逻辑层内部：

```text
performance.now()
  -> Page.setData()
  -> service
  -> bridge
  -> @dimina/render
  -> Vue update
  -> DOM flush
  -> setData callback
  -> performance.now()
```

样本随后通过一个在 `openApp()` 之前注册的容器 API 送回 Web 宿主：

```text
wx.benchmarkReport(...)
```

不需要为了基准测试去改 Dimina 运行时。

`cold-start` 不同：Web 宿主在 `container.openApp()` 之前立即开始计时，并在基准页面到达 `onReady` 且报告就绪时停止。

这测量的是一个包已经可用的、新的 Web 小程序实例。安装包、首次绘制、首次输入和恢复，请用设备侧工具另行测量。

## 安装

在现有的 `fe/` 工作区中：

```bash
pnpm install
pnpm --filter @dimina/benchmark exec playwright install chromium
```

## 启动基准宿主

在 `fe/` 中：

```bash
pnpm --filter @dimina/benchmark dev
```

`predev` 会自动做两件事：

1. 以开发模式构建当前 `@dimina/fe-container-sdk` 的依赖图；
2. 用 Dimina 当前的编译器编译 `packages/benchmark/miniapp`，输出到 `packages/benchmark/web/public/miniapp`。

基准宿主随后可在这里访问：

```text
http://127.0.0.1:5174/
```

如果想手动查看嵌入的 Dimina 容器，在浏览器中打开该地址。

## 运行

在第二个终端中，从 `fe/` 执行：

```bash
pnpm --filter @dimina/benchmark bench
```

默认 URL：

```text
http://127.0.0.1:5174/
```

需要时可以覆盖：

```bash
DIMINA_BENCH_URL=http://127.0.0.1:5174 \
pnpm --filter @dimina/benchmark bench
```

如有需要，把 `DIMINA_BENCH_CHROMIUM` 设为本地基于 Chromium 的浏览器可执行文件路径。
若要单独观察 Web 宿主的应用级过渡，以及加载屏的最短停留，用同一构建跑两次：

```sh
DIMINA_BENCH_OUTPUT=./results/with-app-transitions pnpm --filter @dimina/benchmark bench
DIMINA_BENCH_APP_TRANSITIONS=0 DIMINA_BENCH_OUTPUT=./results/no-app-transitions pnpm --filter @dimina/benchmark bench
```

输出会记录 `appTransitions` 设置。应用内部的页面导航保持不变。

运行单个用例：

```bash
pnpm --filter @dimina/benchmark bench -- --case list-update-one-1000
```

更改结果标签：

```bash
pnpm --filter @dimina/benchmark bench -- --mode vue36-vdom
pnpm --filter @dimina/benchmark bench -- --mode vue36-vapor
```

注意：`--mode` 是**结果标签**，不是运行时开关。每个模式都要从实际包含该渲染器实现的分支、worktree 或构建中运行。

建议的对比流程：

```text
worktree A: current main / Vue 3.5 VDOM  -> --mode baseline
worktree B: Vue 3.6 VDOM                -> --mode vue36-vdom
worktree C: Vue 3.6 Vapor               -> --mode vue36-vapor
```

## 结果

生成在：

```text
packages/benchmark/results/
```

示例：

```text
results/baseline.json
results/vue36-vdom.json
results/vue36-vapor.json
```

对比两份结果文件：

```bash
pnpm --filter @dimina/benchmark compare -- \
  results/baseline.json \
  results/vue36-vapor.json
```

## 前 10 个用例

- `cold-start`
- `mount-1000-nodes`
- `set-data-primitive`
- `set-data-deep-path`
- `set-data-batch-100`
- `list-create-1000`
- `list-update-one-1000`
- `list-replace-1000`
- `wx-if-toggle-1000`
- `component-500-update`

## 控制项

```bash
DIMINA_BENCH_WARMUP=10
DIMINA_BENCH_ITERATIONS=50
DIMINA_BENCH_TIMEOUT=60000
HEADLESS=0
```

示例：

```bash
HEADLESS=0 DIMINA_BENCH_ITERATIONS=20 \
pnpm --filter @dimina/benchmark bench -- --case set-data-primitive
```

## 关于噪声

GitHub 托管的 runner 和普通开发机都有噪声。建议：

- 用中位数表示典型开销；
- 用 P95 / P99 表示尾延迟；
- 做发布判断时使用相同的浏览器版本和同一台机器；
- 下结论之前至少做三次相互独立的全套运行。

最初的基准有意做成端到端。如果发现回归，再补一个更小的、只覆盖渲染的微基准，用来定位所在层。
