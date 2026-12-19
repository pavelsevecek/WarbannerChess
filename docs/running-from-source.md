# Running from source

Open **Play Warbanner Chess.cmd** on Windows, or open **project.godot** with Godot 4.8 and press F5. The first run imports the art. Local play requires only Godot.

The **Play Warbanner Chess.cmd** and **Build Warbanner Chess.cmd** launchers use the `GODOT` environment variable if set. Otherwise they look for `godot.exe` and then `godot4.exe` on `PATH`. For double-click use with a versioned executable, set `GODOT` to its full path in your Windows user environment variables.

## Stockfish

Stockfish powers computer opponents, campaigns, hints and move reviews. On Windows x64, the game can use the `bundle/stockfish-19.zip` archive included in **Warbanner Chess Source.zip**.

For development, set `STOCKFISH_PATH` to an absolute path to a Stockfish executable or use the [upstream build instructions](https://github.com/official-stockfish/Stockfish/wiki/Compiling-from-source) and leave the binary in `third_party/stockfish/src` as `stockfish` or `stockfish.exe`. The environment variable takes priority.

To inspect or build the [Stockfish source](https://github.com/official-stockfish/Stockfish/tree/sf_19), extract `bundle/stockfish-19.zip` or, in a Git checkout, run `git submodule update --init third_party/stockfish`.

To export the game, see [Build the Windows executable](windows-build.md).

[Back to Warbanner Chess](../README.md)
