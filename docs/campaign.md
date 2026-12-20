# Campaign

Choose **Campaign** on the new-game or saved-game screen. Pick any of the seven armies and a time control. Both choices stay fixed for the whole run. **Start campaign** begins game 1 as White in daylight. Each win unlocks the next game and swaps your color. After a draw or loss, retry the same opponent as the same color. Day and night alternate every two games.

Play 10 games in each area on **Easy**, then visit all seven again on **Medium** and **Hard**. Each army faces you 30 times. The Celts return in game 71 at 1100 Elo and game 141 at 1800 Elo.

| Opponent | Environment | Easy games | Medium games | Hard games |
| --- | --- | ---: | ---: | ---: |
| Celts | Forest | 1–10 | 71–80 | 141–150 |
| Egyptians | Desert | 11–20 | 81–90 | 151–160 |
| Vikings | Snowy tundra | 21–30 | 91–100 | 161–170 |
| Romans | Roman forum | 31–40 | 101–110 | 171–180 |
| English | Castle courtyard | 41–50 | 111–120 | 181–190 |
| Middle Eastern | Persian palace | 51–60 | 121–130 | 191–200 |
| Japanese | Japanese garden | 61–70 | 131–140 | 201–210 |

## Challenges

To skip ahead, select **Challenge** in a later section during setup or in the progress window. You must win the section’s first two games, first as White and then as Black. For example, challenge the Easy Egyptians to play games 11 and 12. Winning both marks games 1–12 complete, saves both wins for review and unlocks game 13.

Your first win is provisional. Choose **Play second game** to continue, even after restarting. A loss or draw in either game restores your previous game and clocks. You must replay both games on your next attempt.

## Difficulty and restrictions

Campaign opponents choose their moves at the campaign difficulty from the first turn. Your **Computer opening** preference only applies to single games.

The target starts at 400 Elo and rises by 100 points per section. The final section starts at 2400 and reaches 2500 in game 210. Ratings are estimates. Every campaign opponent takes mate in one when available. **Undo is disabled** throughout the campaign. Hints are unavailable during play, even when you browse earlier moves.

Below Stockfish's 1320 minimum, opponents choose from a wider pool of moves and avoid allowing mate in one whenever a defense exists. After you capture a piece, their chance of prioritizing a legal recapture rises from about 45% at 400 Elo to about 90% just below 1320 Elo. They can still choose to recapture during normal play.

If a move would immediately lose at least four pawns' worth of material after exchanges, Stockfish looks five half-moves ahead without the difficulty limit. It can choose a different move even if it originally planned to recapture. Below 800 Elo, opponents also mix in random moves that skip this material check.

## Progress and game review

Open **Campaign** in the sidebar to pause the clocks and see your progress. Green games are complete, gold marks the current game, and gray games are locked. Hover over a number to see your color, opponent, lighting and target Elo. This window also opens after each result.

Click an **underlined game number** to review a previous win, even after restarting Warbanner Chess. The board opens at the final position with the move history visible. Choose **Back to campaign** to return to the progress window. Your current game or challenge stays paused while you review. Skipped games and wins from older saves without move records have no replay.

Stockfish grades both sides in the background while you think, without the opponent’s Elo limit. Grades and position evaluations stay hidden until you choose **Review game** after a campaign game or challenge. Stockfish then finishes any remaining analysis, giving priority to the selected move.

Click a move in the history or press ← or → to see its grade below the board. To see what Stockfish would have played instead, step back one move with ← and press **H** or click **Hint**. You can return to **Campaign** and move on at any time.

## Saving and resuming

Use **Main menu** to leave and **Campaign** to resume. Warbanner Chess saves your progress, position and clocks in `%APPDATA%\Warbanner Chess\campaign.json` separately from your single match. To start over, choose **New campaign** in the progress window and confirm with **Replace campaign**.

Saves from the 175-game campaign keep their completed game count. Recorded wins and games already in progress retain their original opponents. New games follow the schedule above.

[Back to Warbanner Chess](../README.md)
