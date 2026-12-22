import io

import chess.pgn
import httpx

CHESS_COM_API = "https://api.chess.com/pub"
# chess.com'ning Cloudflare WAF'i User-Agent'siz so'rovlarni ba'zan 403 bilan bloklaydi.
HEADERS = {"User-Agent": "ChessLens/1.0 (+https://chesslens.univel.uz)"}


class PlayerNotFoundError(Exception):
    pass


class NoGamesFoundError(Exception):
    pass


class InvalidPgnError(Exception):
    pass


class ChessComUpstreamError(Exception):
    pass


def fetch_latest_game(username: str) -> str:
    archives_response = httpx.get(
        f"{CHESS_COM_API}/player/{username}/games/archives", follow_redirects=True, headers=HEADERS
    )
    if archives_response.status_code == 404:
        raise PlayerNotFoundError(f"chess.com player not found: {username}")
    if archives_response.status_code != 200:
        raise ChessComUpstreamError(f"chess.com API error: {archives_response.status_code}")

    try:
        archives = archives_response.json()["archives"]
    except (ValueError, KeyError) as exc:
        raise ChessComUpstreamError("unexpected response from chess.com archives endpoint") from exc
    if not archives:
        raise NoGamesFoundError(f"no games found for chess.com player: {username}")

    for archive_url in reversed(archives):
        games_response = httpx.get(archive_url, follow_redirects=True, headers=HEADERS)
        if games_response.status_code != 200:
            raise ChessComUpstreamError(f"chess.com API error: {games_response.status_code}")
        try:
            games = games_response.json()["games"]
        except (ValueError, KeyError) as exc:
            raise ChessComUpstreamError("unexpected response from chess.com games endpoint") from exc
        if games:
            return max(games, key=lambda g: g["end_time"])["pgn"]

    raise NoGamesFoundError(f"no games found for chess.com player: {username}")


def fetch_recent_games(username: str, limit: int = 15) -> list[dict]:
    """Recent games newest-first, so the caller can offer a pick list instead of only the latest."""
    archives_response = httpx.get(
        f"{CHESS_COM_API}/player/{username}/games/archives", follow_redirects=True, headers=HEADERS
    )
    if archives_response.status_code == 404:
        raise PlayerNotFoundError(f"chess.com player not found: {username}")
    if archives_response.status_code != 200:
        raise ChessComUpstreamError(f"chess.com API error: {archives_response.status_code}")

    try:
        archives = archives_response.json()["archives"]
    except (ValueError, KeyError) as exc:
        raise ChessComUpstreamError("unexpected response from chess.com archives endpoint") from exc

    collected: list[dict] = []
    for archive_url in reversed(archives):
        if len(collected) >= limit:
            break
        games_response = httpx.get(archive_url, follow_redirects=True, headers=HEADERS)
        if games_response.status_code != 200:
            raise ChessComUpstreamError(f"chess.com API error: {games_response.status_code}")
        try:
            collected.extend(games_response.json()["games"])
        except (ValueError, KeyError) as exc:
            raise ChessComUpstreamError("unexpected response from chess.com games endpoint") from exc

    if not collected:
        raise NoGamesFoundError(f"no games found for chess.com player: {username}")

    collected.sort(key=lambda g: g["end_time"], reverse=True)
    return [
        {
            "url": g["url"],
            "end_time": g["end_time"],
            "pgn": g["pgn"],
            "white": g["white"]["username"],
            "black": g["black"]["username"],
            "white_result": g["white"]["result"],
            "black_result": g["black"]["result"],
        }
        for g in collected[:limit]
    ]


def parse_pgn(pgn_text: str) -> chess.pgn.Game:
    game = chess.pgn.read_game(io.StringIO(pgn_text))
    if game is None or not list(game.mainline_moves()):
        raise InvalidPgnError("pasted text is not a valid PGN with moves")
    if game.errors:
        raise InvalidPgnError(f"PGN contains illegal moves: {game.errors[0]}")
    return game
