# Warbanner Chess

Warbanner Chess is a free, open-source 3D chess game for local play or matches against Stockfish. Open **Warbanner Chess.exe** on Windows x64 or [run the project from source](#running-from-source-and-exporting).

Choose **[Campaign](#campaign)** to take on 210 Stockfish opponents. For a single match, choose **Computer** or **Local player** and click **Start game**. Against Stockfish, choose White or Black and a difficulty from Easy to Expert. Your army starts at the bottom. If you pick Black, Stockfish makes the first move.

Warbanner Chess remembers your opponent type, color, difficulty, time control, move evaluation, opening display, each side's piece set, environment, lighting and sound in `%APPDATA%\Warbanner Chess\settings.json`. Choices are saved as you change them, even before the first move. Backing out of **New game** restores your previous setup and keeps any appearance or sound changes. **Continue game** restores the saved match and clocks with your current appearance settings.

**Time control** defaults to **Unlimited**. Choose 1, 3, 5, 10 or 30 minutes per player for a fixed clock. The other presets add time after each move. For example, **3+2** gives each player three minutes to start and two extra seconds per move. Other options are **1+1**, **2+1**, **5+3**, **10+5** and **15+10**.

White's clock starts when play begins. Both clocks stay visible with the sidebar closed. They pause during move animations, in setup, **Controls** and **Visuals**, while you confirm a resignation, and while a saved game is closed. Choosing a promotion uses your time. Undo restores both clocks to the start of the turn. Running out of time loses the game unless the opponent lacks mating material, in which case the game is drawn.

Warbanner Chess saves after every move and undo. Reopen an unfinished match and choose **Continue game** to pick up where you left off, or **New game** to change the setup. The saved match stays available until you click **Start game** and the new match starts. If Stockfish is due to move, it waits for you to continue. The save is stored in `%APPDATA%\Warbanner Chess\autosave.json`.

On Windows, Warbanner Chess automatically moves both files from `%APPDATA%\Godot\app_userdata\Warbanner Chess` on startup. If a file already exists in the new folder, Warbanner Chess keeps it and renames the old copy with a `.bak` extension.

If you played under an earlier project name, close the game and copy any missing `settings.json`, `autosave.json` and `campaign.json` files from the previous save folder into `%APPDATA%\Warbanner Chess`.

The menu shows approximate Elo targets. Easy is 800, Normal is 1200, Hard is 1600 and Expert is 2000. Hard and Expert use Stockfish's Elo limiter directly. Easy and Normal use its 1320 minimum and let it choose from more candidate moves at depth one. These estimates can differ from ratings on chess websites.

In a single **Computer** match, Stockfish prepares a hint in the background for each of your turns. It starts while the computer's move animates and searches for up to one second without the opponent's Elo limit. Click **Hint** beside the top-right chevron to reveal the suggestion. If the search is still running, the hint appears as soon as it finishes. You can dismiss and reopen it instantly until you move.

The squares light up in order from the piece to its destination. A gold pulse follows the path, pauses on the mint-green landing square, then repeats. Knights trace an L. You can still play any legal move, and your clock keeps running in timed games.

**Evaluate my moves** is off by default. Enable it in computer game setup or in the sidebar during play. After you move, your grade appears below the board and beside the move in the history. Your saved game keeps the setting and completed grades. Undo removes the grade with its move.

After a single **Local player** or **Computer** match, Stockfish automatically reviews both sides, even with **Evaluate my moves** off. Grades appear in the move history as the analysis runs. Click a move or press ← or → to see its grade below the board. Stockfish prioritizes the move you're viewing and keeps any grades you saw during play.

Stockfish compares each move with its best choice from the same position, without the opponent's Elo limit. Live reviews run during move animations with both clocks paused. A drop of less than one pawn is a **Good move** (✓), one to under two pawns is a **Mistake** (?), and two or more is a **Blunder** (??). These are estimates from short searches.

**Show opening** is off by default. Turn it on in single-game setup or in the sidebar during any game, including a campaign. The game checks the position you’re viewing against its offline opening list, regardless of move order. For example, **1. d4 d5** shows **Queen’s Pawn Game**, **2. c4** changes it to **Queen’s Gambit**, and **2...c6** changes it to **Slav Defense**.

If a position has no entry, the last recognized name stays on screen. After four turns without a name change, counting each player's move, it fades out over two seconds. A new opening or variation brings it back immediately. Queued premoves temporarily take its place.

The standalone game works offline. The first time Warbanner Chess needs Stockfish for an opponent, history hint or postgame review, it checks the bundled Stockfish 19 archive and unpacks the engine, authors and license into `%APPDATA%\Godot\app_userdata\Warbanner Chess\stockfish-19`. Stockfish runs as a separate process. Choose **New game** to change settings, or **Return to game** to keep the current match.

## Campaign

Choose **Campaign** on the new-game or saved-game screen. Pick any of the seven armies and a time control. Both choices stay fixed for the whole run. **Start campaign** begins game 1 as White in daylight. Each win unlocks the next game and swaps your color. After a draw or loss, retry the same opponent as the same color. Day and night alternate every two games.

Play 10 games in each area on **Easy**, then visit all seven again on **Medium** and **Hard**. Each army faces you 30 times. The Celts return in game 71 at 1100 Elo and game 141 at 1800 Elo.

| Opponent | Environment | Easy games | Medium games | Hard games |
| --- | --- | ---: | ---: | ---: |
| Celts | Forest | 1–10 | 71–80 | 141–150 |
| Egyptians | Desert | 11–20 | 81–90 | 151–160 |
| Vikings | Snowy tundra | 21–30 | 91–100 | 161–170 |
| Romans | Roman forum | 31–40 | 101–110 | 171–180 |
| English | Castle courtyard | 41–50 | 111–120 | 181–190 |
| Middle Eastern | Persian palace garden | 51–60 | 121–130 | 191–200 |
| Japanese | Japanese temple garden | 61–70 | 131–140 | 201–210 |

To skip ahead, select **Challenge** in any later section during setup or in the progress window. The button shows the opening Elo for that army and difficulty. For example, beating the Medium Vikings in game 91 marks games 1–91 complete and unlocks game 92. A loss or draw restores your previous game and clocks. You can challenge the same army again. If you exit during a challenge, **Continue challenge** resumes it.

The target starts at 400 Elo and rises by 100 points per section. The final section starts at 2400 and reaches 2500 in game 210. Ratings are estimates. Every campaign opponent takes mate in one when available. **Undo is disabled** throughout the campaign. Hints and move grades are unavailable during play, including when you browse earlier moves.

Below Stockfish's 1320 minimum, opponents choose from a wider pool of moves and avoid allowing mate in one whenever a defense exists. After you capture a piece, their chance of prioritizing a legal recapture rises from about 45% at 400 Elo to about 90% just below 1320 Elo. They can still choose to recapture during normal play. Below 800 Elo, opponents also mix in random moves.

Open **Campaign** in the sidebar to pause the clocks and see your progress. Green games are complete, gold marks the current game, and gray games are locked. Hover over a number to see your color, opponent, lighting and target Elo. This window also opens after each result.

Click an **underlined game number** to review a previous win, even after restarting Warbanner Chess. The board opens at the final position with the move history visible. Choose **Back to campaign** to return to the progress window. Your current game or challenge stays paused while you review. Skipped games and wins from older saves without move records have no replay.

After a campaign game or challenge, choose **Review game** to have Stockfish analyze both sides without the opponent's Elo limit. Click a move in the history or press ← or → to see its grade below the board. Stockfish prioritizes the selected move. To see what Stockfish would have played instead, step back one move with ← and press **H** or click **Hint**. You can return to **Campaign** and move on at any time.

Use **Main menu** to leave and **Campaign** to resume. Warbanner Chess saves your progress, position and clocks in `%APPDATA%\Warbanner Chess\campaign.json` separately from your single match. To start over, choose **New campaign** in the progress window and confirm with **Replace campaign**.

Saves from the 175-game campaign keep their completed game count. Recorded wins and games already in progress retain their original opponents. New games follow the schedule above.

## Piece sets

Open **Visuals** to the left of **Credits** on the new-game or saved-game screen, or to the left of **Volume** in the match sidebar. Choose a piece set for **White** and **Black** separately. You can mix the armies or use the same set for both. White wears ivory and gold, and Black wears dark blue. Press Esc or click **Back** to return to the same position, even while reviewing a move.

**English** is the default army. The towers are rooks, the horsemen are knights and the mitred figures carrying tall cross-topped battle staves are bishops. The white-bearded king wears an arched gold crown and carries a short scepter. Look for the crowned eagle on his velvet mantle when viewing him from behind. The queen has long, loose golden hair, a jeweled crown and a two-handed sword across her back.

In **Middle Eastern**, pawns carry spears and round shields. The knights ride plumed horses, the bishops wear ivory turbans and carry crescent staves, and the rooks are wheeled catapults. The king wears a feathered turban and a long embroidered mantle. The queen wears a pointed gold diadem and draws a curved saber from her back.

In **Japanese**, look for the three gold discs on the clan banners. Pawns carry cross-bladed spears and wear conical helmets. Mounted samurai serve as knights, hooded archers as bishops and three-tiered castle keeps as rooks. The archers carry an asymmetrical longbow called a yumi, with a longer limb above the grip. The king carries a command fan and wears a crescent-crested helmet. The queen wears gold hairpins and draws a katana.

In **Vikings**, pawns carry axes and painted round shields. Mounted guards are knights and bareheaded archers with braided hair and longbows are bishops. The rook is a wolf-headed battering ram suspended from an open oak frame on wheels. Round shields line its sides and a raven pennon flies from the rear crossbeam. The queen wears a winged helmet and carries a double-edged battle axe in both hands. The king carries a war hammer and wears a gold crown over white braids.

In **Romans**, legionaries wear crested helmets, short tunics, segmented chest armor and strapped sandals. They carry curved rectangular shields and short swords. The knights are cavalrymen with broad helmet crests, the bishops wear lion pelts and carry golden eagle standards, and the rooks are wheeled ballistas. The emperor wears a gold laurel wreath and holds an eagle scepter. The empress draws a long, straight sword called a spatha.

In **Egyptians**, the pawns wear pleated linen kilts and carry curved khopesh swords and round-topped scarab shields. Knights ride single-humped camels with fringed saddlecloths and fire a bow past the camel’s neck. The priest carries a winged ankh. The rook is a wheeled temple gate with a falcon-headed battering ram. The pharaoh wears a striped nemes and holds a crook. The queen wears a horned sun disk above a beaded wig and draws a khopesh from her back.

In **Celts**, checked wool, gold torcs and green enamel spirals tie the army together. Pawns carry leaf-shaped swords and oval shields. The riders wear boar-crested helmets. Archers wearing oak wreaths and carrying longbows serve as bishops. The rook is a wheeled hillfort with a thatched roof and a boar-headed ram. The high king carries a matching boar scepter, and the warrior queen draws a long leaf-shaped sword from her back.

## Controls

| Action | Input |
| --- | --- |
| Read credits and licenses | Click **Credits** beside **Volume** on the new-game or saved-game screen. Scroll to read each document. Press Esc or click **Back** to return. |
| Show or hide move history, captures and game controls | Click the chevron at the top right of the board. Each match starts with the panel hidden. |
| Change the environment | Open **Visuals** and click a preview to choose **Forest** (default), **Desert**, **Snowy tundra**, **Roman forum**, **Castle courtyard**, **Japanese temple garden** or **Persian palace garden**. All seven work with day and night lighting. |
| Change the lighting | Open **Visuals** and choose **Day** (default) or **Night**. At night, three torches on each side cast soft, flickering shadows across the moonlit board. |
| Show or hide board coordinates | In **Visuals**, toggle **Show coordinates** to display or hide the file letters (A–H) and rank numbers (1–8). This is on by default. |
| Adjust music and sound effects separately | Choose **Volume** at the bottom of the main menu or match sidebar. Drag a slider or use the mouse wheel over it. Both levels are saved automatically. |
| Mute or restore both channels | Click the speaker beside **Volume**. Muting keeps both slider settings. |
| Show or dismiss a Stockfish hint | Press **H** or click **Hint** on your turn against the computer or while reviewing a position. In campaigns, hints are available only in postgame review. |
| Select and move | Click a piece and then a highlighted square, or drag between them |
| Queue up to five premoves | Click or drag while a piece is moving or Stockfish is thinking |
| Clear all premoves | Press Esc or click **Clear** above the board |
| Cancel selection or dismiss dialog | Esc |
| Resign a game | Open the sidebar, click **Resign** and confirm. In local play the side to move resigns. Against Stockfish you resign your own side, even while the computer is thinking. |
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
| Undo your last move and the computer's reply, or one half-move locally | Ctrl+Z outside the campaign |
| Show controls | F1 |
| Toggle debug mode (FPS counter) | F2 |

Blue squares mark your **premoves**. The bar above the board shows their order. To move the same piece again, select the square where it will land. Against Stockfish, you queue only your own moves. In local play, the queue alternates sides. If a premove becomes illegal, the game drops it and all later premoves.

Review shows the position immediately after the selected move. From the first move, press ← to see the starting position. The board is read-only during review. Clocks keep running and Stockfish can still reply.

Click **Hint** beside **Latest** to see Stockfish’s best move for the side to move in the displayed position. This works for either color in computer and local games and in finished campaign games. Selecting another position clears the suggestion.

The view stays in place between moves unless you flip it. Moves use standard algebraic notation. Captures play out before the turn changes. Castling, en passant, check, checkmate, stalemate, common insufficient-material positions and all four promotions are supported. This version ends the game automatically on the third repetition or after 100 half-moves without a capture or pawn move.

After checkmate, the defeated king and all his remaining troops kneel and bow. Horses and camels fold their forelegs as the riders bow. Rooks stay upright. Stepping back through the moves restores the standing poses, and **Latest** shows the kneeling army again.

## Credits and licenses

Copyright © 2026 Warbanner Chess contributors. Warbanner Chess is provided without warranty.

| Material | License |
| --- | --- |
| Warbanner Chess code, including GDScript, shaders, Python tools, tests and project files | [GNU General Public License, version 3 or any later version](LICENSE) (`GPL-3.0-or-later`) |
| Original artwork, Blender scenes, models, animations, textures, previews, music and sound effects in `art/` and `assets/` | [Creative Commons Attribution-ShareAlike 4.0 International](LICENSE-ASSETS) (`CC-BY-SA-4.0`) |

You may use, modify and redistribute the code under the GPL. When distributing modified versions, keep the code under the GPL and provide the corresponding source. To reuse original assets, credit the Warbanner Chess contributors, link to [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), identify any changes and share adaptations under the same or a compatible license.

Stockfish, Godot, the Lichess opening data and Kenney's original sound samples retain their own terms. See [Third-party notices](THIRD_PARTY_NOTICES.md) for credits and source links. The **Credits & licenses** screen includes the license texts and Godot library notices offline. Select **Stockfish 19** and **Show source ZIP** to access the bundled engine, source, build scripts and authors.

### Publishing a download

Alongside **Warbanner Chess.exe**, offer the complete corresponding Warbanner Chess source for that exact release at no extra charge. Include the project files, editable assets, tools, export settings, these instructions and all license notices. Provide the matching [Stockfish 19 archive](https://github.com/official-stockfish/Stockfish/releases/download/sf_19/stockfish-windows-x86-64-universal.zip) there too, or provide a clear link and keep the source available. A Git source archive alone omits the Stockfish submodule and the ignored ZIP.

## Running from source and exporting

Open **Play Warbanner Chess.cmd** on Windows, or open **project.godot** with Godot 4.8 and press F5. The first run imports the art. Local play requires only Godot.

Both Windows launchers use the `GODOT` environment variable if set. Otherwise they look for `godot.exe` and then `godot4.exe` on `PATH`. For double-click use with a versioned executable, set `GODOT` to its full path in your Windows user environment variables.

### Build the Windows executable

Install Godot 4.8 and its matching Windows export templates. Double-click **Build Warbanner Chess.cmd** or run this command in PowerShell from the project folder.

```powershell
& '.\Build Warbanner Chess.cmd'
```

The script imports the assets and runs Godot's **Windows Desktop** release preset to produce a single **`dist\Warbanner Chess.exe`** for Windows x64. Use `-Godot` to override both `GODOT` and `PATH` for one build.

```powershell
& '.\Build Warbanner Chess.cmd' -Godot 'path\to\godot.exe'
```

The first build downloads the [official Stockfish 19 Windows x64 archive](https://github.com/official-stockfish/Stockfish/releases/download/sf_19/stockfish-windows-x86-64-universal.zip) if `bundle/stockfish-19.zip` is missing. Every build checks its SHA-256 before embedding it. For an offline build, put the intact ZIP at that path beforehand. Git ignores both the archive and the executable.

To inspect or build the [Stockfish source](https://github.com/official-stockfish/Stockfish/tree/sf_19), run `git submodule update --init third_party/stockfish`.

For development, set `STOCKFISH_PATH` to an absolute path to a Stockfish executable or use the [upstream build instructions](https://github.com/official-stockfish/Stockfish/wiki/Compiling-from-source) and leave the binary in `third_party/stockfish/src` as `stockfish` or `stockfish.exe`. The environment variable takes priority.

## Art and source

*The Silent Court* plays during setup and on the saved-game screen. During play, Warbanner Chess shuffles three five-minute pieces, *The Long Watch*, *Lanterns on the Water* and *Stone and Sky*. Each plays once per shuffle, with an eight-second crossfade and no consecutive repeats. The music softens while the result banner is visible.

Run `python art/music.py` to render all four pieces with NumPy and FFmpeg. To render just the two newer tracks, run `python art/music.py ffmpeg lanterns stone_and_sky`. Replace `ffmpeg` with the path to the executable if needed. The script also writes MP3 listening copies if the `.preview` folder exists.

Each piece has three variations on its footsteps, hoofbeats or rolling wheels. The pace follows its stride or wheel rotation. On captures the sound starts with the wind-up, so the blade, arrow, staff, ram or scepter lands on the animation's contact frame.

The game includes the finished stereo clips in `assets`. To remix the movements and attacks, put Kenney’s CC0 [Impact Sounds](https://kenney.nl/assets/impact-sounds) and [RPG Audio](https://kenney.nl/assets/rpg-audio) archives in `.preview` as `kenney_impact-sounds.zip` and `kenney_rpg-audio.zip`, then run `python art/foley.py .preview`. Run `python art/endings.py` for the check drum, victory fanfare, defeat toll and draw chime. Both scripts use NumPy and accept a path to FFmpeg. To render just the drum, run `python art/endings.py ffmpeg check`.

All seven armies and the field have editable Blender 5.0 scenes in `art`. The Blender scripts in that folder generate the geometry, joint pivots, NLA animation tracks, UVs and texture maps. To preview an action in Blender, unmute the matching NLA tracks on the moving parts. Opening a scene initially shows the rest pose. Keep `assets` beside `art` for the linked textures.

Godot uses the GLBs and shared maps in `assets`. The light and dark uniforms use the same geometry and UVs. The finish map stores roughness in green and metallic in blue. The ground shader draws legal moves and check indicators on the field. The saved .blend scenes and all generated game assets are included.

To regenerate from the scripts, run the following from the project folder in PowerShell. The art and verification commands assume `GODOT` points to the Godot executable. This overwrites the generated scenes, GLBs and textures, including any manual edits to them.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.0\blender.exe' -b --factory-startup --python-exit-code 1 --python art/create.py
& $env:GODOT --headless --path . --import
```

Append `-- knight` to the Blender command to regenerate a single piece. Other targets are `paint`, `board`, `pawn`, `soldier_maps`, `bishop`, `rook`, `queen` and `king`.

Use `-- eastern` for the entire Middle Eastern set or prefix one role with `eastern_`, such as `-- eastern_rook`. These models reuse the shared texture maps. The spearman thrusts on frame 17. The catapult releases its stone on frame 15, hits on frame 21 and reloads as the throwing arm returns. Run `tests/eastern_view.gd` in place of `tests/view.gd` for the lineup, close-ups in both colors and contact poses.

Use `-- japanese` to generate all six Japanese pieces or `-- japanese_knight` to generate just the mounted samurai. The pawn uses the spearman’s thrust and the castle rolls and strikes on the siege tower’s timing. Run `tests/eastern_view.gd` with `-- --japanese` for Japanese inspection shots.

Use `-- vikings` for the whole Viking army, `-- vikings_rook` for the wolf-headed ram or `-- vikings_queen` for the queen alone. The pawn’s axe lands on frame 17, the ram strikes on frame 21 and the queen’s two-handed cut lands on frame 38. Run `tests/eastern_view.gd` with `-- --vikings` to inspect both colors and a game against the Japanese army. Use `tests/queen_view.gd` with the same flag for close-ups of the axe swing.

Use `-- romans` for the whole Roman army or `-- romans_rook` for the ballista alone. The legionary strikes on frame 17. The ballista releases its bolt on frame 15, hits on frame 21 and reloads by frame 48. Run `tests/eastern_view.gd` with `-- --romans` to inspect both colors, the contact poses and a game against the Vikings.

Use `-- egyptians` for the full Egyptian set, `-- egyptians_rook` for the falcon ram or `-- egyptians_knight` for the camel rider. The khopesh strikes on frame 17 and the ram on frame 21. The camel advances both legs on the same side together and covers 1.28 model units per cycle. The mounted archer releases on frame 17 and the arrow hits on frame 24. Run `tests/eastern_view.gd` with `-- --egyptians` for both colors, a comparison with the English knight, the contact poses and a game against the Romans in the desert.

Use `-- celts` for the Celtic army or `-- celts_rook` for the hillfort alone. The pawn’s sword strikes on frame 17 and the boar ram on frame 21. Run `tests/eastern_view.gd` with `-- --celts` for both colors, the contact poses and a game against the Romans in the forest.

The `-- board` target rebuilds the [battlefield](art/battlefield-preview.mp4). The square centers sit close to ground level, with the strongest relief in the wheel tracks outside the grid. `art/terrain.py` generates the 4K color and normal maps, fine grain and surface map. The surface channels store grass coverage, roughness and path coverage in red, green and blue respectively. The Blender scripts for the meadow, stockades, woodland and two camps all sample the same elevation function. In Godot, the foreground trees and tents are cut away at shallow angles to keep the board visible. Run `tests/field_view.gd` in place of `tests/view.gd` for camera and terrain inspection shots.

Use `-- landscapes` to regenerate the desert, tundra, Roman forum, castle courtyard, Japanese temple garden and Persian palace garden, plus the shared sand ripple and ice fracture map. The temple garden has a wooden playing surface. The forum, courtyard and palace garden use level stone paving. The other landscapes follow the original field's elevation.

After importing the assets, run `& $env:GODOT --path . --fixed-fps 30 --script art/landscape_previews.gd` to refresh all **Visuals** thumbnails. To update a single preview, append `-- garden` for the palace garden, `-- coast` for the Roman forum or `-- volcanic` for the Japanese temple garden. These keys preserve compatibility with saved games. Import the new images before playing.

Run `& $env:GODOT --path . --resolution 1440x900 --script tests/field_view.gd -- --environments` to capture the selector, day and night views, move highlights and low camera angles for all seven environments in `.preview`.

The pawn, knight and bishop share the same armor, mail, cloth and leather maps. Use `-- soldier_maps pawn knight bishop` to regenerate the textures for both colors and all three models. The harness is in `art/soldier.py`, with separate files for the helmet, weapons, texture generation and motion. The five animations are baked at 30 fps. Godot scales the pawn to 94% of the model size, giving him a 0.752-square stride and proportionally shorter sword reach. If you change the stride or the strike timing, update the matching movement in `game/stage.gd`. Run `tests/pawn_view.gd` in place of `tests/view.gd` below for close-up inspection shots.

The mounted knight uses a dapple gray for White and a dark bay for Black. The horse and reins deform on the Equine armature. The rider, tack and plate armor have matching NLA tracks. The scripts in `art/knight*.py` and `art/horse_*.py` generate them. A 24-frame trot covers 1.28 model units, scaled in Godot to fit the board. The sword hits on frame 24 of the 48-frame attack. Run `tests/knight_view.gd` for inspection shots, or [watch the preview](art/knight-preview.mp4).

The English bishop wears a gold-trimmed cloth mitre over short brown hair. His split robe and embroidered stole leave the backplate exposed. The Blender target `-- bishop` generates the model, its five animations, the portrait texture and the brocade maps. The Drapery armature controls the hem, shoulder bands and prayer beads. Each 30-frame walk covers 0.8 squares. Both gauntlets hold a single oak battle staff throughout the walk, idle and attack. The bishop steps into a diagonal swing, landing the steel-edged cross on frame 18 of the 42-frame attack. He drops the staff as he falls. Run `tests/bishop_view.gd` for close-ups, or [watch the preview](art/bishop-preview.mp4).

Use `-- vikings_bishop celts_bishop japanese_bishop` to regenerate all three foot archers and their idle, walk, attack, fall and kneel animations. On a capture, the archer shoots from the starting square, draws another arrow from the quiver and walks to the captured piece’s square. Godot adjusts the flight to the length of the diagonal. In the 68-frame attack the bowstring snaps forward on frame 25 and the arrow hits on frame 34. The `longbow` cue in `art/foley.py` synchronizes the creaking bow, string snap, whistle and impact with the shot.

The rook is a timber siege tower. The Blender target `-- rook` generates the four siege maps, carriage, tower, pennon and chain-suspended battering ram. The 30-frame roll turns each wheel once. Godot matches the roll to the distance traveled and adjusts the wheel angles through turns. The ram strikes on frame 21 of the 48-frame attack. Run `tests/rook_view.gd` for close-ups, or [watch the tower roll, strike and collapse](art/rook-preview.mp4).

The queen wears a fluted cuirass over a split riding coat. The Blender target `-- queen` regenerates her portrait, crown, harness, sword, five animations and the regalia maps. The Tresses armature lets her loose hair swing across the backplate. A slot in the side of the scabbard lets her lift the blade clear of the closed tip and turn it past her shoulder. The two gauntlets follow the grip through an overhead cut that lands on frame 38. The sword returns to the scabbard before the 84-frame attack ends. Run `tests/queen_view.gd` for close-ups, or [watch the draw and attack](art/queen-preview.mp4).

The king wears a belted damask gown, a chain of office and an ermine collar. The Blender target `-- king` rebuilds his portrait, crown, scepter, court dress and the four sovereign maps. The CourtDress armature lets the gown move with each knee while the velvet mantle trails behind. The orb of the scepter reaches the opponent on frame 22 of the 48-frame capture. The fall is included in the model and the preview. In a match, the king kneels on the board after checkmate. Run `tests/king_view.gd` for inspection shots or [watch the preview](art/king-preview.mp4).

## Verification

To compare Day and Night on the same opening position, run `& $env:GODOT --path . --fullscreen --disable-vsync --script tests/performance.gd`. It reports average FPS, 95th-percentile frame time and median GPU and CPU rendering times. Add `--gpu-profile` for a breakdown by pass.

The 3D scene renders at native resolution up to 2.3 million pixels (1920 × 1200). On larger displays, FSR 2 reconstructs the full image. The menus, labels and controls always render at the window resolution.

```powershell
$godot = $env:GODOT
& $godot --headless --path . --script tests/rules.gd
$armies = "knights", "eastern", "japanese", "vikings", "romans", "egyptians", "celts"
foreach ($white in $armies) {
    foreach ($black in $armies) {
        & $godot --headless --path . --script tests/play.gd -- "--$white" "--black=$black"
    }
}
& $godot --headless --path . --script tests/premoves.gd
& $godot --headless --path . --script tests/autosave.gd
& $godot --headless --path . --script tests/time_control.gd
& $godot --headless --path . --script tests/computer.gd
& $godot --headless --path . --script tests/campaign_data.gd
& $godot --headless --path . --script tests/campaign.gd
& $godot --path . --resolution 1440x900 --script tests/view.gd
```

The rules and gameplay tests cover the army combinations, animation clips, picking, set changes and complete turns. The premove test checks the five-move limit, automatic play, conditional captures and cancellation. The autosave test checks settings across restarts, reopening, special moves, undo and damaged saves. The time control test checks every preset, increments, pauses, restoring clocks and late moves. The computer test uses a real Stockfish executable to check both colors, hints, timed replies, resuming, undo and switching to local play. The campaign tests cover all 210 games, every challenge target, tier changes, older saves, reviews and the final victory. The tests use separate save files. The last command opens a temporary game window and writes screenshots into `.preview`.

