# Dimina Flutter integration sample
[简体中文](README.zh-CN.md)

This project shows how a Flutter host connects to the repository's Dimina Android, iOS, and Harmony SDKs through one `MethodChannel`. It uses the native full-screen container. It does not use `PlatformView`.

## Project layout

- Dart channel: `lib/dimina_host.dart`
- Android host: `android/app/src/main/kotlin/.../MainActivity.kt`
- iOS host: `ios/Runner/AppDelegate.swift`
- Harmony host: `ohos/entry/src/main/ets/`
- Sample mini programs: `shared/jsapp/` at the repository root

Android, iOS, and Harmony all depend on the current repository source through relative paths, which is suitable for verifying an SDK that is still in development. When copying this into a separate product repository, switch to a fixed-version dependency as described in each platform README, and place the mini program resources in the corresponding directory of the product project.

## App icon

The source image is `assets/app_icon.png`. To regenerate the per-platform sizes, run this from the repository root on macOS:

```bash
swift examples/flutter/tool/generate_app_icons.swift
```

## Android

Requires Flutter 3.47.1+, Java 17, Android API 26+, and an ARM64 device:

```bash
cd examples/flutter
flutter pub get
flutter run -d <android-device-id>
```

Gradle treats the repository `shared/` directory as a read-only assets root, so mini programs stay at `jsapp/<appId>/`. The Android SDK is consumed through a composite build of `android/dimina`.

## iOS

The Dimina SDK supports iOS 14+. The Runner deployment target in the current Flutter 3.47 template is iOS 15, and it uses Xcode 16+. Both Runner and the Dimina source compile in Swift 5 language mode:

```bash
cd examples/flutter
flutter pub get
flutter run -d <ios-device-or-simulator-id>
```

Runner references the repository root through a local Swift package. The package already carries `JsApp.bundle`. Before running on a device, configure the product team signing in Xcode. The sample `Info.plist` includes permission copy for commonly used capabilities. A production app should trim that copy to what it actually uses and localize it.

## Harmony

The Harmony target must use a Flutter SDK that supports OHOS/Harmony. Standard Flutter stable does not generate `flutter.har`:

```bash
# Point PATH at the OpenHarmony-SIG/Harmony Flutter SDK first
cd examples/flutter
flutter pub get
flutter run -d <harmony-device-id>
```

The OHOS Flutter tools generate `ohos/har/flutter.har`, Flutter assets, and the plugin registration files. The sample ArkTS project depends on `harmony/dimina` through a local ohpm dependency. Hvigor syncs mini program packages from `shared/jsapp` during the build. Configure signing in DevEco Studio before the first run.

## Acceptance path

1. Open the default `wx92269e3b2f304afc`.
2. Close it from the mini program capsule and return to the Flutter page.
3. Open it again, then use the Flutter page's Close mini program button (labeled "关闭小程序") to verify that the host can close it.
4. Switch between foreground and background, and confirm that Flutter does not forward App/Page lifecycle events more than once.

Resources, lifecycle, and production integration boundaries are covered in [`../../docs/Flutter-Integration.md`](../../docs/Flutter-Integration.md).
