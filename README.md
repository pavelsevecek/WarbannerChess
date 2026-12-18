# Crownfall

Open **dist/Crownfall.exe** on Windows x64. Choose **Computer** or **Local player** and click **Start game**. Against Stockfish, choose White or Black and a difficulty from Easy to Expert. Your army starts at the bottom. If you pick Black, Stockfish makes the first move.

Crownfall remembers your opponent type, color, difficulty, time control, move evaluation and sound in `%APPDATA%\Crownfall\settings.json`. Choices are saved as you change them, even before the first move. Backing out of **New game** restores your previous setup and keeps any sound change. **Continue game** always uses the saved match's settings and clocks.

**Time control** defaults to **Unlimited**. Choose 1, 3, 5, 10 or 30 minutes per player for a fixed clock. The other presets add time after each move. For example, **3+2** gives each player three minutes to start and two extra seconds per move. Other options are **1+1**, **2+1**, **5+3**, **10+5** and **15+10**.

White's clock starts when play begins. Both clocks stay visible with the sidebar closed. They pause during move animations, in setup and help, and while a saved game is closed. Choosing a promotion uses your time. Undo restores both clocks to the start of the turn. Running out of time loses the game unless the opponent lacks mating material, in which case the game is drawn.

Crownfall saves after every move and undo. Reopen an unfinished match and choose **Continue game** to pick up where you left off, or **New game** to change the setup. The saved match stays available until you click **Start game** and the new match starts. If Stockfish is due to move, it waits for you to continue. The save is stored in `%APPDATA%\Crownfall\autosave.json`.

On Windows, Crownfall automatically moves both files from `%APPDATA%\Godot\app_userdata\Crownfall` on startup. If a file already exists in the new folder, Crownfall keeps it and renames the old copy with a `.bak` extension.

The menu shows approximate Elo targets. Easy is 800, Normal is 1200, Hard is 1600 and Expert is 2000. Hard and Expert use Stockfish's Elo limiter directly. Easy and Normal use its 1320 minimum and let it choose from more candidate moves at depth one. These estimates can differ from ratings on chess websites.

Against the computer, Stockfish prepares a hint in the background for each of your turns. It starts while the computer's move animates and searches for up to one second without the opponent's Elo limit. Click **Hint** beside the top-right chevron to reveal the suggestion. If the search is still running, the hint appears as soon as it finishes. You can dismiss and reopen it instantly until you move.

The squares light up in order from the piece to its destination. A gold pulse follows the path, pauses on the mint-green landing square, then repeats. Knights trace an L. You can still play any legal move, and your clock keeps running in timed games.

**Evaluate my moves** is off by default. Enable it in computer game setup or in the sidebar during play. After you move, your grade appears below the board and beside the move in the history. Your saved game keeps the setting and completed grades. Undo removes the grade with its move.

Stockfish compares your move with its best choice from the same position, without the opponent's Elo limit. The review runs during the animation with both clocks paused. A drop of less than one pawn is a **Good move** (✓), one to under two pawns is a **Mistake** (?), and two or more is a **Blunder** (??). These are estimates from short searches.

The standalone game works offline. The first time you play against Stockfish or request a history hint, Crownfall checks the bundled Stockfish 19 archive and unpacks the engine, authors and license into `%APPDATA%\Godot\app_userdata\Crownfall\stockfish-19`. Stockfish runs as a separate process. Choose **New game** to change settings, or **Return to game** to keep the current match.

White fields silver armor and crimson cloth. Black fields dark steel and blue cloth. The towers are rooks, the horsemen are knights and the mitred figures carrying tall cross-topped battle staves are bishops. The white-bearded king wears an arched gold crown and carries a short scepter. Look for the crowned eagle on his velvet mantle when viewing him from behind. The queen has long, loose golden hair, a jeweled crown and a two-handed sword across her back.

## Controls

