import re
from pathlib import Path

import wordly

DATA_DIR = Path(wordly.__file__).with_name("data")
WORD_RE = re.compile(r"[a-z]{5}\Z")


def read_words(filename):
    return (DATA_DIR / filename).read_text(encoding="utf-8").splitlines()


def test_word_data_files_exist():
    assert (DATA_DIR / "answers.txt").is_file()
    assert (DATA_DIR / "allowed.txt").is_file()


def test_word_data_is_clean():
    for filename in ("answers.txt", "allowed.txt"):
        words = read_words(filename)

        assert words, f"{filename} is empty"
        assert all(WORD_RE.fullmatch(word) for word in words)
        assert len(words) == len(set(words)), f"{filename} has duplicates"


def test_answers_are_a_subset_of_allowed():
    answers = set(read_words("answers.txt"))
    allowed = set(read_words("allowed.txt"))

    assert answers <= allowed


def test_word_data_sizes_are_sane():
    answers = read_words("answers.txt")
    allowed = read_words("allowed.txt")

    assert 1500 <= len(answers) <= 2500
    assert 6000 <= len(allowed) <= 15000
    assert len(allowed) > len(answers)
