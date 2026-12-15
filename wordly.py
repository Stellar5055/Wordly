import random
import sys
import time
from pathlib import Path

from rich.console import Console
from rich.text import Text

import stats
from stats import format_elapsed

console = Console()

__version__ = "1.0.0"

DATA_DIR = Path(__file__).with_name("data")
MAX_GUESSES = 6
TILE_WIDTH = 3
EMPTY_TILE = " " * TILE_WIDTH

MAX_HINTS = 2
ORDINALS = ["1st", "2nd", "3rd", "4th", "5th"]

GN = "green"
YW = "yellow"
GY = "grey"

TILE_STYLES = {
    GN: "bold white on #6aaa64",
    YW: "bold white on #c9b458",
    GY: "bold white on #787c7e",
}
EMPTY_TILE_STYLE = "on #3a3a3c"
KEYBOARD_ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
KEY_STYLE = "bold white on #818384"
KEY_STYLES = {
    GN: TILE_STYLES[GN],
    YW: TILE_STYLES[YW],
    GY: "bold white on #3a3a3c",
}
STATUS_RANK = {GY: 0, YW: 1, GN: 2}


def score(guess, answer):
    result = [GY, GY, GY, GY, GY]
    remaining = list(answer)

    for i in range(5):
        if guess[i] == answer[i]:
            result[i] = GN
            remaining[i] = None

    for i in range(5):
        if result[i] == GN:
            continue
        letter = guess[i]
        if letter in remaining:
            result[i] = YW
            remaining[remaining.index(letter)] = None

    return result


def keyboard_status(guesses):
    statuses = {}

    for guess, results in guesses:
        for letter, status in zip(guess, results):
            current = statuses.get(letter)
            if current is None or STATUS_RANK[status] > STATUS_RANK[current]:
                statuses[letter] = status

    return statuses


def greened_positions(guesses):
    positions = set()
    for guess, statuses in guesses:
        for i, status in enumerate(statuses):
            if status == GN:
                positions.add(i)
    return positions


def pick_hint_position(guesses, already_revealed):
    taken = greened_positions(guesses) | already_revealed
    candidates = [i for i in range(5) if i not in taken]

    if not candidates:
        return None
    return random.choice(candidates)


def load_words(filename):
    path = DATA_DIR / filename
    if not path.exists():
        print(f"Can't find data/{filename}")
        return []

    words = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        word = line.strip().lower()
        if len(word) == 5 and word.isascii() and word.isalpha():
            words.append(word)
    return words


def render_board(guesses):
    for row in range(MAX_GUESSES):
        line = Text()

        if row < len(guesses):
            guess, statuses = guesses[row]

            for letter, status in zip(guess, statuses):
                line.append(f" {letter.upper()} ", style=TILE_STYLES[status])
                line.append(" ")

        else:
            for _ in range(5):
                line.append(EMPTY_TILE, style=EMPTY_TILE_STYLE)
                line.append(" ")

        console.print(line)
        if row < MAX_GUESSES - 1:
            console.print()


def render_keyboard(guesses):
    statuses = keyboard_status(guesses)
    console.print()

    for i, row in enumerate(KEYBOARD_ROWS):
        line = Text(" " * i)

        for letter in row:
            status = statuses.get(letter)
            style = KEY_STYLES[status] if status else KEY_STYLE
            line.append(f" {letter.upper()} ", style=style)
            line.append(" ")

        console.print(line)

    console.print()


def prompt_guess(attempt, allowed, answer, guesses, hint_state):
    while True:
        raw = input(f"Guess {attempt}/{MAX_GUESSES}: ").strip()

        if raw == "?":
            if attempt < 4:
                print("You can't use a hint yet")
                continue
            if hint_state["used"] >= MAX_HINTS:
                print("No hints left")
                continue

            position = pick_hint_position(guesses, hint_state["revealed"])
            if position is None:
                print("Nothing left to hint")
                continue

            hint_state["used"] += 1
            hint_state["revealed"].add(position)
            left = MAX_HINTS - hint_state["used"]
            noun = "hint" if left == 1 else "hints"
            print(f"Hint: {ORDINALS[position]} letter is {answer[position].upper()} ({left} {noun} left)")
            continue

        guess = raw.lower()

        if len(guess) != 5:
            print("Guess needs to be exactly 5 letters")
            continue
        if not guess.isascii() or not guess.isalpha():
            print("Only letters")
            continue
        if guess not in allowed:
            print("Not in word list")
            continue

        if guess in {g for g, _ in guesses}:
            print("You've already guessed this word")
            continue

        return guess


def play_round(answer, allowed):
    guesses = []
    start = time.monotonic()
    hint_state = {"used": 0, "revealed": set()}

    console.clear()
    console.print("WORDLY", style="bold")
    console.print()
    render_board(guesses)
    render_keyboard(guesses)

    while len(guesses) < MAX_GUESSES:
        guess = prompt_guess(len(guesses) + 1, allowed, answer, guesses, hint_state)
        statuses = score(guess, answer)
        guesses.append((guess, statuses))

        console.clear()
        console.print("WORDLY", style="bold")
        console.print()
        render_board(guesses)
        render_keyboard(guesses)

        elapsed = time.monotonic() - start
        if guess == answer:
            noun = "guess" if len(guesses) == 1 else "guesses"
            console.print(f"You got the word in {len(guesses)} {noun} ({format_elapsed(elapsed)}).")
            return True, len(guesses), elapsed

        if len(guesses) == 3:
            console.print("Tip: use hint by typing ?")
            console.print()

    console.print(f"You ran out of guesses. The word was '{answer}' ({format_elapsed(elapsed)}).")
    return False, len(guesses), elapsed


def main():
    if "--version" in sys.argv:
        print(f"wordly {__version__}")
        return

    if "--stats" in sys.argv:
        print(stats.format_stats(stats.load_stats()))
        return

    answers = load_words("answers.txt")
    allowed = set(load_words("allowed.txt"))

    if not answers or not allowed:
        print("Word data is missing or empty")
        return

    if not set(answers) <= allowed:
        print("Word data is inconsistent")
        return

    game_stats = stats.load_stats()

    try:
        while True:
            answer = random.choice(answers)
            won, guess_count, elapsed = play_round(answer, allowed)

            game_stats = stats.record_result(game_stats, won, guess_count, elapsed)
            stats.save_stats(game_stats)
            console.print(stats.summary_line(game_stats))

            again = input("\nPlay again? [y/n] ").strip().lower()
            if not again.startswith("y"):
                break
    except (KeyboardInterrupt, EOFError):
        console.print("\nExiting...")


if __name__ == "__main__":
    main()
