# Design System — Biryani Intelligence Studio

**Aesthetic Direction:** Dark Executive Analytics × Warm Editorial Restaurant Branding × Minimalist SaaS BI

---

## 1. Color Palette

| Role | Token | Hex | Usage |
|---|---|---|---|
| Primary Canvas | `bg-canvas` | `#151820` | Report background (`1280×720`) |
| Sidebar Rail | `bg-sidebar` | `#1B1F29` | Persistent `192px` left navigation rail |
| Card / Container | `bg-card` | `#242A35` | KPI cards, chart surfaces, tables, slicers |
| Subtle Hairline | `border-subtle` | `#323A49` | Rounded card borders (`10px` radius) |
| Warm Cream | `text-primary` | `#F4EFE6` | Titles, KPI hero values, active nav labels |
| Secondary Text | `text-muted` | `#A6ABB5` | Subtitles, axis labels, legends, annotations |
| Terracotta Accent | `accent-biryani` | `#D97745` | Biryani metrics, active sidebar bar, primary CTA |
| Muted Gold | `accent-gold` | `#D6AE69` | Secondary emphasis, UK GBP badges, table headers |
| Muted Green | `accent-positive` | `#729B82` | Veg pricing, weekend lift, positive indicators |
| Muted Red | `accent-alert` | `#C66E68` | Non-Veg pricing, lower ratings, risk flags |

> **Currency Separation Convention:** Pages 1–4 carry an **India · INR ₹** Terracotta pill badge; Pages 5–6 carry a **London, UK · GBP £** Muted Gold pill badge. INR and GBP are **never** plotted on the same axis or summed together.

---

## 2. Typography & Spacing Grid
- **Canvas:** `1280 × 720` (16:9 widescreen, `FitToPage`)
- **Left Sidebar:** `x = 0`, `w = 192px`, full `720px` height
- **Main Content Area:** `x = 208px`, `w = 1056px`, generous `12–16px` gutters between cards
- **Editorial Page Title:** `Georgia`, `21px`, `#F4EFE6`
- **Page Subtitle / Scope Note:** `Segoe UI`, `10px`, `#A6ABB5`
- **KPI Callout Value:** `Segoe UI Semibold`, `22px`, `#F4EFE6`
- **Visual Card Title:** `Segoe UI Semibold`, `10.5px`, `#F4EFE6` (subtitle `8.5px`, `#A6ABB5`)
- **Corner Radius:** `10px` on all cards, charts, tables, and slicers

---

## 3. Navigation & Interactivity
- **6 interactive `actionButton` navigation links** on the left sidebar of every page (`PageNavigation` action wired directly to each page ID).
- **Active page state:** Subtle `#242A35` pill fill + `3px` `#D97745` Terracotta left accent bar.
- **Slicers:** Clean dark-styled dropdown slicers tucked neatly in the top-right header bar or compact filter row.
- **Conditional Formatting:**
  - Page 2 (`City Intelligence`): Color-graded data/background accent on Biryani share %.
  - Page 5 (`UK Sales Command Center`): Native Power BI **Matrix Heatmap** (`order_hour` × `DayOfWeek`) using `#1C212B` → `#D6AE69` → `#D97745` gradient.
- **Annotations:** Subtle dark editorial callout strip highlighting **verified, real-data findings only** (no invented commentary or unsupported profitability claims).

---

## 4. Custom Theme Asset
- Registered theme file: **`powerbi/BiryaniIntelligenceStudio.json`** (embedded directly inside `BiryaniBusinessAnalytics.Report/StaticResources/RegisteredResources/`).
- Brand mark SVG: **`powerbi/bis_logo.svg`**.
