# Dimina.Desktop
[简体中文](README.zh-CN.md)

Open Dimina mini programs in standalone windows from a .NET client. This fits WPF, WinForms, and other hosts that are compatible with .NET Standard 2.0.

```csharp
using Dimina.Desktop;

var dimina = await DiminaDesktop.StartAsync(new DesktopOptions {
    RuntimePath = runtimePath,
    PackagesDir = packagesDir,
    DataDir = dataDir,
});
var window = await dimina.OpenAppAsync(new OpenAppOptions { AppId = "your-app-id" });
// When the client exits: await dimina.DisposeAsync();
```

The binding does not include the native runtime. Download the full SDK package for the target platform from the GitHub Release of the same version, and ship the runtime and the compiled mini program output with the client.

Configuration, native capabilities, platform dependencies, and lifecycle behavior are documented in the [SDK integration guide](https://github.com/didi/dimina/blob/main/desktop/sdk/README.md).
