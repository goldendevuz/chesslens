from app.analysis import MoveAnalysis

_SEVERITY_ORDER = {"Blunder": 0, "Mistake": 1}
_CLASSIFICATION_UZ = {"Blunder": "jiddiy xato", "Mistake": "xato"}


def generate_tasks(moves: list[MoveAnalysis]) -> list[str]:
    """Rule-based task generator. The single seam a future LLM layer replaces."""
    flagged = [m for m in moves if m.classification in _SEVERITY_ORDER]
    flagged.sort(key=lambda m: _SEVERITY_ORDER[m.classification])

    tasks = []
    for move in flagged[:3]:
        tasks.append(
            f"{move.move_number}-yurishni ({move.san}) diqqat bilan tahlil qiling: "
            f"bu yerda {_CLASSIFICATION_UZ[move.classification]} tufayli ustunlik qo'ldan ketdi. "
            f"Keyingi partiyalaringizda bunday xatoni takrorlamaslik uchun shunga o'xshash "
            f"pozitsiyalarda yurishdan oldin ikki marta tekshiring."
        )
    return tasks
