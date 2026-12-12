#!/usr/bin/env python3
"""Generate Wordly's answer and allowed-guess lists.

This is a developer tool, not part of the game. It needs wordfreq, which is
not a runtime dependency:

    python -m pip install wordfreq

Download the four SCOWL "large" dictionaries (2026.02.25) from
https://github.com/en-wl/wordlist/releases/tag/rel-2026.02.25, extract them,
and point --scowl-dir at the folder containing:

    en_US-large.txt
    en_GB-large.txt
    en_CA-large.txt
    en_AU-large.txt
"""

import argparse
import re
from pathlib import Path

try:
    from wordfreq import top_n_list, zipf_frequency
except ImportError:
    raise SystemExit("This generator needs wordfreq: python -m pip install wordfreq")

WORD_RE = re.compile(r"[a-z]{5}\Z")
LOWER_RE = re.compile(r"[a-z]+\Z")
ROMAN_RE = re.compile(r"m{0,4}(cm|cd|d?c{0,3})(xc|xl|l?x{0,3})(ix|iv|v?i{0,3})\Z")

DIALECT_FILES = (
    "en_US-large.txt",
    "en_GB-large.txt",
    "en_CA-large.txt",
    "en_AU-large.txt",
)

DEFAULT_ANSWER_COUNT = 2100
DEFAULT_TOP_WORDS = 200_000

# Offensive, abusive, or non-word entries. Excluded from answers and guesses.
BLOCKED = {
    "arses",
    "asses",
    "bimbo",
    "bitch",
    "boner",
    "boobs",
    "busty",
    "cocks",
    "coons",
    "cunts",
    "dicks",
    "dildo",
    "dykes",
    "ecchi",
    "fagot",
    "fecal",
    "felch",
    "fucks",
    "gooks",
    "grope",
    "gypsy",
    "honky",
    "horny",
    "isis",
    "juggs",
    "kikes",
    "kinky",
    "lesbo",
    "nance",
    "nazis",
    "negro",
    "nigga",
    "panty",
    "penis",
    "pikey",
    "ponce",
    "porno",
    "prick",
    "pubes",
    "pussy",
    "queaf",
    "queef",
    "raped",
    "rapes",
    "semen",
    "shite",
    "shits",
    "shota",
    "sissy",
    "skeet",
    "sluts",
    "spazz",
    "spics",
    "spunk",
    "sucks",
    "titty",
    "turds",
    "tushy",
    "twats",
    "twink",
    "vulva",
    "wanks",
    "whore",
    "xterm",
    "xrefs",
    "yiffy",
}

# Valid words that make poor answers: names, places, brands, abbreviations,
# clippings, and other entries that feel out of place in a word game.
ANSWER_BLOCK = {
    "admin",
    "aggie",
    "ariel",
    "astro",
    "benny",
    "bible",
    "bilbo",
    "billy",
    "bobby",
    "booby",
    "botox",
    "brant",
    "brent",
    "brock",
    "bubba",
    "campo",
    "celeb",
    "cesar",
    "chemo",
    "chevy",
    "chico",
    "china",
    "cisco",
    "cline",
    "conte",
    "cotta",
    "cupid",
    "derry",
    "detox",
    "dixie",
    "duper",
    "emery",
    "emmet",
    "esque",
    "expat",
    "fanny",
    "fermi",
    "fitch",
    "fritz",
    "garth",
    "gauss",
    "gemma",
    "genoa",
    "ginny",
    "hakim",
    "hamza",
    "harry",
    "henry",
    "horst",
    "hough",
    "hurst",
    "infra",
    "intra",
    "japan",
    "jello",
    "jerry",
    "jihad",
    "jimmy",
    "kelly",
    "kraft",
    "kylie",
    "lazar",
    "leper",
    "levin",
    "lewis",
    "liber",
    "libra",
    "lilly",
    "lindy",
    "logan",
    "louis",
    "lough",
    "lynch",
    "marge",
    "maria",
    "mavis",
    "mecca",
    "merle",
    "mirza",
    "missy",
    "monde",
    "monte",
    "morse",
    "mufti",
    "multi",
    "neath",
    "nelly",
    "neuro",
    "paleo",
    "pasha",
    "payed",
    "perry",
    "peter",
    "proto",
    "randy",
    "recon",
    "roger",
    "roman",
    "romeo",
    "saith",
    "sahib",
    "sally",
    "sarin",
    "savoy",
    "shiva",
    "smurf",
    "socio",
    "sonny",
    "summa",
    "supra",
    "synth",
    "takin",
    "tammy",
    "thine",
    "tonga",
    "torah",
    "tween",
    "vedic",
    "waldo",
    "wally",
    "willy",
    "xerox",
    "zaire",
}

