"""Pydantic request/response models for the API."""

from pydantic import BaseModel, model_validator


class AnalyzeRequest(BaseModel):
    username: str | None = None
    pgn: str | None = None

    @model_validator(mode="after")
    def at_least_one_source(self) -> "AnalyzeRequest":
        if self.username is None and self.pgn is None:
            raise ValueError("at least one of 'username' or 'pgn' must be set")
        return self


class MoveAnalysisOut(BaseModel):
    model_config = {"from_attributes": True}

    move_number: int
    san: str
    eval_cp: int | None
    eval_mate: int | None
    classification: str


class AnalyzeResponse(BaseModel):
    moves: list[MoveAnalysisOut]
    tasks: list[str]
    accuracy_pct: int
    accuracy_is_combined: bool


class GameSummary(BaseModel):
    url: str
    end_time: int
    pgn: str
    white: str
    black: str
    white_result: str
    black_result: str


class GamesResponse(BaseModel):
    games: list[GameSummary]
