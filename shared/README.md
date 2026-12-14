# Dimina shared resources
[简体中文](README.zh-CN.md)

`shared/` holds the mini program packages and JSSDK output used by the repository's sample projects. Android, iOS, and Harmony copy resources from here at build time, so the same files are not maintained separately in the three platform directories.

This directory is the resource source for the Dimina repository. It is not a release layout that a product host must adopt. Integrators can place a fixed version of the resources in their own project as described in each platform README, or connect a separate package-management flow.

## Directory layout

```text
shared/
├── jsapp/
│   └── <appId>/
│       ├── config.json
│       └── <appId>.zip
└── jssdk/
    ├── config.json
    └── main.zip
```

- `jsapp/`: compiled mini program packages. Each directory is named with an `appId` and contains the package configuration and a zip of the same name.
- `jssdk/`: packaged output of Service, Render, and the related frontend runtime.

## Generate resources

After installing dependencies and finishing compilation in `fe/`, run:

```sh
cd fe
pnpm compile
pnpm build
pnpm generate:app
pnpm generate:sdk
```

`generate:app` updates `shared/jsapp`. `generate:sdk` updates `shared/jssdk`. Both commands increment the version of the corresponding resource. When you are only verifying frontend code, do not accidentally commit version changes in the generated resources.

## Where each platform copies resources

| Platform | Mini program resources | JSSDK resources | Copy entry in the repository |
| --- | --- | --- | --- |
| Android | `android/app/src/main/assets/jsapp/` | `android/dimina/src/main/assets/jssdk/` | `copySharedJsappToAssets` and `copySharedJssdkToAssets` Gradle tasks |
| iOS | `iOS/dimina/Resources/JsApp.bundle/` | `iOS/dimina/Resources/JsSdk.bundle/` | Xcode Build Phase runs `iOS/copy-shared-resources.sh` |
| Harmony | `harmony/entry/src/main/resources/rawfile/jsapp/` | `harmony/dimina/src/main/resources/rawfile/jssdk/` | configuration-phase callback in `harmony/hvigorfile.ts` |

These copy entries are already configured in the repository's sample projects. There is no need to add the Build Phase or build tasks again by hand.

## Add a mini program package

To add a package, create a directory named with the `appId` under `shared/jsapp/`:

```text
shared/jsapp/wx92269e3b2f304afc/
├── config.json
└── wx92269e3b2f304afc.zip
```

The `appId` in `config.json` must match the directory name and the zip file name. When updating an existing package, also increment `versionCode`. Otherwise the native SDK may keep using the old version already in the sandbox.
