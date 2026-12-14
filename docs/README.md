# Dimina documentation
[简体中文](README.zh-CN.md)

Dimina is made up of the DMCC compiler, the logic-layer and render-layer runtimes, built-in components, and containers for Android, iOS, Harmony, Web, and desktop. This directory explains how those modules work together, and it collects topical notes on capability boundaries, lifecycle, and mini program package updates.

> If you only want to run the samples, go back to the [project home](../README.md#quick-start) first. This directory is for readers who are preparing to integrate the SDK, investigating cross-platform differences, or working on the framework.

## Start from a goal

| Your goal | Read this first | Then |
| --- | --- | --- |
| Understand how Dimina works | [Architecture overview](./Architecture-Diagram.md) | [Implementation details](./Architecture-Details.md) |
| Open a mini program in Electron / Tauri / Qt / .NET | [Desktop client integration](./Desktop-Integration.md) | [Standalone window SDK](../desktop/sdk/README.md) |
| Build a desktop mini program host | [Desktop container](../desktop/README.md) | Build, run, and host capabilities |
| Generate a mini program on the Web with your own model | [Web AI mini program generation](./AI-MiniProgram-Web.md) | Local compilation, isolated preview, and the model protocol |
| Decide whether a capability is available | [Capability reference](./API-Reference.md) | The SDK integration guide for that platform |
| Investigate a failed integration, debug a multi-platform issue, or match the host's appearance | [Mini program integration and troubleshooting](./Integration-Troubleshooting.md) | The debug entry for that platform |
| Review framework behavior and where it applies | [Runtime behavior reference](./Runtime-Behavior-Review.md) | Compilation, component, storage, and network contracts |
| Launch a mini program from a Flutter host | [Flutter host integration](./Flutter-Integration.md) | [Android/iOS/Harmony sample projects](../examples/flutter/README.md) |
| Investigate page or component initialization order | [Lifecycle](./Architecture-Lifecycle.md) | `service` / `render` runtime source and tests |
| Integrate multi-mini-program switching and background retention | [Running multiple mini programs](./Multi-Mini-Program.md) | Cross-mini-program navigation APIs and each platform's AppManager |
| Compile and run a WeChat mini game | [Running WeChat mini games](./Mini-Game.md) | `game.js`, Canvas, and runtime-type propagation on the three platforms |
| Debug logic-layer JavaScript on Harmony | [Harmony JavaScript breakpoint debugging](./JavaScript-Debugging.md) | DMCC source maps and QuickJS attach |
| Investigate Canvas nodes, draw order, memory limits, or export lifecycle | [Canvas runtime architecture](./canvas-architecture.md) | compiler, service / render, and the three native export implementations |
| Integrate libpag, load Wasm, or decode video frame by frame | [WXWebAssembly](./WXWebAssembly.md) | [Video decoding](./VideoDecoder.md), in-package Brotli reads, and logic-layer WebGL Canvas |
| Integrate a built-in package or a remote update | [Mini program package updates](./MiniProgram-Update.md) | The Bundle Loader implementation on that platform |
| Integrate maps, choose a map provider, and configure a key | [Map integration](./Map-Integration.md) | Provider interfaces, platform differences, and a minimal sample |
| Extend how Android native components are hosted | [Native component hosting backends](./Native-Component-Backend.md) | Backend factory, layout and touch, lifecycle, and same-layer limits |
| Embed an H5 card, form, or chart inside a page | [Partial web-view embedding (Dimina extension)](./Web-View.md) | The embedded extension attribute, CSS size, scrolling, and the message channel |
| Review the WebSocket API, events, and platform limits | [WebSocket capabilities](./websocket-architecture.md) | The Manager and validation source on that platform |
| Investigate tap, long-press, or `label` activation behavior | [Touch events and gestures](./touch-event-architecture.md) | Gesture and component source in `components` |
| Work on the frontend framework | [Frontend project guide](../fe/README.md) | [Contribution guide](../CONTRIBUTING.md) |

## Core reading path

1. [Architecture overview](./Architecture-Diagram.md): the path from source and compiled output to each platform's container.
2. [Implementation details](./Architecture-Details.md): compiler output layout, the two-thread model, communication channels, and the page container.
3. [Lifecycle](./Architecture-Lifecycle.md): when App, page, and component calls happen, and the constraints around them.
4. [Capability reference](./API-Reference.md): support status for template tags, built-in components, APIs, and extension bridges.
5. [Running multiple mini programs](./Multi-Mini-Program.md): registering multiple runtimes, foreground and background switching, the return protocol, and retention boundaries.
6. [Running WeChat mini games](./Mini-Game.md): recognizing a mini game project, compiled output, the Canvas entry, and the current boundaries.
7. [Canvas runtime architecture](./canvas-architecture.md): legacy / node / mini game entries, DOM ownership, the operation queue, the memory budget, and export lifecycle.
8. [Mini program package updates](./MiniProgram-Update.md): built-in packages, the remote manifest, verification, installation, and `wx.getUpdateManager()`.
9. [WebSocket capabilities](./websocket-architecture.md): the public API, `SocketTask` methods, event data, connection rules, and platform limits.
10. [Touch events and gestures](./touch-event-architecture.md): how gesture events are synthesized, propagation and `catch`, `label` activation, and which container an event belongs to.
11. [Harmony JavaScript breakpoint debugging](./JavaScript-Debugging.md): QuickJS attach, virtual script paths, and source map configuration.

## Platform integration

| Platform | Logic execution environment | View container | Integration guide |
| --- | --- | --- | --- |
| Android | QuickJS | Android WebView | [Android SDK](../android/README.md) |
| iOS | JavaScriptCore | WKWebView | [iOS SDK](../iOS/README.md) |
| Harmony | QuickJS | Harmony WebView | [Harmony SDK](../harmony/dimina/README.md) |
| Web | Web Worker | Browser | [Frontend framework and container](../fe/README.md) |
| Desktop (macOS / Windows / Linux) | Web Worker | System WebView | [Standalone window SDK](../desktop/sdk/README.md) |

A Flutter application integrates the three native SDKs through the native full-screen container. See [Flutter host integration](./Flutter-Integration.md).

## Repository modules

```text
dimina/
├── fe/          # DMCC, service, render, components, and the Web container
├── android/     # Android SDK, QuickJS engine, and samples
├── iOS/         # iOS SDK and samples
├── harmony/     # Harmony SDK and samples
├── desktop/     # Desktop runtime and Electron / Tauri / Qt / .NET bindings
├── shared/      # Mini program packages and the JS SDK shared by the native hosts
├── docs/        # Architecture, capability, and mechanism notes
└── static/      # Images referenced by the README and the docs
```

## Documentation conventions

- In these documents, "logic layer" means the service runtime that runs mini program business logic and lifecycle. "Render layer" means the Vue-driven render runtime.
- `publish` is a message forwarded by the container between the logic layer and the render layer. `invoke` is a call from the logic layer or the render layer into a container capability.
- Capability tables record the implementation status currently confirmed in this repository. They are not the full WeChat Mini Program capability set. Business code should still guard calls at runtime with `wx.canIUse()`.
- The root `config.json` in a compiled-output directory is host package metadata. `main/app-config.json` is the runtime configuration DMCC generates from the mini program configuration. The two files have different jobs.

## Local verification

Commands mentioned by the frontend documents use `fe/` as the working directory:

```sh
cd fe
pnpm install
pnpm compile
pnpm test
pnpm lint
```

Before submitting a documentation change, at least confirm that relative links work and that sample paths match the current repository. After editing a capability table, run:

```sh
cd fe
pnpm --filter compiler sync:compat
git diff -- packages/compiler/src/common/compatibility-reference.js
```

Confirm that the generated file changed in step with the capability table. If capability names did not change, the generated file should stay unchanged. This check compares the compiler's compatibility hints with the [capability reference](./API-Reference.md).
