import random
from pathlib import Path

from rich.console import Console
from rich.text import Text

console = Console()

MAX_GUESSES = 6
TILE_WIDTH = 3
EMPTY_TILE = " " * TILE_WIDTH

GN = "green"
YW = "yellow"
GY = "grey"

TILE_STYLES = {
    GN: "bold white on #6aaa64",
    YW: "bold white on #c9b458",
    GY: "bold white on #787c7e",
}
EMPTY_TILE_STYLE = "on #3a3a3c"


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


def load_words():
    path = Path(__file__).with_name("words.txt")
    if not path.exists():
        print("Can't find words.txt")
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


def prompt_guess(attempt):
    while True:
        guess = input(f"Guess {attempt}/{MAX_GUESSES}: ").strip().lower()

        if len(guess) != 5:
            print("Guess needs to be exactly 5 letters")
            continue
        if not guess.isascii() or not guess.isalpha():
            print("Only letters")
            continue

        return guess


def play_round(answer):
    guesses = []

    console.clear()
    console.print("WORDLY", style="bold")
    console.print()
    render_board(guesses)

    while len(guesses) < MAX_GUESSES:
        guess = prompt_guess(len(guesses) + 1)
        statuses = score(guess, answer)
        guesses.append((guess, statuses))

        console.clear()
        console.print("WORDLY", style="bold")
        console.print()
        render_board(guesses)

        if guess == answer:
            noun = "guess" if len(guesses) == 1 else "guesses"
            console.print(f"\nYou got the word in {len(guesses)} {noun}!")
            return True

    console.print(f"\nYou ran out of guesses. The word was '{answer}'.")
    return False


def main():
    words = load_words()

    if not words:
        print("No usable 5-letter words in words.txt")
        return

    while True:
        answer = random.choice(words)
        play_round(answer)

        again = input("\nPlay again? [y/n] ").strip().lower()
        if not again.startswith("y"):
            break


if __name__ == "__main__":
    main()
