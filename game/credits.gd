extends RichTextLabel
## Selectable, scrollable documents above the menu. Keep the underlying setup intact.

const Stockfish = preload("res://game/stockfish.gd")
const CC0_URL := "https://creativecommons.org/publicdomain/zero/1.0/"
const PAGES = {
	"credits":"Credits", "gpl":"GNU GPL v3", "assets":"CC BY-SA 4.0",
	"stockfish":"Stockfish 19", "godot":"Godot Engine", "libraries":"Godot libraries",
}

var page := ""
var source_error := ""
var has_archive := FileAccess.file_exists(Stockfish.ARCHIVE)


func _ready() -> void:
	hide()
	selection_enabled = true
	add_theme_font_override("normal_font",get_parent().sans)
	add_theme_font_size_override("normal_font_size",17)
	add_theme_color_override("default_color",get_parent().PALE)
	add_theme_constant_override("line_separation",3)
	meta_clicked.connect(_open_link)


func _open_link(target: String) -> void:
	if target in PAGES:
		action.call_deferred(target)
	elif target.begins_with("https://"):
		OS.shell_open(target)


func _heading(label: String) -> void:
	push_color(get_parent().GOLD)
	push_font(get_parent().serif,23)
	add_text(label+"\n")
	pop()
	pop()


func _link(label: String, target: String) -> void:
	push_color(get_parent().GOLD)
	push_meta(target)
	add_text(label)
	pop()
	pop()


func action(key: String) -> void:
	if key=="cancel":
		hide()
		clear()
		return
	if key=="source":
		var path := Stockfish.source_archive()
		if path.is_empty() or OS.shell_show_in_file_manager(path)!=OK:
			source_error = "Could not show the ZIP. Use the source link above."
		else:
			source_error = ""
		return
	if key not in PAGES:
		return
	page = key
	source_error = ""
	clear()
	show()
	match page:
		"credits":
			_heading("Warbanner Chess")
			add_text("Created by pavel  •  © 2026 Warbanner Chess contributors\n")
			add_text("Game code and tools • GPL-3.0-or-later\n")
			add_text("Original art, animation, music and sound • CC BY-SA 4.0\n\n")
			_heading("Chess engine")
			add_text("Stockfish 19 by the Stockfish developers • GPL-3.0-or-later\n")
			add_text("Stockfish powers the computer opponent, hints and move reviews.\n\n")
			_heading("Chess puzzles and openings")
			_link("10,000 puzzles from Lichess","https://database.lichess.org/#puzzles")
			add_text(" • ")
			_link("CC0 1.0 Universal",CC0_URL)
			add_text("\n")
			_link("Lichess opening database","https://github.com/lichess-org/chess-openings")
			add_text(" • ")
			_link("CC0 1.0 Universal",CC0_URL)
			add_text("\n\n")
			_heading("Game engine")
			add_text("Godot Engine by the Godot contributors • MIT\n\n")
			_heading("Music and sound")
			add_text("The Silent Court   ·   The Long Watch\n")
			add_text("Lanterns on the Water   ·   Stone and Sky\n")
			add_text("The Orchard Gate   ·   Bells at Dusk   ·   The Weaver's Road\n\n")
			_link("Impact Sounds","https://kenney.nl/assets/impact-sounds")
			add_text(" and ")
			_link("RPG Audio","https://kenney.nl/assets/rpg-audio")
			add_text(" by Kenney • ")
			_link("CC0 1.0 Universal",CC0_URL)
			add_text("\nThe ")
			_link("asset license","assets")
			add_text(" covers our original contributions to the mixes.")
		"gpl":
			_heading("Game code and tools")
			add_text("© 2026 Warbanner Chess contributors. You may redistribute and modify this software " +
				"under the GNU GPL, version 3 or any later version. It comes without warranty. " +
				"See the source download alongside your copy of Warbanner Chess.\n\n")
			add_text(FileAccess.get_file_as_string("res://LICENSE"))
		"assets":
			_heading("Original artwork and audio")
			add_text("© 2026 Warbanner Chess contributors. Credit the contributors, identify changes and " +
				"share adaptations under the same or a compatible license. Kenney’s original samples remain under ")
			_link("CC0 1.0 Universal",CC0_URL)
			add_text(".\n")
			_link("CC BY-SA 4.0 summary","https://creativecommons.org/licenses/by-sa/4.0/")
			add_text("\n\n")
			add_text(FileAccess.get_file_as_string("res://LICENSE-ASSETS"))
		"stockfish":
			_heading("Stockfish 19")
			add_text("© 2004–2026 The Stockfish developers. Distributed without warranty under the " +
				"GNU GPL, version 3 or any later version. See GNU GPL v3 for the full terms.\n\n")
			add_text("The Windows ZIP includes the engine, source, build scripts and license.\n")
			_link("Source on GitHub","https://github.com/official-stockfish/Stockfish/tree/sf_19")
			add_text("   ·   ")
			_link("Stockfish website","https://stockfishchess.org/")
			add_text("\n\nStockfish uses training data from Leela Chess Zero under the Open Database License.\n\n")
			var zip := ZIPReader.new()
			if has_archive and zip.open(Stockfish.ARCHIVE)==OK:
				_heading("Authors")
				add_text(zip.read_file("stockfish/AUTHORS").get_string_from_utf8().replace("# ",""))
				zip.close()
		"godot":
			_heading("Godot Engine "+Engine.get_version_info().string)
			for paragraph in Engine.get_license_text().split("\n\n"):
				add_text(paragraph.replace("\n"," ")+"\n\n")
		"libraries":
			_heading("Godot library notices")
			for component in Engine.get_copyright_info():
				add_text("\n")
				_heading(component.name)
				for part in component.parts:
					add_text("© "+"\n© ".join(part.copyright)+"\n"+part.license+"\n")
			var licenses := Engine.get_license_info()
			for name in licenses:
				add_text("\n")
				_heading(name)
				add_text(licenses[name]+"\n")
	# The HUD reserves space for the ZIP button on the next draw.
	await RenderingServer.frame_post_draw
	get_v_scroll_bar().value = 0
