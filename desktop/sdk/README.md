# Desktop standalone-window SDK
[简体中文](README.zh-CN.md)

Call the SDK from an existing Electron, Tauri, Qt, or .NET client to open a Dimina mini program in a standalone window. The SDK starts and manages the matching desktop runtime. The runtime owns windows, resource loading, network, files, the clipboard, synchronous and asynchronous storage, and the mini program lifecycle.

Business code does not need to write HTML, a resource server, or a WebView bridge, and it does not need Go installed. Embedding into an existing window, Widget, or Control is not available yet.

When a mini program needs to call native capabilities of the existing client, use [Native API integration](./Native-APIs.md). The host registers a handler for an API the mobile SDK already has. The mini program keeps its existing `wx` call style and does not implement a cross-process protocol itself.

## Get the runtime and the binding

When a release already exists, download the `dimina-desktop-sdk-{version}-{os}-{arch}` archive for the target platform from the corresponding [GitHub Release](https://github.com/didi/dimina/releases), unzip it, and use the directory layout below. The Node/Electron, Tauri, and .NET bindings can also be installed from npm, crates.io, and NuGet respectively. The version must match the runtime. The binding does not download a runtime on its own. The Qt binding ships CMake source inside the SDK package.

Build from source:

Prepare the [desktop build environment](../README.md#build-and-run), then build the SDK from the repository's `fe/` directory:

```sh
cd fe
pnpm install
node ../desktop/sdk/build.mjs
# Choose the target platform. The toolchain requirements match the desktop app build:
node ../desktop/sdk/build.mjs --platform=windows/amd64
```

Build output is in `desktop/sdk/dist/`:

```text
dist/
├── runtime/{platform-arch}/    # complete runtime directory, including the native dependencies it needs
├── node/dimina-desktop-sdk.tgz
├── qt/                        # CMake library sources
├── dotnet/                    # .NET class-library project
├── tauri/                     # Tauri 2 Rust plugin sources
├── licenses/                  # licenses for native dependencies
├── version.json               # version and target platform
├── Native-APIs.md              # desktop native adapters for the mobile APIs
└── README.md
```

The runtime contains container resources only. It does not embed the demo mini programs. Ship your own **Dimina compiled output** with the client, for example:

```text
your-product/
├── dimina-runtime/             # copy the whole runtime/{platform-arch}/ directory here
└── miniapps/
    └── your-app-id/
        ├── main/app-config.json
        ├── main/logic.js
        ├── main/...
        └── sub_xxx/...         # keep subpackages when the mini program has them
```

Runtime path:

| Platform | What `runtimePath` points at |
| --- | --- |
| macOS | `Dimina Desktop.app/Contents/MacOS/Dimina Desktop`. Keep the complete `.app` |
| Windows | The `.exe` in the build directory. Keep the dependencies beside it. The system needs the WebView2 Runtime installed |
| Linux | The executable in the build directory. Also install GTK 3 / WebKitGTK 4.1, which the desktop runtime needs |

`runtimePath`, `packagesDir`, and `dataDir` are all absolute paths. `packagesDir` is a read-only resource root that contains multiple appId subdirectories. `dataDir` is a writable data directory owned exclusively by the current product. Each client keeps one SDK instance. Different products or accounts use different data directories. Do not let more than one runtime write the same directory at the same time.

Source bindings can be referenced directly from `node/`, `qt/`, `dotnet/`, and `tauri/`, or packed as internal artifacts. Maintainer tags, credentials, CI checks, and automatic publishing configuration are in [Desktop SDK releases](../../docs/Desktop-Releasing.md).

## Node.js / Electron

Install a local artifact or the source directory:

```sh
pnpm add /path/to/sdk/dist/node/dimina-desktop-sdk.tgz
# Or: pnpm add file:/path/to/dimina/desktop/sdk/node
```

In Node.js 22+ or in the Electron **main process**:

```js
import { Dimina } from '@dimina/desktop-sdk'

const dimina = await Dimina.start({
  runtimePath: '/absolute/path/to/runtime-executable',
  packagesDir: '/absolute/path/to/miniapps',
  dataDir: '/absolute/path/to/product-data/dimina',
})

const window = await dimina.openApp({
  appId: 'your-app-id',
  path: 'pages/index/index', // optional; uses the entry page from the compile config
  name: 'My mini program',
})
await window.focus()
await window.close()
await dimina.dispose() // call this when the client exits; it closes every mini program window and releases the runtime
```

Electron can locate the runtime and mini programs packaged with the app through `process.resourcesPath`, and store data in a dedicated subdirectory under `app.getPath('userData')`. Initialize after `app.whenReady()`, and wait for `dispose()` before the application exits. The renderer triggers main-process methods through the host's existing IPC, with the call surface restricted. Do not expose the SDK instance or control credentials to a page.

A CommonJS main process can also use `const { Dimina } = await import('@dimina/desktop-sdk')`. Do that inside an async initialization function.

## Tauri

A Tauri 2 Rust plugin and a frontend subpath entry are provided. The host does not need to write IPC or process-management code. On the Rust side, register `tauri_plugin_dimina::init(PluginOptions::new(runtimePath, packagesDir))`. After resources and the `dimina:default` permission are configured, the frontend can call:

```js
import { Dimina } from '@dimina/desktop-sdk/tauri'

const dimina = await Dimina.start()
const app = await dimina.openApp({ appId: 'your-app-id' })
await app.close()
await dimina.dispose()
```

The Rust host configures the runtime path and the data path. The plugin reclaims the process when the application exits. Cargo references, resource packaging, plugin registration, and permission configuration are in the [Tauri integration guide](./tauri/README.md).

## Qt

The binding depends on Qt Core and Network. It supports Qt 5.15 and Qt 6. It does not depend on Qt WebEngine or WebChannel.

```cmake
add_subdirectory(path/to/sdk/qt dimina-sdk)
target_link_libraries(your_client PRIVATE Dimina::Desktop)
```

```cpp
#include "DiminaDesktop.h"

auto *desktop = new Dimina::Desktop(this);
connect(desktop, &Dimina::Desktop::started, this, [desktop] {
    desktop->openApp("your-app-id", "pages/index/index", "My mini program");
});
connect(desktop, &Dimina::Desktop::appOpened, this, [desktop](const QJsonObject &window) {
    const auto id = window["id"].toString();
    // Call desktop->focus(id) or desktop->closeApp(id) from your own button or menu.
});
connect(desktop, &Dimina::Desktop::operationFailed, this,
        [](const QString &operation, const QString &message) { /* show the host error */ });
connect(desktop, &Dimina::Desktop::appOpenFailed, this,
        [](const QString &appId, const QString &message) { /* show the mini program launch error */ });

desktop->start({runtimePath, packagesDir, dataDir}); // three absolute QString paths
// Call desktop->stop() when the client exits; the destructor also releases the runtime it owns.
```

These methods are asynchronous and depend on the Qt event loop. Call the other methods after `started`. `appOpened` is emitted after the mini program's first-screen DOM is ready. `operationFailed` and `appOpenFailed` report a general operation failure and a mini program launch failure, respectively.

## .NET

The class library targets .NET Standard 2.0, so modern .NET and compatible .NET Framework clients can reference it. It does not depend on WPF, WinForms, or the WebView2 control package. The compatibility range is described in the [.NET Standard documentation](https://learn.microsoft.com/en-us/dotnet/standard/net-standard?tabs=net-standard-2-0).

```sh
dotnet add YourClient.csproj reference /path/to/sdk/dotnet/Dimina.Desktop.csproj
# For an internal NuGet package: dotnet pack /path/to/sdk/dotnet/Dimina.Desktop.csproj -c Release
```

```csharp
using Dimina.Desktop;

var desktop = await DiminaDesktop.StartAsync(new DesktopOptions {
    RuntimePath = runtimePath,
    PackagesDir = packagesDir,
    DataDir = dataDir,
});
var window = await desktop.OpenAppAsync(new OpenAppOptions {
    AppId = "your-app-id", Name = "My mini program"
});
await desktop.FocusAsync(window.Id);
await desktop.CloseAppAsync(window.Id);
await desktop.DisposeAsync();
```

A WPF or WinForms button handler can `await OpenAppAsync()` directly. It does not need to switch to the native window thread by hand. Wait for `DisposeAsync()` before the client exits. A synchronous host can use `Dispose()`.

## API and behavior

| Operation | Node / Electron | Tauri frontend | Qt | .NET |
| --- | --- | --- | --- | --- |
| Start the container runtime | `Dimina.start(options)` | `Dimina.start()` | `start(options)` → `started` | `StartAsync(options)` |
| Register a native capability | `registerApi(name, handler, options)` | Rust `PluginOptions.api(...)` | `registerApi(...)` → `nativeApiRegistered` | `RegisterApiAsync<TParams,TResult>(...)` |
| Open and wait for the first-screen DOM | `openApp(options)` | `openApp(options)` | `openApp(appId, path, name)` → `appOpened` | `OpenAppAsync(options)` |
| Focus an existing window | `window.focus()` / `focus(id)` | same as left | `focus(id)` | `FocusAsync(id)` |
| Close a specific window | `window.close()` / `closeApp(id)` | same as left | `closeApp(id)` | `CloseAppAsync(id)` |
| Get the current window list | `windows()` | `windows()` | `windows()` → `windowsReceived` | `WindowsAsync()` |
| Import a compiled-output directory | `importApp(absolutePath)` | same as left, requires `allow-import` | `importApp(path)` → `appImported` | `ImportAppAsync(path)` |
| Close every mini program window | `closeAll()` | `closeAll()` | `closeAll()` | `CloseAllAsync()` |
| Exit and reclaim the runtime | `dispose()` | `dispose()` / host exit | `stop()` / destructor | `DisposeAsync()` / `Dispose()` |

- Within one SDK instance, opening the same appId again focuses and reuses the existing window. If that window has already entered the closing state, the SDK waits for the old window to close and then creates a new one. `path` takes effect when a new window is created. To start again from a different entry, close the existing window first.
- Releasing the SDK requests that windows close, then reclaims the runtime. If the control channel or the page does not respond, it is forcibly reclaimed after a bounded grace period. The host should wait for the asynchronous release to finish. A Qt host can confirm exit through the `stopped` signal.
- The window identifier `id` is generated by the runtime and is not the appId. After the user closes the window with the capsule, that id is no longer valid. Closing a window that has already exited is idempotent. The actual state is available from the window list.
- `openApp` waits until resources and the first-screen DOM are ready. Failure rejects or emits a failure signal. An error window may remain on screen to show the reason, and it can be closed through the window list. Cancelling the request is not the same as closing the window.
- Only Dimina compiled output is supported. Compile new source first. Import does not overwrite an existing imported package of the same appId. An imported package takes priority over a directory of the same name in `packagesDir`.
- Resource authorization for each window is revoked when the window closes. Storage is persisted by appId under `dataDir`. Synchronous and asynchronous storage share the same data source. Hiding and restoring a window, size changes, and capsule close are handled by the runtime.
- The SDK and the runtime must be published together. The SDK checks the startup protocol. Do not replace SDK initialization with the system `open` command, shell string concatenation, or by launching an ordinary desktop application process.

More of the capability range is in the [desktop host guide](../README.md). The runtime is for mini programs the host has approved. A same-origin iframe plus a Worker is not a complete sandbox for malicious third-party code.

## Publish to an existing product

1. Include the complete runtime directory for the target platform, the binding, and the compiled output in the product installer. Do not put the runtime path inside an archive the process cannot execute directly, such as ASAR. Electron can place it in an external resource directory through `extraResources`.
2. On macOS, keep the `.app` structure and include it in the product's signing and notarization flow. On Windows, keep the WebView2 dependencies and prepare the Runtime. On Linux, prepare the system libraries for the host distribution.
3. Put the data directory in the product's user-data area, and keep the resource directory read-only. Update the runtime and the mini program packages separately. Replace the corresponding resources as a whole instead of overwriting a single file that is in use.
4. Keep the licenses and third-party notices from the distribution directory. Release the SDK instance in one place when the application exits.
