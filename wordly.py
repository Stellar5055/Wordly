import os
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
BOARD_WIDTH = 5 * (TILE_WIDTH + 1)

MAX_HINTS = 2
ORDINALS = ["1st", "2nd", "3rd", "4th", "5th"]

PLAIN = False

GN = "green"
YW = "yellow"
GY = "grey"

TILE_STYLES = {
    GN: "bold white on #6aaa64",
    YW: "bold white on #c9b458",
    GY: "bold white on #787c7e",
}
TILE_STYLES_PLAIN = {GN: "bold", YW: "underline", GY: "dim"}
EMPTY_TILE_STYLE = "on #3a3a3c"
EMPTY_TILE_STYLE_PLAIN = "dim"

KEYBOARD_ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
KEYBOARD_WIDTH = max(len(row) for row in KEYBOARD_ROWS) * (TILE_WIDTH + 1)
KEY_STYLE = "bold white on #818384"
KEY_STYLE_PLAIN = "dim"
KEY_STYLES = {
    GN: TILE_STYLES[GN],
    YW: TILE_STYLES[YW],
    GY: "bold white on #3a3a3c",
}
KEY_STYLES_PLAIN = {GN: "bold", YW: "underline", GY: "dim"}

STATUS_RANK = {GY: 0, YW: 1, GN: 2}

MESSAGE_STYLES = {
    "error": ("yellow", "bold"),
    "hint": ("magenta", "italic"),
    "success": ("green", "bold"),
    "loss": ("red", "bold"),
    "tip": ("dim", "dim"),
}


def glyph(unicode_char, ascii_fallback):
    encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    try:
        unicode_char.encode(encoding)
    except (LookupError, UnicodeEncodeError):
        return ascii_fallback
    return unicode_char


PROMPT_GLYPH = glyph("❯", ">")
SUCCESS_GLYPH = glyph("✓", "+")
FAIL_GLYPH = glyph("✗", "x")
DOT = glyph("·", "-")


def pick_style(colored, plain):
    return plain if PLAIN else colored


def message_style(kind):
    colored, plain = MESSAGE_STYLES[kind]
    return pick_style(colored, plain)


