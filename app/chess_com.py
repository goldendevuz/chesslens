import io

import chess.pgn
import httpx

CHESS_COM_API = "https://api.chess.com/pub"


class PlayerNotFoundError(Exception):
    pass


class NoGamesFoundError(Exception):
    pass


class InvalidPgnError(Exception):
    pass


def fetch_latest_game(username: str) -> str:
    archives_response = httpx.get(f"{CHESS_COM_API}/player/{username}/games/archives")
    if archives_response.status_code == 404:
        raise PlayerNotFoundError(f"chess.com player not found: {username}")

    archives = archives_response.json()["archives"]
    if not archives:
        raise NoGamesFoundError(f"no games found for chess.com player: {username}")

    games_response = httpx.get(archives[-1])
    games = games_response.json()["games"]
    if not games:
        raise NoGamesFoundError(f"no games found for chess.com player: {username}")

    latest = max(games, key=lambda g: g["end_time"])
    return latest["pgn"]


def parse_pgn(pgn_text: str) -> chess.pgn.Game:
    game = chess.pgn.read_game(io.StringIO(pgn_text))
    if game is None or not list(game.mainline_moves()):
        raise InvalidPgnError("pasted text is not a valid PGN with moves")
    return game
