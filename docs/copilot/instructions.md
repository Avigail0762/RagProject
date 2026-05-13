# Creative Shortcuts Cheat Sheet — Run & Maintenance Guide

## Running the Project

### Option 1: Direct File Open (not recommended)

```
1. Navigate to the project folder
2. Double-click index.html
3. It opens in your default browser
```

> **Important:** Shortcut data is loaded from `data/shortcuts.json` via `fetch()`. That request **fails on most browsers when opened as `file://`**. You must use a local static server (Options 2–4) for the app to work.

> ES Modules (`type="module"`) also require a server context on some browsers (Chrome may block local file imports).

### Option 2: VS Code Live Server (recommended)

```
1. Install the "Live Server" extension in VS Code
2. Right-click index.html in the Explorer panel
3. Select "Open with Live Server"
4. Browser opens at http://127.0.0.1:5500
```

### Option 3: Python Simple Server

```bash
# From inside the project folder:
python -m http.server 8080
# Then open: http://localhost:8080
```

### Option 4: Node.js serve

```bash
npx serve .
# Then open the URL shown in terminal
```

---

## Project Structure

```
Basic App/
├── index.html              ← Entry point (serve via local server)
├── data/
│   └── shortcuts.json      ← Source of truth: software list + all shortcuts
├── css/
│   ├── variables.css       ← All design tokens (edit to change colors/spacing)
│   ├── base.css            ← CSS reset and typography
│   ├── layout.css          ← Page grid, training panel, platform toggle
│   ├── keyboard.css        ← Visual keyboard component styles
│   └── cards.css           ← Shortcut cards, category chips
├── js/
│   ├── loadData.js         ← fetch + validate JSON, build in-memory bundles
│   ├── data.js             ← Registry getters/setters (populated after load)
│   ├── keyboard.js         ← Keyboard rendering, highlights, PC/Mac labels
│   ├── shortcuts.js        ← Cards, filters, search, keyboard wiring
│   ├── training.js         ← Training mode chord matching
│   ├── theme.js            ← Dark mode toggle logic
│   └── app.js              ← Async bootstrap, UI wiring, global state
├── scripts/
│   └── generate-shortcuts-json.mjs  ← Pretty-print data/shortcuts.json
└── *.md                    ← Documentation files
```

---

## `data/shortcuts.json` — API / integration

Root shape:

```json
{
  "software": [
    {
      "id": "photoshop",
      "label": "Adobe Photoshop",
      "icon": "🖼️",
      "accent": "#1473E6"
    }
  ],
  "shortcuts": [
    {
      "id": "ps-save",
      "softwareId": "photoshop",
      "action": "Save",
      "description": "Save the current document",
      "category": "File",
      "keysPc": ["Ctrl", "S"],
      "keysMac": ["Cmd", "S"],
      "keyCodesPc": ["ControlLeft", "KeyS"],
      "keyCodesMac": ["MetaLeft", "KeyS"]
    }
  ]
}
```

| Field | Required | Notes |
|-------|----------|--------|
| `software[].id` | yes | Stable ID; used in navigation and `softwareId` on shortcuts |
| `software[].label`, `icon`, `accent` | yes | Shown in UI; `accent` is a hex color |
| `shortcuts[].id` | yes | Unique across **all** shortcuts |
| `shortcuts[].softwareId` | yes | Must match a `software[].id` |
| `shortcuts[].action` | yes | Title shown on the card and in training prompts |
| `shortcuts[].description` | optional | Included in search; may be empty string |
| `shortcuts[].category` | yes | Used for category chips and search |
| `keysPc` / `keysMac` | yes | Human labels for chips and `highlightKeys()` (see mapping below) |
| `keyCodesPc` / `keyCodesMac` | yes | `KeyboardEvent.code` values for training and exact chord detection |

At runtime, `loadData.js` groups flat `shortcuts` under each software entry and adds precomputed `searchBlobPc` / `searchBlobMac` (lowercase concatenation of action, description, category, and keys) for fast filtering.

---

## How to Add a New Software

1. Open `data/shortcuts.json`
2. Append an entry to the `software` array with `id`, `label`, `icon`, `accent`
3. Append shortcut objects to `shortcuts` with `softwareId` set to that `id`
4. Reload the app (with a local server running)

---

## How to Add a Shortcut

1. Open `data/shortcuts.json`
2. Add an object to the `shortcuts` array with all required fields (see table above)
3. Ensure `id` is globally unique
4. Run `node scripts/generate-shortcuts-json.mjs` if you want the file pretty-printed

---

## How to Change an Accent Color

1. Open `data/shortcuts.json`
2. Find the software object in `software`
3. Change `accent`
4. Reload the page — cards, badges, and active nav use `--software-accent`

---

## How to Change Global Theme Colors

1. Open `css/variables.css`
2. Modify the properties under `:root` (light theme) or `html[data-theme="dark"]` (dark theme)
3. Changes apply everywhere automatically via CSS cascade

---

## How to Add a Keyboard Row or Key

1. Open `js/keyboard.js`
2. Find the `KEYBOARD_ROWS` array
3. Add a new key object to the appropriate row:

```js
{ label: 'PgUp', code: 'PageUp', size: 'normal' }
```

4. Available sizes: `'normal'`, `'wide'` (1.5×), `'wider'` (2×), `'space'` (6×)

---

## Key Name Mapping

When defining `keysPc` / `keysMac` in JSON, use these exact token strings (they map to highlighted keys via `KEY_NAME_MAP` in `keyboard.js`):

| Key Name | Highlights |
|---|---|
| `Ctrl` | Both Ctrl keys (`ControlLeft` / `ControlRight`) |
| `Cmd` | Both Command keys (`MetaLeft` / `MetaRight`) — use on Mac chord display |
| `Shift` | Both Shift keys |
| `Alt` | Both Alt keys |
| `Enter` | Enter key |
| `Backspace` | Backspace key |
| `Tab` | Tab key |
| `Space` | Spacebar |
| `Esc` | Escape key |
| `Delete` | Delete key |
| `A`–`Z` | Letter key |
| `0`–`9` | Number key (main row) |
| `F1`–`F12` | Function key |

---

## Modifying Responsive Breakpoints

Edit `css/layout.css`:

- `@media (max-width: 1024px)` — switch sidebar to horizontal tabs
- `@media (max-width: 640px)` — switch tabs to dropdown, scale keyboard to 70%

---

## Theme Persistence

The selected theme (`"light"` or `"dark"`) is saved to `localStorage` under the key `"theme"`. To reset to the default theme, run in the browser console:

```js
localStorage.removeItem('theme');
location.reload();
```

---

## PC / Mac preference

The key style toggle (`PC` vs `Mac`) is stored under `localStorage` key `"shortcuts-platform"` (`"pc"` or `"mac"`). Clear it to fall back to PC on next load:

```js
localStorage.removeItem('shortcuts-platform');
location.reload();
```

---

## No Build Step

This project has **no build step, no npm, no bundler, no transpiler**. It uses native ES Modules which are supported by all modern browsers. There is no `package.json` — just open the HTML file.

---

## Updating Documentation

| File | Update when... |
|---|---|
| `spec.md` | System requirements change, new components added, design tokens updated |
| `plans.md` | Architecture changes, new modules added, data flow changes |
| `tasks.md` | Tasks are completed or new tasks are identified |
| `instructions.md` | JSON schema, run instructions, or editor workflows change |
| `insights.md` | New performance findings or UX decisions are made |
