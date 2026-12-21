# Gameplay

Choose **[Campaign](campaign.md)** to take on 210 Stockfish opponents. For a single match, choose **Computer** or **Local player** (two people sharing one computer) and click **Start game**. Against Stockfish, choose White or Black and a difficulty from Easy to Expert. Your army starts at the bottom. If you pick Black, Stockfish makes the first move.

Choose **New game** to change settings, or **Return to game** to keep the current match.

## Local network

On two computers connected to the same trusted network, open **New game** and choose **LAN**.

1. On one computer, choose **Host**, pick your color and time control, then click **Host game**. Share the IPv4 address shown on the waiting screen. If several appear, use the one for your shared Wi-Fi or Ethernet network.
2. On the other computer, choose **Join**, enter that address and click **Join game** or press Enter. The match starts automatically with each player's army at the bottom.

The host accepts one opponent on TCP port 42851. If you can't connect, check that the host is still waiting and that both computers can communicate on your private network. You don't need an internet connection or a separate server.

The host keeps time. Both clocks pause until both move animations finish. Opening menus or confirming a resignation keeps the clock running. You can queue your own premoves and review the move history. Undo, Stockfish assistance and **Play from here** are unavailable.

To end a match early, open the sidebar and **Resign**. After the match or a disconnect, choose **Leave game** to return to setup. LAN matches can't be resumed. Your previous single game and campaign stay intact.

## Puzzles

