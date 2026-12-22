from app.analysis import MoveAnalysis
from app.coach import generate_tasks


def _m(n, cls, loss_cp=0):
    return MoveAnalysis(move_number=n, san="x", eval_cp=0, eval_mate=None, classification=cls, loss_cp=loss_cp)


def test_generate_tasks_returns_at_most_three():
    moves = [_m(i, "Blunder") for i in range(10)]
    assert len(generate_tasks(moves)) <= 3


def test_generate_tasks_returns_empty_for_clean_game():
    moves = [_m(i, "Good") for i in range(10)]
    assert generate_tasks(moves) == []


def test_generate_tasks_mentions_blunder_move_number():
    moves = [_m(1, "Good"), _m(7, "Blunder")]
    tasks = generate_tasks(moves)
    assert any("7" in t for t in tasks)


def test_generate_tasks_text_is_fully_uzbek_not_english_classification():
    moves = [_m(5, "Mistake")]
    tasks = generate_tasks(moves)
    assert "mistake" not in tasks[0].lower().replace("xato", "")
    assert "xato" in tasks[0].lower()


def test_generate_tasks_point_forward_to_the_next_game_not_just_recap_the_past():
    moves = [_m(5, "Blunder")]
    tasks = generate_tasks(moves)
    assert "keyingi partiya" in tasks[0].lower()


def test_generate_tasks_ranks_by_actual_loss_not_just_tier():
    moves = [
        _m(3, "Blunder", loss_cp=320),
        _m(9, "Blunder", loss_cp=900),
        _m(15, "Mistake", loss_cp=150),
    ]
    tasks = generate_tasks(moves)
    assert "9" in tasks[0]
    assert "3" in tasks[1]
    assert "15" in tasks[2]
