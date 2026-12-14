# @dimina/fe-container-sdk
[简体中文](README.zh-CN.md)

Web mini program container runtime SDK. It manages mini program startup, the navigation stack, and lifecycle.

When an existing Electron, Tauri, Qt, or .NET client needs to call a standalone mini program window directly, prefer the packaged [desktop window SDK](../../../desktop/sdk/README.md). This package is for hosts that carry the Web container themselves.

- The core does not include display UI such as an app list or a phone shell. The host provides those. The SDK also ships an optional basic status bar, `createDefaultShell()`.
- The layering matches the "manager plus App instance" model on Android, iOS, and Harmony.
- The `fe/packages/container` demo is the reference consumer.

## Quick start

```bash
npm install @dimina/fe-container-sdk
```

```js
import { createContainer } from '@dimina/fe-container-sdk'
import '@dimina/fe-container-sdk/style.css' // container layout styles (navigation bar, page stack, animation); import this explicitly

const container = createContainer({
	mount: document.getElementById('root'), // required: container root element
})

await container.openApp({ appId: 'wx92269e3b2f304afc', path: 'example/index' })
// path is optional: a normal mini program uses the app-config home page; a mini game uses the game entry
await container.openApp({ appId: 'wx-game-app-id' })
```

- The package is distributed as a prebuilt `dist/` (ESM). Contract types such as `CreateContainerOptions`, `ContainerInstance`, and `ShellAdapter` are exported with the package, so a TypeScript host can `import type` them directly.
- `shell`, `getAppInfo`, and `setRootView` are all optional. If `shell` is omitted, status-bar geometry uses an all-zero rectangle. If `getAppInfo` is omitted, no metadata request is made.

For `openApp()` to actually open a page, two resources have to be in place: the mini program compiled output (the next section) and the render-layer host page `pageFrame.html` (the section after that).

## Mini program resource convention

The SDK does not produce or bundle any mini program. `appId` and `path` are only URL path segments. Before `openApp()`, place the mini program compiled output at the location `resourceBaseUrl` points to, using this fixed directory layout:

```
resourceBaseUrl/
└── {appId}/
    └── main/                   # main package; the directory name is always main
        ├── app-config.json     # required: global config (app.pages, window styles, modules, and so on)
        ├── app.css             # global styles
        ├── logic.js            # logic-layer bundle, loaded into a Worker
        ├── pages_index.js      # one JS/CSS pair per page; "/" in pagePath becomes "_"
        └── pages_index.css     # for example, pagePath "pages/index" -> "pages_index.js/.css"
```

Loading rules:

- `openApp({appId, path})` requests `${resourceBaseUrl}${appId}/main/app-config.json`. `path` must be an entry in that file's `app.pages` array. A 404, a network failure, or invalid JSON does not fail silently as a blank screen. The host is notified through `onAppLaunchError`.
- When `path` is omitted, `app.entryPagePath` is read. When `app.runtimeType === 'game'`, the mini game `game` entry is used, only `logic.js` is loaded, and page view or style files are not requested.
- `pageFrameUrl` (default `resourceBaseUrl/pageFrame.html`) is a separate resource. It is not under the `{appId}/` directory.
- `{name, logo}` returned by `getAppInfo(appId)` is for display only (for example launch-screen copy). It does not depend on loading `app-config.json`.

A real example is `fe/packages/container/public/wx6d707864656d6f01/` (a single page). A subpackaged example is `wxbaf4b47de04f1d8a/` (beside `main/` there are sibling `sub_xxx/` subpackage directories, each with its own `logic.js`).

The output is not tied to a particular compiler. Any directory layout that matches the convention works. Output in this repository is produced by the built-in compiler: `examples/miniprogram/{projectName}/` is the mini program source (the appId is the `appid` field of `project.config.json`). From `fe/` (the pnpm workspace root), `pnpm compile` compiles into `fe/packages/container/public/{appId}/`. The demo then serves `public/` as static assets and uses that directory as `resourceBaseUrl` unchanged.

### Local compiled output

The host can pass text resources keyed by in-package path through `openApp({ appId, resourceContents })`, for example `main/app-config.json`, `main/logic.js`, and page JS/CSS. Those contents take priority over URL loading. `resourceUrls` provides host-created resource URLs under the same keys.

`const miniApp = await container.openApp(options)` waits only for the presentation flow. To confirm that both resources and the first-screen DOM are ready, continue with `await miniApp.whenReady()`. A launch failure rejects.

A trusted host can configure `runtimeAssets: { serviceWorkerUrl, pageFrameHtml }` for an offline or isolated container. The render runtime in `pageFrameHtml` must receive a MessagePort through a `dimina:connect` message and forward invoke/publish messages. These fields are runtime bootstrap code and must not accept model output. AI-generated source should be previewed through the sandbox of the [Web generator](../../../docs/AI-MiniProgram-Web.md).

## Page-frame host page

`resourceBaseUrl` must provide a `pageFrame.html`:

