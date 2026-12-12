from unittest.mock import patch

from rich.console import Console

import wordly
from wordly import GN, GY, YW, keyboard_status, prompt_guess, score


def test_all_green():
    assert score("arise", "arise") == [GN, GN, GN, GN, GN]


def test_all_grey():
    assert score("clown", "arise") == [GY, GY, GY, GY, GY]


def test_duplicate_letter_in_guess():
    assert score("eerie", "crane") == [GY, GY, YW, GY, GN]


def test_duplicate_letter_in_both_words():
    assert score("bobby", "abbey") == [YW, GY, GN, GY, GN]


def test_multiple_yellows():
    assert score("erase", "speed") == [YW, GY, GY, YW, YW]


def test_repeated_letter_in_answer():
    assert score("lolly", "llama") == [GN, GY, YW, GY, GY]


def test_prompt_guess_rejects_non_ascii():
    with patch("builtins.input", side_effect=["na\u00efve", "crane"]):
        assert prompt_guess(1) == "crane"


def test_board_rows_have_equal_width():
    recorder = Console(record=True, width=80, color_system=None)

    with patch.object(wordly, "console", recorder):
        wordly.render_board([("apple", [YW, GY, GY, GY, YW])])

    rows = [line for line in recorder.export_text().splitlines() if line]
    assert len(rows) == wordly.MAX_GUESSES
    assert len({len(row) for row in rows}) == 1


def test_keyboard_status_takes_best_rank():
    guesses = [("eerie", score("eerie", "crane"))]
    statuses = keyboard_status(guesses)

    assert statuses["e"] == GN
    assert statuses["r"] == YW
    assert statuses["i"] == GY
