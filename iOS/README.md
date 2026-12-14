# Dimina iOS SDK
[简体中文](README.zh-CN.md)

## System requirements

- iOS 14.0+
- Xcode 16.0+ (Swift 6 toolchain)

The SDK's `Package.swift` uses Swift tools 6.0, but the source currently compiles in Swift 5 language mode. The host does not need to enable Swift 6 strict concurrency.

## Quick integration

### Step 1: Add the SDK to the project

Add the Dimina SDK to the iOS project with Swift Package Manager:

#### Swift Package Manager

In the host application's Xcode project, choose:

`File > Add Package Dependencies...`

Then enter the repository URL:

```txt
https://github.com/didi/dimina.git
```

The version can be pinned to a version that is already published. If you choose `Up to Next Major Version`, still check the version that was actually resolved before you ship.

#### Troubleshooting a failed dependency install

If Xcode reports `no versions of 'dimina' match the requirement`, check the version tag and the toolchain first. This error happens during dependency resolution, before the SDK source is compiled.

Take `1.7.7` as an example. Xcode's **Exact Version** is `1.7.7`, and the corresponding Git tag is `v1.7.7`. Check from a terminal whether the remote provides that tag:

```bash
git ls-remote --tags https://github.com/didi/dimina.git 'refs/tags/v1.7.7' 'refs/tags/v1.7.7^{}'
xcodebuild -version
xcrun swift --version
```

- If the query fails, check the GitHub network connection or the Git proxy configuration first. If the query succeeds but prints nothing, the selected version does not have a corresponding tag yet.
- Confirm that Xcode 16.0+ is actually in use. The terminal toolchain may differ from the Xcode that has the project open. Also check **Xcode > About Xcode**. Changing the host's Swift language mode to Swift 5 does not replace the Swift 6 toolchain the SDK requires.
- When the tag exists and the Xcode version meets the requirement, cancel the add window, run **File > Packages > Reset Package Caches**, add the dependency again, and run **Resolve Package Versions** so Xcode reads the remote tags again.

If it still fails, resolve dependencies from the host project directory and keep the full log. Replace `Host` below with the real project name and scheme. For a project that uses a workspace, replace `-project Host.xcodeproj` with `-workspace Host.xcworkspace`:

```bash
xcodebuild -resolvePackageDependencies -project Host.xcodeproj -scheme Host
```

Use the log to tell apart an unavailable tag, an incompatible toolchain, a source-dependency conflict, and a failed binary download. Even when only the core `Dimina` product is selected, SwiftPM may still download the AMap XCFramework from the same package. That kind of download error means checking access to the Release assets.

### Step 2: Prepare mini program resources

Place the compiled mini program archive in the `iOS/dimina/Resources/JsApp.bundle` folder. Name each folder with the mini program ID. The sample project can sync resources from the root `shared/jsapp` with `copy-shared-resources.sh`. Each mini program folder must contain:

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
JsApp.bundle/
  ├── wx92269e3b2f304afc/
  │   ├── config.json
  │   └── wx92269e3b2f304afc.zip
  └── wxbaf4b47de04f1d8a/
      ├── config.json
      └── wxbaf4b47de04f1d8a.zip
```

A built-in package is copied or extracted by `versionCode` into the application sandbox directory at startup, then run from there. The responsibility boundary for dynamic delivery, remote download, and `wx.getUpdateManager` is described in [Mini program package updates](../docs/MiniProgram-Update.md).

### Step 3: Launch a mini program

```swift
import Dimina
import SwiftUI

struct ContentView: View {
    var body: some View {
        Button("Open mini program") {
            launchMiniProgram()
        }
    }

