"""Pydantic request/response models for the API."""

from pydantic import BaseModel, model_validator


class AnalyzeRequest(BaseModel):
    username: str | None = None
    pgn: str | None = None

    @model_validator(mode="after")
    def exactly_one_source(self) -> "AnalyzeRequest":
        if (self.username is None) == (self.pgn is None):
            raise ValueError("exactly one of 'username' or 'pgn' must be set")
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
