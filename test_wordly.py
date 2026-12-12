from unittest.mock import patch

from wordly import GN, GY, YW, prompt_guess, score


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
