---
name: ChessLens
description: Deep, honest Stockfish analysis of one chess.com game, read like a tournament arbiter marking a scoresheet.
colors:
  clock-body: "#15120f"
  clock-body-deep: "#221c15"
  paper: "#ece3d2"
  dial: "#f6efe0"
  dial-border: "#d8c8a4"
  brass: "#a9833f"
  brass-bright: "#c9a356"
  ink: "#1c1710"
  ink-soft: "#6b5c3f"
  cream-soft: "#e4d7b8"
  focus-ring: "#8a6a30"
  state-good: "#8a7c5c"
  state-inaccuracy: "#8a5c18"
  state-mistake: "#a2501c"
  state-blunder: "#9c261d"
  state-blunder-bright: "#dd5245"
  state-brilliant: "#1d7958"
typography:
  display:
    fontFamily: "Big Shoulders Display, Archivo Black, sans-serif"
    fontSize: "clamp(2.75rem, 8vw, 3.75rem)"
    fontWeight: 900
    lineHeight: 1
    letterSpacing: "0em"
  headline:
    fontFamily: "Big Shoulders Display, Archivo Black, sans-serif"
    fontSize: "clamp(2rem, 5vw, 2.75rem)"
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.02em"
  title:
    fontFamily: "Big Shoulders Display, Archivo Black, sans-serif"
    fontSize: "1.1rem"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.01em"
  body:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: "0em"
  label:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "0.8rem"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "-0.01em"
rounded:
  sm: "8px"
  md: "10px"
  lg: "14px"
  pill: "999px"
spacing:
  xs: "0.6rem"
  sm: "1rem"
  md: "1.25rem"
  lg: "2rem"
  xl: "2.5rem"
components:
  button-primary:
    backgroundColor: "{colors.brass}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "0.85rem 2.25rem"
  card-dial:
    backgroundColor: "{colors.dial}"
    textColor: "{colors.ink}"
    rounded: "{rounded.lg}"
    padding: "1.25rem"
  input-field:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    padding: "0.65rem 0.75rem"
---

# Design System: ChessLens

## Overview

**Creative North Star: "The Tournament Clock"**

ChessLens reads like a mechanical tournament chess clock, not a SaaS analytics dashboard. A matte near-black clock body — the header bar and the page field itself — holds a pair of warm ivory dial faces, exactly the way a physical clock's case frames its two analog faces. Brass hairlines, a brass-ringed border on every panel, and condensed display numerals carry the "precision instrument" feeling; nothing is glossy, embossed, or faked — surfaces are flat and honest, the way a real clock's cream enamel dial is flat.

This is an explicit, deliberate rejection of the category default: a grey SaaS shell with one accent color and a generic connected-line eval chart. ChessLens has no line chart anywhere. Its one signature motion is reserved for the worst mistake in the game — a small flag drops, the way an arbiter's flag falls on a clock that has run out.

**Key Characteristics:**
- Matte near-black page field (the "clock body") holding floating warm-ivory "dial" panels, never the reverse.
- Elevation is declared once per surface: a visible 2px brass ring, never a ring plus a soft shadow.
- One semantic color ramp carries all real color: a plain brass tick (Good) through amber, burnt orange, to vermilion (Blunder), with a rare emerald mark for Brilliant.
- Big Shoulders Display is reserved for numerals and short headline text; Archivo carries everything a player actually reads.
- No faked physicality anywhere (no CSS bevels, no embossing, no gradient-as-material) — only this world's own real materials: flat ivory, brass hairlines, condensed display type.

## Colors

Two neutrals carry almost the entire page; brass is the one accent that does real structural work (borders, rules, the primary action), and the classification ramp is the only place color carries meaning.

### Primary
- **Brass** (`#a9833f`): the one accent. Every panel's 2px ring, the header's hairline rule, the primary button's fill, default (unflagged) eval ticks, input focus borders.
- **Brass Bright** (`#c9a356`): the primary button's own border, one shade lighter than Brass, for a hairline highlight on its edge.

