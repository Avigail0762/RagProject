---
description: Filter pipeline, training pool, and platform helpers (JS modules)
globs: js/**/*.js
alwaysApply: false
---

# Filters, training, platform

## Filter pipeline

- Card visibility = **category** (`all` or exact `category` string) **AND** multi-token **search** over the active platform’s precomputed `searchBlob`.
- Keep **`setFilterContext` + `applyFilters`** in sync after state changes. If training may be active, call **`trainingNotifyContextChanged`** from [`js/training.js`](js/training.js).

## Platform

- Never hardcode `keysPc` in UI logic; use **`getActiveKeys(shortcut, platform)`** and **`getActiveKeyCodes`** from [`js/data.js`](js/data.js).

## Training

- Pool = **`getFilteredShortcuts()`** in [`js/shortcuts.js`](js/shortcuts.js) — same rules as visible cards.
- Chords compare **`KeyboardEvent.code`** to the active `keyCodesPc` / `keyCodesMac` array.

## Keyboard highlights

- Human labels must exist in **`KEY_NAME_MAP`** in [`js/keyboard.js`](js/keyboard.js) (including **`Cmd`** for Mac). New symbols need a map entry and usually a physical `data-key` on the rendered keyboard.
