# Dimina Desktop
[简体中文](README.zh-CN.md)

A desktop mini program host based on MyGo. It reuses DMCC, Service, Render, and the Web container, runs mini programs through the system WebView, and provides standalone windows and local system capabilities.

To open a standalone mini program window from an existing Electron, Tauri, Qt, or .NET client, use the [desktop window SDK](./sdk/README.md). You do not need to implement a resource server or a mini program bridge yourself.

## Build and run

Requires Go **1.27.3+**, Node.js **22.22.3+**, pnpm **12.2.0+**, and stable Rust (including Cargo). MyGo is pinned to `v0.9.0`.

Prepare frontend dependencies and sample output the first time:

```sh
cd fe
pnpm install
pnpm compile
cd ..
./script/build_and_run.sh
```

macOS output is at `desktop/build/darwin-arm64/Dimina Desktop.app` or `darwin-amd64/`. `./script/build_and_run.sh --build-only` builds only.

The build script prefers the Go binary named by `GO_BIN`, then `go` at `.build/toolchains/go/bin/go` in the repository if that file exists, and otherwise `go` on `PATH`. It does not install or modify the system toolchain.

Cross-platform builds:

```sh
cd fe
node ../desktop/scripts/build.mjs --platform=windows/amd64
node ../desktop/scripts/build.mjs --platform=linux/amd64
```

Windows needs the WebView2 Runtime. Linux needs GTK 3, WebKitGTK 4.1, and system D-Bus / BlueZ. The Bluetooth helper is packaged with the runtime, so integrators do not need to install Rust. Building the helper from source also requires `pkg-config` and the D-Bus development packages on Linux, and the MSVC toolchain on Windows. A cross-platform build needs the corresponding Rust target and linker. You can also build on the target platform itself. The script only produces a runnable artifact. Building a DMG, a Windows installer, or distributing through a store requires separate packaging and code-signing configuration.

## Usage

- Open a built-in sample from the app list. Opening the same mini program again activates the existing window.
- When importing a mini program, choose a **Dimina compiled-output directory** that contains `main/app-config.json` and `main/logic.js`. Mini program source and original WeChat wxapkg packages are not executed directly.
- Imported files are copied into the host data directory. The limit is 256 MiB / 20000 files, and symbolic links are rejected. An already imported version is not overwritten.
- Mini program windows can be resized. Hiding, minimizing, and restoring a window notifies the runtime of foreground and background state.
- A mini program window hides the system title bar and the traffic lights. Drag from the navigation bar at the top of the page, and close with the capsule button. The app list keeps the system window controls.
- Desktop mini programs do not reserve a mobile status bar. The navigation bar is 44px high, the title and capsule are centered, and page content starts below the navigation bar.
- The native window is shown after the loading-screen image, fonts, and layout are ready. On close, it waits for the window to hide, then cleans up the mini program and closes the window. A standalone window does not play the container's full-screen enter and exit animations. In-page navigation keeps its existing animation.

## Host capabilities in place

| Capability | Implementation |
| --- | --- |
| Window and pages | One window per mini program. Page navigation continues to be handled by the existing runtime |
| HTTP and file transfer | `wx.request`, `wx.downloadFile`, and `wx.uploadFile` use Go HTTP. Upload supports progress, response headers, and cancellation |
| TCP / UDP | `wx.createTCPSocket` and `wx.createUDPSocket`. System sockets, binary messages, ongoing events, and listener removal. UDP `bind()` returns the port synchronously |
| WebSocket | Uses the WebView implementation of `wx.connectSocket` / `SocketTask` |
| Scan | `wx.scanCode`. A separate scan window, the system camera permission, QR code and barcode recognition, and image recognition. Cancellation and `onlyFromCamera` are supported |
| BLE | System adapter, discovery, connection, service and characteristic queries, read and write, notifications, RSSI / MTU queries, and ongoing events. Connections and subscriptions are managed per window |
| Clipboard | `wx.setClipboardData` and `wx.getClipboardData` |
| File selection | `wx.chooseMessageFile`. Selected files are provided through temporary resource URLs and revoked after the mini program closes |
| Storage | Synchronous and asynchronous set/get/remove/clearStorage and getStorageInfo, persisted by appId |
| System information | Host platform, architecture, and the runtime viewport. A size change updates the synchronous snapshot first, then notifies `Page.onResize` |

Synchronous storage, socket object methods, and Bluetooth event registration issue synchronous HTTP requests only on the worker thread, so listener registration and call order are preserved. The host returns after the atomic write completes, and a failed write is thrown to the business code. Existing synchronous snapshot APIs, such as system information, do not go through this channel. `wx.canIUse` queries desktop capabilities. Other synchronous APIs return an explicit unsupported result. Closing a window cancels requests, transfers, Bluetooth subscriptions, and connections, closes sockets, and revokes file authorization.

Each launch listens only on a random port of `127.0.0.1`, and resource URLs carry a random prefix. A release build embeds the frontend and the sample output already present for that build. Vite or a proxy service is not required. After changing sample source, run `pnpm compile` again before building the desktop package.

## Identity and runtime boundaries

Go determines the appId from the window that actually made the call. Business code cannot access another mini program's storage by passing a different appId. The synchronous endpoint and temporary authorization for selected files are also bound to the window lifetime. A MyGo session isolates browser storage. Go storage is split into directories by appId.

This host is for approved local packages and built-in samples. **A same-origin iframe plus a Worker is not a complete sandbox for malicious third-party code.** There is no network-domain allowlist, no arbitrary filesystem API, no forced exclusive process, and no CPU or memory quota. Returning from a cross-mini-program jump is not supported, so that host privileges for two appIds are not mixed in the same window. WeChat login, payment, classic Bluetooth, BLE peripheral mode, actively setting MTU, the Android-only `TCPSocket.bindWifi`, and mDNS service discovery have no built-in desktop implementation yet. BLE MTU is negotiated by the system. Upload accepts only file URLs selected or downloaded by the current window. Download does not yet support a specified `filePath`. Component behavior depends on the target system WebView.

Host data is stored in `dimina-desktop/` under the system user configuration directory. That directory contains `packages/`, `storage/`, a per-window `tmp/` that is cleaned up, and `desktop.log`. Set `DIMINA_DESKTOP_DEBUG=1` to enable the Web Inspector.

## Verification

The mobile API compatibility list and the desktop handler-name check share the public API reference. After editing the list, run `node desktop/scripts/sync-mobile-apis.mjs` first. `node desktop/scripts/sync-mobile-apis.mjs --check` checks the generated result, and the desktop build runs that check as well.

Build the frontend first, then run the backend tests:

```sh
cd desktop
go test -race ./...
cd ../fe
pnpm --filter @dimina/service exec vitest run __tests__/synchronous-api.spec.js
pnpm --filter @dimina/fe-container-sdk exec vitest run __tests__/system-info-viewport.spec.ts
pnpm --filter @dimina/fe-container-sdk typecheck
```
