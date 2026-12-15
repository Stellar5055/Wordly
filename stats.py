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
    "best_time": None,
    "worst_time": None,
    "total_time": 0,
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


def record_result(stats, won, guess_count, elapsed):
    stats["played"] += 1
    stats["total_time"] += elapsed

    if stats["worst_time"] is None or elapsed > stats["worst_time"]:
        stats["worst_time"] = elapsed

    if won:
        stats["won"] += 1
        stats["current_streak"] += 1
        stats["max_streak"] = max(stats["max_streak"], stats["current_streak"])
        stats["distribution"][str(guess_count)] += 1

        if stats["best_time"] is None or elapsed < stats["best_time"]:
            stats["best_time"] = elapsed
    else:
        stats["current_streak"] = 0

    return stats


def speed_badge(previous_stats, won, elapsed):
    if not won or previous_stats["played"] == 0:
        return ""

    if previous_stats["best_time"] is not None and elapsed < previous_stats["best_time"]:
        return "New best time!"

    average = previous_stats["total_time"] / previous_stats["played"]
    if elapsed < average:
        return "Faster than your average"

    return ""


def summary_line(stats):
    if stats["played"] == 0:
        return ""

    win_rate = round(100 * stats["won"] / stats["played"])
    avg_time = format_elapsed(stats["total_time"] / stats["played"])
    return f"{stats['played']} played | {win_rate}% win rate | streak {stats['current_streak']} | avg {avg_time}"


def format_elapsed(seconds):
    minutes, seconds = divmod(int(seconds), 60)
    if minutes:
        return f"{minutes}m {seconds}s"
    return f"{seconds}s"


def format_stats(stats):
    if stats["played"] == 0:
        return "No games played yet."

    win_rate = round(100 * stats["won"] / stats["played"])
    avg_time = format_elapsed(stats["total_time"] / stats["played"])
    best_time = "-" if stats["best_time"] is None else format_elapsed(stats["best_time"])
    worst_time = "-" if stats["worst_time"] is None else format_elapsed(stats["worst_time"])
    lines = [
        "WORDLY STATS",
        "",
        f"Played:         {stats['played']}",
        f"Win rate:       {win_rate}%",
        f"Current streak: {stats['current_streak']}",
        f"Max streak:     {stats['max_streak']}",
        f"Best time:      {best_time}",
        f"Avg time:       {avg_time}",
        f"Worst time:     {worst_time}",
        "",
        "Guess distribution:",
    ]

    max_count = max(stats["distribution"].values()) or 1
    for guesses in "123456":
        count = stats["distribution"][guesses]
        bar = "#" * round(count / max_count * 20)
        lines.append(f"{guesses}: {bar} {count}")

    return "\n".join(lines)