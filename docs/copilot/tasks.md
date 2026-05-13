# Creative Shortcuts Cheat Sheet — Task Checklist

## Phase 1: Documentation

- [x] Create `spec.md` — full system specification
- [x] Create `plans.md` — architectural plan and diagrams
- [x] Create `tasks.md` — this checklist
- [x] Create `instructions.md` — run/maintain guide
- [x] Create `insights.md` — UX/performance notes

---

## Phase 2: CSS Design System

- [x] Create `css/variables.css` — all custom property tokens (light + dark themes, software accents)
- [x] Create `css/base.css` — CSS reset, typography, global utilities
- [x] Create `css/layout.css` — body grid, header, sidebar, main, responsive breakpoints
- [x] Create `css/keyboard.css` — keyboard container, key styles, active/hover states
- [x] Create `css/cards.css` — card, category badge, key-chip, pinned state styles

---

## Phase 3: JavaScript — Data

- [x] Create `data/shortcuts.json` — software list + flat shortcuts (`keysPc`/`keysMac`, `keyCodesPc`/`keyCodesMac`)
- [x] Create `js/loadData.js` — `fetch`, validate, group by `softwareId`, precompute search blobs
- [x] Refactor `js/data.js` — `setSoftwareData`, getters, `getActiveKeys` / `getActiveKeyCodes`

---

## Phase 4: JavaScript — Keyboard Module

- [x] Create `js/keyboard.js`
  - [x] Define `KEYBOARD_ROWS` constant (6 rows, full QWERTY layout)
  - [x] Define `KEY_NAME_MAP` (human name → KeyboardEvent.code), including `Cmd` → Meta
  - [x] Implement `renderKeyboard(containerEl)`
  - [x] Implement `highlightKeys(keysArray)`
  - [x] Implement `clearHighlights()`
  - [x] Implement `setKeyboardPlatformLabels(platform)` (Ctrl vs ⌘ on bottom row)

---

## Phase 5: JavaScript — Shortcuts Module

- [x] Create `js/shortcuts.js`
  - [x] Implement `renderShortcuts(softwareId)` (platform-aware chips)
  - [x] Implement `setFilterContext` + `applyFilters()` (category + multi-token search)
  - [x] Implement `getCategoriesForSoftware`, `getFilteredShortcuts` (training pool)
  - [x] Wire card hover → `highlightKeys()`
  - [x] Wire card mouseleave → `clearHighlights()` (respecting pin state)
  - [x] Wire card click → pin/unpin toggle

---

## Phase 6: JavaScript — Theme, Training & App Modules

- [x] Create `js/theme.js`
  - [x] Implement `initTheme()` (reads localStorage)
  - [x] Implement `toggleTheme()` (flips data-theme + saves to localStorage)
  - [x] Swap sun/moon SVG icons on toggle
- [x] Create `js/training.js` — chord match, score, `trainingNotifyContextChanged`
- [x] Create `js/app.js`
  - [x] Async `init()` — `loadShortcutsData` then UI bootstrap
  - [x] `state`: `activeSoftware`, `searchQuery`, `categoryId`, `platform`
  - [x] Wire sidebar / tabs / mobile select
  - [x] Wire search (debounce) + category chips + PC/Mac toggles (sidebar + header)
  - [x] Wire training start/stop
  - [x] Wire theme toggle

---

## Phase 7: HTML Structure

- [x] Create `index.html`
  - [x] Document head: charset, viewport, Google Fonts, CSS links
  - [x] Critical inline script for flash-of-wrong-theme prevention
  - [x] `<header>`: logo, tagline, PC/Mac toggle (≤1024px), dark mode toggle
  - [x] `<aside>`: search, PC/Mac toggle, software list
  - [x] `<main>`: training panel, keyboard section, cards + category toolbar
  - [x] Responsive tab strip (hidden by default, shown at ≤ 1024px)
  - [x] Responsive select dropdown (hidden by default, shown at ≤ 640px)
  - [x] Screen reader live region for announcements
  - [x] JS module script at bottom (`type="module"`)

---

## Phase 8: Quality Assurance

- [x] Fixed ARIA: removed conflicting `role="list"`/`role="button"` on cards
- [ ] Verify keyboard highlights work for all 6 software apps (PC + Mac display)
- [ ] Verify dark mode toggle persists on page refresh
- [ ] Verify search + category + platform filters and training pool stay in sync
- [ ] Verify card pin/unpin behavior after platform switch
- [ ] Test responsive layout at 640px, 768px, 1024px, 1280px
- [ ] Check keyboard navigation (Tab through sidebar + cards + category chips)
- [ ] Verify all aria attributes present
- [ ] Check no console errors on fresh load (with local server)
- [ ] Check total asset size (target: < 50KB excluding Google Fonts + JSON)

---

## Discovered Issues / Fixed

- [x] **BUG-001:** `role="list"` on cards-grid conflicted with `role="button"` on child cards → removed `role="list"` from grid and `role="button"` from cards; kept `tabindex="0"` + `aria-label` for accessibility.

---

## Completion Summary

- Engine v2: JSON data, filters, platform toggle, training mode — implemented 2026-05-11
- Remaining: manual browser QA (Phase 8)
- Last updated: 2026-05-11
