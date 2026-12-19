# Gameplay

Choose **[Campaign](campaign.md)** to take on 210 Stockfish opponents. For a single match, choose **Computer** or **Local player** and click **Start game**. Against Stockfish, choose White or Black and a difficulty from Easy to Expert. Your army starts at the bottom. If you pick Black, Stockfish makes the first move.

Choose **New game** to change settings, or **Return to game** to keep the current match.

## Time controls

**Time control** defaults to **Unlimited**. Choose 1, 3, 5, 10 or 30 minutes per player for a fixed clock. The other presets add time after each move. For example, **3+2** gives each player three minutes to start and two extra seconds per move. Other options are **1+1**, **2+1**, **5+3**, **10+5** and **15+10**.

White's clock starts when play begins. Both clocks stay visible with the sidebar closed. They pause during move animations, in setup, **Controls** and **Visuals**, while you confirm a resignation, and while a saved game is closed. Choosing a promotion uses your time. Undo restores both clocks to the start of the turn. Running out of time loses the game unless the opponent lacks mating material, in which case the game is drawn.

## Settings and saved games

Warbanner Chess remembers your opponent type, color, difficulty, time control, move evaluation, opening display, each side's piece set, environment, lighting and sound in `%APPDATA%\Warbanner Chess\settings.json`. Choices are saved as you change them, even before the first move. Backing out of **New game** restores your previous setup and keeps any appearance or sound changes. **Continue game** restores the saved match and clocks with your current appearance settings.

Warbanner Chess saves after every move and undo. Reopen an unfinished match and choose **Continue game** to pick up where you left off, or **New game** to change the setup. The saved match stays available until you click **Start game** and the new match starts. If Stockfish is due to move, it waits for you to continue. The save is stored in `%APPDATA%\Warbanner Chess\autosave.json`.

On Windows, Warbanner Chess automatically moves both files from `%APPDATA%\Godot\app_userdata\Warbanner Chess` on startup. If a file already exists in the new folder, Warbanner Chess keeps it and renames the old copy with a `.bak` extension.

If you played under an earlier project name, close the game and copy any missing `settings.json`, `autosave.json` and `campaign.json` files from the previous save folder into `%APPDATA%\Warbanner Chess`.

## Computer difficulty

The menu shows approximate Elo targets. Easy is 800, Normal is 1200, Hard is 1600 and Expert is 2000. Hard and Expert use Stockfish's Elo limiter directly. Easy and Normal use its 1320 minimum and let it choose from more candidate moves at depth one. These estimates can differ from ratings on chess websites.

## Hints

In a single **Computer** match, Stockfish prepares a hint in the background for each of your turns. It starts while the computer's move animates and searches for up to one second without the opponent's Elo limit. Click **Hint** beside the top-right chevron to reveal the suggestion. If the search is still running, the hint appears as soon as it finishes. You can dismiss and reopen it instantly until you move.

The squares light up in order from the piece to its destination. A gold pulse follows the path, pauses on the mint-green landing square, then repeats. Knights trace an L. You can still play any legal move, and your clock keeps running in timed games.

## Move evaluation and review

**Evaluate my moves** is off by default. Enable it in computer game setup or in the sidebar during play. After you move, your grade appears below the board and beside the move in the history. Your saved game keeps the setting and completed grades. Undo removes the grade with its move.

After a single **Local player** or **Computer** match, Stockfish automatically reviews both sides, even with **Evaluate my moves** off. Grades appear in the move history as the analysis runs. Click a move or press ← or → to see its grade below the board. Stockfish prioritizes the move you're viewing and keeps any grades you saw during play.

Stockfish compares each move with its best choice from the same position, without the opponent's Elo limit. Live reviews run during move animations with both clocks paused. A drop of less than one pawn is a **Good move** (✓), one to under two pawns is a **Mistake** (?), and two or more is a **Blunder** (??). These are estimates from short searches.

## Opening names

**Show opening** is on by default. You can turn it off in single-game setup or in the sidebar during any game, including a campaign. The game checks the position you’re viewing against its offline opening list, regardless of move order. For example, **1. d4 d5** shows **Queen’s Pawn Game**, **2. c4** changes it to **Queen’s Gambit**, and **2...c6** changes it to **Slav Defense**.

If a position has no entry, the last recognized name stays on screen. After four turns without a name change, counting each player's move, it fades out over two seconds. A new opening or variation brings it back immediately. Queued premoves temporarily take its place.

## Offline play

The standalone game works offline. The first time Warbanner Chess needs Stockfish for an opponent, history hint or postgame review, it checks the bundled Stockfish 19 archive and unpacks the engine, authors and license into `%APPDATA%\Godot\app_userdata\Warbanner Chess\stockfish-19`. Stockfish runs as a separate process.

[Back to Warbanner Chess](../README.md)
