# Visual & Layout Style Guide (`noir-geo-short`)

## 1. Color Palette

| Role | Hex | Usage |
| :--- | :--- | :--- |
| Deep Noir Black | `#0B0C10` | Primary background, deep shadows, silhouette fills |
| Charcoal Slate | `#16181F` | Midground architecture, desks, bunker concrete |
| Muted Steel | `#2A2E39` | Atmospheric fog, highlights, archival paper edges |
| Stark White | `#E8EAED` | Primary bold typography, subtle rim highlights |
| Crimson Accent | `#DC143C` | Focal stamps, waveforms, warning lights, highlighted keywords |

> Keep the frame ~85–90% desaturated monochrome. Reserve `#DC143C` strictly for narrative focal points so the viewer's eye locks immediately at `0.00s`.

## 2. Vertical Safe Zones (`1080×1920`)

YouTube Shorts overlays UI controls along the right edge and bottom fifth of the screen. Keep all critical text, stamps, and focal subjects inside these bounds:

- **Top Margin:** `>= 180 px` (clears top status bar and search icons)
- **Bottom Margin:** `>= 420 px` (clears channel handle, title, Related Video link, and progress bar)
- **Left Margin:** `>= 80 px`
- **Right Margin:** `>= 160 px` (clears like, dislike, comment, share, and remix buttons)

## 3. Typography & On-Screen Text

- **Hook Headline (`0.00s – 2.50s`):** Uppercase bold sans-serif (`Arial Black` / `Impact` / `Montserrat ExtraBold`), 2–3 words max, centered vertically in the upper-middle third (`Y: 420–680 px`).
- **Archival Labels & Stamps:** Monospace uppercase (`Courier New` / `JetBrains Mono`) for dates, coordinates, callsigns, and `"ILLUSTRATIVE"` badges.
- **Burned-In Subtitles (`.ass`):**
  - Font size: `64–70 px` at `1080×1920`
  - Alignment: Bottom-center (`MarginV: 440–520`)
  - Outline: `5 px` pure black (`#000000`) + subtle drop shadow
  - Color: White (`#FFFFFF`), highlighting high-tension keywords in crimson (`&H3C14DC&` in ASS BGR format)

## 4. Camera & Motion Language

- Subtle 2.5D parallax drift between foreground silhouettes, midground props, and background textures.
- Micro camera shake (`2–4 px`, `0.15–0.25 s`) on crimson stamp slams or bass drops.
- Light monochrome film grain overlay (`3–6%` opacity) across all shots for visual cohesion.
