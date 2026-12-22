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


def parse_pgn(pgn_text: str) -> chess.pgn.Game:
    game = chess.pgn.read_game(io.StringIO(pgn_text))
    if game is None or not list(game.mainline_moves()):
        raise InvalidPgnError("pasted text is not a valid PGN with moves")
    if game.errors:
        raise InvalidPgnError(f"PGN contains illegal moves: {game.errors[0]}")
    return game
