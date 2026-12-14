# Dimina Air Battle
[简体中文](README.zh-CN.md)

A Canvas 2D WeChat mini game sample that does not depend on image or audio assets. The project entry and lifecycle follow the WeChat DevTools QuickStart. The aircraft, enemies, particles, and interface are original drawings in this project.

## Controls

- Tap the screen to start the game.
- On mobile, press and drag the aircraft. On PC, after the game starts, move the mouse and the aircraft follows and fires on its own.
- A red item restores one life point. A blue item grants six seconds of rapid twin-shot fire.
- The high score is stored in the current mini program's storage with `wx.getStorage` / `wx.setStorage`.

## Build

From the `fe` directory:

```sh
pnpm compile
```

The Web container shows Dimina Air Battle (`Dimina 空战`) in the app list. Its appId is `wx9f8c2d7e6a5b4c3d`. The three native platforms use the same compiled package at `shared/jsapp/wx9f8c2d7e6a5b4c3d` in the repository.
