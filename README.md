# ChessLens

Deep, honest Stockfish analysis of one chess.com game — paste a username or a PGN, get a move-by-move review plus at most 3 concrete coaching tasks. Free and open, no account, no paywall, no engine key required.

**Live:** https://chesslens.univel.uz

## Why

Existing free tools cap how much they analyze or paywall the engine. ChessLens is narrower on purpose: one game in, three tasks out — no curriculum, no community, no premium tier.

## Stack

FastAPI (Python) backend + vanilla HTML/CSS/JS frontend, single origin. Stockfish runs server-side. Only chess.com's public Data API or a pasted PGN — no scraping.

## Running locally

```bash
uv sync
uv run uvicorn app.main:app --reload
```

Needs a `stockfish` binary on `PATH`.

## Tests

```bash
uv run pytest
```

## Design

See [`DESIGN.md`](DESIGN.md) for the visual design system ("The Tournament Clock").

## License

[MIT](LICENSE)
