# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

FastAPI (Python) backend serving a static HTML/vanilla-JS frontend from the same origin. No frontend framework.

## Users

Chess amateurs rated roughly 0–1800, ages 12–40, who self-study rather than take lessons or use a coach. They just finished a game on chess.com, got its built-in quick review, and want a deeper, more specific look at what went wrong in that exact game.

## Product Purpose

Take one chess.com (or pasted PGN) game and turn it into a short, actionable deep analysis: a Stockfish move-by-move review plus at most 3 concrete tasks drawn from that player's own mistakes in that game. Success is a player walking away knowing exactly what to work on next, not a dashboard of statistics they won't act on.

## Positioning

Existing free tools either cap how much they analyze or paywall the engine; this product is free, open, and narrower on purpose: "deep analyser," not "deep study" — one game in, three concrete tasks out, no curriculum, no community, no premium tooling.

## Operating Context

- Entry point is a single form: a chess.com username (auto-fetches the latest finished game via chess.com's public Data API) or a pasted PGN.
- The player has usually just come from chess.com's own post-game screen, so this product is a second stop in the same session, not a destination they browse cold.
- No accounts, no login, no saved history in the current build — each visit is a fresh analysis of one game.

## Capabilities and Constraints

- Stockfish runs server-side (depth ~12–18); no client-side engine.
- Only chess.com's public Data API (no key) or user-pasted PGN — no scraping, no unofficial endpoints.
- Coaching tasks are rule-based today (Stockfish classifications → templated task text), not an LLM. An LLM layer (offline-first, with a free-gateway and bring-your-own-key fallback) is planned as a drop-in replacement for the same seam, not yet built.
- Task count is a hard product rule: at most 3 per game, 0 when the game had no real mistakes.
- Supports standard chess only; chess variants (Crazyhouse, etc.) are explicitly rejected rather than mis-analyzed.

## Brand Commitments

- Name: **ChessLens**.
- Must read as an international, modern, "live startup" product — not a hobby project or a bare utility page. This is an open, explicit correction to the current build, which shipped intentionally undesigned as an MVP.

## Evidence on Hand

None yet. No real user testimonials, press, or usage data exist; none should be fabricated. The live deployment (chesslens.univel.uz) is the only real artifact so far.

## Product Principles

1. One game, three tasks, no more — the product's restraint is the feature, not a limitation to design around.
2. Self-study, not a classroom: tone and UI should feel like a sharp personal tool, never a textbook or a corporate LMS.
3. Free and open stays free and open; nothing in the design should imply a paywall that doesn't exist yet.
4. International and current: the player base is global and screens on chess.com daily, so the bar is "looks like it belongs next to chess.com/lichess.org," not "looks like a weekend project."
5. The engine output (moves, evals, tasks) is the product; chrome and decoration must never crowd it out.

## Accessibility & Inclusion

No standard confirmed yet; age range includes younger teens, so copy and contrast should stay legible and plain without being asked again.
