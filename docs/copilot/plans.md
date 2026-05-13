# Creative Shortcuts Cheat Sheet — Architectural Plan

## 1. Module Dependency Graph

```
app.js (entry point)
├── imports theme.js      → reads/writes localStorage, toggles html[data-theme]
├── imports keyboard.js   → renders keyboard DOM, exposes highlightKeys()
├── imports shortcuts.js  → renders cards, wires hover/click → keyboard.js
└── imports data.js       → SOFTWARE_DATA (static, no side effects)

shortcuts.js
└── imports keyboard.js   (uses highlightKeys / clearHighlights)

keyboard.js               (no imports — pure DOM utility)
data.js                   (no imports — static data export)
theme.js                  (no imports — reads/writes localStorage + DOM)
```

---

## 2. UI Layout Architecture

### 2.1 CSS Grid Body Layout

```css
body {
  display: grid;
  grid-template-areas:
    "header header"
    "sidebar main";
  grid-template-columns: 240px 1fr;
  grid-template-rows: 64px 1fr;
  min-height: 100vh;
}

header  { grid-area: header; }
aside   { grid-area: sidebar; }
main    { grid-area: main; }
```

### 2.2 Main Area Layout

```
<main>
  ├── <section id="keyboard-section">
  │     ├── <h2>Keyboard Shortcuts</h2>
  │     └── <div id="keyboard-container">  ← keyboard.js renders here
  │
  └── <section id="cards-section">
        ├── <div class="section-header">
        │     ├── <h3 id="software-title">Software Name</h3>
        │     └── <span id="shortcut-count">12 shortcuts</span>
        └── <div id="cards-grid">           ← shortcuts.js renders here
```

### 2.3 Responsive Transitions

```
> 1024px                641–1024px              ≤ 640px
┌──────┬──────────┐    ┌──────────────────┐    ┌──────────────────┐
│      │ keyboard │    │ [tab tab tab..] │    │ [▼ Photoshop ]   │
│ side │──────────│    ├──────────────────┤    ├──────────────────┤
│ bar  │  cards   │    │ keyboard (100%)  │    │ keyboard (70%)   │
│      │          │    ├──────────────────┤    ├──────────────────┤
└──────┴──────────┘    │  cards grid      │    │  cards grid      │
                       └──────────────────┘    └──────────────────┘
```

---

## 3. Theme Switching Architecture

### 3.1 Mechanism

The theme system uses a **single attribute on `<html>`** to cascade all design tokens:

```
localStorage["theme"] = "dark" | "light"
         ↓
html[data-theme="dark"]    ← JS sets/removes this attribute
         ↓
css: html[data-theme="dark"] { --bg-primary: #0F0F1A; ... }
         ↓
All descendants inherit updated custom properties automatically
```

### 3.2 Theme Toggle Flow

```
User clicks toggle button
         ↓
toggleTheme() in theme.js
         ↓
Read current html.dataset.theme
         ↓
Flip to opposite ("dark" ↔ "" )
         ↓
Set html.dataset.theme = newTheme
         ↓
Save to localStorage
         ↓
Swap button icon (moon ↔ sun SVG) via .hidden class on two <span> children
```

### 3.3 Init Flow (on page load)

```
DOMContentLoaded
         ↓
initTheme() — same as before (localStorage "theme")
         ↓
async init():
  read localStorage "shortcuts-platform" → state.platform
  setFilterContext({ platform, searchQuery, categoryId })
  fetch("./data/shortcuts.json") via loadShortcutsData()
         ↓
setSoftwareData(bundles) — nested software[] with .shortcuts[]
         ↓
renderKeyboard() + setKeyboardPlatformLabels(platform)
         ↓
buildSidebar / buildTabStrip / buildMobileSelect
         ↓
renderShortcuts(activeSoftware) → applyFilters() inside
buildCategoryFilter()
wireSearch / wirePlatformToggle / wireTraining / wireThemeToggle
```

### 3.4 Why `<html>` Not `<body>`

Using `html[data-theme]` ensures the attribute is available before `<body>` renders, preventing a flash-of-wrong-theme on fast connections. It also covers any `<head>` meta-theme-color if added later.

---

## 4. Software Accent Color Architecture

### 4.1 Mechanism

Each software has a CSS custom property `--software-accent` that is set dynamically on `<main>` via JavaScript when a software is selected:

