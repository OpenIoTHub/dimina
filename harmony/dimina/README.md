# Dimina Harmony SDK
[简体中文](README.zh-CN.md)

The Dimina Harmony SDK loads and runs mini programs in HarmonyOS applications, and provides navigation, sharing, messaging, and host-extension capabilities.

## System environment

- HarmonyOS 5.0.0+
- `compatibleSdkVersion`: 12

Command-line builds use JDK 17, and `JAVA_HOME` and `PATH` must point at the same version. Do not reuse the JBR from a newer IDE directly: the packager in CLI `6.0.2.640` has an empty-path cleanup problem under JBR 25 and may delete the build working directory. CI pins JDK 17. Other CLI versions should have their Java compatibility range confirmed first.

## Quick integration

### Step 1: Install the SDK

```sh
ohpm install @didi-dimina/dimina
```

### Step 2: Initialize

Initialize DMPApp in the application's EntryAbility:

```ts
const dmpConfig: DMPEntryContext = {
  getContext: (): common.UIAbilityContext => {
    return this.context;
  },
  getWindowStage: (): window.WindowStage => {
    return windowStage;
  }
};
DMPApp.init(dmpConfig, { virtualFilePrefix: 'host-file://' });
```

### Step 3: Configure routing

Bind routerFactory on an existing Navigation. If the product already defines a routerFactory, merge in Dimina's page routes:

```ts
  Navigation(this.pageInfos) {
        .....
  }
  .navDestination(this.routerFactory)

  @Builder
  routerFactory(name: string, paramMap: Map<string, Object>) {
    if (name == DMPPage.ROUTE_NAME) {
      DMPPage({ uri: name, param: paramMap });
    } else if (name == DMPPhotoPreview.ROUTE_NAME) {
      DMPPhotoPreview({ uri: name, param: paramMap });
    }
  }
```

### Step 4: Add the mini program business code

Place the compiled mini program archive in `entry/src/main/resources/rawfile/jsapp`. Name each folder with the mini program ID. The sample project in this repository copies resources from the root `shared/jsapp` into that directory at build time. Each mini program folder must contain:

1. `config.json` - the mini program configuration file, with these fields:

```json5
{
  "appId": "wx92269e3b2f304afc", // unique mini program id
  "name": "Mini program name",
  "path": "example/index", // mini program entry path
  "versionCode": 1, // on launch, the version decides whether an update is required
  "versionName": "1.0.0"
}
```

2. `[appId].zip` - the mini program code package. The file name must match the appId.

Example layout:

```txt
rawfile/
  └── jsapp/
      ├── wx92269e3b2f304afc/
      │   ├── config.json
      │   └── wx92269e3b2f304afc.zip
      └── wxbaf4b47de04f1d8a/
          ├── config.json
          └── wxbaf4b47de04f1d8a.zip
```

A built-in package is extracted by `versionCode` into the application sandbox version directory at startup, then run from there. The responsibility boundary for dynamic delivery, remote download, and `wx.getUpdateManager` is described in [Mini program package updates](../../docs/MiniProgram-Update.md).

### Step 5: Create the mini program and launch it

1. Create a mini program instance

```ts
const appConfig: DMPAppConfig = new DMPAppConfig("Mini program name", "appId") // appId is the unique mini program id
appConfig.isDebugMode = true
appConfig.updateManifestUrl = "https://example.com/jsapp/appId.json" // optional: remote update manifest
this.app = DMPAppManager.sharedInstance().appWithConfig(appConfig)
```

2. Bind the current NavPathStack

```ts
this.app.router.init(this.pageInfos)
this.app.startPackageLoader(getContext(this) as common.UIAbilityContext)
```

3. Launch configuration

```ts
const launchConfig: DMPLaunchConfig = new DMPLaunchConfig()
launchConfig.openType = DMPOpenType.NavigateTo
this.app.launch(launchConfig)
```

The host may hold a `DMPApp`, but `closeDimina()` releases its Worker, pages, and native listeners. Opening the same instance again still requires `startPackageLoader()` and `launch()` in the order above. The SDK re-registers the application and fully rebuilds the temporary runtime state. If the host keeps its own map from appId to instance, do not reuse an earlier closed instance of the same appId while a newer instance is already running.

When the host closes a mini program itself, call the unified exit entry:

```ts
await this.app.closeMiniProgram()
```

That entry completes lifecycle dispatch and runtime reclamation through `DMPAppManager.exitMiniProgram`, and restores the source mini program when one exists. `closeDimina()` is the low-level close primitive and does not restore a cross-mini-program source.

Uninstalling an installed package keeps mini program Storage and persistent files by default. Pass `true` as the second argument to clear them as well:

```ts
await DMPAppManager.sharedInstance().uninstallMiniProgram('appId')
await DMPAppManager.sharedInstance().uninstallMiniProgram('appId', true)
```

Concurrent updates, cleanup of packages waiting to be applied, and the full behavior on each platform are described in [Mini program package updates](../../docs/MiniProgram-Update.md).

### Debug mode and vConsole

When `appConfig.isDebugMode = true`, or the current HAP is a debug package, the SDK appends `?vconsole=1` while loading pageFrame.

The JSSDK depends on vConsole directly and bundles it with pageFrame statically and synchronously. pageFrame initializes vConsole synchronously, before render initialization, only when that enable flag is detected.

Once enabled, `console.log/info/warn/error/debug` from the logic thread and `wx.request` records are forwarded to vConsole. `MiniProgram Storage` is an editing panel for the current mini program's MMKV cache. It reads through the native Storage API, supports adding, editing, and confirming deletion as JSON, applies each operation immediately, and reads MMKV again. Refresh can also be clicked to reload manually. vConsole's built-in Storage page still shows WebView storage. This data is not collected when debugging is off. Upload, download, and WebSocket traffic are not included yet.

Breakpoints, single-stepping, variable inspection, and expression evaluation on the logic-layer QuickJS engine require a Debug HAP, DMCC `--sourcemap` output, and an explicit debug port. Full configuration and the HDC port-forwarding steps are in [Harmony logic-layer JavaScript breakpoint debugging](../../docs/JavaScript-Debugging.md).
