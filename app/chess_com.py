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


_UPSTREAM_FLAKY = "Chess.com hozir vaqtincha javob bermayapti (kod: {code}). Birozdan so'ng qayta urinib ko'ring."
_UNEXPECTED_RESPONSE = "Chess.com'dan kutilmagan javob keldi. Birozdan so'ng qayta urinib ko'ring."


def fetch_latest_game(username: str) -> str:
    archives_response = httpx.get(
        f"{CHESS_COM_API}/player/{username}/games/archives", follow_redirects=True, headers=HEADERS
    )
    if archives_response.status_code == 404:
        raise PlayerNotFoundError(f"Chess.com'da \"{username}\" nomli foydalanuvchi topilmadi.")
    if archives_response.status_code != 200:
        raise ChessComUpstreamError(_UPSTREAM_FLAKY.format(code=archives_response.status_code))

    try:
        archives = archives_response.json()["archives"]
    except (ValueError, KeyError) as exc:
        raise ChessComUpstreamError(_UNEXPECTED_RESPONSE) from exc
    if not archives:
        raise NoGamesFoundError(f"\"{username}\" uchun chess.com'da birorta partiya topilmadi.")

    for archive_url in reversed(archives):
        games_response = httpx.get(archive_url, follow_redirects=True, headers=HEADERS)
        if games_response.status_code != 200:
            raise ChessComUpstreamError(_UPSTREAM_FLAKY.format(code=games_response.status_code))
        try:
            games = games_response.json()["games"]
        except (ValueError, KeyError) as exc:
            raise ChessComUpstreamError(_UNEXPECTED_RESPONSE) from exc
        if games:
            return max(games, key=lambda g: g["end_time"])["pgn"]

    raise NoGamesFoundError(f"\"{username}\" uchun chess.com'da birorta partiya topilmadi.")


def fetch_recent_games(username: str, limit: int = 15) -> list[dict]:
    """Recent games newest-first, so the caller can offer a pick list instead of only the latest."""
    archives_response = httpx.get(
        f"{CHESS_COM_API}/player/{username}/games/archives", follow_redirects=True, headers=HEADERS
    )
    if archives_response.status_code == 404:
        raise PlayerNotFoundError(f"Chess.com'da \"{username}\" nomli foydalanuvchi topilmadi.")
    if archives_response.status_code != 200:
        raise ChessComUpstreamError(_UPSTREAM_FLAKY.format(code=archives_response.status_code))

    try:
        archives = archives_response.json()["archives"]
    except (ValueError, KeyError) as exc:
        raise ChessComUpstreamError(_UNEXPECTED_RESPONSE) from exc

    collected: list[dict] = []
    for archive_url in reversed(archives):
        if len(collected) >= limit:
            break
        games_response = httpx.get(archive_url, follow_redirects=True, headers=HEADERS)
        if games_response.status_code != 200:
            raise ChessComUpstreamError(_UPSTREAM_FLAKY.format(code=games_response.status_code))
        try:
            collected.extend(games_response.json()["games"])
        except (ValueError, KeyError) as exc:
            raise ChessComUpstreamError(_UNEXPECTED_RESPONSE) from exc

    if not collected:
        raise NoGamesFoundError(f"\"{username}\" uchun chess.com'da birorta partiya topilmadi.")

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
        raise InvalidPgnError("Joylangan matn yurishlari bor to'g'ri PGN emas. PGN formatini tekshirib qayta joylang.")
    if game.errors:
        raise InvalidPgnError(f"PGN noto'g'ri yurish o'z ichiga oladi: {game.errors[0]}")
    return game