    func launchMiniProgram() {
        if let windowScene = UIApplication.shared.connectedScenes.first as? UIWindowScene,
            let window = windowScene.windows.first
        {
            let navController = UINavigationController()

            // Create a new ContentView as the root view; replace it as needed
            let contentView = ContentView()
            let hostingController = UIHostingController(rootView: contentView)
            
            hostingController.navigationItem.title = "Dimina"

            // Set it as the root view
            navController.viewControllers = [hostingController]
            window.rootViewController = navController

            // Create the mini program config and instance
            let manager: DMPAppManager = DMPAppManager.sharedInstance()
            var appConfig: DMPAppConfig = DMPAppConfig(appName: "Mini program name", appId: "wx92269e3b2f304afc")
            appConfig.isDebugMode = true
            appConfig.updateManifestUrl = "https://example.com/jsapp/wx92269e3b2f304afc.json" // optional: remote update manifest
            let app: DMPApp = manager.appWithConfig(appConfig: appConfig)

            // Set up navigation
            app.getNavigator()!.setup(navigationController: navController)

            // Launch the mini program
            Task { @MainActor in
                let launchConfig: DMPLaunchConfig = DMPLaunchConfig()
                await app.launch(launchConfig: launchConfig)
            }
        }
    }
}
```

Uninstalling an installed package keeps mini program Storage and persistent files by default. Pass `clearUserData: true` to clear them as well:

```swift
try await DMPAppManager.sharedInstance().uninstallMiniProgram(
    appId: "wx92269e3b2f304afc"
)
```

Concurrent updates, cleanup of packages waiting to be applied, and the full behavior on each platform are described in [Mini program package updates](../docs/MiniProgram-Update.md).

#### Debug mode and vConsole

Set `appConfig.isDebugMode = true` before launch to enable vConsole for a specific mini program. Once enabled, the SDK appends `?vconsole=1` while loading pageFrame. A Debug build of the SDK also marks the WKWebView as inspectable on iOS 16.4 and later, so Safari Web Inspector can debug the render layer.

The JSSDK depends on vConsole directly and bundles it with pageFrame statically and synchronously. pageFrame initializes vConsole synchronously, before render initialization, only when that enable flag is detected.

Once enabled, `console.log/info/warn/error/debug` from the logic thread and `wx.request` records are forwarded to vConsole. `MiniProgram Storage` is an editing panel for the current mini program's MMKV cache. It reads a native MMKV snapshot, distinguishes ordinary and encrypted storage with the `encrypted` field, supports adding, editing, and confirming deletion as JSON, applies each operation immediately, and reads MMKV again. Refresh can also be clicked to reload manually. vConsole's built-in Storage page still shows WebView storage. This data is not collected when debugging is off. Upload, download, and WebSocket traffic are not included yet.


### Close a mini program

When the mini program is no longer needed, it can be closed:

```swift
try await app.closeMiniProgram()

// On the MainActor, destroy every mini program instance and keep persistent data
try await DMPAppManager.sharedInstance().destroyAllMiniPrograms()
```

`closeMiniProgram()` finishes page exit, App/Page hide, and restoration of a source mini program when one exists, and then destroys the runtime. `destroy()` is the low-level resource-reclamation entry and should not replace a normal close of a visible mini program.

## Integrating an Objective-C project

An Objective-C project adds the **Dimina** product through the Swift Package Manager steps above. The host does not need to be migrated to Swift. The samples below require the SDK to provide the `DMPObjC*` interfaces. An older version that does not provide these classes needs to be upgraded first.

Import the module SwiftPM generates in the `.m` file (`Enable Modules (C and Objective-C)` set to `YES`; the host does not need a Bridging Header):

```objc
@import Dimina;
```

Create the instance on the main thread and attach the host's existing `UINavigationController`:

```objc
DMPObjCManager *manager = DMPObjCManager.shared;
[manager setupWithApiNamespaces:@[]];
DMPObjCAppConfig *config = [[DMPObjCAppConfig alloc]
    initWithAppName:@"Mini program name" appId:@"wx92269e3b2f304afc"];
config.isDebugMode = YES; // turn on when needed; usually off in production
// When there is no built-in package, set the real remote manifest URL:
// config.updateManifestUrl = @"https://your-server/jsapp/wx92269e3b2f304afc.json";
DMPObjCApp *app = [manager appWithConfig:config];
[app setupWithNavigationController:self.navigationController];