# Informal spellings and clippings that are fine as guesses but poor answers.
INFORMAL = {
    "dunno",
    "gimme",
    "gonna",
    "gotta",
    "kinda",
    "lemme",
    "outta",
    "sorta",
    "wanna",
}

# Words ending in S that are not simple plurals.
PLURAL_KEEP = {
    "alas",
    "brass",
    "chaos",
    "corps",
    "genus",
    "jeans",
    "kudos",
    "lens",
    "maths",
    "means",
    "news",
    "pants",
    "press",
    "yours",
}


def load_dialects(scowl_dir):
    """Return (allowed, source_words) from the SCOWL dictionary files."""
    allowed = set()
    source_words = set()

    for name in DIALECT_FILES:
        path = scowl_dir / name
        if not path.is_file():
            raise SystemExit(
                f"Missing {path}\n"
                "Download the SCOWL large dictionaries and see data/README.md."
            )

        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            word = line.strip()
            if LOWER_RE.fullmatch(word):
                source_words.add(word)
            if WORD_RE.fullmatch(word):
                allowed.add(word)

    allowed = {word for word in allowed if not ROMAN_RE.fullmatch(word)}
    allowed -= BLOCKED
    return allowed, source_words


def is_plural(word, source_words):
    """Return True for simple plurals and third-person verb forms."""
    if not word.endswith("s") or word in PLURAL_KEEP:
        return False

    stem = word[:-1]
    if len(stem) >= 4 and stem in source_words:
        return True

    if word.endswith("es") and word[:-2] in source_words:
        return True

    if word.endswith("ies") and word[:-3] + "y" in source_words:
        return True

    return False


def build_answers(allowed, source_words, count, top_words):
    """Pick common, non-plural answers in wordfreq frequency order."""
    candidates = []
    seen = set()

    for raw_word in top_n_list("en", top_words):
        word = raw_word.strip()
        if word in seen or not WORD_RE.fullmatch(word):
            continue
        seen.add(word)

        if word not in allowed or word in INFORMAL or word in ANSWER_BLOCK:
            continue
        if is_plural(word, source_words):
            continue

        candidates.append(word)

    return candidates[:count], candidates


def write_words(path, words):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(sorted(words)) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scowl-dir",
        type=Path,
        required=True,
        help="folder containing the four en_*-large.txt files",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "data",
        help="where to write answers.txt and allowed.txt",
    )
    parser.add_argument(
        "--answers",
        type=int,
        default=DEFAULT_ANSWER_COUNT,
        help=f"number of answers to keep (default: {DEFAULT_ANSWER_COUNT})",
    )
    parser.add_argument(
        "--top-words",
        type=int,
        default=DEFAULT_TOP_WORDS,
        help=f"wordfreq tokens to scan (default: {DEFAULT_TOP_WORDS})",
    )
    args = parser.parse_args()

    allowed, source_words = load_dialects(args.scowl_dir)
    answers, candidates = build_answers(
        allowed, source_words, args.answers, args.top_words
    )

    if len(answers) < args.answers:
        raise SystemExit(
            f"Only found {len(answers)} answers, wanted {args.answers}. "
            "Try a larger --top-words value."
        )

    missing = set(answers) - allowed
    if missing:
        raise SystemExit(f"Answers missing from allowed list: {sorted(missing)}")

    write_words(args.out_dir / "allowed.txt", allowed)
    write_words(args.out_dir / "answers.txt", answers)

    cutoff = zipf_frequency(answers[-1], "en")
    print(f"Allowed guesses: {len(allowed)}")
    print(f"Answer candidates: {len(candidates)}")
    print(f"Answers written: {len(answers)} (wordfreq zipf cutoff {cutoff:.2f})")
    print(f"Wrote {args.out_dir / 'allowed.txt'}")
    print(f"Wrote {args.out_dir / 'answers.txt'}")


if __name__ == "__main__":
    main()