- Its script entry `import`s this package's `@dimina/fe-container-sdk/pageFrame` and `@dimina/fe-container-sdk/pageFrame.css`.
- A reference implementation is `fe/packages/container/src/pageFrameEntry.js` together with `pageFrame.html` in the same directory.
- That subpath entry provides ESM only. It is loaded inside an iframe as `<script type="module">`.

## Options (CreateContainerOptions)

| Field | Description |
|---|---|
| `mount` | Required. The container root element |
| `appTransitions` | Whether to play an animation when a whole mini program enters or leaves the container. Default `true`. Passing `false` also cancels the loading wait reserved for the enter animation. In-page navigation animations are unaffected |
| `onAppWillDismiss` | Notifies the host before leaving the presentation stack. May return a Promise. The SDK waits for it to finish before starting exit and cleanup, so a native host can hide the window first. If the callback throws, the error is logged and cleanup continues |
| `onAppDismiss` | Notifies the host after the mini program has finished exiting and has left the presentation stack |
| `shell.getStatusBarRect` | The host provides status-bar geometry (`{top,left,width,height,...}`), used to align a custom navigation bar and the capsule button |
| `shell.updateStatusBarColor` | Notification that the status-bar foreground color (black/white) changed, so the host shell can switch between dark and light |
| `resourceBaseUrl` | Base path for mini program resource requests. Default `/`. Normalized to an absolute URL through a real `URL` parse (a relative path is resolved against `window.location.origin`). A malformed value throws synchronously. A host deployed off the root path must pass this explicitly |
| `pageFrameUrl` | URL of the render-layer iframe. The default resolves `pageFrame.html` from the normalized `resourceBaseUrl`. Also parsed with `URL`. A malformed value throws synchronously |
| `virtualFilePrefix` | Virtual file protocol prefix. Default `difile://`. Must be a custom URI scheme ending in `://`. System schemes and schemes reserved by the SDK cannot be used. Isolated per container instance, and passed into the logic layer synchronously before the service Worker starts |
| `allowedOrigins` | Allowlist of the origins finally resolved from `resourceBaseUrl` and `pageFrameUrl` (for example `[location.origin]`). Omitting it does not restrict origin. If it is passed, both origins, including an origin resolved from a default, must match exactly, or `createContainer()` throws synchronously |
| `apiNamespaces` | Extra API namespaces (for example `['qd']`). Every mini program's `getApiNamespaces()` returns them |
| `urlSync` | Address-bar route sync. The default uses the built-in `QueryRouter`. It can also be turned off, or a custom adapter can be passed. Details are below |
| `instanceKey` | Instance namespace when several containers share the built-in address-bar router. Details are below |
| `storageSync` | Persistence adapter for mini program Storage. The default uses `window.localStorage`. Details are below |
| `getAppInfo(appId)` | Mini program metadata provider. May return `{name?, logo?} \| null \| undefined` synchronously or asynchronously. The default returns `{}` |
| `onAppLaunchError(error, {appId})` | Notification that mini program launch failed (configuration unreachable, empty, or invalid, and similar cases). `openApp` does not reject because of this, matching the native side where open succeeds and a content-load failure goes through a callback. Interruption by container destruction does not fire it |
| `apis` | Container-level APIs registered at startup (`{name: handler}`). Equivalent to calling `registerApi` for each one as soon as the container instance is available, but guaranteed to happen strictly before any `openApp()` (see "registerApi boundaries" below) |
| `extModules` | Third-party extension modules registered at startup (`{name: handler}`). Equivalent to calling `registerExtModule` for each one immediately |
| `launchDiagnostics` | Optional. Pass `{}` to enable local launch events, or pass `{ versions: { host?, sdk?, jssdk?, compiler? } }` to also record the actual artifact versions |

### Launch-screen transition

The host can set `--dimina-launch-screen-fade-ms: 150ms` on the mount element so the launch screen fades out after the first-screen DOM is ready. The default hides it immediately. The fade does not delay `whenReady()`, and it does not block clicks on a page that is already ready. When the system "reduce motion" setting is on, the fade is no longer than 100ms.

### Address-bar sync

`urlSync` is written back in one place by `application.syncUrl()`, from the top instance of the current presentation stack. Opening, bringing a mini program to the foreground, revealing the next instance after a close, and clearing the stack all sync. Navigation inside a mini program does not rewrite the address bar on its own.

- The default `true` uses the built-in `QueryRouter` and maintains `?appId=&entry=&page=` through `history.replaceState`. Those parameters are cleared when no mini program is open.
- `false` turns address-bar sync off.
- A custom adapter has the shape `{ syncStack(appId, stack), clear(), buildShareUrl?(appId, stack) }`. Once one is passed, the SDK no longer touches `history` directly. If `buildShareUrl` is not implemented, the mini program menu hides "Copy link".

When several containers use the built-in `QueryRouter` at the same time, give each container a different `instanceKey`. Route parameters are namespaced with that value, for example `appId__{instanceKey}`, and each container's `clear()` deletes only its own parameters. If `instanceKey` is not set, the original un-namespaced behavior is kept. `instanceKey` does not affect a custom `urlSync` adapter.