Choose **Puzzles** on the new-game or saved-game screen. Pick a difficulty and a theme, then click **Play puzzle**. Each fixed difficulty has 1,000 positions for White and 1,000 for Black. **Play daily** selects the same puzzle all day regardless of your filters. It changes at local midnight. All 10,000 [Lichess puzzles](../THIRD_PARTY_NOTICES.md#chess-puzzles) work offline without Stockfish.

Choose **Adaptive** to practice near your current puzzle rating. At 1200, for example, the game looks for puzzles rated 1100–1300. It updates the target before each new puzzle, including when **Auto-advance** is on. If none in that range remain, it picks the closest remaining puzzle in your chosen theme.

| Difficulty | Lichess puzzle rating |
| --- | --- |
| Beginner | Below 1000 |
| Easy | 1000–1399 |
| Medium | 1400–1799 |
| Hard | 1800–2199 |
| Expert | 2200 and above |
| Adaptive | Within 100 points of your rating when available |

Your side starts at the bottom. The highlighted squares show the opponent’s last move. Find the best reply and keep playing your side until the solution bar is full. Your opponent replies automatically. Any immediate checkmate counts, even if the recorded solution uses a different move. Some puzzles end with a material or positional advantage.

Your local puzzle rating starts at 1200. Solving a new puzzle on the first try raises your rating and extends your streak. A wrong move or **Hint** ends the streak and lowers your rating. You can keep trying from the same position or use **Retry** to start the line over. Each puzzle affects your rating only once. A later success still counts toward your solved total. Skipping an untouched puzzle has no penalty.

**Next puzzle** uses your current filters and gives priority to unseen positions. Turn on **Auto-advance** in the puzzle menu or sidebar to load the next puzzle 1.5 seconds after you solve one. The toggle starts off and remembers your choice. Turn it off during the countdown to keep studying the board.

Choose **Back to puzzles** to change filters, then **Back** to return to the previous menu. Puzzle progress is saved separately in `%APPDATA%\Warbanner Chess\puzzles.json`. Your match and campaign stay intact.

### My mistakes

In **Puzzles**, click **View list** under **My mistakes**. The list stays in the order you collected the positions. Select a row to start just before that move, or choose **Play random** if you have more than one puzzle. These puzzles require Stockfish and leave your puzzle rating and streak unchanged.

**Next puzzle**, **Skip puzzle** and **Auto-advance** show each remaining position once in random order, then reshuffle the puzzles. **Retry** and **Replay** repeat the current position.

When Stockfish grades a move **Mistake** or **Blunder**, the game automatically adds the position only if Stockfish rates its best move **at least 1.5 pawns above the second-best move**. This applies to live, background and postgame analysis. There’s no limit per game. Repeated positions share one entry.

In **Computer** and **Campaign** games, only your moves count. In **Local player**, both sides count. LAN games, reviews of archived wins and moves carried over by **Play from here** are excluded.

Solve a position **three times without hints** to remove it from the list. Each **Good**, **Best** or **Brilliant** move counts as one solve. You can correct a wrong move without losing progress. Using **Hint** or pressing H makes that attempt practice only.

A fresh mistake in the same position can add it back. Practice in **Learn from your mistakes** after a game doesn’t count toward the three solves. Your list and progress are saved in `%APPDATA%\Warbanner Chess\personal_puzzles.json`.

## Time controls

**Time control** defaults to **Unlimited**. Choose 1, 3, 5, 10 or 30 minutes per player for a fixed clock. The other presets add time after each move. For example, **3+2** gives each player three minutes to start and two extra seconds per move. Other options are **1+1**, **2+1**, **5+3**, **10+5** and **15+10**.

The clock starts for the side to move when play begins. Both clocks stay visible with the sidebar closed. They pause during move animations. Outside LAN play, they also pause in setup, **Controls** and **Visuals**, while you confirm a resignation, and while a saved game is closed. Choosing a promotion uses your time. Undo restores both clocks to the start of the turn. Running out of time loses the game unless the opponent lacks mating material, in which case the game is drawn.

## Settings and saved games

Warbanner Chess remembers your opponent type, color, difficulty, computer opening, time control, move evaluation, named position display, each side's piece set, environment, lighting and sound in `%APPDATA%\Warbanner Chess\settings.json`. Choices are saved as you change them, even before the first move. Backing out of **New game** restores your previous setup and keeps any appearance or sound changes. **Continue game** restores the saved match and clocks with your current appearance settings.

Warbanner Chess saves **Computer** and **Local player** games after every move and undo. Reopen an unfinished match and choose **Continue game** to pick up where you left off, or **New game** to change the setup. The saved match stays available until you click **Start game** and the new match starts. If Stockfish is due to move, it waits for you to continue. The save is stored in `%APPDATA%\Warbanner Chess\autosave.json`.

On Windows, Warbanner Chess automatically moves both files from `%APPDATA%\Godot\app_userdata\Warbanner Chess` on startup. If a file already exists in the new folder, Warbanner Chess keeps it and renames the old copy with a `.bak` extension.

If you played under an earlier project name, close the game and copy any missing `settings.json`, `autosave.json` and `campaign.json` files from the previous save folder into `%APPDATA%\Warbanner Chess`.

## Computer difficulty

The menu shows approximate Elo targets. Easy is 800, Normal is 1200, Hard is 1600 and Expert is 2000. These estimates can differ from ratings on chess websites.

Hard and Expert use Stockfish's Elo limiter directly. Easy and Normal use its 1320 minimum and a wider choice of moves at depth one. If the chosen move would immediately lose at least four pawns' worth of material after exchanges, Stockfish takes a second look five half-moves ahead without the difficulty limit.

## Computer opening

In a new **Computer** game, choose your color, then open **Computer opening** to see openings for the other side. Each preview shows the main line for both colors. For example, play White, choose **Sicilian Defense** and start with **1. e4**. Black replies **1...c5**.

To practice defending against Scholar’s Mate, play Black and choose **Wayward Queen Attack**. After **1. e4 e5 2. Qh5 Nc6 3. Bc4**, White threatens mate on f7. Try **3...g6 4. Qf3 Nf6**. Playing **3...Nf6** too soon allows **4. Qxf7#**.

You choose every move for your side. The computer follows the opening for its first five moves, including some common variations. After its fifth move, or sooner if you leave the supported lines, Stockfish plays at your chosen difficulty. The default **No preference** lets Stockfish choose from the start. **Show named positions** only controls the name displayed on the board.

## Hints

In a single **Computer** match, Stockfish prepares a hint in the background for each of your turns. It starts while the computer's move animates and searches for up to one second without the opponent's Elo limit. Click **Hint** beside the top-right chevron to reveal the suggestion. If the search is still running, the hint appears as soon as it finishes. You can dismiss and reopen it instantly until you move.

The squares light up in order from the piece to its destination. A gold pulse follows the path, pauses on the mint-green landing square, then repeats. Knights trace an L. You can still play any legal move, and your clock keeps running in timed games.

## Show threats

Press **T** or toggle **Show threats** in the sidebar. It starts off and remembers your choice. During play, only **Computer** games allow it, even when browsing the move history. After the game, it works in every review, including **Local player**, LAN, **Campaign** and archived campaign wins. You can also use it in **Learn from your mistakes**. It stays off in puzzles, including **My mistakes**.

The markings follow your side even if you flip the board. In **Local player** review, they follow the side to move in the displayed position.

- **Red shading** marks squares your opponent controls. A **red ring** marks one of your pieces under attack. It pulses if the opponent’s last move created a new attack.
- **Gold diamonds** mark your undefended pieces, except the king.
- **Violet brackets** mark pieces pinned to your king.

Hover over any square or select one of your pieces to see animated lines from the pieces that control the square. Red lines come from opposing pieces and green lines from yours. Pinned pieces still control squares even when they can’t legally capture there.

## Move evaluation and review

In **Local player** and **Computer** games, Stockfish automatically grades completed moves in the background while you think. The computer’s replies and hints take priority. By default, grades stay hidden until the game ends.

To see your own grades during a **Computer** game, turn on **Evaluate my moves** in setup or the sidebar. Both clocks pause while Stockfish grades your move during the animation. Your grades appear below the board and beside your moves in the history. Your saved game keeps the setting and your live grades. Undo removes the grade with its move.

When the game ends, the sidebar opens with the grades earned so far. Stockfish finishes grading the remaining moves, giving priority to the move you’re viewing.

Stockfish also grades moves in the background during campaign games. Grades and position evaluations stay hidden until you choose **Review game** after the match. You can also open a saved win from the campaign progress window.

The breakdown shows how many moves earned each grade for White, Black and both sides combined. The counts update as analysis runs and cover the whole game while you browse. Click a move or press ← or → to see its grade below the board.

The evaluation bar on the left follows the position you’re reviewing, including the starting position. A positive score favors White and a negative score favors Black. Scores are in pawns. **+M** or **−M** means White or Black has a forced mate. The bar flips with the board. Use **Show eval bar** in the review sidebar to hide it. It starts on and remembers your choice.

To try a variation, move a piece for the side to play. You control both sides. The game uses the same grading rules for trial moves and recorded moves. Each grade appears below the board even when the evaluation bar is hidden. If the bar is visible, it updates after each move.

Click **Continue review** above the board to discard the variation and return to the position you selected. Trial moves leave the recorded game, grade totals and **My mistakes** list unchanged.

**Forced (□)** marks the only legal move available to the player. It applies even when the king is out of check.

Both sides earn the **Book** grade and a gold book icon for moves that follow a line in **Computer opening**, excluding the Wayward Queen Attack. For example, **1. e4 e5** earns two books. **2. Qh5** leaves the book. This works even with **No preference** selected or **Show named positions** off.

For other moves, Stockfish compares what you played with its first choice from the same position. Background and postgame analysis use the same full-strength searches of 300 ms each. Stockfish can reuse a completed hint search if it had at least 300 ms at full strength. Each move gets one grade.

- **Brilliant (!!)** rewards a sound sacrifice. The move newly offers a knight, bishop, rook or queen for a net loss of at least two pawns after captures and recaptures on that square. The opponent can decline. The move must be within 0.2 pawns of the best evaluation and leave the player no worse than half a pawn behind. Another move winning by at least three pawns rules out Brilliant.
- **Best (★)** marks Stockfish’s first choice when it doesn’t qualify as Brilliant.
- A move earns **Good (✓)** if it loses less than one pawn of evaluation. A **Mistake (?)** loses one to under two pawns. A **Blunder (??)** loses two or more.

These grades are estimates from short searches.

### Learn from your mistakes

Once Stockfish finishes grading the game, click **Learn from your mistakes** in the review sidebar. You can retry up to three moves graded **Mistake** or **Blunder** that cost you the most in Stockfish’s evaluation. The 1.5-pawn gap required for **My mistakes** doesn’t apply here.

In **Computer** and **Campaign** games, including saved campaign wins, you retry your own moves. In **Local player**, the game picks up to three moves across both sides. LAN games and moves carried over by **Play from here** are excluded.

Each position starts just before the mistake. When Stockfish provides a reply, the sidebar shows how the opponent could answer your move. Find a **Good**, **Best** or **Brilliant** move to solve it. Any move that loses less than one pawn of evaluation counts.

If you miss, try again from the same position. Click **Hint** or press H for a suggestion. You can skip a position or choose **Back to review** at any time. Practice leaves the game, clocks and saves unchanged.

### Play from a reviewed position

Select a move or press ← to step back, then click **Play from here** in the sidebar. The side to move is selected for you. Choose the other color if you want Stockfish to move first. Set the difficulty and time control, then click **Start game** or **Back to review**.

Starting replaces any saved single game. The new match keeps the moves up to the selected position and starts with fresh clocks. **Undo** stops at your first turn. You can also play from a finished campaign game or archived win without changing campaign progress.

## Named positions

**Show named positions** is on by default. You can switch it off in single-game setup or in the sidebar during a game or puzzle.

The game checks the position you’re viewing against its offline opening list, regardless of move order. For example, **1. d4 d5** shows **Queen’s Pawn Game**, **2. c4** changes it to **Queen’s Gambit**, and **2...c6** changes it to **Slav Defense**.

When you leave the opening book, the last recognized opening stays on screen. After four turns without a name change, counting each player's move, it fades out over two seconds. A new opening or variation brings it back immediately. Queued premoves temporarily take its place.

At checkmate the same label can show one of 29 mating patterns, including **Damiano’s Mate** and **Epaulette Mate**. The name stays visible while you view the final position. If several patterns fit, the game shows one name. If none fit, it leaves the label hidden.

In puzzles the name appears only after you deliver checkmate. If you find a different mating move, the label describes your solution.

## Offline play

The standalone game works offline. The first time Warbanner Chess needs Stockfish for an opponent, hint or move analysis, it checks the bundled Stockfish 19 archive and unpacks the engine, authors and license into `%APPDATA%\Godot\app_userdata\Warbanner Chess\stockfish-19`. Stockfish runs as a separate process.

[Back to Warbanner Chess](../README.md)