| Action | Input |
| --- | --- |
| Show or hide move history, captures and game controls | Click the chevron at the top right of the board. Each match starts with the panel hidden. |
| Adjust music and sound effects separately | Choose **Volume** at the bottom of the main menu or match sidebar. Drag a slider or use the mouse wheel over it. Both levels are saved automatically. |
| Mute or restore both channels | Click the speaker beside **Volume**. Muting keeps both slider settings. |
| Show or dismiss a Stockfish hint | Click **Hint** on your turn against the computer or while reviewing a position. Click again to hide it. |
| Select and move | Click a piece and then a highlighted square, or drag between them |
| Cancel selection or dismiss dialog | Esc |
| Dismiss the end-of-game banner and stop its sound | Click the board or press Esc. Open the sidebar to see the result again. |
| Choose a promotion | Click queen, rook, bishop or knight |
| Orbit | Hold the right mouse button and drag |
| Zoom at the pointer | Mouse wheel over the field |
| Pan while zoomed in | Middle drag |
| Turn the board around | F |
| Restore the current side's view | R |
| Review a position | Click a move in the history or use ← and → to step through individual moves, even with the panel closed |
| Scroll the move list | Mouse wheel over the list |
| Return to the current position | Click **Latest** or the last move, or press Esc |
| Undo your last move and the computer's reply, or one half-move locally | Ctrl+Z |
| Show controls | F1 |
| Toggle debug mode (FPS counter) | F2 |

Review shows the position immediately after the selected move. From the first move, press ← to see the starting position. The board is read-only during review. Clocks keep running and Stockfish can still reply.

Click **Hint** beside **Latest** to see Stockfish’s best move for the side to move in the displayed position. This works for either color in computer and local games, including after the game ends. Selecting another position clears the suggestion.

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

*The Silent Court* plays during setup and on the saved-game screen. During play, Crownfall shuffles three five-minute pieces, *The Long Watch*, *Lanterns on the Water* and *Stone and Sky*. Each plays once per shuffle, with an eight-second crossfade and no consecutive repeats. The music softens while the result banner is visible.

Run `python art/music.py` to render all four pieces with NumPy and FFmpeg. To render just the two newer tracks, run `python art/music.py ffmpeg lanterns stone_and_sky`. Replace `ffmpeg` with the path to the executable if needed. The script also writes MP3 listening copies if the `.preview` folder exists.

Each piece has three variations on its footsteps, hoofbeats or rolling wheels. The pace follows its stride or wheel rotation. On captures the sound starts with the wind-up, so the blade, staff, ram or scepter lands on the animation's contact frame.

