# Running from source

Open **project.godot** in Godot 4.8, let the editor finish importing the assets, then press F5. Local play requires only Godot.

To run from PowerShell, set `GODOT` to the full path of your Godot executable and run these commands from the project folder. The import step prepares a fresh checkout.

```powershell
& $env:GODOT --headless --path . --import | Out-Host
& $env:GODOT --path .
```

## Stockfish

Stockfish powers computer opponents, campaigns, hints and move reviews. On Windows x64, the game can use the `bundle/stockfish-19.zip` archive included in **Warbanner Chess Source.zip**. In a fresh Git checkout, the [Windows build](windows-build.md) downloads and verifies this archive. On other platforms, use a native Stockfish executable.

For development, set `STOCKFISH_PATH` to an absolute path to a Stockfish executable or use the [upstream build instructions](https://github.com/official-stockfish/Stockfish/wiki/Compiling-from-source) and leave the binary in `third_party/stockfish/src` as `stockfish` or `stockfish.exe`. The environment variable takes priority.

To inspect or build the [Stockfish source](https://github.com/official-stockfish/Stockfish/tree/sf_19), extract `bundle/stockfish-19.zip` or, in a Git checkout, run `git submodule update --init third_party/stockfish`.

To export the game, see [Build the Windows executable](windows-build.md).

[Back to Warbanner Chess](../README.md)
