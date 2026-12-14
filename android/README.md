# Dimina Android SDK
[简体中文](README.zh-CN.md)

[![dimina](https://jitpack.io/v/didi/dimina.svg)](https://jitpack.io/#didi/dimina)

## System requirements

- Android SDK: minimum API 26 (Android 8.0)
- Java 17
- Android Gradle Plugin 8.0+
- ARM64 only (arm64-v8a)

## Quick integration

### Step 1: Add the JitPack repository

Add the following to `settings.gradle` or `settings.gradle.kts` in the project root:

```kotlin
dependencyResolutionManagement {
    repositories {
        // other repositories...
        maven { url = uri("https://jitpack.io") }
    }
}
```

### Step 2: Add the dependency

Add the following to `build.gradle` or `build.gradle.kts` in the application module:

#### Groovy DSL

```groovy
dependencies {
    // Dimina core library
    implementation 'com.github.didi.dimina:dimina:latest.release'
}
```

#### Kotlin DSL

```kotlin
dependencies {
    // Dimina core library
    implementation("com.github.didi.dimina:dimina:latest.release")
}
```

### Step 3: Initialize the SDK

Initialize the Dimina SDK in the application's `Application` class:

```kotlin
import com.didi.dimina.Dimina

class MyApplication : Application() {
    override fun onCreate() {
        super.onCreate()

        Dimina.init(this, Dimina.DiminaConfig.Builder()
            // Debug mode: controls log output and lets pageFrame initialize vConsole
            // Debug mode skips the "app already up to date" check and always runs JSSDK and JSApp update detection
            .setDebugMode(true)
            // Optional: must be set during SDK init; native path resolution and the logic layer share this prefix
            .setVirtualFilePrefix("host-file://")
            .build()
        )
    }
}
```

#### Debug mode and vConsole

When `setDebugMode(true)` is configured before `Dimina.init`, the SDK appends `?vconsole=1` while loading pageFrame. The host controls this switch. It applies to both Debug and Release AARs, and it is off by default. The JSSDK depends on vConsole directly and bundles it with pageFrame statically and synchronously. pageFrame initializes vConsole synchronously, before render initialization, only when that enable flag is detected.

In debug mode, `console.log/info/warn/error/debug` from the logic thread is forwarded to vConsole, and `wx.request` requests together with their success or failure results appear in the Network panel. Logs from the startup phase are buffered and delivered after the page render channel is ready (at most 200 entries).

The `MiniProgram Storage` panel reads the current appId's native MMKV data through the mini program Storage API, including keys that are still valid in current storage and in legacy storage. It refreshes when the panel opens or when Refresh is clicked. It supports adding, editing, and confirming deletion as JSON, then reads MMKV again after success. Operations take effect immediately. vConsole's built-in Storage panel still represents the WebView's browser storage. The logic-thread collection above is enabled only when the Android SDK has `setDebugMode(true)`. `uploadFile`, `downloadFile`, and WebSocket traffic are not included yet.

### Step 4: Launch a mini program

Place the compiled mini program archive in the `app/src/main/assets/jsapp` folder. Name each folder with the mini program ID. The sample project in this repository copies resources from the root `shared/jsapp` into that directory at build time. Each mini program folder must contain:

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
assets/
  └── jsapp/
      ├── wx92269e3b2f304afc/
      │   ├── config.json
      │   └── wx92269e3b2f304afc.zip
      └── wxbaf4b47de04f1d8a/
          ├── config.json
          └── wxbaf4b47de04f1d8a.zip
```

A built-in package is extracted by `versionCode` into the application sandbox directory at startup, then run from there. The responsibility boundary for dynamic delivery, remote download, and `wx.getUpdateManager` is described in [Mini program package updates](../docs/MiniProgram-Update.md).

Launch a mini program:

```kotlin
// Create a MiniProgram from config.json
val miniProgram = MiniProgram(
    appId = "wx92269e3b2f304afc",  // unique mini program id
    name = "Mini program name",      // mini program name
    versionCode = 1,            // version code
    versionName = "1.0.0",      // version name
    path = "example/index",      // mini program entry path
    // updateManifestUrl = "https://example.com/jsapp/wx92269e3b2f304afc.json" // optional: remote update manifest
)

// Launch the mini program
Dimina.getInstance().startMiniProgram(context, miniProgram)
```

When the host closes a mini program itself, call the lifecycle-safe close entry:

```kotlin
val accepted = Dimina.getInstance().closeMiniProgram("wx92269e3b2f304afc")

// On the main thread, destroy every mini program instance and keep persistent data
Dimina.getInstance().destroyAllMiniPrograms()
```

This method must be called on the main thread. A return value of `true` means the running page accepted the exit request. A return value of `false` means `appId` is empty or there is no corresponding Activity. Do not call `Activity.finish()` or `MiniApp.clear()` directly. That bypasses the exit lifecycle and cross-mini-program source restoration.

Uninstalling an installed package keeps mini program Storage and persistent files by default. Pass `clearUserData = true` to clear them as well:

```kotlin
Dimina.getInstance().uninstallMiniProgram("wx92269e3b2f304afc")
Dimina.getInstance().uninstallMiniProgram("wx92269e3b2f304afc", clearUserData = true)
```

Concurrent updates, cleanup of packages waiting to be applied, and the full behavior on each platform are described in [Mini program package updates](../docs/MiniProgram-Update.md).

## Modules

- **dimina**: the core library, including the mini program runtime, UI components, and lifecycle management
- **engine-qjs**: the QuickJS JavaScript engine, which provides the JS execution environment
