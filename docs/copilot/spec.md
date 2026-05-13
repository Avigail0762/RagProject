# Creative Shortcuts Cheat Sheet — System Specification

## 1. Overview

A fully static, client-side web application that provides an interactive visual cheat sheet for common keyboard shortcuts used in popular creative and development software. No backend, no build step, no external runtime dependencies.

---

## 2. Tech Stack

| Layer | Technology |
|---|---|
| Markup | HTML5 (semantic elements) |
| Styling | CSS3 with Custom Properties (no preprocessor) |
| Logic | Vanilla JavaScript ES2020 (ES Modules, no framework) |
| Fonts | Google Fonts — Inter (400, 500, 600, 700) |
| Icons | Inline SVG (theme toggle), Unicode emoji (software icons) |
| Storage | `localStorage` (`theme`, `shortcuts-platform`) |
| Data | `data/shortcuts.json` loaded at runtime via `fetch()` (requires HTTP server) |
| Hosting | Static file server (not `file://` for full functionality) |

---

## 3. Supported Software

| ID | Label | Accent Color | Icon |
|---|---|---|---|
| `photoshop` | Adobe Photoshop | `#1473E6` (Blue) | 🖼️ |
| `premiere` | Adobe Premiere Pro | `#9B59B6` (Purple) | 🎬 |
| `illustrator` | Adobe Illustrator | `#FF9A00` (Orange) | ✏️ |
| `aftereffects` | Adobe After Effects | `#9B9BFF` (Indigo) | ✨ |
| `figma` | Figma | `#F24E1E` (Red-Orange) | 🎨 |
| `vscode` | VS Code | `#007ACC` (Teal-Blue) | 💻 |

---

## 4. Design System

### 4.1 Color Tokens (CSS Custom Properties)

```
Light Theme (:root)
--bg-primary:      #FFFFFF
--bg-secondary:    #F4F6F9
--bg-sidebar:      #ECEEF2
--text-primary:    #1A1A2E
--text-secondary:  #6B7280
--border-color:    #E5E7EB
--key-bg:          #FFFFFF
--key-border:      #D1D5DB
--key-shadow:      rgba(0, 0, 0, 0.12)
--key-active-text: #FFFFFF
--software-accent: #1473E6   (overridden per software)

Dark Theme (html[data-theme="dark"])
--bg-primary:      #0F0F1A
--bg-secondary:    #1A1A2E
--bg-sidebar:      #16213E
--text-primary:    #E2E8F0
--text-secondary:  #94A3B8
--border-color:    #2D3748
--key-bg:          #1E2A3A
--key-border:      #3D4F63
--key-shadow:      rgba(0, 0, 0, 0.5)
```

### 4.2 Typography

- Font family: `'Inter', system-ui, -apple-system, sans-serif`
- Base size: `16px`
- Scale: 12px (captions), 14px (body-sm), 16px (body), 18px (h4), 22px (h3), 28px (h2), 36px (h1)
- Line height: `1.5` for body, `1.2` for headings

### 4.3 Spacing Scale

`4px, 8px, 12px, 16px, 20px, 24px, 32px, 40px, 48px, 64px`

### 4.4 Border Radius Scale

`4px` (chips/badges), `8px` (keys), `12px` (cards), `16px` (panels)

### 4.5 Transition

All interactive transitions use `var(--transition-speed)` = `0.25s ease`

---

## 5. Layout Architecture

```
┌─────────────────────────────────────────────────┐
│                    HEADER (64px)                │
│  [Logo + tagline]            [🌙 Dark Mode btn] │
├──────────────┬──────────────────────────────────┤
│              │  KEYBOARD SECTION                │
│   SIDEBAR    │  [Visual Keyboard Grid]          │
│   (240px)    ├──────────────────────────────────┤
│              │  SHORTCUT CARDS SECTION          │
│  [Search]    │  [Grid of shortcut cards]        │
│  [Software   │  (auto-fill, minmax 280px)       │
│   list]      │                                  │
└──────────────┴──────────────────────────────────┘
```

### Responsive Breakpoints

| Viewport | Sidebar Behavior | Keyboard Scale |
|---|---|---|
| > 1024px | Fixed 240px sidebar | 100% |
| 641–1024px | Horizontal tab strip (top of main) | 100% |
| ≤ 640px | `<select>` dropdown | 70% |

---

## 6. Component Specifications

### 6.1 Visual Keyboard

- **Implementation:** CSS Flexbox (row-per-row), CSS Grid for key sizing
- **Rows:** 5 rows (Esc/F-keys, numbers, QWERTY, ASDF, ZXCV + Space)
- **Key sizing classes:**
  - `.key` — standard 44×44px
  - `.key--wide` — 1.5× width (Tab, CapsLock, etc.)
  - `.key--wider` — 2× width (Shift, Backspace, Enter)
  - `.key--space` — 6× width (Spacebar)
