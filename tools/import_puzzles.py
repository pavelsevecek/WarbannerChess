"""Select 10,000 puzzles from the CC0 export at https://database.lichess.org/#puzzles.

Decompress lichess_db_puzzle.csv.zst with zstd, then run
python tools/import_puzzles.py path/to/lichess_db_puzzle.csv
"""

import argparse
import csv
import json
import random
from bisect import bisect_right
from collections import Counter
from pathlib import Path


LIMITS = (1000, 1400, 1800, 2200)
PER_COLOR = 1000
TOTAL = (len(LIMITS) + 1) * 2 * PER_COLOR
OUTPUT = Path(__file__).resolve().parents[1] / "game" / "puzzles.json"


def select_puzzles(rows):
    puzzles = []
    counts = Counter()
    ids, positions = set(), set()
    for row in rows:
        if (int(row["NbPlays"]) < 200 or int(row["Popularity"]) < 92
                or int(row["RatingDeviation"]) > 95):
            continue
        rating = int(row["Rating"])
        fen = row["FEN"]
        placement, side = fen.split()[:2]
        # The FEN is before the opponent's setup move, so the solver plays
        # the opposite color. Keep that move for playback on the board.
        bucket = (bisect_right(LIMITS, rating), side)
        if counts[bucket] == PER_COLOR:
            continue
        puzzle_id, moves = row["PuzzleId"], row["Moves"]
        if puzzle_id in ids or placement in positions:
            continue
        if not moves or len(moves.split()) % 2:
            continue
        ids.add(puzzle_id)
        positions.add(placement)
        counts[bucket] += 1
        puzzles.append([puzzle_id, fen, moves, rating, row["Themes"]])
        if len(puzzles) == TOTAL:
            # Interleave difficulties reproducibly, including the rarer high ratings.
            random.Random(42).shuffle(puzzles)
            return puzzles
    raise ValueError(f"Only found {len(puzzles)} of {TOTAL} puzzles. Check the input CSV.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="Decompressed Lichess puzzle export")
    args = parser.parse_args()
    with args.csv.open(encoding="utf-8", newline="") as source:
        puzzles = select_puzzles(csv.DictReader(source))
    lines = (json.dumps(puzzle, separators=(",", ":")) for puzzle in puzzles)
    with OUTPUT.open("w", encoding="utf-8", newline="\n") as output:
        output.write("[\n" + ",\n".join(lines) + "\n]\n")


if __name__ == "__main__":
    main()
