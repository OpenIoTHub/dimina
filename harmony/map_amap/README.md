# Dimina AMap adapter
[简体中文](README.zh-CN.md)

Optional AMap native map support for Dimina. Install the adapter version that matches the Dimina SDK:

```sh
ohpm install @didi-dimina/map-amap
```

```ts
import { DMPMapProviders } from '@didi-dimina/dimina';
import { DMPAMapProvider } from '@didi-dimina/map-amap';

DMPMapProviders.register('amap', new DMPAMapProvider(context, apiKey, () => privacyConsentGranted));
```

The host supplies the AMap platform key, the actual privacy-consent state, and location permission. Full configuration is in the [map integration guide](https://github.com/didi/dimina/blob/main/docs/Map-Integration.md). The core SDK does not depend on this optional adapter.