- **Key states:**
  - Default: flat white/dark with subtle shadow
  - `.key--active`: filled with `--software-accent`, text white, slight press effect
  - Hover: brightness increase
- **Data attribute:** `data-key` = KeyboardEvent.code value (e.g., `"KeyS"`, `"ControlLeft"`)

### 6.2 Shortcut Cards

- **Layout:** CSS Grid, `auto-fill minmax(280px, 1fr)`
- **Content per card:**
  - **Action** title (bold) — from JSON `action`
  - Description (secondary text)
  - Category badge (accent-tinted pill)
  - Key chips from `keysPc` or `keysMac` depending on global platform toggle
- **Interactions:**
  - Hover → lift animation + keyboard keys highlight (`highlightKeys` with active keys)
  - Click → pin highlight (persists until another card is clicked)
  - Pinned card receives `.card--pinned` class

### 6.3 Sidebar

- Software list items with emoji icon + software name
- Active item highlighted with `--software-accent` left border + tinted background
- Search input (debounced 200ms) updates global filter state and calls `applyFilters()` (multi-token substring match)
- **PC / Mac toggle** (also duplicated in header for viewports where sidebar is hidden): switches displayed keys and visual keyboard bottom-row labels (`Ctrl` vs `⌘`)

### 6.4 Category filter

- Toolbar of chips above the card grid: **All** plus one chip per distinct `category` in the active software’s shortcuts
- Chips call the same filter pipeline as search (AND with search tokens)

### 6.5 Training mode

- **Start / Stop** controls in a panel at the top of `<main>`
- Random shortcut chosen from **filtered** shortcuts (respects software, category, search)
- User matches chord using `KeyboardEvent.code` against `keyCodesPc` or `keyCodesMac`
- Score increments on correct chord; live region announces rounds
- Optional keyboard hint (`highlightKeys`) after first incorrect attempt in a round

### 6.6 Dark Mode Toggle

- Button in header, top-right
- Sun SVG icon in dark mode, Moon SVG icon in light mode
- Applies `data-theme="dark"` attribute to `<html>` element
- Persisted in `localStorage` key `"theme"`

---

## 7. Data Model

### JSON file (`data/shortcuts.json`)

On disk the app uses a **flat** shortcut list plus a **software metadata** array. At runtime `loadData.js` groups shortcuts under each software object.

**Software (JSON):**

```json
{ "id": "photoshop", "label": "Adobe Photoshop", "icon": "🖼️", "accent": "#1473E6" }
```

**Shortcut (JSON):**

```json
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
```

### In-memory shortcut (after load)

The loader appends derived fields used by search:

- `searchBlobPc`, `searchBlobMac` — lowercase strings for token matching

Runtime helpers: `getActiveKeys(shortcut, platform)`, `getActiveKeyCodes(shortcut, platform)` in `data.js`.

---

## 8. File Structure

```
Basic App/
├── index.html
├── data/
│   └── shortcuts.json
├── css/
│   ├── variables.css
│   ├── base.css
│   ├── layout.css
│   ├── keyboard.css
│   └── cards.css
├── js/
│   ├── loadData.js
│   ├── data.js
│   ├── keyboard.js
│   ├── shortcuts.js
│   ├── training.js
│   ├── theme.js
│   └── app.js
├── scripts/
│   └── generate-shortcuts-json.mjs
├── spec.md
├── instructions.md
├── tasks.md
├── plans.md
└── insights.md
```

---

## 9. Accessibility Requirements

- All interactive elements keyboard-navigable (Tab order)
- `aria-label` on icon-only buttons (theme toggle)
- `aria-current="true"` on active software in sidebar
- `aria-live="polite"` on cards section for search result announcements
- Color contrast: WCAG AA minimum (4.5:1 for text, 3:1 for large text)
- Focus indicators visible in both light and dark mode

---

## 10. Performance Targets

- First Contentful Paint: < 1.5s on 3G (no JS blocking, CSS inlined above the fold via link rel=stylesheet)
- No layout shift after JavaScript loads (keyboard pre-rendered in HTML, JS only adds `.key--active`)
- Debounced search (200ms) to prevent excessive DOM updates
- Total asset size: < 50KB (excluding Google Fonts)

---

## 11. Browser Support

- Chrome 90+, Firefox 90+, Safari 14+, Edge 90+
- ES Modules (`type="module"`) required — no IE11 support
- CSS Custom Properties required — no IE11 support