def board_padding():
    return max((console.width - BOARD_WIDTH) // 2, 0)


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


def render_header():
    tagline = "guess the word in six tries"

    console.print("WORDLY", style="bold", justify="center")
    if console.width >= len(tagline):
        console.print(tagline, style="dim", justify="center")
    console.print()


def render_board(guesses):
    pad = " " * board_padding()

    for row in range(MAX_GUESSES):
        line = Text(pad)

        if row < len(guesses):
            guess, statuses = guesses[row]

            for letter, status in zip(guess, statuses):
                style = pick_style(TILE_STYLES[status], TILE_STYLES_PLAIN[status])
                line.append(f" {letter.upper()} ", style=style)
                line.append(" ")

        else:
            for _ in range(5):
                style = pick_style(EMPTY_TILE_STYLE, EMPTY_TILE_STYLE_PLAIN)
                line.append(EMPTY_TILE, style=style)
                line.append(" ")

        console.print(line)
        if row < MAX_GUESSES - 1:
            console.print()


def render_keyboard(guesses):
    if console.width < KEYBOARD_WIDTH:
        return

    statuses = keyboard_status(guesses)
    console.print()

    for row in KEYBOARD_ROWS:
        pad = max((console.width - len(row) * (TILE_WIDTH + 1)) // 2, 0)
        line = Text(" " * pad)

        for letter in row:
            status = statuses.get(letter)
            if status:
                style = pick_style(KEY_STYLES[status], KEY_STYLES_PLAIN[status])
            else:
                style = pick_style(KEY_STYLE, KEY_STYLE_PLAIN)
            line.append(f" {letter.upper()} ", style=style)
            line.append(" ")

        console.print(line)

    console.print()


def guess_prompt(attempt, hint_state):
    prompt = Text(" " * board_padding())
    prompt.append(f"Guess {attempt}/{MAX_GUESSES} ", style="dim")

    if attempt >= 4 and hint_state["used"] < MAX_HINTS:
        prompt.append("? ", style=message_style("hint"))

    prompt.append(f"{PROMPT_GLYPH} ", style=pick_style("bold cyan", "bold"))
    return prompt


def prompt_guess(attempt, allowed, answer, guesses, hint_state):
    while True:
        raw = console.input(guess_prompt(attempt, hint_state)).strip()

        if raw == "?":
            if attempt < 4:
                console.print(
                    f"{FAIL_GLYPH} Hints unlock after 3 guesses",
                    style=message_style("error"),
                )
                continue
            if hint_state["used"] >= MAX_HINTS:
                console.print(f"{FAIL_GLYPH} No hints left", style=message_style("error"))
                continue

            position = pick_hint_position(guesses, hint_state["revealed"])
            if position is None:
                console.print(
                    f"{FAIL_GLYPH} Nothing left to hint", style=message_style("error")
                )
                continue

            hint_state["used"] += 1
            hint_state["revealed"].add(position)
            left = MAX_HINTS - hint_state["used"]
            noun = "hint" if left == 1 else "hints"
            console.print(
                f"? {ORDINALS[position]} letter is {answer[position].upper()} "
                f"{DOT} {left} {noun} left",
                style=message_style("hint"),
            )
            continue

        guess = raw.lower()

        if len(guess) != 5:
            console.print(
                f"{FAIL_GLYPH} Guess needs to be exactly 5 letters",
                style=message_style("error"),
            )
            continue
        if not guess.isascii() or not guess.isalpha():
            console.print(f"{FAIL_GLYPH} Only letters", style=message_style("error"))
            continue
        if guess not in allowed:
            console.print(f"{FAIL_GLYPH} Not in word list", style=message_style("error"))
            continue
        if guess in {g for g, _ in guesses}:
            console.print(
                f"{FAIL_GLYPH} You've already guessed this word",
                style=message_style("error"),
            )
            continue

        return guess


def play_round(answer, allowed):
    guesses = []
    start = time.monotonic()
    hint_state = {"used": 0, "revealed": set()}

    console.clear()
    render_header()
    render_board(guesses)
    render_keyboard(guesses)

    while len(guesses) < MAX_GUESSES:
        guess = prompt_guess(len(guesses) + 1, allowed, answer, guesses, hint_state)
        statuses = score(guess, answer)
        guesses.append((guess, statuses))

        console.clear()
        render_header()
        render_board(guesses)
        render_keyboard(guesses)

        elapsed = time.monotonic() - start
        if guess == answer:
            noun = "guess" if len(guesses) == 1 else "guesses"
            console.print(
                f"{SUCCESS_GLYPH} Solved in {len(guesses)} {noun} "
                f"{DOT} {format_elapsed(elapsed)}",
                style=message_style("success"),
            )
            return True, len(guesses), elapsed

        if len(guesses) == 3:
            console.print("Tip: press ? for a hint", style=message_style("tip"))
            console.print()

    console.print(
        f"{FAIL_GLYPH} The word was {answer.upper()} {DOT} {format_elapsed(elapsed)}",
        style=message_style("loss"),
    )
    return False, len(guesses), elapsed


def get_seed_word():
    if "--seed" not in sys.argv:
        return None

    index = sys.argv.index("--seed")
    if index + 1 >= len(sys.argv):
        return ""

    return sys.argv[index + 1].strip().lower()


def main():
    global PLAIN
    PLAIN = "--plain" in sys.argv or "NO_COLOR" in os.environ

    if "--version" in sys.argv:
        console.print(f"wordly {__version__}")
        return

    if "--stats" in sys.argv:
        console.print(stats.format_stats(stats.load_stats()))
        return

    answers = load_words("answers.txt")
    allowed = set(load_words("allowed.txt"))

    if not answers or not allowed:
        console.print(f"{FAIL_GLYPH} Word data is missing or empty", style=message_style("error"))
        return

    if not set(answers) <= allowed:
        console.print(f"{FAIL_GLYPH} Word data is inconsistent", style=message_style("error"))
        return
    
    seed_word = get_seed_word()
    if seed_word is not None and seed_word not in allowed:
        console.print(
            f"{FAIL_GLYPH} --seed needs a valid 5-letter word",
            style=message_style("error"),
        )
        return

    game_stats = stats.load_stats()

    try:
        while True:
            answer = seed_word or random.choice(answers)
            seed_word = None
            won, guess_count, elapsed = play_round(answer, allowed)

            badge = stats.speed_badge(game_stats, won, elapsed)
            game_stats = stats.record_result(game_stats, won, guess_count, elapsed)
            stats.save_stats(game_stats)

            if badge:
                console.print(badge, style=message_style("success"))

            summary = stats.summary_line(game_stats)
            if summary:
                console.print(summary, style="dim")

            again = console.input("\n[bold]Play again? [y/n] [/]").strip().lower()
            if not again.startswith("y"):
                break
    except (KeyboardInterrupt, EOFError):
        console.print("\nExiting...")


if __name__ == "__main__":
    main()
