# Crownfall

Open **dist/Crownfall.exe** on Windows x64. Choose **Computer** or **Local player** and click **Start game**. Against Stockfish, choose White or Black and a difficulty from Easy to Expert. Your army starts at the bottom. If you pick Black, Stockfish makes the first move.

**Time control** defaults to **Unlimited**. Choose 1, 3, 5, 10 or 30 minutes per player for a fixed clock. The other presets add time after each move. For example, **3+2** gives each player three minutes to start and two extra seconds per move. Other options are **1+1**, **2+1**, **5+3**, **10+5** and **15+10**.

White's clock starts when play begins. Both clocks stay visible with the sidebar closed. They pause during move animations, in setup and help, and while a saved game is closed. Choosing a promotion uses your time. Undo restores both clocks to the start of the turn. Running out of time loses the game unless the opponent lacks mating material, in which case the game is drawn.

Crownfall saves after every move and undo. Reopen an unfinished match and choose **Continue game** to pick up where you left off, or **New game** to change the setup. The saved match stays available until you click **Start game** and the new match starts. If Stockfish is due to move, it waits for you to continue. The save is stored in `%APPDATA%\Godot\app_userdata\Crownfall\autosave.json`.

The menu shows approximate Elo targets. Easy is 800, Normal is 1200, Hard is 1600 and Expert is 2000. Hard and Expert use Stockfish's Elo limiter directly. Easy and Normal use its 1320 minimum and let it choose from more candidate moves at depth one. These estimates can differ from ratings on chess websites.

The standalone game works offline. On the first computer game it checks the bundled Stockfish 19 archive and unpacks the engine, authors and license into `%APPDATA%\Godot\app_userdata\Crownfall\stockfish-19`. Stockfish runs as a separate process. Choose **New game** to change settings, or **Return to game** to keep the current match.

White fields silver armor and crimson capes. Black fields dark steel and blue capes. The towers are rooks, the horsemen are knights and the mitred figures with croziers are bishops. The king carries a sword and wears a cross. The queen carries a scepter.

## Controls

| Action | Input |
| --- | --- |
| Show or hide move history, captures and game controls | Click the chevron at the top right of the board. Each match starts with the panel hidden. |
| Select and move | Click a piece and then a highlighted square, or drag between them |
| Cancel selection or dismiss dialog | Esc |
| Choose a promotion | Click queen, rook, bishop or knight |
| Orbit | Hold the right mouse button and drag |
| Zoom at the pointer | Mouse wheel over the field |
| Pan while zoomed in | Middle drag |
| Turn the board around | F |
| Restore the current side's view | R |
| Review earlier moves | Mouse wheel over the move list |
| Undo your last move and the computer's reply, or one half-move locally | Ctrl+Z |
| Show controls | F1 |

The view stays in place between moves unless you flip it. Moves use standard algebraic notation. Captures play out before the turn changes. Castling, en passant, check, checkmate, stalemate, common insufficient-material positions and all four promotions are supported. This version ends the game automatically on the third repetition or after 100 half-moves without a capture or pawn move.

## Running from source and exporting

Open **Play Crownfall.cmd** on Windows, or open **project.godot** with Godot 4.8 and press F5. The launcher uses `D:\programs\Godot`. The first run imports the art. Local play requires only Godot.

