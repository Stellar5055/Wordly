import copy
from unittest.mock import patch

import pytest
from rich.console import Console

import wordly
from wordly import GN, GY, YW, MAX_HINTS, get_seed_word, keyboard_status, prompt_guess, score
from stats import (
    DEFAULT_STATS,
    format_elapsed,
    format_stats,
    load_stats,
    record_result,
    speed_badge,
    summary_line,
)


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
        assert prompt_guess(1, {"crane"}, "crane", [], {"used": 0, "revealed": set()}) == "crane"


def test_prompt_guess_rejects_unknown_word():
    with patch("builtins.input", side_effect=["zzzzz", "crane"]):
        assert prompt_guess(1, {"crane"}, "crane", [], {"used": 0, "revealed": set()}) == "crane"


def test_prompt_guess_normalizes_case():
    with patch("builtins.input", side_effect=["CRANE"]):
        assert prompt_guess(1, {"crane"}, "crane", [], {"used": 0, "revealed": set()}) == "crane"


def test_prompt_guess_rejects_wrong_length():
    with patch("builtins.input", side_effect=["abc", "crane"]):
        assert prompt_guess(1, {"crane"}, "crane", [], {"used": 0, "revealed": set()}) == "crane"


def test_prompt_guess_rejects_non_letters():
    with patch("builtins.input", side_effect=["12345", "crane"]):
        assert prompt_guess(1, {"crane"}, "crane", [], {"used": 0, "revealed": set()}) == "crane"


def test_format_elapsed_under_a_minute():
    assert format_elapsed(47) == "47s"


def test_format_elapsed_over_a_minute():
    assert format_elapsed(125) == "2m 5s"


def test_play_round_loss_shows_time():
    recorder = Console(record=True, width=80, color_system=None)
    words = ["slate", "brick", "pound", "fuzzy", "whale", "joker"]

    with (
        patch.object(wordly, "console", recorder),
        patch("builtins.input", side_effect=words),
    ):
        won, guess_count, elapsed = wordly.play_round("crane", set(words))

    assert won is False
    assert guess_count == wordly.MAX_GUESSES
    assert elapsed >= 0
    assert "The word was CRANE" in recorder.export_text()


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


def test_record_result_win_increments_streak():
    s = copy.deepcopy(DEFAULT_STATS)
    s = record_result(s, won=True, guess_count=3, elapsed=42)

    assert s["played"] == 1
    assert s["won"] == 1
    assert s["current_streak"] == 1
    assert s["distribution"]["3"] == 1


def test_record_result_loss_resets_streak():
    s = copy.deepcopy(DEFAULT_STATS)
    s["current_streak"] = 4
    s = record_result(s, won=False, guess_count=6, elapsed=99)

    assert s["current_streak"] == 0
    assert s["played"] == 1


def test_summary_line_empty_before_any_games():
    assert summary_line(copy.deepcopy(DEFAULT_STATS)) == ""


def test_format_stats_lists_all_distribution_rows():
    s = copy.deepcopy(DEFAULT_STATS)
    s["played"] = 1
    s["won"] = 1
    s["distribution"]["3"] = 1

    text = format_stats(s)
    for guesses in "123456":
        assert f"{guesses}:" in text


def test_load_stats_recovers_from_corrupt_json(tmp_path, monkeypatch):
    path = tmp_path / "stats.json"
    path.write_text("{not json")
    monkeypatch.setattr("stats.STATS_PATH", path)

    assert load_stats() == DEFAULT_STATS


def test_format_stats_handles_missing_time_keys():
    s = copy.deepcopy(DEFAULT_STATS)
    s["played"] = 1
    s["won"] = 1

    text = format_stats(s)

    assert "Best time:      -" in text
    assert "Worst time:     -" in text


def test_hint_blocked_before_fourth_attempt():
    with patch("builtins.input", side_effect=["?", "crane"]):
        hint_state = {"used": 0, "revealed": set()}
        assert prompt_guess(1, {"crane"}, "crane", [], hint_state) == "crane"
    assert hint_state["used"] == 0


def test_hint_reveals_a_non_green_position():
    guesses = [("crame", score("crame", "crane"))]
    hint_state = {"used": 0, "revealed": set()}

    with patch("builtins.input", side_effect=["?", "crane"]):
        prompt_guess(4, {"crane"}, "crane", guesses, hint_state)

    assert hint_state["used"] == 1
    assert hint_state["revealed"] == {3}


def test_hint_runs_out_after_max_hints():
    hint_state = {"used": MAX_HINTS, "revealed": {0, 1}}

    with patch("builtins.input", side_effect=["?", "crane"]):
        assert prompt_guess(4, {"crane"}, "crane", [], hint_state) == "crane"


def test_prompt_guess_rejects_repeated_word():
    guesses = [("crane", score("crane", "slate"))]
    with patch("builtins.input", side_effect=["crane", "slate"]):
        assert prompt_guess(2, {"crane", "slate"}, "slate", guesses, {"used": 0, "revealed": set()}) == "slate"


def test_speed_badge_first_game():
    assert speed_badge(copy.deepcopy(DEFAULT_STATS), won=True, elapsed=10) == ""


def test_speed_badge_loss():
    s = copy.deepcopy(DEFAULT_STATS)
    s["played"] = 2

    assert speed_badge(s, won=False, elapsed=5) == ""


def test_speed_badge_new_best_time():
    s = copy.deepcopy(DEFAULT_STATS)
    s["played"] = 2
    s["best_time"] = 30
    s["total_time"] = 120

    assert speed_badge(s, won=True, elapsed=20) == "New best time!"


def test_speed_badge_faster_than_average():
    s = copy.deepcopy(DEFAULT_STATS)
    s["played"] = 2
    s["best_time"] = 10
    s["total_time"] = 100

    assert speed_badge(s, won=True, elapsed=20) == "Faster than your average"


def test_speed_badge_slow_round():
    s = copy.deepcopy(DEFAULT_STATS)
    s["played"] = 2
    s["best_time"] = 10
    s["total_time"] = 100

    assert speed_badge(s, won=True, elapsed=80) == ""


def test_get_seed_word_absent(monkeypatch):
    monkeypatch.setattr("sys.argv", ["wordly.py"])

    assert get_seed_word() is None


def test_get_seed_word_normalizes(monkeypatch):
    monkeypatch.setattr("sys.argv", ["wordly.py", "--seed", "CRANE"])

    assert get_seed_word() == "crane"


def test_get_seed_word_missing_value(monkeypatch):
    monkeypatch.setattr("sys.argv", ["wordly.py", "--seed"])

    assert get_seed_word() == ""
