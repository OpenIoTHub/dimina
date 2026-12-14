# Dimina mini program compiler
[简体中文](README.zh-CN.md)

[![npm version](https://img.shields.io/npm/v/@dimina/compiler.svg?style=flat)](https://www.npmjs.com/package/@dimina/compiler)

## Compiler

The Dimina mini program compiler (DMCC) compiles mini program source into the file format required by the Dimina mini program runtime.

### Install

The runtime requirement is Node.js 22.22.3 or newer. The compiler publishes ESM output only.

```sh
npm install @dimina/compiler -g
```

Or install it locally in a project:

```sh
npm install @dimina/compiler --save-dev
```

### Run with npx

If you do not want a global install, npx can run it directly:

```sh
# Run the compiler with npx
npx @dimina/compiler build [options]
```

When it is already installed in the project, add scripts in package.json:

```json
{
  "scripts": {
    "build": "dmcc build",
    "dev": "dmcc build -w"
  }
}
```

Then run them with npm:

```sh
# Compile the project
npm run build

# Development mode (watch for file changes)
npm run dev
```

### Usage

#### Basic commands

```sh
# Show the version
dmcc --version

# Compile a mini program
dmcc build [options]
```

#### build command options

```sh
Usage: dmcc build [options]

Options:
  -c, --work-path <path>     Directory of the files to compile (default: current directory)
  -s, --target-path <path>   Directory for the build output (default: current directory)
  -w, --watch                Watch for changes and recompile
  --sourcemap                Generate logic.js.map for breakpoint debugging in the native logic layer
  --compatibility-report    Write a static compatibility report; full builds only
  --no-app-id-dir            Do not include appId in the output root (default: false)
  -h, --help                 Show help
```

#### Examples

```sh
# Compile the mini program in the current directory
dmcc build

# Compile a given directory and write the output to another directory
dmcc build -c ./src -s ./dist

# Watch for file changes and recompile
dmcc build -w

# Full example: compile a given directory, write to a given directory, and watch
dmcc build -c ./src -s ./dist -w

# Omit appId from the output root
dmcc build --no-app-id-dir

# Generate the source map Harmony QuickJS needs for breakpoint debugging
dmcc build -c ./miniapp -s ./dist --sourcemap
```

Virtual script paths on Harmony, VS Code attach, and HDC port-forwarding configuration are in [JavaScript breakpoint debugging](../../../docs/JavaScript-Debugging.md).

### Compatibility report

```sh
dmcc build -c ./miniapp -s ./dist --compatibility-report
```

After a successful build, `dimina-compatibility-report.json` is written at the output root (by default `./dist/<appId>/`). The report lists directly referenced `wx` APIs, basic components recognized in templates, source locations, and the `[compat]` warnings from this build. `apis[].platforms` matches the Android, iOS, Harmony, and Web columns of the [capability reference](../../../docs/API-Reference.md). The values are `supported` (an implementation exists), `unavailable` (not provided), or `unverified` (not confirmed). `platforms: null` means the API is not in the manifest, and you should check whether the host registered it. `components[].listed` says whether the component is on the support list. Each one still needs to be verified on the target platform.

The static scan covers direct references such as `wx.foo` and `wx['foo']`. Dynamic property names, API arguments, runtime behavior, and desktop capabilities need to be checked separately. The same build may also pass `--sourcemap`. Watch mode, `--watch`, only prints the console warnings it continues to use.

### Compilation flow

The compiler converts mini program source into a format the Dimina mini program runtime can recognize:

```txt
app.js, index.js      ->  logic.js     (logic files)
app.ts, index.ts      ->  logic.js     (TypeScript logic files)
index.wxml            ->  page view module (written into that page's .js)
app.wxss, index.wxss  ->  app.css / the matching page .css
app.less, index.less  ->  app.css / the matching page .css
app.scss, index.scss  ->  app.css / the matching page .css
app.sass, index.sass  ->  app.css / the matching page .css
app.json, index.json  ->  main/app-config.json (runtime config)
game.js, game.json    ->  main/logic.js + main/app-config.json (mini game entry; no page view or styles)
miniprogram_npm/      ->  compile components and dependencies (npm components)
```

### CPU and memory tuning

DMCC runs at most two compilation stages concurrently by default, balancing compile speed, CPU peaks, and Worker memory. An ordinary WXSS/DDSS project does not load the Less or Sass runtime. The budget can be set explicitly for CI or for a development machine:

```sh
# Tight memory, or you want a lower CPU peak
DIMINA_COMPILER_MAX_WORKERS=1 dmcc build

# A larger build machine, preferring throughput
DIMINA_COMPILER_MAX_WORKERS=3 dmcc build

# V8 old-generation limit for one Worker (MiB, default cap 2048)
DIMINA_COMPILER_WORKER_MEMORY_MB=1024 dmcc build
```

Container environments read CPU and memory limits from cgroup v1/v2. The variables above only change the resource budget. They do not change logic/view/style output or incremental compilation semantics.

### WeChat mini game entry

When `compileType` in `project.config.json` is `game`, or the project has only `game.json` plus `game.js`/`game.ts` and no `app.json`, DMCC compiles it as a mini game. The output `main/app-config.json` contains `app.runtimeType: "game"` and `app.entryPagePath: "game"`. `main/logic.js` contains `game.js` and its local dependencies. WXML pages and page CSS are not generated. Runtime capabilities and boundaries are in [Running WeChat mini games](../../../docs/Mini-Game.md).

### TypeScript, Less, and Sass

- `.ts` files are converted to CommonJS by esbuild. DMCC does not type-check, and it does not read `tsconfig.json`
- ES module import supports relative paths, npm package paths, and mini program absolute paths that start with `/`
- `.less` files are compiled by Less. `.scss` and `.sass` files are compiled by Dart Sass
- If style preprocessing or a PostCSS transform fails, the build reports an error. It does not silently keep the original style

#### Supported file types

Logic files are looked up in this order: `.js` → `.ts`

Style files are looked up in this order: `.wxss` → `.ddss` → `.less` → `.scss` → `.sass`

See [TypeScript, Less, and SCSS support](./docs/typescript-less-scss-support.md).

### Custom file types

The compiler recognizes the built-in `wx*` extensions (`.wxml/.wxss/.wxs`) and the `dd*` extensions (`.ddml/.ddss`). Through `options.fileTypes` on the programmatic `build()` entry, custom brand extensions (such as `.qdml/.qdss/.qds`) can be **appended** on top of the built-in ones and compiled as equivalent to the matching built-in type:

```js
import build from '@dimina/compiler'

await build(targetPath, workPath, true, {
  fileTypes: {
    template: ['qdml'],   // extra template extensions, equivalent to .wxml/.ddml
    style: ['qdss'],      // extra style extensions, equivalent to .wxss/.ddss
    viewScript: ['qds'],  // extra WXS-like view scripts: covers .qds files and inline <qds> tags
  },
})
```

- Normalization is automatic: a leading dot is added, the value is lowercased, and duplicates are removed. Built-in entries come first and custom entries come after, which is the lookup priority.
- The built-in `wx` / `dd` families are always kept. Entries are only appended, never replaced.
- `viewScript` applies both to the **file extension** (`.qds`) and to the **inline tag** (`<qds module>`).
- The CLI does not expose a matching flag yet. Custom file types are injected through the programmatic entry.

### npm component support

The compiler resolves a `miniprogram_npm` directory that the developer tools or `miniprogram-ci` have already generated:

- npm components are searched from the current directory upward to the project root
- The component and its `usingComponents` dependencies are compiled
- Relative paths and mini program absolute-path component references are preserved
- The repository's batch compile entry reuses the persisted compile cache when it runs

#### npm component example

```json
// pages/index/index.json
{
  "usingComponents": {
    "lib-button": "lib-weapp/button",
    "custom-component": "./components/custom"
  }
}
```

See [npm support](./docs/npm-support.md).

### Compiled output layout

By default, compilation creates a directory named with the mini program ID under the target directory. Main-package resources live in a fixed `main/` subdirectory:

```txt
dist/
└── {appId}/
    └── main/
        ├── app-config.json     # global config
        ├── app.css             # global styles
        ├── logic.js            # main-package logic
        ├── pages_index.js      # page view code; the file name comes from the page path
        └── pages_index.css     # page styles
```

A subpackage produces a `sub_<root>/` directory beside `main/`. `--no-app-id-dir` removes only the `{appId}/` level. `main/` and the subpackage directories stay as they are:

```txt
dist/
└── main/
    ├── app-config.json
    ├── app.css
    ├── logic.js
    ├── pages_index.js
    └── pages_index.css
```

### Common problems

If compilation fails, check in this order:

1. Check the mini program directory layout and the `app.json` configuration
2. Check that `miniprogram_npm` has already been built and that project dependencies are fully installed
3. Use `-w` to watch file changes and read the latest error
