# DiminaMapAMap (Swift Package)
[简体中文](README.zh-CN.md)

The Dimina main repository provides two Swift Package products: the `Dimina` core SDK and the optional `DiminaMapAMap` AMap adapter.

## Integrate from the same repository

1. In Xcode **Add Package Dependencies**, add `https://github.com/didi/dimina.git` and select a version or branch that contains the map product.
2. Link the `DiminaMapAMap` product to the application target. It depends on the same `Dimina` core target.
3. Take the resources from `MAMapKit.xcframework/ios-arm64/MAMapKit.framework/AMap.bundle` downloaded by SwiftPM, and add them to the application target's **Copy Bundle Resources**. The XCFramework downloaded by Xcode is under `SourcePackages/artifacts` in DerivedData. The same resource can also be taken from the local package in a Release and kept in the host project for CI. AMap looks up resources from the application main bundle. Resources that exist only inside the framework are not enough.
4. Register on the main actor before opening a mini program:

```swift
import Dimina
import DiminaMapAMap

DMPMapProviders.register("amap", provider: DiminaMapAMap.DMPAMapProvider(
    apiKey: apiKey,
    hasPrivacyConsent: { privacyConsentGranted }
))
```

The host provides the key and the actual privacy consent. Location requires `NSLocationWhenInUseUsageDescription`. Do not link another version of MAMapKit or AMapFoundationKit as well.

Selecting only `Dimina` does not link the AMap SDK. Binary targets in the same package may still be downloaded while SwiftPM resolves dependencies.

**Version boundary:** the map product in the main repository is available starting with 1.7.6. The 1.7.5 tag and earlier tags do not contain it. Before the 1.7.6 tag is published, select a branch or commit that contains the change. Adding a Release asset alone does not change `Package.swift` inside an older tag.

## Offline integration

Download `DiminaMapAMap-<version>.zip` from a Dimina Release and unzip it. Add it with **Add Package Dependencies → Add Local**, and link the `DiminaMapAMap` product. Resources are in `Resources/AMap.bundle` and must also be copied into the host main bundle.

The local package contains the `Dimina` core source of the same version and the AMap binaries, and it provides both the `Dimina` and `DiminaMapAMap` products. It replaces the remote Dimina package. If a remote dependency is already present, remove it first, then link the two products the application needs from the local package. Do not add both copies at once. Third-party dependencies of the core SDK still need to be resolved over the network, or satisfied from an existing cache.

The AMap official libraries currently pinned support arm64 iOS devices and the x86_64 iOS simulator. They do not include an arm64 simulator slice. On Apple silicon, use a device or an x86_64/Rosetta simulator.

## Release maintenance

```sh
python3 scripts/package-ios-amap.py --version <core-sdk-version> --output /tmp/dimina-map-release
```

The script checks the vendor SHA-256 and produces a local Swift Package ZIP and two XCFramework ZIPs. The release flow builds the local package and the main-repository map product, then attaches the artifacts. It does not overwrite a binary asset that already exists.

`Package.swift` at the repository root pins the remote binary URL and checksum. It currently reuses the AMap assets from the `v1.7.5` Release. A core version bump does not require republishing the same AMap binaries. When upgrading the AMap version, first publish and verify the XCFramework at a new immutable URL, then update the manifest URL and the `swift package compute-checksum` result, and finally publish the core version tag that references that manifest.
