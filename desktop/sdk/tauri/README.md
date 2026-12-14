# Tauri integration
[简体中文](README.zh-CN.md)

Open standalone mini program windows from a Tauri 2 client on macOS, Windows, and Linux through `tauri-plugin-dimina`. The Rust plugin starts the matching runtime, forwards calls, and reclaims the process on exit. The frontend calls it through `@dimina/desktop-sdk/tauri`. The mini program is not embedded in Tauri's own WebView.

## Install

Build the runtime and the binding for the target platform as described in the [SDK guide](../README.md), then depend on the plugin source from the host's `src-tauri/Cargo.toml`:

```toml
[dependencies]
tauri-plugin-dimina = { path = "/path/to/sdk/dist/tauri" }
```

Install the local npm artifact in the host frontend. The host must already have Tauri 2's `@tauri-apps/api`:

```sh
pnpm add /path/to/sdk/dist/node/dimina-desktop-sdk.tgz
```

## Configure resources and the plugin

Copy the complete contents of `runtime/{platform-arch}/` to the host's `src-tauri/dimina-runtime/`, and place Dimina compiled output in `src-tauri/miniapps/{appId}/`. Keep the directories and file permissions inside the macOS `.app`, and keep the native dependencies on the other platforms.

Merge the resource configuration into the existing `tauri.conf.json`:

```json
{
  "bundle": {
    "resources": {
      "dimina-runtime/": "dimina-runtime/",
      "miniapps/": "miniapps/"
    }
  }
}
```

Register the plugin in the Rust entry:

```rust
pub fn run() {
    #[cfg(target_os = "macos")]
    let runtime = "dimina-runtime/Dimina Desktop.app/Contents/MacOS/Dimina Desktop";
    #[cfg(target_os = "windows")]
    let runtime = "dimina-runtime/Dimina Desktop.exe";
    #[cfg(target_os = "linux")]
    let runtime = "dimina-runtime/dimina-desktop";

    tauri::Builder::default()
        .plugin(tauri_plugin_dimina::init(
            tauri_plugin_dimina::PluginOptions::new(runtime, "miniapps"),
        ))
        .run(tauri::generate_context!())
        .expect("failed to run application");
}
```

Relative paths are resolved against Tauri's resource directory. The Rust host may also pass absolute paths. The default data directory is the host's `app_data_dir()/dimina`, and it is not shared with the standalone desktop sample app. To use a custom directory, set `PluginOptions.data_dir = Some(absolute_path)` before registration. The path is fixed when the plugin is registered.

The resource-copy and path rules above are in the [Tauri resources documentation](https://v2.tauri.app/develop/resources/). Packaging still has to finish the runtime dependencies, signing, and notarization for the target platform. See [Publishing the SDK into an existing product](../README.md#publish-to-an-existing-product).

## Allow the host window to call

Add `dimina:default` to the permission list in the existing `src-tauri/capabilities/default.json`, and set `windows` to the actual window label:

```json
{
  "identifier": "default",
  "windows": ["main"],
  "permissions": ["core:default", "dimina:default"]
}
```

The default permission covers start, open, focus, close, the window list, and dispose. If the host also needs to import compiled output from an absolute path the user selected, add `dimina:allow-import` as well. Shell/process plugin permissions are not required, and the runtime executable path or control credentials do not need to be passed to the frontend. The permission mechanism follows the [Tauri plugin specification](https://v2.tauri.app/develop/plugins/#command-permissions).

## Frontend calls

```js
import { Dimina } from '@dimina/desktop-sdk/tauri'

const dimina = await Dimina.start()
const app = await dimina.openApp({ appId: 'your-app-id', name: 'My mini program' })
await app.focus()
await app.close()
// When the mini program is no longer needed:
await dimina.dispose()
```

Also provided: `windows()`, `closeAll()`, and `importApp(absolutePath)`. Methods return a Promise. A failed start or open rejects. `openApp` waits until the first-screen DOM is ready. Opening the same appId again reuses the existing window. The behavior matches the Node/Electron entry.

One Tauri application shares one runtime managed by the plugin. `Dimina.start()` reuses an instance that is already running. `dispose()` closes every mini program window of that application. Call `start()` again if you need to use it after that. Do not destroy the whole runtime automatically on component unmount or hot reload. When the host application actually exits, the plugin reclaims the runtime it owns. If the host exits abnormally, the runtime also exits when the control pipe disconnects.

The Tauri frontend uses the `/tauri` subpath entry. The Node/Electron main process uses the package root entry. Both call `Dimina.start()`, and neither requires you to write an IPC forwarding layer. Qt and .NET integration are in the [SDK guide](../README.md).

To attach a Rust native implementation to an API the mobile SDK already has, register it with `PluginOptions.api(name, options, handler)`. The full example and the cancellation contract are in [Native API integration](../Native-APIs.md#tauri--rust).

## Development tests

The lifecycle cases under `cargo test` support Windows, macOS, and Linux. The tests compile the native process fixture in `tests/testdata/runtime/` with Node.js 22+ and Go 1.27.3+, and they verify startup, cancellation, pipe backpressure, and exit reclamation. A camera, a Bluetooth device, or a desktop window is not required. Go may be selected with `GO_BIN`, or found on `PATH`. CI reuses a fixture compiled ahead of time through `DIMINA_TEST_RUNTIME`. Those tools are only for running development tests. They are not runtime dependencies of integrating the Rust plugin.
