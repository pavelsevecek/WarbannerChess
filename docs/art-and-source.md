# Art and source

Run commands from the project folder with `GODOT` set to the Godot executable. To capture inspection shots, substitute the relevant `*_view.gd` script for `tests/view.gd` in the [verification commands](verification.md#gameplay-tests-and-screenshots).

## Music and sound effects

*The Silent Court* plays during setup and on the saved-game screen. During play, Warbanner Chess shuffles six five-minute pieces, *The Long Watch*, *Lanterns on the Water*, *Stone and Sky*, *The Orchard Gate*, *Bells at Dusk* and *The Weaver's Road*. Each plays once per shuffle, with an eight-second crossfade and no consecutive repeats. The music softens while the result banner is visible.

Run `python art/music.py` to render all seven pieces with NumPy and FFmpeg. To render just the three newer tracks, run `python art/music.py ffmpeg orchard_gate bells_at_dusk weavers_road`. Replace `ffmpeg` with the path to the executable if needed. The script also writes MP3 listening copies if the `.preview` folder exists.

Each piece has three variations on its footsteps, hoofbeats or rolling wheels. The pace follows its stride or wheel rotation. On captures the sound starts with the wind-up, so the blade, arrow, staff, ram or scepter lands on the animation's contact frame.

The game includes the finished stereo clips in `assets`. To remix the movements and attacks, put Kenney’s CC0 [Impact Sounds](https://kenney.nl/assets/impact-sounds) and [RPG Audio](https://kenney.nl/assets/rpg-audio) archives in `.preview` as `kenney_impact-sounds.zip` and `kenney_rpg-audio.zip`, then run `python art/foley.py`. Run `python art/endings.py` for the check drum, victory fanfare, defeat toll, draw chime and puzzle sounds. Both scripts use NumPy and accept a path to FFmpeg. To render just the rising success chime and falling mistake chime, run `python art/endings.py ffmpeg puzzle_success puzzle_mistake`.

## Blender scenes and Godot assets

All seven armies and the field have editable Blender 5.0 scenes in `art`. The Blender scripts in that folder generate the geometry, joint pivots, NLA animation tracks, UVs and texture maps. To preview an action in Blender, unmute the matching NLA tracks on the moving parts. Opening a scene initially shows the rest pose. Keep `assets` beside `art` for the linked textures.

Godot uses the GLBs and shared maps in `assets`. The light and dark uniforms use the same geometry and UVs. The finish map stores roughness in green and metallic in blue. The ground shader draws legal moves and check indicators on the field. The saved .blend scenes and all generated game assets are included.

To regenerate from the scripts, put Blender 5.0 on `PATH` and run the following from the project folder in PowerShell. This overwrites the generated scenes, GLBs and textures, including any manual edits to them.

```powershell
blender -b --factory-startup --python-exit-code 1 --python art/create.py
& $env:GODOT --headless --path . --import | Out-Host
```

Append `-- knight` to the Blender command to regenerate a single piece. Other targets are `paint`, `board`, `pawn`, `soldier_maps`, `bishop`, `rook`, `queen` and `king`.

## Army sets

On captures, the Middle Eastern catapult and Roman ballista fire from their starting square. Godot extends the projectile’s flight along the rank or file and keeps the impact on frame 21. The rook rolls to the captured square after the defender falls. Rooks with battering rams roll into range before striking.

Use `-- eastern` for the entire Middle Eastern set or prefix one role with `eastern_`, such as `-- eastern_rook`. These models reuse the shared texture maps. The spearman thrusts on frame 17. The catapult releases its stone on frame 15, hits on frame 21 and reloads as the throwing arm returns. Run `tests/eastern_view.gd` in place of `tests/view.gd` for the lineup, close-ups in both colors and contact poses.

Use `-- japanese` to generate all six Japanese pieces or `-- japanese_knight` to generate just the mounted samurai. The pawn uses the spearman’s thrust and the castle rolls and strikes on the siege tower’s timing. Run `tests/eastern_view.gd` with `-- --japanese` for Japanese inspection shots.

Use `-- vikings` for the whole Viking army, `-- vikings_rook` for the wolf-headed ram or `-- vikings_queen` for the queen alone. The pawn’s axe lands on frame 17, the ram strikes on frame 21 and the queen’s two-handed cut lands on frame 38. Run `tests/eastern_view.gd` with `-- --vikings` to inspect both colors and a game against the Japanese army. Use `tests/queen_view.gd` with the same flag for close-ups of the axe swing.

Use `-- romans` for the whole Roman army or `-- romans_rook` for the ballista alone. The legionary strikes on frame 17. The ballista releases its bolt on frame 15, hits on frame 21 and reloads by frame 48. Run `tests/eastern_view.gd` with `-- --romans` to inspect both colors, the contact poses and a game against the Vikings.

Use `-- egyptians` for the full Egyptian set, `-- egyptians_rook` for the falcon ram or `-- egyptians_knight` for the camel rider. The khopesh strikes on frame 17 and the ram on frame 21. The camel advances both legs on the same side together and covers 1.28 model units per cycle. The mounted archer releases on frame 17 and the arrow hits on frame 24. Run `tests/eastern_view.gd` with `-- --egyptians` for both colors, a comparison with the English knight, the contact poses and a game against the Romans in the desert.

Use `-- celts` for the Celtic army or `-- celts_rook` for the hillfort alone. The pawn’s sword strikes on frame 17 and the boar ram on frame 21. Run `tests/eastern_view.gd` with `-- --celts` for both colors, the contact poses and a game against the Romans in the forest.

## Board and environments

The `-- board` target rebuilds the battlefield. The square centers sit close to ground level, with the strongest relief in the wheel tracks outside the grid. `art/terrain.py` generates the 4K color and normal maps, fine grain and surface map. The surface channels store grass coverage, roughness and path coverage in red, green and blue respectively. The Blender scripts for the meadow, stockades, woodland and two camps all sample the same elevation function. In Godot, the foreground trees and tents are cut away at shallow angles to keep the board visible. Run `tests/field_view.gd` in place of `tests/view.gd` for camera and terrain inspection shots.

Use `-- landscapes` to regenerate the desert, tundra, Roman forum, castle courtyard, Japanese garden and Persian palace, plus the shared sand ripple and ice fracture map. The Japanese garden has a wooden playing surface. The forum, courtyard and palace use level stone paving. The other landscapes follow the original field's elevation.

After importing the assets, run `& $env:GODOT --path . --fixed-fps 30 --script art/landscape_previews.gd` to refresh all **Visuals** thumbnails. To update a single preview, append `-- garden` for the Persian palace, `-- coast` for the Roman forum or `-- volcanic` for the Japanese garden. These keys preserve compatibility with saved games. Import the new images before playing.

Run `& $env:GODOT --path . --resolution 1440x900 --script tests/field_view.gd -- --environments` to capture the selector, day and night views, move highlights and low camera angles for all seven environments in `.preview`.

## Pieces and animations

Use `-- night_gear` to regenerate the handheld torches, mounted torches and shield-free armor shared by all seven armies. The day models combine each shield with the hand or forearm mesh. At night, `game/night_piece.gd` swaps those meshes and attaches the equipment to the existing animated joints. Rooks with battering rams carry two torches in iron sockets. Each piece has one short-range light with shadows disabled.

The flames follow the contours of each scepter, staff and blade. The queen’s sword burns even on her back, and the Viking queen carries a battle axe with two flaming edges. During a cut, `game/fire_trail.gd` traces the sword from guard to tip or both edges of the axe with fire, embers and smoke. The same effect follows arrows, catapult stones and ballista bolts from release to impact. Smoke drifts upward and fades while the weapon reloads.

The pawn, knight and bishop share the same armor, mail, cloth and leather maps. Use `-- soldier_maps pawn knight bishop` to regenerate the textures for both colors and all three models. The harness is in `art/soldier.py`, with separate files for the helmet, weapons, texture generation and motion. The five animations are baked at 30 fps. Godot scales the pawn to 94% of the model size, giving him a 0.752-square stride and proportionally shorter sword reach. If you change the stride or the strike timing, update the matching movement in `game/stage.gd`. Run `tests/pawn_view.gd` in place of `tests/view.gd` for close-up inspection shots.

The mounted knight uses a dapple gray for White and a dark bay for Black. The horse and reins deform on the Equine armature. The rider, tack and plate armor have matching NLA tracks. The scripts in `art/knight*.py` and `art/horse_*.py` generate them. A 24-frame trot covers 1.28 model units, scaled in Godot to fit the board. The sword hits on frame 24 of the 48-frame attack. Run `tests/knight_view.gd` for inspection shots.

The English bishop wears a gold-trimmed cloth mitre over short brown hair. His split robe and embroidered stole leave the backplate exposed. The Blender target `-- bishop` generates the model, its five animations, the portrait texture and the brocade maps. The Drapery armature controls the hem, shoulder bands and prayer beads. Each 30-frame walk covers 0.8 squares. Both gauntlets hold a single oak battle staff throughout the walk, idle and attack. The bishop steps into a diagonal swing, landing the steel-edged cross on frame 18 of the 42-frame attack. He drops the staff as he falls. Run `tests/bishop_view.gd` for close-ups.

Use `-- vikings_bishop celts_bishop japanese_bishop` to regenerate all three foot archers and their idle, walk, attack, fall and kneel animations. On a capture, the archer shoots from the starting square, draws another arrow from the quiver and walks to the captured piece’s square. Godot adjusts the flight to the length of the diagonal. In the 68-frame attack the bowstring snaps forward on frame 25 and the arrow hits on frame 34. The `longbow` cue in `art/foley.py` synchronizes the creaking bow, string snap, whistle and impact with the shot.

The rook is a timber siege tower. The Blender target `-- rook` generates the four siege maps, carriage, tower, pennon and chain-suspended battering ram. The 30-frame roll turns each wheel once. Godot matches the roll to the distance traveled and adjusts the wheel angles through turns. The ram strikes on frame 21 of the 48-frame attack. Run `tests/rook_view.gd` for close-ups.

The queen wears a fluted cuirass over a split riding coat. The Blender target `-- queen` regenerates her portrait, crown, harness, sword, five animations and the regalia maps. The Tresses armature lets her loose hair swing across the backplate. A slot in the side of the scabbard lets her lift the blade clear of the closed tip and turn it past her shoulder. The two gauntlets follow the grip through an overhead cut that lands on frame 38. The sword returns to the scabbard before the 84-frame attack ends. Run `tests/queen_view.gd` for close-ups.

The king wears a belted damask gown, a chain of office and an ermine collar. The Blender target `-- king` rebuilds his portrait, crown, scepter, court dress and the four sovereign maps. The CourtDress armature lets the gown move with each knee while the velvet mantle trails behind. The orb of the scepter reaches the opponent on frame 22 of the 48-frame capture. The model includes a fall animation. In a match, the king kneels on the board after checkmate. Run `tests/king_view.gd` for inspection shots.

[Back to Warbanner Chess](../README.md)
