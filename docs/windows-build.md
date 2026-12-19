# Build the Windows executable

On Windows x64, install Godot 4.8 and its matching Windows export templates. Set the `GODOT` user environment variable to the full path of the editor executable, or put `godot.exe` or `godot4.exe` on `PATH`. Double-click **Build Warbanner Chess.cmd** or run this command in PowerShell from the project folder.

```powershell
& '.\Build Warbanner Chess.cmd'
```

The script imports the assets and runs Godot's **Windows Desktop** release preset. Each build puts the following files in `dist`, even when the Windows x64 executable is unchanged.

| File | Contents |
| --- | --- |
| `Warbanner Chess.exe` | Standalone game with Stockfish and the game assets embedded |
| `Warbanner Chess Source.zip` | Source for this build, including local edits and the matching Stockfish release |
| `README.md`, `docs/`, `THIRD_PARTY_NOTICES.md` | Screenshot, guides, credits and source links |
| `LICENSE`, `LICENSE-ASSETS`, `LICENSE-CC0` | GPL v3, CC BY-SA 4.0 and CC0 1.0 texts |
| `GODOT_LICENSES.txt`, `STOCKFISH_AUTHORS.txt` | Engine and library notices from Godot and the author list from the Stockfish archive |

Use `-Godot` to override both `GODOT` and `PATH` for one build. If the existing game is running, add `-Subfolder Puzzles` to put a separate copy of the distribution in `dist\Puzzles`.

```powershell
& '.\Build Warbanner Chess.cmd' -Godot 'path\to\godot.exe'
```

The first build downloads the [official Stockfish 19 Windows x64 archive](https://github.com/official-stockfish/Stockfish/releases/download/sf_19/stockfish-windows-x86-64-universal.zip) if `bundle/stockfish-19.zip` is missing. Every build checks its SHA-256 before embedding it. For an offline build, put the intact ZIP at that path beforehand. Git ignores both the archive and the executable.

See [Running from source](running-from-source.md) for Godot and Stockfish setup and [Publishing a download](publishing.md) for distribution instructions.

[Back to Warbanner Chess](../README.md)
