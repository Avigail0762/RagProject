---
description: Creative Shortcuts cheat sheet — stack, run constraints, and module boundaries
alwaysApply: true
---

# Creative Shortcuts — project context

## Stack

- Static site: **HTML + CSS + vanilla ES modules** only. No bundler, no `package.json` required for the app itself.
- Entry: [`index.html`](index.html) → [`js/app.js`](js/app.js) (`async` bootstrap).

## Running / loading data

- **`fetch('./data/shortcuts.json')`** and **ES modules** fail on **`file://`**. Changes must assume a **local HTTP server** (Live Server, `npx http-server`, etc.). Call this out if users hit a blank or stuck “Loading…” state.

## Module roles (do not blur)

- [`js/loadData.js`](js/loadData.js) — fetch JSON, validate, group by `softwareId`, attach `searchBlobPc` / `searchBlobMac`.
- [`js/data.js`](js/data.js) — in-memory registry only (`setSoftwareData`, `getSoftwareById`, `getActiveKeys`, `getActiveKeyCodes`). No embedded shortcut arrays.
- [`js/shortcuts.js`](js/shortcuts.js) — cards, `setFilterContext`, `applyFilters`, category + token search, `getFilteredShortcuts` (training pool).
- [`js/keyboard.js`](js/keyboard.js) — `KEYBOARD_ROWS`, `KEY_NAME_MAP` (includes `Cmd` → Meta), `highlightKeys`, `setKeyboardPlatformLabels`.
- [`js/training.js`](js/training.js) — chord matching on `KeyboardEvent.code`; respects filters via `getFilteredShortcuts`.
- [`js/theme.js`](js/theme.js) — `localStorage` key `theme` only.

## Docs in repo root

- Human-facing project docs: `spec.md`, `plans.md`, `instructions.md`, `tasks.md`, `insights.md`. Update them when behavior or schema changes materially.
