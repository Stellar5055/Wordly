from unittest.mock import patch

import pytest
from rich.console import Console

import wordly
from wordly import GN, GY, YW, keyboard_status, prompt_guess, score, format_elapsed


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
        assert prompt_guess(1, {"crane"}) == "crane"


def test_prompt_guess_rejects_unknown_word():
    with patch("builtins.input", side_effect=["zzzzz", "crane"]):
        assert prompt_guess(1, {"crane"}) == "crane"


def test_prompt_guess_normalizes_case():
    with patch("builtins.input", side_effect=["CRANE"]):
        assert prompt_guess(1, {"crane"}) == "crane"


def test_prompt_guess_rejects_wrong_length():
    with patch("builtins.input", side_effect=["abc", "crane"]):
        assert prompt_guess(1, {"crane"}) == "crane"


def test_prompt_guess_rejects_non_letters():
    with patch("builtins.input", side_effect=["12345", "crane"]):
        assert prompt_guess(1, {"crane"}) == "crane"


def test_format_elapsed_under_a_minute():
    assert format_elapsed(47) == "47s"


def test_format_elapsed_over_a_minute():
    assert format_elapsed(125) == "2m 5s"


def test_play_round_loss_shows_time():
    recorder = Console(record=True, width=80, color_system=None)

    with (
        patch.object(wordly, "console", recorder),
        patch("builtins.input", side_effect=["slate"] * wordly.MAX_GUESSES),
    ):
        assert wordly.play_round("crane", {"slate"}) is False

    assert "Time:" in recorder.export_text()


@pytest.mark.parametrize("exc", [EOFError, KeyboardInterrupt])
def test_main_exits_cleanly(monkeypatch, exc):
    monkeypatch.setattr(wordly, "load_words", lambda filename: ["crane"])
    monkeypatch.setattr(wordly.random, "choice", lambda words: "crane")
    with patch("builtins.input", side_effect=exc):
        wordly.main()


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