### Neutral
- **Clock Body** (`#15120f`): the page field and header background — the "case" the dial panels sit in. Never used for text.
- **Clock Body Deep** (`#221c15`): the header's own subtle top-to-bottom gradient stop, one shade lighter than Clock Body.
- **Dial** (`#f6efe0`): every floating panel's own background — input cards, the eval card, the move rail, task cards, game-picker rows. This is the "dial face."
- **Paper** (`#ece3d2`): the input/textarea field surface, one shade warmer-muted than Dial, so a field reads as a recessed slot in its card rather than the card's own face.
- **Dial Border** (`#d8c8a4`): quiet internal dividers only (the line between move rows, an input's own hairline) — never a panel's outer edge, which is always Brass.
- **Ink** (`#1c1710`): primary text on any ivory (Dial/Paper) surface, and the primary button's own label.
- **Ink Soft** (`#6b5c3f`): secondary/muted text on ivory surfaces — field labels, placeholders, move numbers, the "Good" classification label.
- **Cream Soft** (`#e4d7b8`): text on the dark Clock Body surface — the wordmark, tagline, status line, section titles, numeral labels.
- **Focus Ring** (`#8a6a30`): the one color used for `:focus-visible`, chosen (not reused from Brass Bright) specifically because it clears 3:1 contrast against ivory, paper, and the dark page field at once.

### Named Rules
**The One Ground Rule.** The page field is always Clock Body. A dial panel is always Dial. These never swap, and nothing else is ever used as a full-bleed page background.

**The Single Ring Rule.** A panel declares its edge exactly once — a 2px Brass border. It never also carries a soft drop shadow; that combination (a near-invisible border plus a wide shadow) is the "ghost card" this system explicitly refuses.

### Classification Ramp (semantic, not decorative)
- **Good** (`#8a7c5c`, text rendered as Ink Soft): a plain brass-toned tick mark, the default, unremarkable move.
- **Brilliant** (`#1d7958`): the rare "noteworthy" stamp — the only place emerald appears.
- **Inaccuracy** (`#8a5c18`): small, early-tier amber.
- **Mistake** (`#a2501c`): burnt orange, one tier up.
- **Blunder** (`#9c261d` on ivory surfaces, `#dd5245` where the same meaning must read on the dark Clock Body field): vermilion, the top of the ramp, and the only classification with its own icon (the falling flag).

## Typography

**Display Font:** Big Shoulders Display (with Archivo Black, sans-serif fallback)
**Body Font:** Archivo (with system-ui, sans-serif fallback)

**Character:** A condensed, heavy display face reads as engraved clock-face numerals and the wordmark; a plain grotesque carries every word a player actually has to read, so the display face never competes with comprehension.

### Hierarchy
- **Display** (900, `clamp(2.75rem, 8vw, 3.75rem)`, line-height 1): the two headline numerals after an analysis — accuracy % and the final position's eval.
- **Headline** (700, `clamp(2rem, 5vw, 2.75rem)`, line-height 1.1): the wordmark only.
- **Title** (700, 1.05–1.1rem, line-height 1.2, uppercase): section titles ("Yurishlar", "Topshiriqlar") and the primary button's own label — Big Shoulders Display used at UI scale, not headline scale.
- **Body** (400, 1rem, line-height 1.5): inputs, task card text, move SAN.
- **Label** (600, 0.78–0.85rem, uppercase, tight tracking): field labels, move classification keys, numeral captions, game-row metadata.

### Named Rules
**The Two-Face Rule.** Big Shoulders Display never appears below Title scale. Any text a player has to actually read at length is always Archivo.

## Layout

A single centered column, `max-width: 880px`, with consistent `1.5rem` horizontal padding shared by the header and the main column so their content lines up exactly. The two input dial-cards sit in a two-column grid above the fold, collapsing to one column under 640px. Below the fold, every result section (accuracy numerals, eval ticks, move rail, task cards) stacks in a single column at any width. Vertical rhythm runs in a small set of steps: `0.6rem` for tight label gaps, `1rem`–`1.25rem` for a card's own internal padding, `2rem`–`2.5rem` between major sections.

## Elevation & Depth

This system is flat by design: every panel's depth is carried entirely by its 2px Brass ring against the dark Clock Body field, never by a shadow. The one shadow in the whole system is a plain, non-inset drop shadow under the primary button, for lift only — no inset highlight, no inset shade, nothing simulating a domed or beveled material.

### Named Rules
**The Flat-By-Default Rule.** No panel casts or receives a shadow. Depth is contrast between the dark field and the light panels, nothing else.

## Shapes

Panels use a single consistent corner radius (`14px`) throughout — input cards, the eval card, the move rail, task cards. Smaller interactive rows (game-picker rows) use a slightly tighter `10px`, and the primary action is a true pill (`999px`), the one fully rounded shape in the system, reserved for the single primary action. Input fields nested inside a dial-card use an `8px` inner radius, visibly tighter than their parent card, so the field reads as a recessed slot rather than a second independent panel.

## Components

### Buttons
- **Shape:** full pill (`border-radius: 999px`).
- **Primary (the "winding knob"):** Brass fill, Ink text, a Brass Bright 2px border, `0.85rem 2.25rem` padding. The only button in the system; there is no secondary/ghost variant.
- **Hover / Focus:** hover lifts 1px (`translateY(-1px)`); active presses down and scales to 0.98; busy state spins the whole button 360° once over 0.6s ("winding up"), then holds, and is disabled for the duration.

### Cards / Containers ("Dial" panels)
- **Corner style:** 14px radius.
- **Background:** Dial (`#f6efe0`).
- **Elevation strategy:** a 2px Brass ring only — see Elevation & Depth.
- **Internal padding:** `1.25rem` (cards), `1rem 1.15rem` (task cards), `1rem 1.25rem` (the eval card).

### Inputs / Fields
- **Style:** Paper background, 1px Dial Border stroke, 8px radius, nested inside a Dial card.
- **Focus:** border shifts to Brass (not the global focus ring, which is reserved for keyboard-only `:focus-visible`).
- **Placeholder:** Ink Soft at full opacity — never dimmed with `opacity`, which drops it below the 4.5:1 contrast floor.

### The Eval Tick Row (signature component)
A row of discrete, fixed-width (3px) vertical ticks rising or falling from a center baseline by that move's evaluation, replacing the generic connected-line eval chart this system explicitly refuses. Each tick is Brass by default; a flagged move's tick takes its classification color instead, so the ramp reads directly in the row. On a long game the row scrolls horizontally inside its card rather than overflowing it.

### Task Cards
A plain Dial card holding one coaching sentence. Only the single worst task (by actual centipawn loss, not just its classification tier) carries the vermilion falling-flag icon; the others carry no icon, so the flag stays a genuine "worst of the worst" marker rather than a per-classification label.

## Do's and Don'ts

### Do:
- **Do** keep the page field Clock Body and every floating panel Dial — never invert this.
- **Do** declare a panel's edge with exactly one device: the 2px Brass ring.
- **Do** reserve Big Shoulders Display for numerals and short headline/title text; Archivo for everything else.
- **Do** keep the vermilion flag to the single worst task/move, ranked by actual loss, not tier order.
- **Do** use the dedicated Focus Ring color for `:focus-visible`, not Brass Bright, which fails 3:1 against ivory surfaces.

### Don't:
- **Don't** add a drop shadow to any panel; depth comes from the dark field/light panel contrast alone.
- **Don't** render any eval or move-quality data as a connected line chart — this system's one deliberate category refusal.
- **Don't** fake physicality (CSS bevels, inset highlight/shade pairs, embossing) on any element; this system's materials are flat, honest, real.
- **Don't** present a combined, both-sides accuracy figure as if it were one player's — label it explicitly when the player's own side can't be determined.