DMPObjCLaunchConfig *launch = [DMPObjCLaunchConfig new];
launch.query = @{ @"from": @"objc-host" };
launch.launchAnimated = @YES;
[app launchWithConfig:launch completion:^(BOOL launched) {
    if (!launched) {
        NSLog(@"Mini program launch failed or another operation is in progress");
    }
}];
```

- The host must hold `DMPObjCApp`. It can later call `hideWithCompletion:` to keep a background instance, `closeWithCompletion:` to exit normally and destroy it, or `[manager destroyAllMiniProgramsWithCompletion:...]` to destroy every instance. The callback argument of these close interfaces is `NSError *`. Success is `nil`. Persistent user data is not cleared.
- Manager and instance interfaces are called on the main thread, and the asynchronous completion callback also runs once on the main thread. A launch return of `YES` means the native launch path succeeded. It does not mean the JS page has fired `onReady`.
- Launch fields such as `appEntryPath`, `query`, `scene`, and `referrerInfo` match the Swift version. Optional booleans use `NSNumber *`. `nil` keeps the SDK default. To turn one off explicitly, pass `@NO`. The launch configuration is copied at the call, so later changes do not affect this launch.
- Set the navigation container before the first launch. When the same instance is entered again, call `launchWithConfig:completion:` directly and do not reset the navigation stack again.
- The resource format is the same as the Swift integration. With a remote SPM dependency, `updateManifestUrl` can be configured to download the first package. A built-in package must be packed with the local SDK's `Resources/JsApp.bundle`. Current SPM prefers the SDK's own resource bundle. Putting the business package only in the host bundle and assuming it overrides the SDK bundle does not work.

A complete controller sample that can be copied: [DMPExampleViewController.h](Examples/ObjectiveC/DMPExampleViewController.h) and [DMPExampleViewController.m](Examples/ObjectiveC/DMPExampleViewController.m). Add them to an Objective-C target that links the Dimina product, put the controller on the host navigation stack, and call `openMiniProgram` from a button. Replace the sample appId and the resource or manifest with the real mini program.

From the repository root, `bash iOS/Examples/ObjectiveC/verify.sh` builds the real SwiftPM SDK and compiles the arm64/x86_64 simulator Objective-C sample. That check does not include a launch run or device verification.

This adapter covers host launch and instance lifecycle. Swift extension modules, the map provider, and similar protocols are not exported through this Objective-C facade yet.

## Permissions

If the mini program uses system capabilities such as the camera or location, add the matching permission descriptions to `Info.plist`:

```xml
<key>NSCameraUsageDescription</key>
<string>This mini program needs to use your camera</string>
<key>NSLocationWhenInUseUsageDescription</key>
<string>This mini program needs to use your location</string>
```


## Sample project

Run:

```bash
open iOS/dimina.xcodeproj
```

Opening `dimina.xcodeproj` in Xcode shows the sample project. Before the sample project builds, it runs `copy-shared-resources.sh` and syncs resources from the root `shared/jsapp` and `shared/jssdk` into `iOS/dimina/Resources`.

## Running tests

Select an installed iOS simulator in Xcode, then run **Product > Test**. From the command line, get a device identifier with `xcrun simctl list devices available` first, then run this from the repository root:

```bash
xcodebuild test \
  -project iOS/dimina.xcodeproj \
  -scheme dimina \
  -destination 'platform=iOS Simulator,id=<SIMULATOR_UDID>' \
  -resultBundlePath /tmp/DiminaTests.xcresult
```

GitHub Actions pins macOS 26 and Xcode 26.5, and selects a runtime whose major and minor versions match the iOS Simulator SDK. If the matching simulator is missing, it is created or installed, the test waits until startup finishes, and then the full test runs. It does not fall back to an older runtime.

### JavaScriptCore compatibility on the simulator

Address-handling differences in JavaScriptCore on some simulator runtimes can crash in `JSRopeString::resolveToBuffer` or on a JSC compiler thread when PAG plays repeatedly. If that happens, keep the full pointer, the crashing instruction, and the runtime version, and check runtime compatibility with the same build artifact.

After choosing a runtime, check both PAG transfer modes, the pixel result, and the full playback flow. A simulator compatibility limit does not change the SDK's minimum supported iOS version.
