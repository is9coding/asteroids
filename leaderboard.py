import json
from pathlib import Path
from typing import TypedDict

MAX_LEADERBOARD_ENTRIES = 5
MAX_NAME_LENGTH = 3
LEADERBOARD_PATH = Path(__file__).with_name("leaderboard.json")


class ScoreEntry(TypedDict):
    name: str
    score: int


def append_name_character(name: str, character: str) -> str:
    if not character or not character.isprintable():
        return name
    if character.isspace():
        if not name or name[-1].isspace():
            return name
        return name + " "
    if len(name.strip()) >= MAX_NAME_LENGTH:
        return name
    return name + character


def load_leaderboard(path: Path = LEADERBOARD_PATH) -> list[ScoreEntry]:
    try:
        with path.open(encoding="utf-8") as leaderboard_file:
            data = json.load(leaderboard_file)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid leaderboard file {path}: {error}") from error

    if not isinstance(data, list):
        raise ValueError(f"Invalid leaderboard file {path}: expected a list")

    entries: list[ScoreEntry] = []
    for index, entry in enumerate(data):
        if (
            not isinstance(entry, dict)
            or not isinstance(entry.get("name"), str)
            or not entry["name"].strip()
            or not isinstance(entry.get("score"), int)
            or isinstance(entry.get("score"), bool)
            or entry["score"] < 0
        ):
            raise ValueError(f"Invalid leaderboard entry at index {index} in {path}")
        entries.append(
            {
                "name": entry["name"].strip()[:MAX_NAME_LENGTH],
                "score": entry["score"],
            }
        )

    sorted_entries = sorted(
        entries,
        key=lambda entry: (-entry["score"], entry["name"].casefold()),
    )
    return sorted_entries[:MAX_LEADERBOARD_ENTRIES]


def record_score(
    name: str,
    score: int,
    path: Path = LEADERBOARD_PATH,
) -> tuple[list[ScoreEntry], bool]:
    normalized_name = name.strip()
    if not normalized_name:
        raise ValueError("Player name cannot be empty")
    if len(normalized_name) > MAX_NAME_LENGTH:
        raise ValueError(f"Player name cannot exceed {MAX_NAME_LENGTH} characters")
    if not isinstance(score, int) or isinstance(score, bool) or score < 0:
        raise ValueError("Score must be a non-negative integer")

    candidate: ScoreEntry = {"name": normalized_name, "score": score}
    ranked = sorted(
        [*load_leaderboard(path), candidate],
        key=lambda entry: (-entry["score"], entry["name"].casefold()),
    )
    made_leaderboard = any(
        entry is candidate for entry in ranked[:MAX_LEADERBOARD_ENTRIES]
    )
    entries = ranked[:MAX_LEADERBOARD_ENTRIES]

    with path.open("w", encoding="utf-8") as leaderboard_file:
        json.dump(entries, leaderboard_file, indent=2)
        leaderboard_file.write("\n")

    return entries, made_leaderboard
