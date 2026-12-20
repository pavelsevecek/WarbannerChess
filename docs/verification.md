# Verification

Run these PowerShell commands from the project folder with `GODOT` set to the Godot 4.8 executable. The computer and campaign tests also need [Stockfish](running-from-source.md#stockfish).

## Rendering performance

To compare Day and Night on the same opening position, run `& $env:GODOT --path . --fullscreen --disable-vsync --script tests/performance.gd`. It reports average FPS, 95th-percentile frame time and median GPU and CPU rendering times. Add `--gpu-profile` for a breakdown by pass.

The 3D scene renders at native resolution up to 2.3 million pixels (1920 × 1200). On larger displays, FSR 2 reconstructs the full image. The menus, labels and controls always render at the window resolution.

## Gameplay tests and screenshots

```powershell
$godot = $env:GODOT
& $godot --headless --path . --import | Out-Host
& $godot --headless --path . --script tests/rules.gd
& $godot --headless --path . --script tests/mate_patterns.gd
& $godot --headless --path . --script tests/puzzle_book.gd
& $godot --headless --path . --script tests/puzzle_data.gd
& $godot --headless --path . --script tests/puzzles.gd
$armies = "knights", "eastern", "japanese", "vikings", "romans", "egyptians", "celts"
foreach ($white in $armies) {
    foreach ($black in $armies) {
        & $godot --headless --path . --script tests/play.gd -- "--$white" "--black=$black"
    }
}
& $godot --headless --path . --script tests/premoves.gd
& $godot --headless --path . --script tests/lan_connection.gd
& $godot --headless --path . --script tests/lan.gd
& $godot --headless --path . --script tests/autosave.gd
& $godot --headless --path . --script tests/time_control.gd
& $godot --headless --path . --script tests/computer.gd
& $godot --headless --path . --script tests/campaign_data.gd
& $godot --headless --path . --script tests/campaign.gd
& $godot --path . --resolution 1440x900 --script tests/view.gd
```

The rules and gameplay tests cover the army combinations, animation clips, picking, set changes and complete turns. The premove test checks the five-move limit, automatic play, conditional captures and cancellation. The autosave test checks settings across restarts, reopening, special moves, undo and damaged saves. The time control test checks every preset, increments, pauses, restoring clocks and late moves. The computer test uses a real Stockfish executable to check both colors, hints, timed replies, resuming, undo and switching to local play. The campaign tests cover all 210 games, every challenge target, tier changes, older saves, reviews and the final victory. The tests use separate save files. The last command opens a temporary game window and writes screenshots into `.preview`.

The LAN tests use TCP loopback. The connection test checks the version handshake, partial messages, timeouts and disconnects. The gameplay test needs port 42851 free. It runs two boards at different animation speeds and checks side assignment, premoves, underpromotion, invalid moves, clock increments, resignation, checkmate, timeout, disconnects and restoration of a suspended game.

The puzzle tests check filters, daily selection, rating, streaks and saved progress. They replay all 10,000 solutions, check for duplicate positions and verify the balance of colors and difficulty levels. The menu and board test covers automatic replies, hints, retries, alternate mates, underpromotion and returning to a timed match.

The mate tests check all 29 patterns for both colors. The puzzle replay compares the name shown on each final board with its Lichess mate tags. Any one of several tags can match. Two puzzles, `098RM` and `03PJo`, have two-bishop tags even though the bishop on c1 plays no part in the mate. The game leaves those positions unnamed.

[Back to Warbanner Chess](../README.md)