The game includes the finished stereo clips in `assets`. To remix the movements and attacks, put Kenney’s CC0 [Impact Sounds](https://kenney.nl/assets/impact-sounds) and [RPG Audio](https://kenney.nl/assets/rpg-audio) archives in `.preview` as `kenney_impact-sounds.zip` and `kenney_rpg-audio.zip`, then run `python art/foley.py .preview`. Run `python art/endings.py` for the victory fanfare, defeat toll and draw chime. Both scripts use NumPy and accept an optional path to FFmpeg as the last argument.

The six characters and the field have editable Blender 5.0 scenes in `art`. The Blender scripts in that folder generate the geometry, joint pivots, NLA animation tracks, UVs and texture maps. To preview an action in Blender, unmute the matching NLA tracks on the moving parts. Opening a scene initially shows the rest pose. Keep `assets` beside `art` for the linked textures.

Godot uses the GLBs and shared maps in `assets`. The light and dark uniforms use the same geometry and UVs. The finish map stores roughness in green and metallic in blue. The ground shader draws legal moves and check indicators on the field. The saved .blend scenes and all generated game assets are included.

To regenerate from the scripts, run the following from the project folder in PowerShell. This overwrites the generated scenes, GLBs and textures, including any manual edits to them.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.0\blender.exe' -b --factory-startup --python-exit-code 1 --python art/create.py
& 'D:\programs\Godot\Godot_v4.8-stable_win64_console.exe' --headless --path . --import
```

Append `-- knight` to the Blender command to regenerate a single piece. Other targets are `paint`, `board`, `pawn`, `soldier_maps`, `bishop`, `rook`, `queen` and `king`.

The `-- board` target rebuilds the [battlefield](art/battlefield-preview.mp4). The square centers sit close to ground level, with the strongest relief in the wheel tracks outside the grid. `art/terrain.py` generates the 4K color and normal maps, fine grain and surface map. The surface channels store grass coverage, roughness and path coverage in red, green and blue respectively. The Blender scripts for the meadow, stockades, woodland and two camps all sample the same elevation function. In Godot, the foreground trees and tents are cut away at shallow angles to keep the board visible. Run `tests/field_view.gd` in place of `tests/view.gd` for camera and terrain inspection shots.

The pawn, knight and bishop share the same armor, mail, cloth and leather maps. Use `-- soldier_maps pawn knight bishop` to regenerate the textures for both armies and all three models. The harness is in `art/soldier.py`, with separate files for the helmet, weapons, texture generation and motion. The four animations are baked at 30 fps. Godot scales the pawn to 94% of the model size, giving him a 0.752-square stride and proportionally shorter sword reach. If you change the stride or the strike timing, update the matching movement in `game/stage.gd`. Run `tests/pawn_view.gd` in place of `tests/view.gd` below for close-up inspection shots.

The mounted knight uses a dapple gray for White and a dark bay for Black. The horse and reins deform on the Equine armature. The rider, tack and plate armor have matching NLA tracks. The scripts in `art/knight*.py` and `art/horse_*.py` generate them. A 24-frame trot covers 1.28 model units, scaled in Godot to fit the board. The sword hits on frame 24 of the 48-frame attack. Run `tests/knight_view.gd` for inspection shots, or [watch all four clips](art/knight-preview.mp4).

The bishop wears a gold-trimmed cloth mitre over short brown hair. His split robe and embroidered stole leave the backplate exposed. The Blender target `-- bishop` generates the model, its four animations, the portrait texture and the brocade maps. The Drapery armature controls the hem, shoulder bands and prayer beads. Each 30-frame walk covers 0.8 squares. Both gauntlets hold a single oak battle staff throughout the walk, idle and attack. The bishop steps into a diagonal swing, landing the steel-edged cross on frame 18 of the 42-frame attack. He drops the staff as he falls. Run `tests/bishop_view.gd` for close-ups, or [watch all four clips](art/bishop-preview.mp4).

The rook is a timber siege tower. The Blender target `-- rook` generates the four siege maps, carriage, tower, pennon and chain-suspended battering ram. The 30-frame roll turns each wheel once. Godot matches the roll to the distance traveled and adjusts the wheel angles through turns. The ram strikes on frame 21 of the 48-frame attack. Run `tests/rook_view.gd` for close-ups, or [watch the tower roll, strike and collapse](art/rook-preview.mp4).

The queen wears a fluted cuirass over a split riding coat. The Blender target `-- queen` regenerates her portrait, crown, harness, sword, four animations and the regalia maps. The Tresses armature lets her loose hair swing across the backplate. A slot in the side of the scabbard lets her lift the blade clear of the closed tip and turn it past her shoulder. The two gauntlets follow the grip through an overhead cut that lands on frame 38. The sword returns to the scabbard before the 84-frame attack ends. Run `tests/queen_view.gd` for close-ups, or [watch the draw and all four animations](art/queen-preview.mp4).

The king wears a belted damask gown, a chain of office and an ermine collar. The Blender target `-- king` rebuilds his portrait, crown, scepter, court dress and the four sovereign maps. The CourtDress armature lets the gown move with each knee while the velvet mantle trails behind. The orb of the scepter reaches the opponent on frame 22 of the 48-frame capture. The fall is included in the model and the preview. In a match, checkmate ends the game with the king still on the board. Run `tests/king_view.gd` for inspection shots or [watch all four clips](art/king-preview.mp4).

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

The first two commands check the rules, all 24 animation clips, picking and complete turns. The autosave test checks settings across restarts, reopening, special moves, undo and damaged saves. The time control test checks every preset, increments, pauses, restoring clocks and late moves. The computer test uses a real Stockfish executable to check both colors, hints, timed replies, resuming, undo and switching to local play. The tests use separate save files. The last command opens a temporary game window and writes screenshots into `.preview`.