### Storage persistence

`storageSync` controls where `wx.setStorage`, `getStorage`, `removeStorage`, `clearStorage`, and `getStorageInfo` persist:

- The default `true` uses `window.localStorage`. v2 keys isolate mini programs with an appId length prefix.
- `false` turns persistence off. All five methods go to `fail`, and storage is neither read nor written.
- Passing `{ getItem, setItem, removeItem, length, key }` hands persistence to a custom adapter.

An old key of the uniquely recognizable form `` `${appId}_${key}` `` is migrated on an exact read. Old keys that contain underscores and cannot be attributed are not guessed at, and `clearStorage` does not delete across applications using an ambiguous old prefix. Several containers with the same appId share one logical store by default. To isolate by container, add an instance namespace in the custom adapter.

```js
const container = createContainer({
	mount: document.getElementById('root'),
	shell: {
		getStatusBarRect: () => hostShell.getStatusBarRect(),
		updateStatusBarColor: color => hostShell.setStatusBarColor(color),
	},
	resourceBaseUrl: '/static/miniapp/',
	apiNamespaces: ['qd'],
	getAppInfo: appId => hostApi.fetchAppInfo(appId),
})
```

## Container API (ContainerInstance)

| Member | Description |
|---|---|
| `application` | Navigation-stack application instance (mounted under `mount`) |
| `openApp({appId, path?, scene?, destroy?, restoreStack?})` | Open or bring forward a mini program or mini game. Opening the same appId again reuses the cached instance. `destroy: true` destroys instances of other appIds first. Resolves to the opened miniApp instance. When `path` is omitted, `restoreStack[0]` is preferred, otherwise `entryPagePath` from `app-config.json` is read. A mini game uses the `game` entry |
| `closeApp(miniApp?)` | Close (without destroying) the current or the specified mini program |
| `registerExtModule(name, handler)` | Register a third-party extension bridge module |
| `registerApi(name, handler)` | Register or override an API at container level (the mini program side calls it through `wx.xxx` or a namespace). It applies to mini programs already open and to ones opened later. `this` is the miniApp instance that triggered the call |
| `setRootView(view)` | Optionally inject a root view (a host-defined home, such as an app list page) |
| `getLaunchDiagnostics()` | Returns the current launch-diagnostics snapshot, or `undefined` when diagnostics are not enabled |

Additional behavior:

- Consecutive `openApp()` calls in the same container are queued serially. The next call is handled only after the previous presentation has finished, including the enter animation. They do not interrupt each other even without `await`.
- A miniApp instance also supports instance-level `registerApi(name, handler)` (a later write overrides a container-level registration of the same name) and `getApiNamespaces()`.

### Export launch diagnostics

```js
const container = createContainer({
	mount,
	launchDiagnostics: { versions: { host: hostVersion, sdk: sdkVersion } },
})
const miniApp = await container.openApp({ appId })
try {
	await miniApp.whenReady()
}
finally {
	const report = container.getLaunchDiagnostics()
	if (report) console.log(JSON.stringify(report, null, 2))
}
```

Each container keeps the most recent 200 events in memory. The same page-resource load, logic-layer and render-layer ready, the first render messages, and DOM ready are correlated through `bridgeId` and `resourceLoadId`. `elapsedMs` is the number of milliseconds since the container diagnostics instance was created. `launch-ready` means the container launch succeeded. The moment something is actually visible or clickable has to be measured separately. Reusing a mini program that is already ready does not produce a new launch sequence.

The snapshot strips page parameters and keeps only the event category and the correlation fields. Before exporting, check whether the appId, page path, and version numbers can be shared.

### registerApi boundaries

- A container-level registration takes priority over the container's built-in implementation (it can override an API the container implements, such as `scanCode`). An API that already has a built-in implementation inside the `@dimina/service` logic layer (the call never leaves the worker) cannot be overridden from the container side.
- Names registered before the first `openApp()` are enumerable in the logic layer's `Object.keys(wx)` (so frameworks such as Taro that build a table by name can see them). A name registered later can still be called, but it is not guaranteed to be enumerable. `createContainer({apis, extModules})` is what guarantees registration happens before any `openApp()`.

## Default status-bar shell (optional)

If you do not want to implement a shell adapter yourself, use `createDefaultShell()`. It renders a minimal unbranded status bar (44px high by default, showing the time as HH:MM, and switching between dark and light with the page's `navigationBarTextStyle`) and implements `getStatusBarRect` / `updateStatusBarColor`:

```js
import { createContainer, createDefaultShell } from '@dimina/fe-container-sdk'

const shell = createDefaultShell({ mount: document.getElementById('shell-host') })
const container = createContainer({ mount: document.getElementById('root'), shell })
// When it is no longer needed: shell.destroy()
```

Options: `mount` (if provided, the shell is prepended automatically; if omitted, insert `shell.el` yourself), `height` (default 44), and `showTime` (default true). The returned methods can safely be destructured and passed as bare function references.
