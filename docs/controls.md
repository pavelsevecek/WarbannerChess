# Controls

| Action | Input |
| --- | --- |
| Read credits and licenses | Click **Credits** beside **Volume** on the new-game or saved-game screen. Scroll to read each document. Press Esc or click **Back** to return. |
| Show or hide the sidebar | Click the chevron at the top right of the board. Matches start with the sidebar hidden. Puzzle mode starts with it open and keeps your choice between puzzles. |
| Randomize armies, environment and lighting | Turn on **Random for new games** in **Visuals**. Each new puzzle, local game, LAN game or computer game randomly selects an army for each side, an environment and either **Day** or **Night**. **Retry** and **Replay** keep the same visuals. The switch is off by default and has no effect on campaigns or resumed games. |
| Change the environment | Open **Visuals** and click a preview to choose **Forest** (default), **Desert**, **Snowy tundra**, **Roman forum**, **Castle courtyard**, **Japanese garden** or **Persian palace**. All seven work with day and night lighting. |
| Change the lighting | Open **Visuals** and choose **Day** (default) or **Night**. At night, torches and flaming weapons light the board. Archers, catapults and ballistas fire burning projectiles. |
| Show or hide board coordinates | In **Visuals**, toggle **Show coordinates** to display or hide the file letters (A–H) and rank numbers (1–8). This is on by default. |
| Adjust or skip piece animations | In **Visuals**, drag the **Piece animation** slider or use the mouse wheel to choose **0.5×** to **3.0×**. Click **Off** at the right end for instant moves and captures. Pieces also stand still between turns. Click **1×** to restore the default. Your choice is saved automatically. |
| Adjust music and sound effects separately | Choose **Volume** at the bottom of the main menu or match sidebar. The current track title appears below the sliders. Drag a slider or use the mouse wheel over it. Both levels are saved automatically. |
| Skip a song | In **Volume**, click the next-track button beside the title. Skipping the menu theme starts the shuffled playlist. |
| Mute or restore both channels | Click the speaker beside **Volume**. Muting keeps both slider settings. |
| Show or dismiss a Stockfish hint | Press **H** or click **Hint** on your turn against the computer or while reviewing a position outside LAN games. In campaigns, hints are available only in postgame review. |
| Show or hide threats | During a **Computer** game or any postgame review, press **T** or toggle **Show threats** in the sidebar. Hover over any square or select one of your pieces to see who controls the square. |
| Practice a position from your games | In **Puzzles**, click **View list** under **My mistakes**. Select a row or click **Play random** if you have more than one puzzle. Choose **Retry** after a hint or **Replay** after a solve to repeat the position. |
| Reveal the next puzzle move | Press **H** or click **Hint**. This ends a rated attempt. In **My mistakes**, the current attempt won’t count toward the three solves. Press **H** again to hide the move. |
| Move to another puzzle | Click **Next puzzle** or **Skip puzzle**, or turn on **Auto-advance** to move on after a solve. |
| Leave a puzzle | Click **Back to puzzles** or **Back to list** in **My mistakes**. You can also press Esc, which clears a selection, hint or dialog first. |
| Select and move | Click a piece and then a highlighted square, or drag between them |
| Queue up to five premoves | Click or drag during a move animation or while waiting for Stockfish or your LAN opponent |
| Clear all premoves | Press Esc or click **Clear** above the board |
| Cancel selection or dismiss dialog | Esc |
| Resign a game | Open the sidebar, click **Resign** and confirm. On a shared computer, the side to move resigns. In LAN and computer games, you resign your own side even during your opponent’s turn. |
| Dismiss the end-of-game banner and stop its sound | Click the board or press Esc. Open the sidebar to see the result again. |
| Choose a promotion | Click queen, rook, bishop or knight |
| Orbit | Hold the right mouse button and drag |
| Zoom at the pointer | Mouse wheel over the field |
| Pan while zoomed in | Middle drag |
| Turn the board around | F |
| Restore the current side's view | R |
| Review a position | Click a move in the history or use ← and → to switch positions instantly. The arrow keys also work with the panel closed. |
| Try a variation | Click or drag a piece for the side to play. Moves and captures use your usual animation settings. Click **Continue review** above the board to discard the variation and return to the selected position. |
| Retry mistakes after a game | Once grading finishes, click **Learn from your mistakes** in the review sidebar. Click **Hint** or press H for help. Use **Skip** or **Next** to move on. |
| End practice | Click **Back to review** or press Esc. Esc clears a selection or hint first. |
| Play the displayed position against the computer | During review, click **Play from here** in the sidebar, choose a side and click **Start game**. |
| Scroll the move list | Mouse wheel over the list |
| Return to the current position | Click **Latest** or the last move, or press Esc |
| Undo your last move and the computer's reply, or one half-move locally | Ctrl+Z in **Computer** or **Local player** mode |
| Show controls | F1 |
| Toggle debug mode (FPS counter) | F2 |

## Premoves

Blue squares mark your **premoves**. The bar above the board shows their order. To move the same piece again, select the square where it will land. Against Stockfish or a LAN opponent, you queue only your own moves. On a shared computer, the queue alternates sides. If a premove becomes illegal, the game drops it and all later premoves.

## Move history

Review shows the position immediately after the selected move. From the first move, press ← to see the starting position. You can try variations in local and computer games and in campaign reviews after the game. During a live game, clocks keep running and Stockfish or your LAN opponent can still reply.

Click **Hint** above the board to see Stockfish’s best move for the side to move in the displayed position. This also works while trying a variation. Moving a piece or selecting another position clears the suggestion.

## Rules and game endings

The view stays in place between moves unless you flip it. Moves use standard algebraic notation. Captures play out before the turn changes. Castling, en passant, check, checkmate, stalemate, common insufficient-material positions and all four promotions are supported. This version ends the game automatically on the third repetition or after 100 half-moves without a capture or pawn move.

After checkmate, the defeated king and all his remaining troops kneel and bow. Horses and camels fold their forelegs as the riders bow. Rooks stay upright. Stepping back through the moves restores the standing poses, and **Latest** shows the kneeling army again.

[Back to Warbanner Chess](../README.md)
