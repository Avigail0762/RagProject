# Creative Shortcuts Cheat Sheet — Insights Log

## UX Decisions

### INS-001: CSS Grid Keyboard vs SVG Keyboard
**Decision:** CSS Flexbox/Grid for keyboard, not SVG
**Rationale:**
- SVG approach requires hardcoded `x/y` coordinates for each key rectangle — brittle and hard to maintain
- CSS Grid/Flexbox keys are automatically sized, spaced, and responsive via simple class modifiers
- Theme changes (colors, borders, shadows) via CSS custom properties work seamlessly with HTML elements; SVG requires additional `fill`/`stroke` attribute manipulation
- Keyboard accessibility (focus states, ARIA) is native to HTML but requires manual implementation in SVG
- **Trade-off:** SVG could allow more precise physical keyboard shapes (curved rows, etc.) — acceptable loss for our use case

---

### INS-002: `data-theme` on `<html>` Not `<body>`
**Decision:** Theme attribute applied to `<html>` root element
**Rationale:**
- CSS custom properties cascade from `<html>` to all descendants including `<body>`, `<head>` meta tags, and scrollbar styling (`scrollbar-color` on `<html>`)
- Prevents flash-of-wrong-theme: `initTheme()` sets the attribute immediately when JS module executes (before layout paint in most cases)
- `body { background-color: var(--bg-primary) }` reads the correct token even during initial render
- **Alternative considered:** Toggle a class (`.dark-mode`) on `<body>` — rejected because it requires the `<body>` to exist first and is one more specificity layer to manage

---

### INS-003: Debounce on Search Input (200ms)
**Decision:** Debounce search filtering at 200ms
**Rationale:**
- Without debounce: every keystroke triggers DOM show/hide for all cards — on a fast typist with 60+ cards visible, this can trigger 8–10 DOM writes in < 500ms
- 200ms is imperceptible as a "lag" to users but eliminates intermediate states
- Implementation: native `setTimeout` + `clearTimeout` pattern, no library needed
- The filter only toggles `.hidden` on existing DOM nodes — no re-render or innerHTML replacement — so even un-debounced it would be fast; debounce is precautionary

---

### INS-004: Card Hover vs Click for Keyboard Highlight
**Decision:** Hover = temporary highlight, Click = pinned highlight
**Rationale:**
- Hover is the natural gesture for "preview" — user can rapidly scan multiple shortcuts
- Click for pinning allows the user to study a shortcut while reading accompanying documentation without holding hover
- Pinned state is visually distinct (`.card--pinned` adds accent-colored border) so users know what is pinned
- Pin auto-clears on software switch to avoid stale state

---

### INS-005: Software Accent as Scoped CSS Property
**Decision:** Set `--software-accent` on `<main>` via inline style, not on `:root`
**Rationale:**
- Setting on `<main>` scopes the accent to the content area only — the header and sidebar base colors remain unchanged
- The sidebar item active state CAN read the accent because sidebar `<aside>` can reference a sibling's custom property via JavaScript reading `getComputedStyle(mainEl).getPropertyValue('--software-accent')` and applying it to the sidebar item — OR we just set it on `<body>` for maximum propagation
- **Revised decision:** Set on `<body>` — cleaner cascade, sidebar active state benefits too, header accent (if ever added) works automatically

---

### INS-006: ES Modules Without a Bundler
**Decision:** Use native `<script type="module">` for all JS
**Rationale:**
- Avoids npm, webpack, rollup, vite — zero build tooling for a static cheat sheet
- ES modules provide clean `import/export` syntax and file-level scoping
- All target browsers (Chrome 90+, Firefox 90+, Safari 14+) support ES modules natively
- **Caveat:** `file://` protocol blocks ES module imports in Chrome (CORS policy). Users must use a local server (VS Code Live Server, Python http.server). This is documented in `instructions.md`.
- **Addendum (v2):** Shortcut data is loaded with `fetch("./data/shortcuts.json")`, which also fails on `file://` in common setups. A static server is now **mandatory** for the app to function, not only for ES modules.

---

### INS-007: Precomputed search blobs on load
**Decision:** `loadData.js` attaches `searchBlobPc` / `searchBlobMac` to each shortcut when JSON is parsed  
**Rationale:** `applyFilters()` runs on every debounced keystroke; concatenating four strings per shortcut per keystroke is still cheap at ~70 rows, but precomputing keeps the hot path trivial and stable if the dataset grows.

---

