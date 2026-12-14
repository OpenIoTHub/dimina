# Dimina frontend framework
[简体中文](README.zh-CN.md)

## Project structure

This project is made up of several packages:

- **common**: Shared utility functions used across the packages.
- **compiler**: Compiler for mini program source.
- **components**: Built-in standard mini program components.
- **container-sdk**: Web mini program container runtime SDK (`createContainer`, without UI). A host can embed it. Usage is in its [README](./packages/container-sdk/README.md).
- **container-ui**: App list, search, status prompts, and logo handling shared by Web and desktop hosts. Loading, opening, and importing apps go through host callbacks.
- **generator**: Connect a developer's own model, compile locally in the browser, and run in isolation. The entry is integrated into the Web demo's "AI 创建" (AI Create) workspace. See [Web AI mini program generation](../docs/AI-MiniProgram-Web.md).
- **container**: Container demo that consumes container-sdk. `index.html` is the demo entry (app list plus phone shell).
- **jdimina**: WebView SDK that provides the calling protocol for the webview component.
- **render**: Render layer, responsible for UI display and message handling.
- **server**: Web network-request proxy server, used to handle cross-origin requests.
- **service**: Logic layer (JavaScript runtime, worker thread, and message channel).

## Requirements

Node.js 22.22.3+ and pnpm 12.2.0+ are required. The repository configures Volta Node.js 22.22.3 and pins pnpm 12.2.0 through `packageManager`. If you use Volta, you can run pnpm commands directly in the `fe/` directory.

Workspace packages inherit the Node.js version in `fe/package.json` through `volta.extends`, so entering a package to run a script does not fall back to the global default. New workspace packages should configure the same inheritance. Upgrading Node.js only requires changing the Volta configuration in `fe/package.json` and keeping `.nvmrc` and `engines.node` in sync.

## Getting started

### Installation

```sh
# Enter the frontend workspace
cd fe

# Install dependencies
pnpm install
```

### Development

```sh
# Compile every mini program under ../examples/miniprogram/
pnpm compile

# Ignore the local compile cache and force a rebuild of every mini program under ../examples/miniprogram/
pnpm compile --force

# Build (development, uncompressed)
pnpm build:dev

# Build (production, minified)
pnpm build

# Preview the production build
pnpm preview

# Web development
pnpm dev

# Debug against a native container
pnpm dev:native

# Run tests
pnpm test

# Generate mini program packages
# Note: the shared/jsapp directory must exist
pnpm generate:app

# Generate the SDK package
# Note: run the build command first
pnpm generate:sdk
```

`pnpm dev` builds dependencies first, then starts the proxy and Vite together. Ctrl+C stops both services at once.
If development port 5173 is already in use, this startup reports an error and stops the proxy it started. It does not switch ports automatically.
`pnpm test:scripts` includes regressions for exit, restart, and port conflicts of a real development process. That group of process tests is skipped on Windows, or when the local development port is already in use.

### Resource generation tools

#### pnpm compile

Compiles every mini program under `../examples/miniprogram/` and writes the output to `packages/container/public`.

By default the command reads `packages/container/public/compile-cache.json`:

- A mini program with no changes at all is skipped entirely.
- When only ordinary source files change, affected pages are computed from the persisted dependency graph, and only the required view, logic, or style stage runs.
- When the compiler, JSON configuration, or file structure changes, it automatically falls back to a full compile of the whole mini program.

To ignore the local cache and recompile every sample mini program:

```sh
pnpm compile --force
```

A short flag is also supported:

```sh
pnpm compile -f
```

#### pnpm generate:app

Packages the compiled mini programs and copies them to `shared/jsapp` at the repository root.

Notes:
- `shared/jsapp` must already exist before the command runs, or the command stops
- Mini program version numbers are incremented automatically
- Generated resources include a `config.json` configuration file and an `[appId].zip` code package

#### pnpm generate:sdk

Packages the built SDK and copies it to `shared/jssdk` at the repository root.

Notes:
- A build command, `pnpm build` or `pnpm build:dev`, must be run first
- The SDK version number is incremented automatically
- Generated resources include a `config.json` configuration file and a `main.zip` SDK package

### vConsole debugging

The JSSDK depends on vConsole directly and bundles it with pageFrame statically and synchronously. It initializes only when a vConsole enable flag is detected. `pageFrame` checks URL parameters before render initialization. The Web container enables vConsole by default through a pageFrame URL parameter. After a debug flag is turned on, the three native SDKs append the same URL parameter.

What turns it on:
- Web container: always appends `?vconsole=1` when loading pageFrame
- Android: `Dimina.DiminaConfig.Builder().setDebugMode(true)`
- iOS: a Debug build, or `DMPAppConfig.isDebugMode = true`
- Harmony: a debug HAP, or `DMPAppConfig.isDebugMode = true`

Notes:
- vConsole is bundled with pageFrame statically and synchronously, and initializes only when the enable flag is present
- The Web container appends the enable flag by default. On the three native platforms, each debug flag controls whether the enable flag is appended

### The dmcc compiler

See the [compiler guide](./packages/compiler/README.md).