```js
// In shortcuts.js
document.body.style.setProperty('--software-accent', software.accent);
```

This scoped override cascades down to all child elements (keyboard active keys, card badges, sidebar active item) without touching any other element.

### 4.2 Accent Propagation

```
SOFTWARE_DATA[n].accent (hex)
         ↓
mainEl.style.setProperty('--software-accent', hex)
         ↓
.key--active    { background: var(--software-accent) }
.category-badge { background: color-mix(in srgb, var(--software-accent) 15%, transparent) }
.key-chip       { border-color: var(--software-accent) }
.sidebar-item.active { border-left: 3px solid var(--software-accent) }
```

---

## 5. Visual Keyboard Rendering Plan

### 5.1 KEYBOARD_ROWS Data Structure

```js
const KEYBOARD_ROWS = [
  // Row 0: Escape + Function keys
  [
    { label: 'Esc',   code: 'Escape',      size: 'normal' },
    { label: 'F1',    code: 'F1',          size: 'normal' },
    // ... F2-F12
  ],
  // Row 1: Backtick + Number row + Backspace
  [
    { label: '`',     code: 'Backquote',   size: 'normal' },
    { label: '1',     code: 'Digit1',      size: 'normal' },
    // ... 2-0, -, =
    { label: '⌫',    code: 'Backspace',   size: 'wider' },
  ],
  // Row 2: Tab + QWERTY + \
  [
    { label: 'Tab',   code: 'Tab',         size: 'wide' },
    { label: 'Q',     code: 'KeyQ',        size: 'normal' },
    // ... W-P, [, ]
    { label: '\\',    code: 'Backslash',   size: 'wide' },
  ],
  // Row 3: CapsLock + ASDF + Enter
  [
    { label: 'Caps',  code: 'CapsLock',    size: 'wide' },
    { label: 'A',     code: 'KeyA',        size: 'normal' },
    // ... S-L, ;, '
    { label: 'Enter', code: 'Enter',       size: 'wider' },
  ],
  // Row 4: Shift + ZXCV + Shift
  [
    { label: '⇧',    code: 'ShiftLeft',   size: 'wider' },
    { label: 'Z',     code: 'KeyZ',        size: 'normal' },
    // ... X-M, ,, ., /
    { label: '⇧',    code: 'ShiftRight',  size: 'wider' },
  ],
  // Row 5: Ctrl + Alt + Space + Alt + Ctrl
  [
    { label: 'Ctrl',  code: 'ControlLeft', size: 'wide' },
    { label: 'Alt',   code: 'AltLeft',     size: 'wide' },
    { label: '',      code: 'Space',       size: 'space' },
    { label: 'Alt',   code: 'AltRight',    size: 'wide' },
    { label: 'Ctrl',  code: 'ControlRight',size: 'wide' },
  ],
];
```

### 5.2 renderKeyboard() Algorithm

```
1. For each row in KEYBOARD_ROWS:
   a. Create <div class="keyboard-row">
   b. For each key in row:
      i.  Create <div class="key key--{size}" data-key="{code}">
      ii. Set textContent = key.label
      iii. Append to row div
   c. Append row to container
```

### 5.3 highlightKeys() Algorithm

```
highlightKeys(keysArray: string[])
  // keysArray = human-readable: ["Ctrl", "S"]
  1. Call clearHighlights() first
  2. For each key in keysArray:
     a. Map key name to KeyboardEvent.code(s) via KEY_NAME_MAP
        "Ctrl"  → ["ControlLeft", "ControlRight"]
        "Cmd"   → ["MetaLeft", "MetaRight"]
        "Shift" → ["ShiftLeft", "ShiftRight"]
        "Alt"   → ["AltLeft", "AltRight"]
        "S"     → ["KeyS"]
        "F5"    → ["F5"]
     b. Query all [data-key="{code}"] elements
     c. Add class .key--active to each
