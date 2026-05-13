---
description: Required fields and IDs for data/shortcuts.json
globs: data/**/*.json
alwaysApply: false
---

# shortcuts.json

## Root

- `software`: array of `{ id, label, icon, accent }`.
- `shortcuts`: flat array of shortcut rows (grouped at runtime by `loadData.js`).

## Each shortcut row

| Field | Notes |
|-------|--------|
| `id` | Globally unique string |
| `softwareId` | Must match `software[].id` |
| `action` | Card title + training prompt |
| `description` | Optional; included in search blobs |
| `category` | Used for category chips |
| `keysPc`, `keysMac` | Display strings for chips / `highlightKeys` |
| `keyCodesPc`, `keyCodesMac` | `KeyboardEvent.code` values; keep lengths consistent with chord |

When adding Ctrl/Cmd shortcuts, update **both** `keys*` and `keyCodes*` pairs for PC and Mac.
