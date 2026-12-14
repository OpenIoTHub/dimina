# Shared container UI
[简体中文](README.zh-CN.md)

The Web demo and desktop hosts share the app-list DOM, search filtering, loading and empty states, open state, and logo handling. The host provides the catalog and the actions. This package does not depend on the phone shell, browser routing, the AI workspace, or MyGo.

```js
import { AppListView, getAppInfo } from '@dimina/container-ui'
import '@dimina/container-ui/style.css'

const list = new AppListView({
  loadApps: async () => (await host.listApps()).map(getAppInfo),
  onOpen: app => host.openApp(app.appId),
  refreshable: true,
  action: {
    label: 'Import mini program',
    onClick: () => host.importApp(),
    refreshAfter: true,
  },
})
mount.appendChild(list.el)
await list.refresh()
```

`setExtraApps()` supplies locally generated projects pinned to the top. Entries with `generated: true` show a generated-project marker. The open action is still left to the host. An action that returns `false` means cancel, and `refreshAfter` does not refresh the catalog. Errors are shown in the list. When the host removes the whole view, call `destroy()` to detach event listeners and ignore unfinished async results.

Shared styles cover only the component's basic structure and interaction states. Phone-simulator scaling, the top status bar, and the desktop window's type size and spacing come from each host's own styles. This package is an internal workspace source package. The host Vite build inlines it, and it is not published on its own.