```

### 5.4 KEY_NAME_MAP

```js
const KEY_NAME_MAP = {
  'Ctrl':       ['ControlLeft', 'ControlRight'],
  'Cmd':        ['MetaLeft', 'MetaRight'],
  'Shift':      ['ShiftLeft', 'ShiftRight'],
  'Alt':        ['AltLeft', 'AltRight'],
  'Enter':      ['Enter'],
  'Backspace':  ['Backspace'],
  'Tab':        ['Tab'],
  'Space':      ['Space'],
  'Esc':        ['Escape'],
  'Delete':     ['Delete'],
  'A': ['KeyA'], 'B': ['KeyB'], 'C': ['KeyC'], ... 'Z': ['KeyZ'],
  '0': ['Digit0'], ... '9': ['Digit9'],
  'F1': ['F1'], ... 'F12': ['F12'],
};
```

---

## 6. State Management Plan

All state lives in a single plain object in `app.js`:

```js
const state = {
  activeSoftware: 'photoshop',
  searchQuery: '',
  categoryId: 'all',
  platform: 'pc', // or 'mac' — persisted in localStorage "shortcuts-platform"
};
```

Pinned shortcut state remains module-private in `shortcuts.js` (`_pinnedShortcutId`).

### State Transitions

```
sidebar click(softwareId)
  → state.activeSoftware = softwareId; state.searchQuery = ''; state.categoryId = 'all'
  → clearPinnedCard(); setFilterContext(...); renderShortcuts(); buildCategoryFilter(); updateNavActive()

search input (debounced 200ms)
  → state.searchQuery = value; setFilterContext; applyFilters(); trainingNotifyContextChanged()

category chip
  → state.categoryId; setFilterContext; applyFilters(); trainingNotifyContextChanged(); rebuild chips

platform toggle
  → state.platform; persist; setKeyboardPlatformLabels; refreshCardsForPlatform(); applyFilters(); trainingNotifyContextChanged()

card hover
  → highlightKeys(getActiveKeys(shortcut, platform))

theme toggle click
  → toggleTheme()
```

---

## 9. Search & filter algorithm (`shortcuts.js`)

**Token search:** `searchQuery` is trimmed, lowercased, split on whitespace into tokens `T[]`. A shortcut matches if **every** token appears as a substring of the precomputed blob (`searchBlobPc` or `searchBlobMac` from loader), where the blob concatenates `action`, `description`, `category`, and the space-joined active platform keys.

**Category:** If `categoryId === 'all'`, pass; else shortcut.category must equal `categoryId` (case-sensitive string match).

**Composition:** For each card in the current software grid, `visible = matchesCategory && matchesSearch`. Toggle `.hidden` on non-matches; update count and empty state.

---

## 10. Training mode algorithm (`training.js`)

1. **Pool:** `getFilteredShortcuts()` in `shortcuts.js` — same visibility rules as browse mode (current software, category, search, implicit in DOM).
2. **Round:** Pick uniform random shortcut from pool. Display `action` as prompt. Track `pressed` as a `Set` of `KeyboardEvent.code` from `keydown`; remove on `keyup`.
3. **Wrong chord:** If any pressed code is not in `expected = new Set(getActiveKeyCodes(shortcut, platform))`, clear `pressed`, mark round missed, optionally call `highlightKeys(getActiveKeys(...))` as hint (after first miss).
4. **Success:** When `pressed` and `expected` are equal as sets, increment score, `pickNext()`.
5. **Listeners:** Registered with `capture: true` on `window` while training is active. Events are ignored when focus is inside `input`, `textarea`, `select`, or `[contenteditable]`.
6. **preventDefault:** Applied when the key is in `expected` or is a modifier `code`, to reduce browser shortcut conflicts while training.
7. **Filter changes:** `trainingNotifyContextChanged()` reuses score; if current shortcut left the pool, advance to a new random challenge.

---

## 7. CSS Architecture — Cascade Order

Files are linked in this exact order to ensure proper cascade:

```
1. variables.css  — custom properties (no selectors except :root and html[data-theme])
2. base.css       — reset, body defaults, typography
3. layout.css     — structural grid layout
4. keyboard.css   — keyboard + key component styles
5. cards.css      — card, badge, key-chip component styles
```

No file imports another (no @import). All files read from the same custom properties defined in variables.css.

---

## 8. Performance Architecture

| Concern | Solution |
|---|---|
| Layout shift | Keyboard is rendered by JS on DOMContentLoaded before paint |
| Theme flash | `initTheme()` runs at start of `init()` before async `fetch` |
| Search perf | Debounced 200ms; `applyFilters()` only toggles `.hidden` (no card rebuild) |
| Data load | Single `fetch` of JSON; failure shows inline error (requires HTTP server) |
| Reflow on key highlight | Only class add/remove (no size/position change) = composite-only repaint |
| Font loading | `font-display: swap` via Google Fonts `&display=swap` parameter |
