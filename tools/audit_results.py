"""Audit Phase 7 CSV files for seat-tally and agent-perspective errors."""

import csv
import glob
import sys


def audit(path: str) -> dict:
    with open(path, newline="", encoding="utf-8") as csv_file:
        rows = list(csv.DictReader(csv_file))
    if not rows:
        return {"path": path, "rows": 0}
    required = {"winner", "first_player"}
    if not required.issubset(set(rows[0])):
        return {
            "path": path,
            "rows": len(rows),
            "skipped": "schema lacks winner/first_player",
        }

    seat_wins = sum(row["winner"] == "P1" for row in rows)
    seat_losses = sum(row["winner"] == "P2" for row in rows)
    draws = sum(row["winner"] == "draw" for row in rows)

    agent_wins = 0
    agent_losses = 0
    for row in rows:
        first = int(row["first_player"])
        if first == 1:
            agent_wins += row["winner"] == "P1"
            agent_losses += row["winner"] == "P2"
        else:
            agent_wins += row["winner"] == "P2"
            agent_losses += row["winner"] == "P1"

    return {
        "path": path,
        "rows": len(rows),
        "seat_tally": (seat_wins, draws, seat_losses),
        "agent_tally": (agent_wins, draws, agent_losses),
        "seat_25_25": seat_wins == seat_losses == 25,
    }


def main() -> None:
    patterns = sys.argv[1:] or ["results/*.csv"]
    paths = []
    for pattern in patterns:
        paths.extend(glob.glob(pattern))

    for path in sorted(set(paths)):
        if path.endswith("ga_generation_log_full_r1.csv") or path.endswith("ga_generation_log_smoke1.csv"):
            continue
        print(audit(path))


if __name__ == "__main__":
    main()
