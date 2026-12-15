import copy
import json
from pathlib import Path


STATS_DIR = Path.home() / ".wordly"
STATS_PATH = STATS_DIR / "stats.json"


DEFAULT_STATS = {
    "played": 0,
    "won": 0,
    "current_streak": 0,
    "max_streak": 0,
    "distribution": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 0, "6": 0},
}


def load_stats():
    if not STATS_PATH.exists():
        return copy.deepcopy(DEFAULT_STATS)

    try:
        sdata = json.loads(STATS_PATH.read_text())
    except (json.JSONDecodeError, OSError):
        return copy.deepcopy(DEFAULT_STATS)

    if not isinstance(sdata, dict):
        return copy.deepcopy(DEFAULT_STATS)

    stats = copy.deepcopy(DEFAULT_STATS)
    stats.update({key: value for key, value in sdata.items() if key != "distribution"})

    if isinstance(sdata.get("distribution"), dict):
        stats["distribution"].update(sdata["distribution"])

    return stats


def save_stats(stats):
    STATS_DIR.mkdir(parents=True, exist_ok=True)
    tmp_path = STATS_PATH.with_name(STATS_PATH.name + ".tmp")
    tmp_path.write_text(json.dumps(stats, indent=2))
    tmp_path.replace(STATS_PATH)


def record_result(stats, won, guess_count):
    stats["played"] += 1

    if won:
        stats["won"] += 1
        stats["current_streak"] += 1
        stats["max_streak"] = max(stats["max_streak"], stats["current_streak"])
        stats["distribution"][str(guess_count)] += 1

    else:
        stats["current_streak"] = 0

    return stats

def summary_line(stats):
    if stats["played"] == 0:
        return ""

    win_rate = round(100 * stats["won"] / stats["played"])
    return f"{stats['played']} played · {win_rate}% win rate · streak {stats['current_streak']}"


def format_stats(stats):
    if stats["played"] == 0:
        return "No games played yet."

    win_rate = round(100 * stats["won"] / stats["played"])
    lines = [
        "WORDLY STATS",
        "",
        f"Played:         {stats['played']}",
        f"Win rate:       {win_rate}%",
        f"Current streak: {stats['current_streak']}",
        f"Max streak:     {stats['max_streak']}",
        "",
        "Guess distribution:",
    ]

    max_count = max(stats["distribution"].values()) or 1
    for guesses in "123456":
        count = stats["distribution"][guesses]
        bar = "█" * round(count / max_count * 20)
        lines.append(f"{guesses}: {bar} {count}")

    return "\n".join(lines)