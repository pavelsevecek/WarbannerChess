# Third-party notices

## Stockfish 19

Copyright © 2004–2026 The Stockfish developers. [Stockfish](https://stockfishchess.org/) is a UCI chess engine derived from Glaurung 2.1. See the [full list of authors](https://github.com/official-stockfish/Stockfish/blob/sf_19/AUTHORS).

Warbanner Chess runs Stockfish as a separate process. The unmodified [Stockfish 19 Windows x64 archive](https://github.com/official-stockfish/Stockfish/releases/download/sf_19/stockfish-windows-x86-64-universal.zip) contains the executable, source, build scripts, authors and license. It is embedded in the game and included at `bundle/stockfish-19.zip` in **Warbanner Chess Source.zip**. The Windows release also includes the author list in `STOCKFISH_AUTHORS.txt`. The Git repository pins the [source at tag sf_19](https://github.com/official-stockfish/Stockfish/tree/sf_19) in `third_party/stockfish`.

Stockfish is distributed without warranty under the [GNU General Public License, version 3 or any later version](LICENSE). You may copy, modify and redistribute it under those terms.

Stockfish credits the [Leela Chess Zero project](https://storage.lczero.org/files/training_data) for neural network training data made available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/).

## Chess puzzles

Warbanner Chess includes 10,000 puzzles from the December 2, 2026 [Lichess puzzle database](https://database.lichess.org/#puzzles), released under [CC0 1.0 Universal](LICENSE-CC0). Each entry in `game/puzzles.json` retains the Lichess ID, FEN, move sequence, rating and theme tags. The puzzle ID in the sidebar corresponds to the last part of a Lichess training URL such as [lichess.org/training/06bbh](https://lichess.org/training/06bbh).

To refresh the pack, decompress the Lichess CSV export with Zstandard and run `python tools/import_puzzles.py path/to/lichess_db_puzzle.csv` in the source folder. Run the [puzzle tests](docs/verification.md) after import. The importer requires at least 200 plays, popularity of 92 or higher and rating deviation of 95 or lower. It selects 1,000 puzzles per side in each difficulty and shuffles the set with a fixed seed. Newer exports can change the selection.

## Chess openings

The [Lichess chess-openings dataset](https://github.com/lichess-org/chess-openings/tree/48a8c0e733facfdc9a3723fe882e51ec28014074) is available under [CC0 1.0 Universal](LICENSE-CC0). The source ZIP includes `game/openings.json`, which maps each position to its English name. To refresh it, use the `epd` and `name` columns of the project's `dist/all.tsv` as JSON keys and values.

## Godot Engine

Copyright © 2014–present Godot Engine contributors. Copyright © 2007–2014 Juan Linietsky and Ariel Manzur.

[Godot Engine](https://godotengine.org/) is distributed under the [MIT license](https://godotengine.org/license/). Its libraries have their own [copyright and license notices](https://github.com/godotengine/godot/blob/4.8-stable/COPYRIGHT.txt). Read these notices in `GODOT_LICENSES.txt` beside the game or in **Credits & licenses** under **Godot Engine** and **Godot libraries**.

## Kenney audio

The movement and attack sounds in Warbanner Chess mix samples from [Impact Sounds](https://kenney.nl/assets/impact-sounds) and [RPG Audio](https://kenney.nl/assets/rpg-audio) by Kenney. The original samples remain available under [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). See the [full CC0 text](LICENSE-CC0). The [asset license](LICENSE-ASSETS) covers our original contributions to the mixes.