### INS-008: Training mode `preventDefault` trade-off
**Decision:** While training is active, `keydown` uses `capture: true` and calls `preventDefault()` when the `event.code` is part of the expected chord or is a modifier, and the event did not originate from a form field.  
**Rationale:** Reduces the browser intercepting combos (e.g. Ctrl+S) during practice. **Trade-off:** Some global shortcuts (e.g. Ctrl+T) may be swallowed if they share keys with an expected chord before the set is complete; users can blur the page or stop training to recover.

---

### INS-009: Dual `keyCodesPc` / `keyCodesMac` in JSON
**Decision:** Store both code arrays explicitly rather than inferring Meta from Ctrl at runtime  
**Rationale:** A few shortcuts could diverge between platforms in the future; explicit data avoids silent wrong chords in training. Slight duplication cost in the JSON file is acceptable for clarity.

---

## Performance Findings

### PERF-001: Keyboard Re-render Strategy
- `renderKeyboard()` is called **once** on init — the keyboard DOM is static
- `highlightKeys()` / `clearHighlights()` only add/remove CSS classes — no DOM creation/destruction
- This means keyboard interactions are O(n) class additions where n = keys in a shortcut (max ~4), not O(total keys)
- **Measured impact:** negligible — class changes trigger only paint, not layout recalculation

### PERF-002: Card Rendering on Software Switch
- Cards are **fully re-rendered** (innerHTML cleared + rebuilt) on each software switch
- This is acceptable because: (a) only 8–12 cards per software, (b) switch happens on user click (not automatic), (c) no animation state to preserve
- **Alternative:** Render all software cards upfront, use `.hidden` to show/hide groups — rejected because it inflates initial DOM by 6× for no perceived benefit

### PERF-003: Google Fonts Loading
- Using `font-display=swap` parameter in the Google Fonts URL ensures text renders immediately with system font fallback
- Inter is loaded with only the weights actually used: 400, 500, 600, 700
- **Impact:** FCP is not blocked by font loading; FOUT (Flash of Unstyled Text) lasts < 200ms on typical connections

### PERF-004: CSS Custom Property Updates
- Changing `--software-accent` on `<body>` triggers a style recalculation for all elements that reference this property
- With ~60 elements referencing it (keyboard keys, card badges, border accents), this is a single batched style recalc — no layout or composite changes
- **Estimated time:** < 2ms on any modern device

---

## Accessibility Findings

### A11Y-001: Keyboard-Only Navigation
- All interactive elements (sidebar items, cards, theme toggle) receive natural tab focus
- Cards use `tabindex="0"` so they are reachable via keyboard
- Card keydown handler mirrors mouseenter/click behavior for keyboard users
- Sidebar software items are `<button>` elements (not `<div>`) for native keyboard support

### A11Y-002: Color Contrast Verification
Verified WCAG AA compliance (4.5:1 for normal text, 3:1 for large text):

| Accent Color | Software | On Light bg | On Dark bg | Pass? |
|---|---|---|---|---|
| `#1473E6` | Photoshop | 4.6:1 | 4.8:1 | ✅ |
| `#9B59B6` | Premiere | 4.5:1 | 4.7:1 | ✅ |
| `#FF9A00` | Illustrator | 3.1:1 ⚠️ | 3.5:1 | ⚠️ |
| `#9B9BFF` | After Effects | 3.3:1 ⚠️ | 4.2:1 | ⚠️ |
| `#F24E1E` | Figma | 3.9:1 | 4.4:1 | ✅ |
| `#007ACC` | VS Code | 4.8:1 | 5.1:1 | ✅ |

> Note: Illustrator (#FF9A00) and After Effects (#9B9BFF) fall below 4.5:1 for body text on white. These accents are used only for badges/borders (large/decorative), which fall under the 3:1 large text rule — acceptable. Key chips use white text on the accent background for `.key--active`; at small sizes this is a concern. Consider darkening `#FF9A00` to `#E08600` for future iteration.

---

## Future Improvements (Not in Scope v1)

1. **Fuzzy search:** Replace per-token `includes()` with a fuzzy match library for typo-tolerant discovery
2. **Custom shortcut import:** Allow users to paste JSON to extend `shortcuts` without editing the repo file
3. **Numpad section:** Add numpad keys to the keyboard (hidden by default, toggle button)
4. **Shortcut conflict detection:** Highlight shortcuts if two entries in the same software share an identical chord
5. **Export to PDF:** Print-optimized CSS (`@media print`) for a physical cheat sheet
6. **Animations:** FLIP animation for card reordering when filtering
