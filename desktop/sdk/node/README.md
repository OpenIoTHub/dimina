# @dimina/desktop-sdk
[简体中文](README.zh-CN.md)

Dimina standalone-window container SDK for the Node.js / Electron main process and for Tauri frontends. The Node/Electron entry has no npm runtime dependencies and uses the matching desktop runtime. It does not download or install a runtime on its own.

```js
import { Dimina } from '@dimina/desktop-sdk'

const desktop = await Dimina.start({ runtimePath, packagesDir, dataDir })
const window = await desktop.openApp({ appId: 'your-app-id', name: 'My mini program' })
await window.focus()
await window.close()
await desktop.dispose()
```

All three directory or file paths must be absolute. On macOS, `runtimePath` points at the executable inside the complete `.app`. On Windows it points at the matching `.exe`. On Linux it points at the matching executable. `packagesDir` contains Dimina compiled-output directories named by appId. `dataDir` belongs exclusively to the current product.

Also provided: `windows()`, `closeAll()`, and `importApp(absolutePath)`. Opening the same appId again reuses the existing window. The first open may pass `path` to choose the entry. Wait for `dispose()` when the client exits. Do not expose the SDK instance to a renderer or to a mini program.

The main process can register a native capability with `await desktop.registerApi(name, handler, { appIds, timeoutMs })`, supplying a desktop native implementation for an API the mobile SDK already has. The handler receives `(params, { appId, windowId, signal })` and returns a JSON object or a Promise. Asynchronous work can use `signal` to take part in cancellation.

Build, platform dependency, and distribution notes are in the repository's `desktop/sdk/README.md`.

Tauri 2 frontends use `import { Dimina } from '@dimina/desktop-sdk/tauri'`. After the matching Rust plugin and permissions are registered, call `await Dimina.start()`. The Rust host configures the runtime path. The full integration steps are in `desktop/sdk/tauri/README.md`.

Running `pnpm test` during source development requires Node.js 22+ and Go 1.27.3+. The tests compile a cross-platform native process fixture. Go may be selected with `GO_BIN`. CI points `DIMINA_TEST_RUNTIME` at a prebuilt fixture. Integrating this SDK into an application does not require those test tools.