The [Stockfish submodule](https://github.com/official-stockfish/Stockfish/tree/sf_19) pins the source to `sf_19`. For a fresh checkout, run these commands in PowerShell to fetch the matching official Windows x64 archive. Keep the ZIP intact for export. The archive and exported game are ignored by Git.

```powershell
git submodule update --init third_party/stockfish
New-Item -ItemType Directory -Force bundle,dist | Out-Null
$archive = 'bundle/stockfish-19.zip'
Invoke-WebRequest -UseBasicParsing -OutFile $archive -Uri 'https://github.com/official-stockfish/Stockfish/releases/download/sf_19/stockfish-windows-x86-64-universal.zip'
if ((Get-FileHash $archive).Hash -ne '3c8bf1f9ea66a09350a40df4f632288285ac206d99f33ab5842c408fc30b48a7') {
    throw 'Unexpected Stockfish archive checksum'
}
```

Install the Godot 4.8 export templates and use the **Windows Desktop** preset to create the single-file game.

```powershell
$godot = 'D:\programs\Godot\Godot_v4.8-stable_win64_console.exe'
& $godot --headless --path . --import
& $godot --headless --path . --export-release "Windows Desktop" dist/Crownfall.exe
```

For development, set `STOCKFISH_PATH` to an absolute path to a Stockfish executable or use the [upstream build instructions](https://github.com/official-stockfish/Stockfish/wiki/Compiling-from-source) and leave the binary in `third_party/stockfish/src` as `stockfish` or `stockfish.exe`. The environment variable takes priority. Stockfish uses the [GNU GPL v3](third_party/stockfish/Copying.txt). The bundled release includes its source, license and authors.

## Art and source

The six characters and the field have editable Blender 5.0 scenes in `art`. The Blender scripts in that folder generate the geometry, joint pivots, NLA animation tracks, UVs and texture maps. To preview an action in Blender, unmute the matching NLA tracks on the moving parts. Opening a scene initially shows the rest pose. Keep `assets` beside `art` for the linked textures.

Godot uses the GLBs and shared maps in `assets`. The light and dark uniforms use the same geometry and UVs. The finish map stores roughness in green and metallic in blue. The ground shader draws legal moves and check indicators on the field. The saved .blend scenes and all generated game assets are included.

To regenerate from the scripts, run the following from the project folder in PowerShell. This overwrites the generated scenes, GLBs and textures, including any manual edits to them.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.0\blender.exe' -b --factory-startup --python-exit-code 1 --python art/create.py
& 'D:\programs\Godot\Godot_v4.8-stable_win64_console.exe' --headless --path . --import
```

Append `-- knight` to the Blender command to regenerate a single piece. Other targets are `paint`, `board`, `pawn`, `soldier_maps`, `bishop`, `rook`, `queen` and `king`.

The pawn, knight and bishop share the same armor, mail, cloth and leather maps. Use `-- soldier_maps pawn knight bishop` to regenerate the textures for both armies and all three models. The harness is in `art/soldier.py`, with separate files for the helmet, weapons, texture generation and motion. The four animations are baked at 30 fps. Each walking cycle covers 0.8 squares. If you change the stride or the strike timing, update the matching movement in `game/stage.gd`. Run `tests/pawn_view.gd` in place of `tests/view.gd` below for close-up inspection shots.

The mounted knight uses a dapple gray for White and a dark bay for Black. The horse and reins deform on the Equine armature. The rider, tack and plate armor have matching NLA tracks. The scripts in `art/knight*.py` and `art/horse_*.py` generate them. A 24-frame trot covers 1.28 model units, scaled in Godot to fit the board. The sword hits on frame 24 of the 48-frame attack. Run `tests/knight_view.gd` for inspection shots, or [watch all four clips](art/knight-preview.mp4).

The bishop wears a mitre over a visored helmet. His split robe and embroidered stole leave the backplate exposed. The Blender target `-- bishop` generates the model, its four animations and the brocade maps. The Drapery armature controls the hem, shoulder bands and prayer beads. Each 30-frame walk covers 0.8 squares and the mace lands on frame 18 of the 42-frame attack. Run `tests/bishop_view.gd` for close-ups, or [watch all four clips](art/bishop-preview.mp4).

## Verification

```powershell
$godot = 'D:\programs\Godot\Godot_v4.8-stable_win64_console.exe'
& $godot --headless --path . --script tests/rules.gd
& $godot --headless --path . --script tests/play.gd
& $godot --headless --path . --script tests/autosave.gd
& $godot --headless --path . --script tests/time_control.gd
& $godot --headless --path . --script tests/computer.gd
& $godot --path . --resolution 1440x900 --script tests/view.gd
```

The first two commands check the rules, all 24 animation clips, picking and complete turns. The autosave test checks reopening, special moves, undo and damaged saves. The computer test uses a real Stockfish executable to check both colors, resuming before a reply, undo and switching to local play. The tests use separate save files. The last command opens a temporary game window and writes screenshots into `.preview`.

