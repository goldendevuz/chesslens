from app.analysis import MoveAnalysis

_FLAGGED_CLASSIFICATIONS = {"Blunder", "Mistake"}
_CLASSIFICATION_UZ = {"Blunder": "jiddiy xato", "Mistake": "xato"}


def generate_tasks(moves: list[MoveAnalysis]) -> list[str]:
    """Rule-based task generator. The single seam a future LLM layer replaces."""
    flagged = [m for m in moves if m.classification in _FLAGGED_CLASSIFICATIONS]
    # Sort by actual centipawn loss, not just tier, so the worst move genuinely
    # leads even when several moves share a classification.
    flagged.sort(key=lambda m: -m.loss_cp)

    tasks = []
    for move in flagged[:3]:
        tasks.append(
            f"{move.move_number}-yurishni ({move.san}) diqqat bilan tahlil qiling: "
            f"bu yerda {_CLASSIFICATION_UZ[move.classification]} tufayli ustunlik qo'ldan ketdi. "
            f"Keyingi partiyalaringizda bunday xatoni takrorlamaslik uchun shunga o'xshash "
            f"pozitsiyalarda yurishdan oldin ikki marta tekshiring."
        )
    return tasks
