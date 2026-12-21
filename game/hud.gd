extends Control
## All the chess overlay geometry is drawn in viewport coordinates, at UI resolution.

const Chess = preload("res://game/chess.gd")
const ThreatMap = preload("res://game/threat_map.gd")
const Stage = preload("res://game/stage.gd")
const Stockfish = preload("res://game/stockfish.gd")
const OpeningBook = preload("res://game/opening_book.gd")
const MatchClock = preload("res://game/match_clock.gd")
const Campaign = preload("res://game/campaign.gd")
const MistakeReview = preload("res://game/mistake_review.gd")
const PuzzleBook = preload("res://game/puzzle_book.gd")
const Puzzle = preload("res://game/puzzle.gd")
const ResultBanner = preload("res://game/result_banner.gd")
const Credits = preload("res://game/credits.gd")
const GOLD = Color("dfbb76")
const PALE = Color("f3e8cf")
const MUTED = Color("a6aba8")
const EDGE = Color("66604d")
const BG = Color("10191d")
const INK = Color("081014")
const RED = Color("ff7956")
const PREMOVE = Color("96ceff")
const GREEN = Color("83dba5")
const VIOLET = Color("ce9aff")
const GRADE_COLORS = {
	Stockfish.BRILLIANT:Color("50e2d2"), Stockfish.BEST:Color("b1d978"), Stockfish.BOOK:GOLD,
	Stockfish.FORCED:Color("b4c9db"), Stockfish.GOOD:GREEN, Stockfish.MISTAKE:Color("ffbb60"), Stockfish.BLUNDER:RED,
}
const GRADE_MARKS = {
	Stockfish.BRILLIANT:"!!", Stockfish.BEST:"★", Stockfish.FORCED:"□",
	Stockfish.GOOD:"✓", Stockfish.MISTAKE:"?", Stockfish.BLUNDER:"??",
}
const GLYPHS = ["","♟","♞","♝","♜","♛","♚"]
const WIDTH := 334.
const ARMY_LABELS := {"knights":"English","eastern":"Middle Eastern","japanese":"Japanese",
	"vikings":"Vikings","romans":"Romans","egyptians":"Egyptians","celts":"Celts"}
const ARMY_GAP := 10.
const PREVIEWS := {
	"forest":preload("res://assets/forest_preview.png"),
	"desert":preload("res://assets/desert_preview.png"),
	"tundra":preload("res://assets/tundra_preview.png"),
	"coast":preload("res://assets/coast_preview.png"),
	"castle":preload("res://assets/castle_preview.png"),
	"volcanic":preload("res://assets/volcanic_preview.png"),
	"garden":preload("res://assets/garden_preview.png"),
}
const FOOTER_HEIGHT := 64.
const MATCH_BUTTON_HEIGHT := 48
const LEARN_BUTTON_Y := 319
const HISTORY_ROW_HEIGHT := 26
const THREAT_KEY_WIDTH := 490.
const PERSONAL_PAGE_SIZE := 7
const SLIDE_SECONDS := .28
const HINT_SPEED := 4.0
const OPENING_HOLD_MOVES := 4
const OPENING_FADE_SECONDS := 2.
const NO_OPENING := "No preference"

var table
var game: Chess
var stage: Stage
var serif := SystemFont.new()
var sans := SystemFont.new()
var symbols := SystemFont.new()
var caption := FontVariation.new()
var title := FontVariation.new()
var hits := {}
var mouse := Vector2(-1,-1)
var scroll := 0
var banner := ResultBanner.new()
var credits := Credits.new()
var lan_address := LineEdit.new()
var visuals_open := false
var debug_mode := false
var volume_open := false
var volume_box := Rect2()
var modal := "":
	set(value):
		modal = value
		_progress_time = 0.
		visuals_open = false
		volume_open = false
		hits.clear()
		lan_address.hide()
		if modal!="":
			banner.hide()
var board_blocked: bool:
	get: return modal!="" or visuals_open
var setup_open: bool:
	get: return modal in ["new","openings","lan","resume"]
var _show_evaluation_toggle: bool:
	get: return not table.in_campaign and table.computer_side!=0 and game.result.is_empty()
var _show_breakdown: bool:
	get: return not game.result.is_empty() and table.can_show_eval_bar()
var _progress_time := 0.
var panel_open := false
var _panel_progress := 0.
var _hint_path := PackedInt32Array()
var _hint_started := 0
var _threat_map: ThreatMap
var _threat_board := PackedInt32Array()
var _threat_side := 0
var _opening_text := ""
var _opening_fade := 0.
var _opening_previews := {}
var vignette := ColorRect.new()


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	serif.font_names = PackedStringArray(["Georgia","Cambria","Times New Roman","Liberation Serif"])
	sans.font_names = PackedStringArray(["Segoe UI","Inter","Arial","DejaVu Sans"])
	symbols.font_names = PackedStringArray(["Segoe UI Symbol","DejaVu Sans"])
	caption.base_font = sans
	caption.spacing_glyph = 2
	title.base_font = serif
	title.spacing_glyph = 2
	vignette.mouse_filter = MOUSE_FILTER_IGNORE
	vignette.material = ShaderMaterial.new()
	vignette.material.shader = preload("res://game/vignette.gdshader")
	vignette.show_behind_parent = true
	add_child(vignette)
	vignette.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	banner.show_behind_parent = true
	add_child(banner)
	banner.setup(serif)
	add_child(credits)
	lan_address.hide()
	lan_address.placeholder_text = "192.168.1.10"
	lan_address.alignment = HORIZONTAL_ALIGNMENT_CENTER
	lan_address.max_length = 32
	lan_address.add_theme_font_override("font",sans)
	lan_address.add_theme_font_size_override("font_size",21)
	lan_address.add_theme_color_override("font_color",PALE)
	lan_address.add_theme_color_override("font_placeholder_color",MUTED)
	lan_address.add_theme_color_override("caret_color",GOLD)
	lan_address.add_theme_stylebox_override("normal",StyleBoxEmpty.new())
	lan_address.add_theme_stylebox_override("focus",StyleBoxEmpty.new())
	lan_address.text_submitted.connect(func(_address: String): table._action("lan_connect"))
	add_child(lan_address)
	_slide_panel(SLIDE_SECONDS)


func _process(delta: float) -> void:
	mouse = get_global_mouse_position()
	_slide_panel(delta)
	if not board_blocked:
		_advance_opening(delta)
	if modal=="campaign":
		_progress_time += delta
	if banner.visible:
		banner.advance(delta,Vector2(size.x-stage.panel_width,size.y))
	queue_redraw()


func _slide_panel(delta: float) -> void:
	var target := 1. if setup_open or panel_open else 0.
	if _panel_progress==target:
		return
	# A second click reverses the same curve from the current position.
	_panel_progress = move_toward(_panel_progress,target,delta/SLIDE_SECONDS)
	stage.panel_width = WIDTH*smoothstep(0.,1.,_panel_progress)
	stage.frame()


func over_panel(at: Vector2) -> bool:
	return at.x >= size.x-stage.panel_width or action_at(at) in ["panel","hint","puzzle_next","latest","continue_review","cancel"]


func action_at(at: Vector2) -> String:
	for name in hits:
		var box: Rect2 = hits[name]
		if (volume_open or visuals_open) and table.is_slider(name):
			# Include the whole handle at both ends of the track.
			box = box.grow_individual(10,0,10,0)
		if box.has_point(at):
			return name
	return ""


func scroll_moves(amount: int) -> void:
	scroll = clampi(scroll+amount,0,maxi(0,ceil_div_moves()-rows()))


func reveal_move(ply: int) -> void:
	# Scroll counts rows up from the bottom. Keep the current page when possible.
	var row := maxi(0,(ply-1)>>1)
	var below := maxi(0,ceil_div_moves()-row-1)
	scroll = clampi(scroll,maxi(0,below-rows()+1),below)


func ceil_div_moves() -> int:
	return (game.history.size()+1)>>1


func rows() -> int:
	# Each toggle above the ledger takes one history row.
	var capacity := 9
	if modal!="resume":
		capacity -= 2 if _show_evaluation_toggle else 1
		if table.can_show_eval_bar():
			capacity -= 1
		if _show_breakdown:
			capacity -= 3
		elif table.can_show_threats():
			# The compact postgame panel already leaves space for this switch.
			capacity -= 1
	return capacity+floori((size.y-900.)/HISTORY_ROW_HEIGHT)


func _text(t: String, at: Vector2, px: int, color: Color, font: Font, center := false, outline := 0) -> void:
	if center:
		at.x -= font.get_string_size(t,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x*.5
	at = at.round()
	if outline:
		draw_string_outline(font,at,t,HORIZONTAL_ALIGNMENT_LEFT,-1,px,outline,Color("101419df"))
	draw_string(font,at,t,HORIZONTAL_ALIGNMENT_LEFT,-1,px,color)


func _diamond(at: Vector2, r: float, color: Color) -> void:
	draw_colored_polygon(PackedVector2Array([at+Vector2.UP*r,at+Vector2.RIGHT*r,
		at+Vector2.DOWN*r,at+Vector2.LEFT*r]),color)


func _book(at: Vector2) -> void:
	# Draw the two pages and the edge of the cover at ledger size.
	for side in [-1,1]:
		draw_colored_polygon(PackedVector2Array([at+Vector2(side,-4),at+Vector2(4*side,-6),
			at+Vector2(8*side,-6),at+Vector2(8*side,3),at+Vector2(4*side,3),at+Vector2(side,5)]),GOLD)
		draw_polyline(PackedVector2Array([at+Vector2(0,7),at+Vector2(4*side,5),
			at+Vector2(9*side,5)]),GOLD,1.4,true)


func _grade_mark(at: Vector2, grade: String) -> void:
	if grade==Stockfish.BOOK:
		_book(at)
	elif grade in GRADE_MARKS:
		_text(GRADE_MARKS[grade],at+Vector2(0,6),17,GRADE_COLORS[grade],symbols,true)


func _rook(at: Vector2) -> void:
	for s in [-1,1]:
		draw_line(at+Vector2(41*s,0),at+Vector2(117*s,0),EDGE,1)
		_diamond(at+Vector2(42*s,0),3.6,GOLD)
		_diamond(at+Vector2(113*s,0),2.6,GOLD)
		for i in range(5):
			var p := at+Vector2(s*(53+i*7),0)
			draw_colored_polygon(PackedVector2Array([p,p+Vector2(11*s,-8+i),
				p+Vector2(8*s,-2)]),Color("a08552"))
	draw_set_transform(at)
	draw_colored_polygon(PackedVector2Array([
		Vector2(-17,-22),Vector2(-9,-22),Vector2(-9,-16),Vector2(-4,-16),
		Vector2(-4,-22),Vector2(4,-22),Vector2(4,-16),Vector2(9,-16),
		Vector2(9,-22),Vector2(17,-22),Vector2(17,-12),Vector2(12,-8),
		Vector2(-12,-8),Vector2(-17,-12)]),GOLD)
	draw_colored_polygon(PackedVector2Array([
		Vector2(-10,-6),Vector2(10,-6),Vector2(13,8),Vector2(15,8),
		Vector2(17,12),Vector2(-17,12),Vector2(-15,8),Vector2(-13,8)]),GOLD)
	_diamond(Vector2(0,1),5,INK)
	draw_colored_polygon(PackedVector2Array([
		Vector2(-17,14),Vector2(17,14),Vector2(19,18),Vector2(-19,18)]),GOLD)
	draw_set_transform(Vector2.ZERO)


func _button(rect: Rect2, action: String, label: String, primary := false, enabled := true, px := 18) -> void:
	if enabled and (not table.busy or action in ["reset","flip","sound","panel","cancel"] or modal=="promote"):
		hits[action] = rect
	else:
		enabled = false
	var hover := enabled and rect.has_point(mouse)
	var fill := Color("29383b") if hover else Color("182429")
	if primary:
		fill = Color("f3d493") if hover else GOLD
	draw_rect(rect,fill)
	draw_rect(rect,GOLD if hover or primary else (EDGE if enabled else Color("293339")),false,1)
	var fg := INK if primary else PALE
	if not enabled:
		fg = Color("697171")
	_text(label,rect.get_center()+Vector2(0,6),px,fg,sans,true)


func _text_button(rect: Rect2, action: String, label: String, enabled := true) -> void:
	if enabled:
		hits[action] = rect
	var color := GOLD if rect.has_point(mouse) else MUTED
	# Keep the same top spacing as Controls even when the click area is taller.
	_text(label,rect.position+Vector2(rect.size.x*.5,26),15,color if enabled else Color("697171"),sans,true)


func _section(x: float, y: float, label: String) -> void:
	_text(label,Vector2(x+30,y),13,GOLD,caption)
	var length := caption.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,13).x
	draw_line(Vector2(x+44+length,y-5),Vector2(x+WIDTH-32,y-5),EDGE)
	_diamond(Vector2(x+WIDTH-32,y-5),3.4,GOLD)


func _king(at: Vector2, light: bool, radius: int) -> void:
	draw_circle(at,radius,PALE if light else INK)
	draw_arc(at,radius+2,0,TAU,64,GOLD,1.2,true)
	_text("♚",at+Vector2(0,radius*.46),roundi(radius*1.34),INK if light else PALE,symbols,true)


func _choice(rect: Rect2, action: String, chosen: bool) -> Color:
	hits[action] = rect
	var hover := rect.has_point(mouse)
	var fill := Color("33352e") if chosen else (Color("29383b") if hover else Color("182429"))
	draw_rect(rect,fill)
	draw_rect(rect,GOLD if chosen or hover else EDGE,false,1.5 if chosen else 1.)
	return fill


func _toggle(x: float, y: float, action: String, label: String, enabled: bool) -> void:
	var rect := Rect2(x+28,y,278,34)
	if not table.busy:
		hits[action] = rect
	var hover: bool = not table.busy and rect.has_point(mouse)
	if hover:
		draw_rect(rect,Color("29383b"))
	_text(label,rect.position+Vector2(5,23),17,GOLD if hover else PALE,sans)
	var center := rect.position+Vector2(252,17)
	var tint := GOLD if enabled else Color("485458")
	draw_line(center-Vector2(10,0),center+Vector2(10,0),tint,20.)
	for dx in [-10,10]:
		draw_circle(center+Vector2(dx,0),10.,tint,true,-1.,true)
	draw_circle(center+Vector2(10 if enabled else -10,0),7.,INK if enabled else PALE,true,-1.,true)


func _time_choices(at: Vector2, preset_name: String, columns: int, step: Vector2) -> void:
	var i := 0
	for preset in MatchClock.PRESETS:
		var rect := Rect2(at+Vector2(i%columns,i/columns)*step,step-Vector2(7,4))
		var chosen: bool = preset_name==preset
		_choice(rect,"time_"+preset,chosen)
		_text(preset,rect.get_center()+Vector2(0,5),16,GOLD if chosen else PALE,sans,true)
		i += 1


func _color_choices(at: Vector2, selected: int) -> void:
	for i in 2:
		var rect := Rect2(at+Vector2(i*144,0),Vector2(134,38))
		var color := 1 if i==0 else -1
		_choice(rect,Chess.side(color).to_lower(),selected==color)
		_king(rect.position+Vector2(32,19),i==0,14)
		_text(Chess.side(color),rect.position+Vector2(61,25),18,PALE,sans)


func _time_control(x: float, cx: float, start_y: float) -> void:
	# Leave room below the grid for both the clock description and the save warning.
	var top := minf(546,start_y-216)
	_section(x,top,"TIME CONTROL")
	_time_choices(Vector2(x+28,top+12),table.menu_time,3,Vector2(95,38))
	if table.engine_missing:
		_text("Stockfish unavailable",Vector2(cx,top+184),17,RED,sans,true)
		var hint := "See README for setup." if OS.has_feature("editor") else "Check disk space and try again."
		_text(hint,Vector2(cx,top+204),16,MUTED,sans,true)
		return
	var settings: Vector2i = MatchClock.PRESETS[table.menu_time]
	if settings.x:
		var note := "%d min per player" % settings.x
		if settings.y:
			note += "  ·  +%d sec per move" % settings.y
		_text(note,Vector2(cx,top+184),16,MUTED,sans,true)
	if table.in_campaign:
		_text("Replaces any saved single game.",Vector2(cx,start_y-13),15,PALE,sans,true)
	elif not game.history.is_empty() and game.result=="":
		_text("Starting replaces your saved game.",Vector2(cx,start_y-13),15,PALE,sans,true)


func _setup(x: float, cx: float) -> void:
	if table.busy:
		var center := Vector2(cx,size.y*.5)
		var angle := Time.get_ticks_msec()*.004
		draw_arc(center,32,0,TAU,64,EDGE,2,true)
		draw_arc(center,32,angle,angle+PI*.7,32,GOLD,3,true)
		_text("♚",center+Vector2(0,13),38,PALE,symbols,true)
		_text("Preparing Stockfish…",center+Vector2(0,88),23,PALE,serif,true)
		return
	if table.review_start:
		_text("Play against Stockfish",Vector2(cx,127),22,PALE,serif,true)
		_text(_history_label(),Vector2(cx,157),18,GOLD,sans,true)
		_text(Chess.side(table.view_turn)+" to move",Vector2(cx,182),16,MUTED,sans,true)
	else:
		_mode_buttons(x,104)
		_button(Rect2(x+28,156,98,36),"computer","Computer",table.menu_computer,true,16)
		_button(Rect2(x+134,156,106,36),"local","Local player",not table.menu_computer,true,16)
		_button(Rect2(x+248,156,58,36),"lan","LAN",false,true,16)
	if table.menu_computer:
		_section(x,215,"PLAY AS")
		_color_choices(Vector2(x+28,226),table.menu_color)
		if not table.review_start:
			_section(x,287,"COMPUTER OPENING")
			var rect := Rect2(x+28,298,278,38)
			var id: String = table.menu_opponent_opening
			_choice(rect,"choose_opening",not id.is_empty())
			var label: String = NO_OPENING if id.is_empty() else OpeningBook.OPENINGS[id].name
			_text(label,rect.position+Vector2(13,25),18,PALE if id.is_empty() else GOLD,sans)
			var arrow := rect.position+Vector2(257,19)
			draw_polyline(PackedVector2Array([arrow-Vector2(4,7),arrow+Vector2(3,0),arrow+Vector2(-4,7)]),GOLD,2.,true)
		var top := 287 if table.review_start else 359
		_section(x,top,"DIFFICULTY (ELO)")
		var step := 72 if table.review_start else 39
		for i in Stockfish.LEVELS.size():
			var level: Dictionary = Stockfish.LEVELS[i]
			var rect := Rect2(x+28+i%2*144,top+11+i/2*step,134,step-5)
			var chosen: bool = table.menu_level==i
			_choice(rect,"level"+str(i),chosen)
			var center := rect.get_center()
			_text(level.name,center+Vector2(-57,6),17,GOLD if chosen else PALE,sans)
			_text("≈ %d" % level.elo,center+Vector2(32,5),15,PALE if chosen else MUTED,sans,true)
		_toggle(x,444,"evaluate","Evaluate my moves",table.menu_evaluate)
	else:
		_king(Vector2(cx-61,270),true,32)
		_king(Vector2(cx+61,270),false,32)
		_diamond(Vector2(cx,270),4,GOLD)
		_text("Two players",Vector2(cx,347),26,PALE,serif,true)
		_section(x,382,"CONTROLS")
		_text("Click or drag to move.",Vector2(cx,409),17,PALE,sans,true)
		_text("Press F to flip the board.",Vector2(cx,433),17,PALE,sans,true)
		_text("Press F2 to toggle debug mode.",Vector2(cx,457),17,PALE,sans,true)
	_toggle(x,478,"opening","Show named positions",table.menu_show_opening)
	var can_return: bool = table.started or not game.history.is_empty()
	var bottom := size.y-FOOTER_HEIGHT
	var start_y := bottom-92 if can_return else bottom-84
	_time_control(x,cx,start_y)
	_button(Rect2(x+28,start_y,278,44),"confirm","Start game",true)
	if can_return:
		var label := "Return to game" if table.started else "Back to saved game"
		if table.review_start:
			label = "Back to review"
		_button(Rect2(x+28,bottom-40,278,40),"cancel",label)
	elif table.menu_computer:
		_text("Powered by Stockfish",Vector2(cx,bottom-12),15,MUTED,sans,true)


func _lan_turn() -> String:
	if table.busy:
		return Chess.side(game.turn)+" moves"
	if not table.lan.ready:
		return "Waiting…"
	return "Your turn" if game.turn==table.lan.side else "Opponent’s turn"


func _lan_status(board_width: float) -> void:
	var rect := Rect2(board_width*.5-164,size.y-64,328,44)
	draw_rect(rect,BG)
	draw_rect(rect,EDGE,false)
	_king(rect.position+Vector2(25,22),table.lan.side==1,13)
	_text("You play "+Chess.side(table.lan.side),rect.position+Vector2(52,28),16,PALE,sans)
	draw_line(rect.position+Vector2(172,10),rect.position+Vector2(172,34),EDGE)
	_text(_lan_turn(),rect.position+Vector2(250,28),17,GOLD,sans,true)


func _turn(x: float) -> void:
	var position: Chess = table.view_position
	var turn: int = -position.turn if table.animating_variation else position.turn
	var checked: bool = position.check and not table.animating_variation
	var light := turn==1
	if position.winner!=0:
		light = position.winner==1
	var compact := _show_breakdown
	var box := Rect2(x+24,129 if compact else 147,WIDTH-48,50 if compact else 84)
	draw_rect(box,Color("1e282a"))
	draw_rect(box,Color("514e40"),false)
	draw_rect(Rect2(box.position,Vector2(3,box.size.y)),PALE if light else Color("5586ad"))
	_king(Vector2(x+52 if compact else x+61,box.get_center().y),light,16 if compact else 24)
	var status := Chess.side(turn)+" to move"
	var note := "Move "+str(position.fullmove)
	if table.exploring:
		note = "Variation   ·   "+note
	elif table.in_history():
		note = "Review   ·   "+note
	elif table.in_lan:
		status = _lan_turn()
		note = Chess.side(turn)+"   ·   "+note
	elif table.computer_side!=0 and modal!="resume":
		status = "Your turn"
		if table.computer_turn():
			status = "Stockfish moves" if table.busy else "Thinking…"
		note = Chess.side(turn)+"   ·   "+note
	if table.animating_variation:
		status = Chess.side(turn)+" moves"
		note = "Variation   ·   "+position.history.back().san
	elif table.busy and modal!="resume" and not table.computer_turn():
		status = Chess.side(turn)+" moves"
		if table.premoves.size()<table.MAX_PREMOVES and table.input_position.result.is_empty():
			note = "Premove as "+Chess.side(table.input_position.turn)
	if checked:
		note += "   ·   Check"
	var board: PackedInt32Array = table.view_board if table.in_history() else table.input_position.board
	if table.selected>=0:
		note = Chess.NAMES[absi(board[table.selected])]+" on "+Chess.square_name(table.selected)
		if checked:
			note += "   ·   Check"
	elif table.hover>=0 and board[table.hover] and not checked:
		var piece: int = board[table.hover]
		note = Chess.side(signi(piece))+" "+Chess.NAMES[absi(piece)].to_lower()+" on "+Chess.square_name(table.hover)
	if not table.animating_variation and not position.result.is_empty():
		status = position.result
		note = position.reason
	var at := Vector2(x+81,150) if compact else Vector2(x+101,187)
	_text(status,at,19 if compact else 23,PALE,serif)
	_text(note,at+Vector2(1,20 if compact else 24),15,RED if checked else MUTED,sans)


func _breakdown(x: float, learn: bool) -> void:
	var counts: Dictionary = table.move_counts()
	var graded := 0
	var y := 219.
	var row_height := (LEARN_BUTTON_Y-y)/(Stockfish.GRADES.size()-1)
	for grade in Stockfish.GRADES:
		var pair: Vector2i = counts[grade]
		var total := pair.x+pair.y
		graded += total
		_grade_mark(Vector2(x+42,y-6),grade)
		_text(grade,Vector2(x+60,y),15,GRADE_COLORS[grade],sans)
		_text(str(pair.x),Vector2(x+174,y),16,PALE if pair.x else MUTED,sans,true)
		_text(str(pair.y),Vector2(x+231,y),16,PALE if pair.y else MUTED,sans,true)
		_text(str(total),Vector2(x+286,y),16,GOLD if total else MUTED,sans,true)
		y += row_height
	var heading := "Moves"
	if table.analyzing:
		heading = "%d / %d graded" % [graded,game.history.size()]
	elif graded<game.history.size():
		heading = "%d ungraded" % (game.history.size()-graded)
	_text(heading,Vector2(x+33,198),14,MUTED,sans)
	_text("White",Vector2(x+174,198),14,PALE,sans,true)
	_text("Black",Vector2(x+231,198),14,PALE,sans,true)
	_text("Total",Vector2(x+286,198),14,GOLD,sans,true)
	draw_line(Vector2(x+30,202),Vector2(x+WIDTH-30,202),EDGE)
	var prompt := "Learn from your mistakes"
	if not learn and not table.analyzing:
		prompt = "No mistakes to retry"
		if graded<game.history.size():
			prompt = "Stockfish unavailable" if table.engine.path.is_empty() else Stockfish.UNAVAILABLE
	_text_button(Rect2(x+28,LEARN_BUTTON_Y,278,MATCH_BUTTON_HEIGHT),"learn",prompt,learn and not table.busy)


func _threat_toggle(x: float, y: float) -> void:
	_toggle(x,y,"threats","Show threats",table.show_threats)
	_text("T",Vector2(x+235,y+23),15,MUTED,sans,true)


func _ledger(x: float) -> void:
	var top := 270
	if modal!="resume":
		var y := LEARN_BUTTON_Y+MATCH_BUTTON_HEIGHT if _show_breakdown else 239
		if _show_evaluation_toggle:
			_toggle(x,y,"evaluate","Evaluate my moves",table.evaluate_moves)
			y += 34
		if table.can_show_eval_bar():
			_toggle(x,y,"eval_bar","Show eval bar",table.show_eval_bar)
			y += 34
		if table.can_show_threats():
			_threat_toggle(x,y)
			y += 34
		_toggle(x,y,"opening","Show named positions",table.show_opening)
		top = y+52
	_section(x,top,"MOVE HISTORY")
	var header_y := top+(25 if _show_breakdown else 30)
	_text("#",Vector2(x+51,header_y),15,MUTED,sans,true)
	_text("White (you)" if table.opponent_side()==-1 else "White",Vector2(x+131,header_y),16,PALE,sans,true)
	_text("Black (you)" if table.opponent_side()==1 else "Black",Vector2(x+247,header_y),16,PALE,sans,true)
	var first_y := header_y+11
	draw_line(Vector2(x+31,first_y-2),Vector2(x+WIDTH-31,first_y-2),Color("39403e"))
	var capacity := rows()
	var track := capacity*HISTORY_ROW_HEIGHT
	if game.history.is_empty():
		_text("No moves yet",Vector2(x+WIDTH*.5,first_y+track*.5+6),17,MUTED,sans,true)
		return
	var count := ceil_div_moves()
	var start := maxi(0,count-capacity-scroll)
	var clickable: bool = not board_blocked and not table.busy
	for row in range(mini(count,capacity)):
		var number := row+start
		var y := first_y+(row+.5)*HISTORY_ROW_HEIGHT+6
		_text(str(number+1)+".",Vector2(x+52,y),15,MUTED,sans,true)
		for column in 2:
			var idx := number*2+column
			if idx < game.history.size():
				var at := Vector2(x+131+116*column,y)
				var rect := Rect2(at.x-56,first_y+row*HISTORY_ROW_HEIGHT,112,HISTORY_ROW_HEIGHT-1)
				var active: bool = idx+1==table.view_ply
				var hover := clickable and rect.has_point(mouse)
				if clickable:
					hits["history_"+str(idx+1)] = rect
				if active or hover:
					draw_rect(rect,Color("33352e") if active else Color("29383b"))
				if active:
					draw_rect(Rect2(rect.position,Vector2(3,rect.size.y)),GOLD)
				_text(game.history[idx].san,at,18,GOLD if active or hover else PALE,sans,true)
				_grade_mark(at+Vector2(42,-6),table.move_grade(idx))
	if count>capacity:
		draw_rect(Rect2(x+WIDTH-23,first_y,2,track),EDGE)
		draw_rect(Rect2(x+WIDTH-24,first_y+track*start/float(count),4,track*capacity/float(count)),GOLD)


func _premoves(board_width: float) -> void:
	var count: int = table.premoves.size()
	var width := 238.+count*84.
	var box := Rect2((board_width-width)*.5,16,width,40)
	draw_rect(box,BG)
	draw_rect(box,EDGE,false,1.)
	draw_rect(Rect2(box.position,Vector2(3,40)),PREMOVE)
	var at := box.position+Vector2(70,26)
	_text("Premoves  %d/%d" % [count,table.MAX_PREMOVES],at,16,PREMOVE,sans,true)
	at.x += 66
	for move in table.premoves:
		draw_line(at-Vector2(0,17),at+Vector2(0,5),EDGE)
		var label := Chess.square_name(move.src)+"–"+Chess.square_name(move.to)
		if move.promote:
			label += "="+Chess.LETTER[move.promote]
		_text(label,at+Vector2(42,0),17,PALE,sans,true)
		at.x += 84
	_button(Rect2(at.x,box.position.y,102,box.size.y),"cancel","Clear (Esc)")


func _advance_opening(delta: float) -> void:
	# Keep the mate visible while its position is on the board.
	var position: Chess = table.view_position
	if position.reason=="Checkmate":
		_opening_text = table.mate_name()
		_opening_fade = 0.
		return
	var label: String = table.opening_name()
	if label!=_opening_text or label.is_empty() or position.history.back().opening_age<OPENING_HOLD_MOVES:
		_opening_fade = 0.
	else:
		_opening_fade = minf(_opening_fade+delta,OPENING_FADE_SECONDS)
	_opening_text = label


func _opening(board_width: float, right: float) -> void:
	if _opening_text.is_empty() or _opening_fade>=OPENING_FADE_SECONDS:
		return
	var alpha := 1.-smoothstep(0.,OPENING_FADE_SECONDS,_opening_fade)
	var gold := Color(GOLD,alpha)
	var parts := _opening_text.split(": ",true,1)
	var family := parts[0]
	var variation := parts[1] if parts.size()>1 else ""
	# Keep clear of the clock and review controls. Drop the deepest subvariations first.
	var limit := right-180.-48.
	var family_width := serif.get_string_size(family,0,-1,21).x
	var variation_width := sans.get_string_size(variation,0,-1,16).x
	while variation_width>limit and ", " in variation:
		variation = variation.left(variation.rfind(", "))
		variation_width = sans.get_string_size(variation,0,-1,16).x
	var width := minf(limit,maxf(family_width,variation_width))+48.
	var height := 44. if variation.is_empty() else 60.
	var center := Vector2(minf(board_width*.5,right-width*.5),42)
	var box := Rect2(center-Vector2(width,height)*.5,Vector2(width,height))
	draw_rect(box,Color(BG,alpha))
	draw_rect(box,Color(EDGE,alpha),false,1.)
	for side in [-1,1]:
		_diamond(center+Vector2(side*(width*.5-12),0),3.5,gold)
	var px := 21 if family_width<=limit else floori(21.*limit/family_width)
	_text(family,center+Vector2(0,7 if variation.is_empty() else -3),px,Color(PALE,alpha),serif,true)
	if not variation.is_empty():
		px = 16 if variation_width<=limit else floori(16.*limit/variation_width)
		_text(variation,center+Vector2(0,19),px,gold,sans,true)


func _grade_index() -> int:
	if table.exploring:
		return table.view_position.history.size()-1
	if table.in_history() or not game.result.is_empty():
		return table.view_ply-1
	# Keep the player's last grade visible through the computer's reply.
	if table.busy and game.turn!=table.computer_side:
		return -1
	return game.history.size()-(1 if game.turn==table.computer_side else 2)


func _move_grade(board_width: float) -> void:
	var idx := _grade_index()
	var label: String = table.move_grade(idx,table.view_position) if idx>=0 else ""
	var left := board_width*.5-122
	if _threat_map:
		var width := THREAT_KEY_WIDTH+(254. if not label.is_empty() else 0.)
		left = (board_width-width)*.5
		_threat_key(Rect2(left,size.y-64,THREAT_KEY_WIDTH,44))
		left += THREAT_KEY_WIDTH+10.
	if label.is_empty():
		return
	var entry: Dictionary = table.view_position.history[idx]
	var color: Color = GRADE_COLORS.get(label,MUTED)
	var rect := Rect2(left,size.y-64,244,44)
	draw_rect(rect,BG)
	draw_rect(rect,EDGE,false,1.)
	draw_rect(Rect2(rect.position,Vector2(3,44)),color)
	_text(entry.san,rect.position+Vector2(48,29),19,PALE,sans,true)
	draw_line(rect.position+Vector2(95,10),rect.position+Vector2(95,34),EDGE)
	var marked := label in [Stockfish.BOOK,Stockfish.FORCED,Stockfish.BEST,Stockfish.BRILLIANT]
	if marked:
		_grade_mark(rect.position+Vector2(122,22),label)
	_text(label,rect.position+Vector2(182 if marked else 169,29),17 if label in GRADE_COLORS else 14,color,sans,true)


func _eval_bar() -> void:
	var score: Variant = table.review_score()
	var margin := roundf(size.y*.15)
	var bar := Rect2(22,margin,24,size.y-margin*2)
	draw_rect(bar.grow(3),INK)
	draw_rect(bar.grow(2),GOLD if score!=null else EDGE,false,1.)
	draw_rect(bar,BG)
	var split := bar.get_center().y
	var bottom := 1 if cos(stage.yaw)>=0 else -1
	var label := "…" if table.eval_pending() else "—"
	if score!=null:
		# Compress large leads so small differences around equality remain visible.
		var advantage := tanh(score/500.)
		split = roundf(split-bottom*advantage*bar.size.y*.5)
		if absi(score)>=Stockfish.MATE_SCORE:
			label = "+M" if score>0 else "−M"
		else:
			label = "0.0" if absi(score)<5 else "%+.1f" % (score/100.)
	var white_end := bar.end.y if bottom==1 else bar.position.y
	var white := Rect2(bar.position.x,minf(split,white_end),bar.size.x,absf(white_end-split))
	draw_rect(white,PALE if score!=null else EDGE)
	for x in [bar.position.x,bar.end.x]:
		draw_line(Vector2(x-5,bar.get_center().y),Vector2(x+5,bar.get_center().y),GOLD,2.)
	# Keep the score clear of the rank labels even with the sidebar open.
	var tag := Rect2(bar.get_center().x-28,split-15,56,30)
	draw_rect(tag,BG)
	draw_rect(tag,GOLD if score!=null else EDGE,false,1.)
	_text(label,tag.get_center()+Vector2(0,6),17,PALE,sans,true)


func _prisoners(x: float, y: float, compact := false) -> void:
	if not compact:
		_section(x,y,"CAPTURED")
	for team in [1,-1]:
		var row := y+28 if team==1 else y+56
		if compact:
			row = y if team==1 else y+22
		var label := Chess.side(team)+" took" if compact else "By "+Chess.side(team)
		_text(label,Vector2(x+30,row),15,MUTED,sans)
		var taken := []
		for item in table.view_position.history:
			if item.move.captured*team<0:
				taken.append(absi(item.move.captured))
		taken.sort()
		taken.reverse()
		if taken.is_empty():
			_text("—", Vector2(x+119,row),16,EDGE,sans)
		for i in taken.size():
			var dx := minf(24,170./maxi(taken.size()-1,1))
			_text(GLYPHS[taken[i]],Vector2(x+122+dx*i,row+2),20 if compact else 23,
				Color("9bbbd1") if team==1 else PALE,symbols,true,2)


func _panel_toggle(x: float) -> float:
	var rect := Rect2(x-64,20,44,44)
	_button(rect,"panel","")
	var c := rect.get_center()
	var tip := Vector2.LEFT.rotated(PI*stage.panel_width/WIDTH)*5.
	var wing := tip.orthogonal()*1.8
	draw_polyline(PackedVector2Array([c-tip+wing,c+tip,c-tip-wing]),GOLD,3.,true)
	return rect.position.x


func _history_label() -> String:
	var ply: int = table.view_ply
	if ply==0:
		return "Starting position"
	return "%d%s %s" % [(ply+1)>>1,"." if ply%2 else "...",game.history[ply-1].san]


func _history_button(right: float) -> float:
	var rect := Rect2(right-270,20,270,44)
	_button(rect,"latest","")
	_text(_history_label(),rect.position+Vector2(86,28),18,GOLD,sans,true)
	draw_line(rect.position+Vector2(172,10),rect.position+Vector2(172,34),EDGE)
	_text("Latest »",rect.position+Vector2(221,28),18,PALE,sans,true)
	return rect.position.x


func _hint_button(right: float) -> float:
	if table.history_hint.failed:
		_button(Rect2(right-176,20,176,44),"hint","Hint unavailable")
		return right-176
	var move: Dictionary = table.hint_move
	var width := 96.
	if table.hint_pending:
		width = 166.
	elif not move.is_empty():
		width = 182. if move.promote else 150.
	var rect := Rect2(right-width,20,width,44)
	_button(rect,"hint","")
	var icon := rect.position+Vector2(24,22)
	if table.hint_pending:
		var angle := Time.get_ticks_msec()*.005
		draw_arc(icon,8,angle,angle+PI*1.5,24,GOLD,2.,true)
		_text("Analyzing…",icon+Vector2(19,6),18,PALE,sans)
	elif not move.is_empty():
		var label := Chess.square_name(move.src)+" to "+Chess.square_name(move.to)
		if move.promote:
			label += "="+Chess.LETTER[move.promote]
		_text(GLYPHS[absi(move.piece)],icon+Vector2(0,8),24,GOLD,symbols,true)
		_text(label,icon+Vector2(20,6),18,PALE,sans)
	else:
		# A small lamp beside the label.
		draw_arc(icon+Vector2(0,-3),7,.95,TAU+PI-.95,32,GOLD,2.,true)
		for dy in [5,9]:
			draw_line(icon+Vector2(-3,dy),icon+Vector2(3,dy),GOLD,2.,true)
		_text("Hint",icon+Vector2(20,6),18,PALE,sans)
		return rect.position.x
	_text("×",Vector2(right-19,48),19,MUTED,sans,true)
	return rect.position.x


static func hint_path(move: Dictionary) -> PackedInt32Array:
	var dx: int = move.to%8 - move.src%8
	var dy: int = (move.to>>3) - (move.src>>3)
	var step := signi(dx)+8*signi(dy)
	var distance := maxi(absi(dx),absi(dy))
	if absi(move.piece)==Chess.KNIGHT:
		# Trace the long leg of the L first, even when jumping over a piece.
		step = signi(dx) if absi(dx)==2 else 8*signi(dy)
		distance = 3
	var path := PackedInt32Array()
	for i in distance:
		path.append(move.src+i*step)
	path.append(move.to)
	return path


static func hint_lights(path: PackedInt32Array, seconds: float) -> PackedFloat32Array:
	var lights := PackedFloat32Array()
	lights.resize(64)
	if path.is_empty():
		return lights
	# Scale the whole cycle together, including the hold and fade at the destination.
	var last := path.size()-1
	var interval := clampf(1.12/last,.18,.38)
	var phase := fposmod(seconds*HINT_SPEED,last*interval+1.15)
	for i in path.size():
		var age := phase-i*interval
		var hold := .52 if i==last else .18
		var pulse := smoothstep(0.,.13,age)*(1.-smoothstep(hold,hold+.34,age))
		var base := .18 if i==0 or i==last else 0.
		lights[path[i]] = lerpf(base,1.,pulse)
	return lights


func _update_hint(move: Dictionary) -> void:
	if move.is_empty():
		if _hint_path.is_empty():
			return
		_hint_path.clear()
	elif _hint_path.is_empty() or _hint_path[0]!=move.src or _hint_path[-1]!=move.to:
		_hint_path = hint_path(move)
		_hint_started = Time.get_ticks_msec()
	var elapsed := (Time.get_ticks_msec()-_hint_started)*.001
	stage.earth.set_shader_parameter("hint_glow",hint_lights(_hint_path,elapsed))
	stage.earth.set_shader_parameter("hint_destination",move.get("to",-1))


func _clocks() -> void:
	var clock: MatchClock = table.clock
	var bottom := 1 if cos(stage.yaw)>=0 else -1
	for side in [1,-1]:
		var at := Vector2(20,size.y-84 if side==bottom else 20)
		var rect := Rect2(at,Vector2(150,64))
		var ms: int = clock.remaining[side]
		var active: bool = game.turn==side and clock.is_running()
		var accent := RED if ms<=10000 else GOLD
		draw_rect(rect,Color("33352e") if active else BG)
		draw_rect(rect,accent if active else EDGE,false,2 if active else 1)
		if active:
			draw_rect(Rect2(at,Vector2(4,64)),accent)
		_king(at+Vector2(30,32),side==1,17)
		var label := Chess.side(side)
		if clock.increment_ms:
			label += "  +%ds" % (clock.increment_ms/1000)
		_text(label,at+Vector2(60,22),15,PALE if active else MUTED,sans)
		_text(MatchClock.display(ms),at+Vector2(59,52),27,accent if active or ms==0 else PALE,sans)


func _army_width(army: String) -> float:
	return maxf(127.,ceilf(sans.get_string_size(ARMY_LABELS[army],0,-1,18).x)+28.)


func _army_choices(at: Vector2, team: int) -> void:
	var rect := Rect2(at,Vector2(0,44))
	var selected: String = stage.piece_set(team) if team else table.campaign_army
	var prefix := Chess.side(team).to_lower() if team else "army"
	for army: String in Stage.ARMIES:
		rect.size.x = _army_width(army)
		var chosen := selected==army
		_choice(rect,prefix+"_"+army,chosen)
		_text(ARMY_LABELS[army],rect.get_center()+Vector2(0,6),18,GOLD if chosen else PALE,sans,true)
		rect.position.x += rect.size.x+ARMY_GAP


func _environment_choices(cx: float, y: float) -> void:
	const COLUMNS := 4
	const CARD := Vector2(270,136)
	const GAP := 12
	var i := 0
	for landscape: String in Stage.ENVIRONMENTS:
		var col := i%COLUMNS
		var count := mini(COLUMNS,Stage.ENVIRONMENTS.size()-i+col)
		var x := cx+(col-(count-1)*.5)*(CARD.x+GAP)-CARD.x*.5
		var rect := Rect2(Vector2(x,y+(i/COLUMNS)*(CARD.y+GAP)),CARD)
		var chosen := stage.environment==landscape
		_choice(rect,"environment_"+landscape,chosen)
		var preview := Rect2(rect.position+Vector2(5,5),Vector2(260,96))
		draw_texture_rect(PREVIEWS[landscape],preview,false)
		var at := Vector2(rect.get_center().x,rect.end.y-11)
		_text(Stage.ENVIRONMENTS[landscape],at,18,GOLD if chosen else PALE,sans,true)
		i += 1


func _lighting_buttons(x: float, y: float) -> void:
	for i in 2:
		var night := i==1
		var rect := Rect2(x+i*122,y,112,44)
		var chosen := stage.night==night
		var fill := _choice(rect,"night" if night else "day",chosen)
		var tint := GOLD if chosen else PALE
		var at := rect.get_center()-Vector2(22 if night else 18,0)
		if night:
			draw_circle(at,8.,tint,true,-1.,true)
			draw_circle(at+Vector2(3,-3),7.,fill,true,-1.,true)
		else:
			draw_circle(at,4.5,tint,true,-1.,true)
			for ray in 8:
				var dir := Vector2.RIGHT.rotated(ray*TAU/8.)
				draw_line(at+dir*6.,at+dir*9.,tint,1.5,true)
		_text("Night" if night else "Day",rect.get_center()+Vector2(12,5),16,tint,sans,true)


func _footer_link(x: float, width: float, action: String, label: String, active := false, enabled := true) -> void:
	var box := Rect2(x,size.y-44,width,40)
	if enabled:
		hits[action] = box
	var color := GOLD if active or box.has_point(mouse) else MUTED
	_text(label,box.get_center()+Vector2(0,5),15,color if enabled else Color("697171"),sans,true)
	draw_line(Vector2(box.end.x,size.y-32),Vector2(box.end.x,size.y-16),EDGE)


func _audio_buttons(x: float) -> void:
	var divider := x+(268 if setup_open else 229)
	_footer_link(divider-92,92,"volume","Volume",volume_open)
	var box := Rect2(divider,size.y-44,46,40)
	hits["sound"] = box
	var at := box.get_center()
	var tint := GOLD if box.has_point(mouse) else MUTED
	draw_colored_polygon(PackedVector2Array([at+Vector2(-11,-4),at+Vector2(-7,-4),
		at+Vector2(-1,-9),at+Vector2(-1,9),at+Vector2(-7,4),at+Vector2(-11,4)]),tint)
	if table.sound:
		for radius in [6.,10.]:
			draw_arc(at,radius,-.82,.82,16,tint,1.7,true)
	else:
		for sign_x in [-1,1]:
			draw_line(at+Vector2(7+4*sign_x,-4),at+Vector2(7-4*sign_x,4),tint,1.8,true)


func _slider(key: String, x: float, y: float, width: float, fraction: float) -> void:
	var track := Rect2(x,y-16,width,32)
	hits[key] = track
	var active: bool = track.has_point(mouse) or table.pressed==key
	var knob := Vector2(x+width*fraction,y)
	draw_line(Vector2(x,y),Vector2(x+width,y),Color("475456"),4.)
	if fraction>0.:
		draw_line(Vector2(x,y),knob,GOLD,4.)
	draw_circle(knob,9. if active else 7.,PALE if active else GOLD,true,-1.,true)
	draw_circle(knob,3.,INK,true,-1.,true)


func _volume_slider(key: String, label: String, level: int, y: float) -> void:
	var x := volume_box.position.x+26
	var width := volume_box.size.x-52
	_text(label,Vector2(x,y-21),17,PALE,sans)
	var value := "%d%%" % level
	_text(value,Vector2(x+width-sans.get_string_size(value,0,-1,16).x,y-21),16,GOLD,sans)
	_slider(key,x,y,width,level/100.)


func _animation_mark(x: float, y: float, action: String, label: String) -> void:
	var box := Rect2(x-20,y+16,40,22)
	if not table.busy:
		hits[action] = box
	_text(label,Vector2(x,y+30),14,GOLD if box.has_point(mouse) else MUTED,sans,true)


func _animation_slider(cx: float, y: float) -> void:
	var x := cx-118.
	var width := 174.
	# Mark the original pace so it's easy to return to 1×.
	var normal := x+width*inverse_lerp(Stage.MIN_ANIMATION_SPEED,table.ANIMATION_OFF,1.)
	draw_line(Vector2(normal,y-6),Vector2(normal,y+6),MUTED,2.)
	_animation_mark(normal,y,"animation_normal","1×")
	_animation_mark(x+width,y,"animation_off","Off")
	var fraction := inverse_lerp(Stage.MIN_ANIMATION_SPEED,table.ANIMATION_OFF,table.animation_slider)
	_slider("animation_speed",x,y,width,fraction)
	var value := "Instant" if stage.skip_animations else "%.1f×" % stage.animation_speed
	_text(value,Vector2(cx+100,y+6),18,PALE,sans,true)


func _volume_popup() -> void:
	var left := size.x-WIDTH
	var height := 242.
	var y := size.y-FOOTER_HEIGHT-height
	volume_box = Rect2(left+19,y,WIDTH-32,height)
	# Keep the speaker accessible while the controls underneath are covered.
	hits.clear()
	draw_rect(Rect2(left+7,0,WIDTH-7,size.y),Color("04090b9c"))
	_audio_buttons(left)
	draw_rect(volume_box.grow(4),Color("02090b80"))
	draw_rect(volume_box,Color("172327"))
	draw_rect(volume_box,GOLD,false,1.)
	var x := volume_box.position.x+26
	_text("Volume",Vector2(x,y+36),23,PALE,serif)
	if not table.sound:
		_text("MUTED",Vector2(x+105,y+34),12,GOLD,caption)
	var close := Rect2(volume_box.end.x-48,y+5,42,42)
	hits["close_volume"] = close
	_text("×",close.get_center()+Vector2(0,7),24,GOLD if close.has_point(mouse) else MUTED,sans,true)
	draw_line(Vector2(x,y+51),Vector2(volume_box.end.x-26,y+51),EDGE)
	_volume_slider("music_volume","Music",table.music_volume,y+103)
	_volume_slider("effects_volume","Sound effects",table.effects_volume,y+165)
	draw_line(Vector2(x,y+192),Vector2(volume_box.end.x-26,y+192),EDGE)
	_text("♫",Vector2(x,y+223),19,GOLD,symbols)
	_text(table.current_track.tags.title,Vector2(x+27,y+223),18,PALE,serif)
	var skip := Rect2(volume_box.end.x-60,y+196,42,42)
	hits["skip_track"] = skip
	var c := skip.get_center()
	var hover := skip.has_point(mouse)
	draw_circle(c,17.,Color("29383b") if hover else Color("182429"),true,-1.,true)
	draw_circle(c,17.,GOLD if hover else EDGE,false,1.5,true)
	var tint := PALE if table.pressed=="skip_track" else GOLD
	draw_colored_polygon(PackedVector2Array([c+Vector2(-6,-7),c+Vector2(4,0),c+Vector2(-6,7)]),tint)
	draw_rect(Rect2(c+Vector2(5,-7),Vector2(2.5,14)),tint)


func _mode_buttons(x: float, y: float) -> void:
	for i in 2:
		var rect := Rect2(x+28+i*144,y,134,42)
		_button(rect,"campaign" if i==0 else "puzzles","")
		var at := rect.get_center()
		if i==0 and table.campaign:
			_text("Campaign",at+Vector2(0,-2),17,GOLD,serif,true)
			_text("%d / %d" % [table.campaign.wins,Campaign.TOTAL],at+Vector2(0,15),13,PALE,sans,true)
		else:
			_text("Campaign" if i==0 else "Puzzles",at+Vector2(0,6),19,GOLD,serif,true)


func _sidebar(x: float) -> void:
	var cx := x+WIDTH*.5
	var bottom := size.y
	draw_rect(Rect2(x,0,WIDTH,bottom),BG)
	draw_rect(Rect2(x,0,2,bottom),Color("aa8954"))
	draw_rect(Rect2(x+6,0,1,bottom),Color("514934"))
	_rook(Vector2(cx,36))
	_text("WARBANNER CHESS",Vector2(cx,87),25,PALE,title,true)
	if not volume_open:
		_audio_buttons(x)
	if table.lesson:
		_lesson_sidebar(x,table.lesson)
		return
	if setup_open:
		if not table.busy:
			if not table.in_campaign:
				_footer_link(x+20,78,"visuals","Visuals")
			_footer_link(x+98,78,"credits","Credits")
	elif table.in_campaign:
		if not table.in_archive:
			_footer_link(x+30,107,"main_menu","Main menu",false,not table.busy)
	else:
		_footer_link(x+59,78,"visuals","Visuals",false,not table.busy)
	if modal in ["new","openings","lan"]:
		_setup(x,cx)
		return
	if table.puzzle:
		_puzzle_sidebar(x,table.puzzle)
		return
	var mode := "LOCAL  •  TWO PLAYERS"
	if table.in_lan:
		mode = "LAN  •  YOU PLAY "+Chess.side(table.lan.side).to_upper()
	elif table.in_campaign:
		var prefix := ("REVIEW" if table.in_archive else "GAME")+" "+str(table.campaign_index+1)
		if table.challenge_game>0 and not table.in_archive:
			prefix = "CHALLENGE %d/2  •  %d" % [table.challenge_game,table.campaign_index+1]
		mode = "%s  •  ≈ %d ELO" % [prefix,table.campaign_level.elo]
	elif table.computer_side!=0:
		mode = "STOCKFISH  •  "+Stockfish.LEVELS[table.difficulty].name.to_upper()
	_text(mode,Vector2(cx,115),13,GOLD,caption,true)
	_turn(x)
	var learn: bool = _show_breakdown and table.can_learn()
	if _show_breakdown:
		_breakdown(x,learn)
	_ledger(x)
	var actions_end := bottom-FOOTER_HEIGHT
	var action_y := actions_end-40-MATCH_BUTTON_HEIGHT
	var flip_y := action_y-8-MATCH_BUTTON_HEIGHT
	if _show_breakdown:
		# Keep all four history rows at the minimum viewport height.
		_prisoners(x,flip_y-31,true)
	else:
		_prisoners(x,actions_end-257)
		draw_line(Vector2(x+30,actions_end-174),Vector2(x+WIDTH-30,actions_end-174),EDGE)
	if modal=="resume":
		if table.engine_missing and not table.busy:
			_text("Stockfish unavailable",Vector2(cx,actions_end-130),17,RED,sans,true)
			_button(Rect2(x+28,actions_end-100,134,48),"continue_local","Play locally")
			_button(Rect2(x+172,actions_end-100,134,48),"resume","Retry",true)
		else:
			if table.busy:
				_text("Preparing Stockfish…",Vector2(cx,actions_end-130),23,PALE,serif,true)
			else:
				_mode_buttons(x,actions_end-154)
			_button(Rect2(x+28,actions_end-100,278,48),"resume","Continue game",true)
		_button(Rect2(x+28,actions_end-40,278,40),"new","New game")
		return
	if table.in_campaign or table.in_lan:
		_button(Rect2(x+28,flip_y,278,MATCH_BUTTON_HEIGHT),"flip","⇄  Flip board")
	else:
		_button(Rect2(x+28,flip_y,134,MATCH_BUTTON_HEIGHT),"undo","↶  Undo",false,table.can_undo())
		_button(Rect2(x+172,flip_y,134,MATCH_BUTTON_HEIGHT),"flip","⇄  Flip board")
	var action := "campaign" if table.in_campaign else "new"
	var label := "Campaign" if table.in_campaign else "New game"
	var full := Rect2(x+28,action_y,278,MATCH_BUTTON_HEIGHT)
	var left := Rect2(x+28,action_y,134,MATCH_BUTTON_HEIGHT)
	var right := Rect2(x+172,action_y,134,MATCH_BUTTON_HEIGHT)
	if table.in_lan:
		if game.result.is_empty():
			_button(full,"resign","Resign",false,table.live_turn())
		else:
			_button(full,"lan_leave","Leave game",true)
	elif table.can_play_from_here():
		_button(left,"play_from_here","Play from here",not learn)
		_button(right,action,"‹ Campaign" if table.in_archive else label)
	elif game.result.is_empty():
		_button(left,"resign","Resign",false,table.live_turn())
		_button(right,action,label,true)
	else:
		_button(full,action,"Back to campaign" if table.in_archive else label,not learn)
	_text_button(Rect2(x+28,actions_end-40,134,40),"help","Controls")
	_text_button(Rect2(x+172,actions_end-40,134,40),"reset","Reset view")


func _menu_dialog(heading: String, dimensions: Vector2) -> Rect2:
	hits.clear()
	draw_rect(Rect2(Vector2.ZERO,size),Color("03080ac8"))
	var rect := Rect2((size-dimensions)*.5,dimensions)
	draw_rect(rect,BG)
	draw_rect(rect,GOLD,false,1.5)
	draw_rect(rect.grow(-7),EDGE,false,1)
	var top := rect.position.y
	var x := rect.position.x+40
	_rook(Vector2(size.x*.5,top+49))
	_text(heading,Vector2(size.x*.5,top+109),32,PALE,serif,true)
	draw_line(Vector2(x,top+136),Vector2(rect.end.x-40,top+136),EDGE)
	_diamond(Vector2(size.x*.5,top+136),5,GOLD)
	return rect


func _lan_dialog() -> void:
	var rect := _menu_dialog("Local network",Vector2(668,556))
	var top := rect.position.y
	var left := rect.position.x+40
	var cx := rect.get_center().x
	var host: bool = table.lan_hosting
	var addresses: PackedStringArray = table.lan_addresses
	var waiting: bool = table.lan.waiting
	if host or waiting:
		lan_address.hide()
	if waiting:
		var status := "Waiting for an opponent…" if host else "Connecting to host…"
		_text(status,Vector2(cx,top+198),25,PALE,serif,true)
		if host:
			var summary := "You play %s   ·   %s" % [Chess.side(table.lan_color),table.lan_time]
			_text(summary,Vector2(cx,top+233),18,GOLD,sans,true)
			var note := "Share your IPv4 address with the other player on this network."
			_text(note,Vector2(cx,top+289),17,MUTED,sans,true)
			if addresses.is_empty():
				_text("No local IPv4 address found.",Vector2(cx,top+334),18,RED,sans,true)
			for i in mini(12,addresses.size()):
				var row := i/3
				var columns := mini(3,addresses.size()-row*3)
				var x := cx+(i%3-(columns-1)*.5)*196
				_text(addresses[i],Vector2(x,top+334+row*32),20,PALE,sans,true)
		else:
			_text(lan_address.text.strip_edges(),Vector2(cx,top+249),21,GOLD,sans,true)
		_button(Rect2(cx-112,top+470,224,48),"cancel","Cancel")
		return
	_choice(Rect2(left,top+158,288,44),"lan_host",host)
	_choice(Rect2(cx+6,top+158,288,44),"lan_join",not host)
	_text("Host",Vector2(cx-150,top+186),19,GOLD if host else PALE,sans,true)
	_text("Join",Vector2(cx+150,top+186),19,PALE if host else GOLD,sans,true)
	var note := "The match starts when the other player joins."
	if host:
		_section(left-28,top+240,"PLAY AS")
		_color_choices(Vector2(left,top+254),table.lan_color)
		_section(left-28,top+333,"YOUR ADDRESS")
		var address := "No IPv4 address found" if addresses.is_empty() else addresses[0]
		_text(address,Vector2(left+139,top+373),21,PALE,sans,true)
		if addresses.size()>1:
			_text("More addresses after hosting",Vector2(left+139,top+401),16,MUTED,sans,true)
		_section(cx-12,top+240,"TIME CONTROL")
		_time_choices(Vector2(cx+16,top+254),table.lan_time,3,Vector2(95,41))
	else:
		_text("Join a player on the same network.",Vector2(cx,top+258),22,PALE,serif,true)
		_text("HOST’S IPv4 ADDRESS",Vector2(cx,top+307),13,GOLD,caption,true)
		var field := Rect2(cx-177,top+325,354,52)
		draw_rect(field,INK)
		draw_rect(field,GOLD if lan_address.has_focus() else EDGE,false)
		lan_address.position = field.position
		lan_address.size = field.size
		if not lan_address.visible:
			lan_address.show()
			lan_address.grab_focus()
			lan_address.edit()
		note = "The host chooses the colors and time control."
	var failed: bool = not table.lan_error.is_empty()
	_text(table.lan_error if failed else note,Vector2(cx,top+448),17,RED if failed else MUTED,sans,true)
	_button(Rect2(cx-232,top+470,224,48),"cancel","Back")
	_button(Rect2(cx+8,top+470,224,48),"lan_connect","Host game" if host else "Join game",true)


func _opening_dialog() -> void:
	var side: int = -table.menu_color
	var ids := [""]
	for id: String in OpeningBook.OPENINGS:
		if OpeningBook.OPENINGS[id].side==side:
			ids.append(id)
	var rect := _menu_dialog("Computer opening   ·   "+Chess.side(side),Vector2(866,320+ids.size()*48))
	var left := rect.position.x+40
	var cx := rect.get_center().x
	var top := rect.position.y+172
	_text("OPENING",Vector2(left+44,top),13,GOLD,caption)
	_text("MAIN LINE",Vector2(left+286,top),13,GOLD,caption)
	for i in ids.size():
		var id: String = ids[i]
		var box := Rect2(left,top+12+i*48,rect.size.x-80,42)
		var chosen: bool = id==table.menu_opponent_opening
		_choice(box,"opening_"+id,chosen)
		var mark := box.position+Vector2(22,21)
		draw_arc(mark,7,0,TAU,32,GOLD if chosen else EDGE,1.5,true)
		if chosen:
			draw_circle(mark,4,GOLD,true,-1.,true)
		var label: String = NO_OPENING if id.is_empty() else OpeningBook.OPENINGS[id].name
		_text(label,box.position+Vector2(44,27),18,GOLD if chosen else PALE,sans)
		if not _opening_previews.has(id):
			_opening_previews[id] = "Stockfish chooses from the first move." if id.is_empty() else OpeningBook.preview(id)
		_text(_opening_previews[id],box.position+Vector2(286,27),17,PALE if chosen else MUTED,sans)
	var note := "Stockfish takes over on %s after its fifth move or if you leave the supported lines."
	_text(note % Stockfish.LEVELS[table.menu_level].name,Vector2(cx,rect.end.y-104),17,MUTED,sans,true)
	_button(Rect2(cx-101,rect.end.y-78,202,46),"cancel","Back")


func _puzzle_dialog() -> void:
	var book: PuzzleBook = table.puzzles
	var rect := _menu_dialog("Chess puzzles",Vector2(924,726))
	var left := rect.position.x+40
	var top := rect.position.y
	var cx := rect.get_center().x
	var right := rect.end.x-40
	var values := [str(book.rating),str(book.streak),str(book.best),"%d / 10,000" % book.solved]
	for i in 4:
		var x := left+105.5+211*i
		_text(["YOUR RATING","STREAK","BEST STREAK","SOLVED"][i],Vector2(x,top+168),13,GOLD,caption,true)
		_text(values[i],Vector2(x,top+201),26,PALE,serif,true)
		if i:
			draw_line(Vector2(x-106,top+157),Vector2(x-106,top+204),EDGE)

	var today := book.daily()
	var daily_solved := not today.is_empty() and book.is_solved(today[0])
	var count: int = table.personal.entries.size()
	var saved := "1 puzzle" if count==1 else "%d puzzles" % count
	for i in 2:
		var box := Rect2(left+i*426,top+226,418,74)
		draw_rect(box,Color("1e282a"))
		draw_rect(box,EDGE,false)
		var at := box.position
		_king(at+Vector2(37,37),i==0,21)
		_text("Daily puzzle" if i==0 else "My mistakes",at+Vector2(74,33),23,PALE,serif)
		var note := "Already solved" if daily_solved else "New every day"
		var highlight := daily_solved if i==0 else count>0
		_text(note if i==0 else saved,at+Vector2(75,56),16,GOLD if highlight else MUTED,sans)
		var button := Rect2(at+Vector2(258,14),Vector2(144,46))
		if i==0:
			_button(button,"puzzle_daily","Replay daily" if daily_solved else "Play daily",false,not today.is_empty())
		else:
			_button(button,"puzzle_personal","View list")

	_section(left-30,top+335,"DIFFICULTY")
	var step := (right-left+8)/PuzzleBook.LEVELS.size()
	var ranges := ["Any rating","Under 1000","1000–1399","1400–1799","1800–2199","2200+","Near %d" % book.rating]
	for i in PuzzleBook.LEVELS.size():
		var box := Rect2(left+i*step,top+350,step-8,60)
		var chosen := i==book.level
		_choice(box,"puzzle_level_"+str(i),chosen)
		_text(PuzzleBook.LEVELS[i],box.get_center()+Vector2(0,-3),18,GOLD if chosen else PALE,sans,true)
		_text(ranges[i],box.get_center()+Vector2(0,18),14,MUTED,sans,true)
	_section(left-30,top+446,"THEME")
	var i := 0
	for key: String in PuzzleBook.THEMES:
		var box := Rect2(left+i%4*213,top+461+i/4*47,205,39)
		var chosen := book.theme==key
		_choice(box,"puzzle_theme_"+key,chosen)
		_text(PuzzleBook.THEMES[key],box.get_center()+Vector2(0,6),17,GOLD if chosen else PALE,sans,true)
		i += 1
	var count_label := "%s matching puzzles" % ("10,000" if book.count==10000 else str(book.count))
	if table.puzzle_error:
		count_label = "Could not load puzzle"
	elif book.count==0:
		count_label = "No matching puzzles"
	elif book.level==PuzzleBook.ADAPTIVE:
		count_label = "Target %d–%d   ·   Adjusts with your rating" % [
			book.rating-PuzzleBook.RATING_WINDOW,book.rating+PuzzleBook.RATING_WINDOW]
	elif book.count==1:
		count_label = "1 matching puzzle"
	_text(count_label,Vector2(left,top+621),17,RED if table.puzzle_error else MUTED,sans)
	_toggle(right-306,top+598,"puzzle_auto_advance","Auto-advance",table.puzzle_auto_advance)
	_button(Rect2(cx-245,top+641,234,48),"cancel","Back")
	_button(Rect2(cx+11,top+641,234,48),"puzzle_play","Play puzzle",true,book.count>0)


func _personal_rows(left: float, top: float) -> void:
	var entries: Array = table.personal.entries
	var target: int = table.personal.TARGET
	var first: int = table.personal_page*PERSONAL_PAGE_SIZE
	_text("SIDE",Vector2(left+56,top),13,GOLD,caption)
	_text("ORIGINAL MOVE",Vector2(left+171,top),13,GOLD,caption)
	_text("GRADE",Vector2(left+378,top),13,GOLD,caption)
	_text("SOLVES",Vector2(left+548,top),13,GOLD,caption)
	for i in range(first,mini(first+PERSONAL_PAGE_SIZE,entries.size())):
		var item: Dictionary = entries[i]
		var box := Rect2(left,top+13+(i-first)*48,844,42)
		_button(box,"personal_play_"+str(i),"")
		var at := box.position+Vector2(0,21)
		_king(at+Vector2(29,0),item.turn==1,13)
		_text(Chess.side(item.turn),at+Vector2(56,6),17,PALE,sans)
		var move := "%d%s %s" % [item.fullmove,"." if item.turn==1 else "...",item.san]
		_text(move,at+Vector2(171,6),18,PALE,sans)
		_grade_mark(at+Vector2(355,0),item.grade)
		_text(item.grade,at+Vector2(378,6),17,GRADE_COLORS[item.grade],sans)
		for j in target:
			draw_rect(Rect2(at+Vector2(548+28*j,-3),Vector2(23,6)),GOLD if j<item.solves else EDGE)
		_text("%d / %d" % [item.solves,target],at+Vector2(650,6),17,PALE,sans)
		_text("Play  ›",at+Vector2(786,6),18,GOLD,sans,true)


func _personal_dialog() -> void:
	var count: int = table.personal.entries.size()
	var rect := _menu_dialog("My mistakes",Vector2(924,726 if count else 486))
	var left := rect.position.x+40
	var cx := rect.get_center().x
	var top := rect.position.y
	var rule: String = "Solve each unrated puzzle %d times without hints to remove it from this list." % table.personal.TARGET
	var selection := "A mistake or blunder qualifies only if one move beats every alternative by at least 1.5 pawns."
	if count:
		_text(rule,Vector2(cx,top+172),20,PALE,serif,true)
		_text(selection,Vector2(cx,top+201),17,MUTED,sans,true)
		_personal_rows(left,top+237)
	else:
		_king(Vector2(cx-44,top+196),true,24)
		_diamond(Vector2(cx,top+196),4,GOLD)
		_king(Vector2(cx+44,top+196),false,24)
		_text("Your list is empty",Vector2(cx,top+267),25,PALE,serif,true)
		_text(selection,Vector2(cx,top+302),17,MUTED,sans,true)
		_text(rule,Vector2(cx,top+331),17,MUTED,sans,true)
	var error: String = table.personal_error
	if error.is_empty() and table.personal.save_failed:
		error = "Could not save your puzzles"
	if table.busy or not error.is_empty():
		_text("Preparing Stockfish…" if table.busy else error,Vector2(cx,rect.end.y-110),17,GOLD if table.busy else RED,sans,true)
	var y := rect.end.y-85
	var paged := count>PERSONAL_PAGE_SIZE
	if count>1:
		var start := left if paged else cx-208
		var width := 182 if paged else 202
		_button(Rect2(start,y,width,48),"cancel","Back to puzzles",false,not table.busy)
		_button(Rect2(start+width+12,y,width,48),"personal_random","Play random",true)
	else:
		_button(Rect2(cx-101,y,202,48),"cancel","Back to puzzles",false,not table.busy)
	if paged:
		var page: int = table.personal_page
		var pages := ceili(float(count)/PERSONAL_PAGE_SIZE)
		_button(Rect2(left+406,y,138,48),"personal_prev","‹  Previous",false,page>0)
		_text("Page %d of %d" % [page+1,pages],Vector2(left+625,y+30),17,PALE,sans,true)
		_button(Rect2(left+706,y,138,48),"personal_next","Next  ›",false,page+1<pages)


func _practice_turn(x: float, side: int, status: String, note: String, solved: bool) -> void:
	var box := Rect2(x+24,147,WIDTH-48,84)
	draw_rect(box,Color("1e282a"))
	draw_rect(box,Color("514e40"),false)
	_king(Vector2(x+61,189),side==1,24)
	_text(status,Vector2(x+101,187),23,GREEN if solved else PALE,serif)
	_text(note,Vector2(x+102,211),16,MUTED,sans)


func _practice_progress(x: float, label: String, filled: int, total: int) -> void:
	_section(x,270,label)
	var step := 284./total
	for i in total:
		draw_rect(Rect2(x+28+i*step,288,step-6,5),GOLD if i<filled else EDGE)


func _lesson_move(x: float, y: float, san: String, grade: String) -> void:
	_text(san,Vector2(x+90,y),23,PALE,serif,true)
	_grade_mark(Vector2(x+181,y-7),grade)
	_text(grade,Vector2(x+202,y),19,GRADE_COLORS[grade],sans)


func _lesson_reply(cx: float, y: float, side: int, san: String) -> void:
	var action := " can mate with " if san.ends_with("#") else " can play "
	_text(Chess.side(side)+action+san,Vector2(cx,y),17,MUTED,sans,true)


func _lesson_sidebar(x: float, lesson: MistakeReview) -> void:
	var cx := x+WIDTH*.5
	var original := lesson.original
	var total := lesson.plies.size()
	var personal: bool = not table.personal_entry.is_empty()
	_text("MY MISTAKES  •  UNRATED" if personal else "LEARN FROM YOUR MISTAKES",Vector2(cx,115),13,GOLD,caption,true)
	var status := Chess.side(original.turn)+" to move"
	var note := "Move "+str(original.fullmove)
	if lesson.solved:
		status = "Position solved"
		note = Chess.side(original.turn)+"   ·   "+note
	elif original.check:
		note += "   ·   Check"
	_practice_turn(x,original.turn,status,note,lesson.solved)

	if personal:
		var solves: int = table.personal_entry.solves
		var target: int = table.personal.TARGET
		_practice_progress(x,"SOLVES   %d / %d" % [solves,target],solves,target)
		var progress := "Only solves without hints count."
		var tint := MUTED
		if table.personal.save_failed:
			progress = "Could not save puzzle progress"
			tint = RED
		elif solves>=target:
			progress = "Removed from My mistakes"
			tint = GREEN
		elif table.personal_hinted:
			progress = "Hint used. Retry without a hint."
			tint = GOLD
		elif lesson.solved:
			progress = "Solved without a hint"
			tint = GREEN
		_text(progress,Vector2(cx,323),17,tint,sans,true)
	else:
		_practice_progress(x,"POSITION %d OF %d" % [lesson.index+1,total],lesson.completed,total)
		_text("%d of %d solved" % [lesson.completed,total],Vector2(cx,323),17,MUTED,sans,true)
	_section(x,360,"ORIGINAL MOVE")
	_lesson_move(x,398,original.san,original.grade)
	if not lesson.original_reply.is_empty():
		_lesson_reply(cx,425,-original.turn,lesson.original_reply)
	_section(x,460,"YOUR MOVE")
	if table.busy and not lesson.solved:
		_text("Checking your move…",Vector2(cx,500),21,GOLD,serif,true)
	elif lesson.grade==Stockfish.UNAVAILABLE:
		_text("Stockfish unavailable",Vector2(cx,500),21,RED,serif,true)
		var retry := "Try again or return to the list." if personal else "Try again or return to review."
		_text(retry,Vector2(cx,532),17,MUTED,sans,true)
	elif lesson.attempt.is_empty():
		_text("Find a better move",Vector2(cx,500),21,PALE,serif,true)
		_text("Good, Best or Brilliant all count.",Vector2(cx,532),17,MUTED,sans,true)
	else:
		_lesson_move(x,500,lesson.attempt,lesson.grade)
		var feedback := "Well played!" if lesson.solved else "Try again"
		var show_reply: bool = not lesson.reply.is_empty() and lesson.attempt!=original.san
		if show_reply:
			_lesson_reply(cx,527,-original.turn,lesson.reply)
		_text(feedback,Vector2(cx,555 if show_reply else 532),18,GREEN if lesson.solved else PALE,sans,true)

	var bottom := size.y-FOOTER_HEIGHT
	_text("F1   Controls" if lesson.solved else "H   Hint       F1   Controls",Vector2(cx,bottom-10),15,MUTED,sans,true)
	if personal:
		_personal_actions(x,bottom,lesson.solved)
		return
	_threat_toggle(x,bottom-260)
	_prisoners(x,bottom-202,true)
	draw_line(Vector2(x+30,bottom-155),Vector2(x+WIDTH-30,bottom-155),EDGE)
	_button(Rect2(x+28,bottom-136,134,42),"flip","Flip board")
	_button(Rect2(x+172,bottom-136,134,42),"reset","Reset view")
	if lesson.index+1<total:
		_button(Rect2(x+28,bottom-84,160,46),"lesson_exit","Back to review")
		_button(Rect2(x+198,bottom-84,108,46),"lesson_next","Next" if lesson.solved else "Skip",lesson.solved)
	else:
		_button(Rect2(x+28,bottom-84,278,46),"lesson_exit","Back to review",lesson.solved)


func _personal_actions(x: float, bottom: float, solved: bool) -> void:
	var more: bool = table.has_next_personal()
	var retired: bool = table.personal_entry.solves>=table.personal.TARGET
	_toggle(x,bottom-250,"puzzle_auto_advance","Auto-advance",table.puzzle_auto_advance)
	draw_line(Vector2(x+30,bottom-206),Vector2(x+WIDTH-30,bottom-206),EDGE)
	_button(Rect2(x+28,bottom-194,134,46),"flip","Flip board")
	_button(Rect2(x+172,bottom-194,134,46),"reset","Reset view")
	if not retired:
		_button(Rect2(x+28,bottom-137,134 if more else 278,42),"personal_replay","Replay" if solved else "Retry",
			solved and not more,solved or table.personal_hinted)
	if more:
		var rect := Rect2(x+28 if retired else x+172,bottom-137,278 if retired else 134,42)
		_advance_button(rect,"lesson_next",solved)
	elif retired:
		_text("All puzzles cleared",Vector2(x+WIDTH*.5,bottom-110),20,GREEN,serif,true)
	_button(Rect2(x+28,bottom-84,278,46),"lesson_exit","Back to list",retired and not more)


func _advance_button(rect: Rect2, action: String, solved: bool) -> void:
	_button(rect,action,"Next puzzle" if solved else "Skip puzzle",solved)
	if table.puzzle_advance_progress>0.:
		draw_rect(Rect2(rect.position.x+1,rect.end.y-5,(rect.size.x-2)*table.puzzle_advance_progress,4),INK)


func _puzzle_next_button(rect: Rect2, puzzle: Puzzle) -> bool:
	if not puzzle.book.has_next(puzzle.row):
		return false
	_advance_button(rect,"puzzle_next",puzzle.solved)
	return true


func _puzzle_sidebar(x: float, puzzle: Puzzle) -> void:
	var book := puzzle.book
	var cx := x+WIDTH*.5
	var rating := int(puzzle.row[3])
	var level: String = PuzzleBook.LEVELS[PuzzleBook.level_for(rating)]
	var mode := "ADAPTIVE PUZZLES" if book.level==PuzzleBook.ADAPTIVE else "PUZZLES"
	_text("DAILY PUZZLE" if puzzle.daily else mode,Vector2(cx,115),13,GOLD,caption,true)
	var status := Chess.side(puzzle.side)+" to move"
	var note := "%s   ·   %d" % [level,rating]
	if puzzle.solved:
		status = "Puzzle solved"
	elif table.busy:
		status = Chess.side(game.turn)+" moves"
	elif game.check:
		note += "   ·   Check"
	_practice_turn(x,puzzle.side,status,note,puzzle.solved)

	var done := game.history.size()/2
	_practice_progress(x,"SOLUTION",done,puzzle.line.size()/2)
	var feedback := "Find the best move"
	var color := PALE
	if puzzle.solved:
		feedback = puzzle.theme_label if puzzle.theme_label!="" else "Well played"
		if game.reason=="Checkmate":
			feedback = "Checkmate"
		color = GREEN
	elif not puzzle.mistake.is_empty():
		feedback = puzzle.mistake+"   ·   Try again"
		color = RED
	elif not table.hint_move.is_empty():
		feedback = "Follow the highlighted move"
		color = GOLD
	elif done:
		feedback = "Correct" if table.busy else "Correct   ·   Keep going"
		color = GREEN
	_text(feedback,Vector2(cx,333),21,color,serif,true)
	var last: String = game.history.back().san
	_text("Last move   "+last,Vector2(cx,364),17,MUTED,sans,true)
	_text("Lichess   ·   #"+puzzle.row[0],Vector2(cx,394),15,MUTED,sans,true)

	_section(x,432,"YOUR PROGRESS")
	var points := str(book.rating)
	if puzzle.change:
		points += "  (%+d)" % puzzle.change
	for i in 3:
		var y := 460+i*26
		_text(["Puzzle rating","Streak","Best streak"][i],Vector2(x+31,y),17,MUTED,sans)
		var value: String = [points,str(book.streak),str(book.best)][i]
		_text(value,Vector2(x+WIDTH-31-sans.get_string_size(value,0,-1,18).x,y),18,PALE,sans)
	var explanation := "A mistake or hint costs rating points."
	if book.save_failed:
		explanation = "Could not save puzzle progress"
	elif puzzle.solved:
		explanation = "Practice complete" if puzzle.practice else "Solved on your first try"
	elif puzzle.practice:
		explanation = "Practice   ·   No further rating changes"
	_text(explanation,Vector2(cx,541),16,RED if book.save_failed else GOLD,sans,true)

	var bottom := size.y-FOOTER_HEIGHT
	_toggle(x,bottom-284,"opening","Show named positions",table.show_opening)
	_toggle(x,bottom-250,"puzzle_auto_advance","Auto-advance",table.puzzle_auto_advance)
	draw_line(Vector2(x+30,bottom-206),Vector2(x+WIDTH-30,bottom-206),EDGE)
	var more := _puzzle_next_button(Rect2(x+28,bottom-194,278,48),puzzle)
	if not more:
		_text("Only puzzle in this selection",Vector2(cx,bottom-164),16,MUTED,sans,true)
	_button(Rect2(x+28,bottom-136,134,42),"puzzle_replay","Replay" if puzzle.solved else "Retry",false,done>0 or puzzle.practice)
	_button(Rect2(x+172,bottom-136,134,42),"flip","Flip board")
	_button(Rect2(x+28,bottom-84,278,42),"puzzle_menu","Back to puzzles",not more)
	_text("F1   Controls" if puzzle.solved else "H   Hint       F1   Controls",Vector2(cx,bottom-12),15,MUTED,sans,true)


func _army_row_width() -> float:
	var row_width := -ARMY_GAP
	for army: String in Stage.ARMIES:
		row_width += _army_width(army)+ARMY_GAP
	return row_width


func _campaign_dialog() -> void:
	var setup := modal=="campaign_setup"
	var run: Campaign = table.campaign
	var finished: bool = table.in_campaign and not game.result.is_empty()
	var won: bool = finished and game.winner==-table.computer_side
	var heading := "Campaign"
	if setup:
		heading = "New campaign"
	elif run.wins==Campaign.TOTAL:
		heading = "Campaign complete"
	elif finished:
		var outcome := "Victory" if won else ("Draw" if game.winner==0 else "Defeat")
		heading = "%s   ·   Game %d" % [outcome,table.campaign_index+1]
		if table.challenge_game>0:
			if won:
				heading = "Challenge   ·   First game won" if table.challenge_game==1 else "Challenge complete   ·   Both games won"
			else:
				heading = "Challenge failed   ·   %s in game %d" % [outcome.to_lower(),table.campaign_index+1]
	elif run.challenge>=0:
		heading = "Challenge   ·   Game %d of 2" % run.challenge_game
	const COLUMN_WIDTH := 176
	const ROW_LABEL := 112
	var columns := Campaign.CHAPTERS.size()
	var rect := _menu_dialog(heading,Vector2(52+ROW_LABEL+columns*COLUMN_WIDTH,840))
	var cx := rect.get_center().x
	var top := rect.position.y
	var subtitle := "%d games   •   %d per area on each difficulty   •   Stockfish from ≈ %d to %d Elo" % [
		Campaign.TOTAL,Campaign.PER_CHAPTER,Stockfish.CAMPAIGN_MIN_ELO,Stockfish.CAMPAIGN_MAX_ELO]
	if not setup:
		subtitle = "%d / %d completed      •      %s      •      %s" % [run.wins,Campaign.TOTAL,ARMY_LABELS[run.army],run.preset]
		if run.challenge_game==2:
			subtitle = "%d / %d completed      •      Win game %d as %s to complete the challenge." % [
				run.wins,Campaign.TOTAL,run.current+1,Chess.side(run.game_step(run.current).side)]
		elif finished and table.challenge_game>0 and not won:
			subtitle = "%d / %d completed      •      No progress awarded. Retry the challenge from the first game." % [
				run.wins,Campaign.TOTAL]
	_text(subtitle,Vector2(cx,top+169),20,PALE,sans,true)

	var left := rect.position.x+26
	var grid := left+ROW_LABEL
	_text("DIFFICULTY",Vector2(left+50,top+294),13,MUTED,caption,true)
	for i in columns:
		var chapter: Dictionary = Campaign.CHAPTERS[i]
		var at := Vector2(grid+(i+.5)*COLUMN_WIDTH,top+187)
		var image := Rect2(at-Vector2(83,0),Vector2(166,61))
		var active: bool = not setup and run.current<Campaign.TOTAL and run.current%Campaign.PER_TIER/Campaign.PER_CHAPTER==i
		draw_texture_rect(PREVIEWS[chapter.environment],image,false)
		draw_rect(image,GOLD if active else EDGE,false,2. if active else 1.)
		_text(ARMY_LABELS[chapter.army],at+Vector2(0,86),20,GOLD if active else PALE,serif,true)
		_text(Stage.ENVIRONMENTS[chapter.environment],at+Vector2(0,107),15,MUTED,sans,true)

	var hovered := -1
	for tier in Campaign.TIERS.size():
		var first := tier*Campaign.PER_TIER
		var y := top+309+tier*(41 if setup else 111)
		var current := not setup and run.current>=first and run.current<first+Campaign.PER_TIER
		var label := Vector2(left+50,y+(23 if setup else 43))
		_text(Campaign.TIERS[tier],label,21,GOLD if current else PALE,serif,true)
		if not setup:
			_text("%d–%d" % [first+1,first+Campaign.PER_TIER],label+Vector2(0,23),15,MUTED,sans,true)
			if tier>0:
				draw_line(Vector2(left,y-8),Vector2(rect.end.x-26,y-8),EDGE)
		for i in columns:
			var start := first+i*Campaign.PER_CHAPTER
			var at := Vector2(grid+i*COLUMN_WIDTH+5,y)
			_campaign_target(Rect2(at,Vector2(166,34 if setup else 30)),start,run,setup)
			if not setup:
				var hit := _campaign_chapter(at+Vector2(0,35),start,run,won)
				if hit>=0:
					hovered = hit
	if setup:
		_text("YOUR ARMY",Vector2(cx,top+460),13,GOLD,caption,true)
		_army_choices(Vector2(cx-_army_row_width()*.5,top+475),0)
		_text("TIME CONTROL",Vector2(cx,top+550),13,GOLD,caption,true)
		_time_choices(Vector2(cx-441,top+565),table.campaign_time,6,Vector2(148,44))
		_text("Start with the Celts on Easy or challenge a later section. Your army and clock stay fixed.",
			Vector2(cx,top+686),18,PALE,sans,true)
		var note := "No undo. Hints and grades are available in postgame review. Lighting changes every two games."
		if run:
			note = "Starting over will replace your saved campaign."
		_text(note,Vector2(cx,top+716),16,RED if run else MUTED,sans,true)
	else:
		_campaign_details(Vector2(cx,top+662),hovered,run.current)
	_campaign_actions(Vector2(cx,top+760),setup,finished,won)


func _campaign_target(box: Rect2, start: int, run: Campaign, setup: bool) -> void:
	var rating := "%d Elo" % Campaign.step(start).elo
	var label := rating
	var color := MUTED
	if (start>0 if setup else run.can_challenge(start)):
		_button(box,"challenge_"+str(start),"")
		label = "Challenge  ·  "+rating
		color = GOLD
	elif setup:
		label = "Start  ·  "+rating
		color = GOLD
	elif start+Campaign.PER_CHAPTER<=run.wins:
		label = "Completed"
		color = GREEN
	elif run.current>=start and run.current<start+Campaign.PER_CHAPTER:
		label = "Current"
		color = GOLD
	_text(label,box.get_center()+Vector2(0,5),15,color,sans,true)


func _campaign_chapter(at: Vector2, start: int, run: Campaign, won: bool) -> int:
	# On victory the gold tile settles into the completed row as the next tile lights up.
	var transition := smoothstep(.12,.86,_progress_time) if won else 1.
	var hovered := -1
	for i in Campaign.PER_CHAPTER:
		var index := start+i
		var box := Rect2(at+Vector2(i%5,i/5)*Vector2(34,32),Vector2(30,29))
		var fill := Color("22453b") if index<run.wins else Color("202a2e")
		var ink := GREEN if index<run.wins else Color("899295")
		var highlight := 0.
		if index==run.current:
			highlight = transition
		elif won and index==table.campaign_index:
			highlight = 1.-transition
		var recorded := run.can_review(index)
		if recorded:
			hits["review_"+str(index)] = box
			if box.has_point(mouse):
				fill = Color("30604f")
		draw_rect(box,fill.lerp(GOLD,highlight))
		if run.challenge_game==2 and index==run.challenge:
			draw_rect(box,GOLD,false,1.)
		if box.has_point(mouse):
			draw_rect(box,GOLD if recorded else PALE,false,1.)
			hovered = index
		ink = ink.lerp(INK,highlight)
		_text(str(index+1),box.get_center()+Vector2(0,5),15,ink,sans,true)
		if recorded:
			draw_line(box.position+Vector2(6,25),box.position+Vector2(24,25),ink,2.)
	return hovered


func _campaign_details(at: Vector2, hovered: int, current: int) -> void:
	for i in 3:
		var point := at+Vector2(i*138-332,0)
		var color: Color = [GREEN,GOLD,Color("899295")][i]
		draw_rect(Rect2(point-Vector2(7,12),Vector2(14,14)),color)
		_text(["Completed","Current","Locked"][i],point+Vector2(16,0),16,PALE,sans)
	_text("Click an underlined game to review",at+Vector2(65,0),16,PALE,sans)
	if hovered<0 and current==Campaign.TOTAL:
		_text("You defeated all seven armies on all three difficulties.",at+Vector2(0,52),24,GOLD,serif,true)
		return
	var index := hovered if hovered>=0 else current
	var step: Dictionary = table.campaign.game_step(index)
	var tier: String = Campaign.TIERS[step.tier] if step.tier>=0 else "Original schedule"
	var detail := "Game %d     •     %s     •     You play %s     •     %s     •     %s     •     ≈ %d Elo" % [
		index+1,tier,Chess.side(step.side),ARMY_LABELS[step.army],"Night" if step.night else "Day",step.elo]
	if index<table.campaign.wins:
		detail += "     •     Click to review" if table.campaign.can_review(index) else "     •     No moves saved"
	elif table.campaign.challenge_game==2 and index==table.campaign.challenge:
		detail += "     •     First win pending"
	_text(detail,at+Vector2(0,52),21,GOLD if index==current else PALE,serif,true)


func _campaign_actions(at: Vector2, setup: bool, finished: bool, won: bool) -> void:
	if table.busy:
		hits.clear()
		_text("Preparing Stockfish…",at+Vector2(0,29),22,PALE,serif,true)
		return
	var left := Rect2(at+Vector2(-224,0),Vector2(214,48))
	var right := Rect2(at+Vector2(10,0),Vector2(214,48))
	var run: Campaign = table.campaign
	if table.engine_missing:
		_text("Stockfish unavailable",at+Vector2(0,-9),16,RED,sans,true)
	elif table.save_failed:
		_text("Could not save game",at+Vector2(0,-9),16,RED,sans,true)
	if setup:
		_button(left,"cancel","Back")
		_button(right,"campaign_play","Replace campaign" if run else "Start campaign",true)
		return
	var playing: bool = table.in_campaign
	var complete := run.wins==Campaign.TOTAL
	if not complete and (finished or not playing):
		left.position.x -= 117
		right.position.x += 117
		var label := "Continue game" if not run.match_data.is_empty() else "Play game %d" % (run.current+1)
		if run.challenge>=0:
			label = "Play second game" if run.challenge_game==2 and run.match_data.is_empty() else "Continue challenge"
		elif finished and table.campaign_index>run.wins:
			label = "Return to game %d" % (run.wins+1)
		elif finished:
			label = "Next game" if won else "Retry game"
		_button(right,"campaign_play",label,true)
		right.position.x -= 234
	if playing:
		_button(left,"main_menu","Main menu",complete)
		if finished:
			_button(right,"campaign_review","Review game")
		else:
			_button(right,"cancel","Return to game",true)
	else:
		_button(left,"cancel","Back")
		_button(right,"new_campaign","New campaign",complete)


func _challenge_dialog() -> void:
	var index: int = table.challenge_target
	var step := Campaign.step(index)
	var second := Campaign.step(index+1)
	var setup: bool = table.challenge_from_setup
	var army: String = table.campaign_army if setup else table.campaign.army
	var preset: String = table.campaign_time if setup else table.campaign.preset
	var first: int = 1 if setup else table.campaign.wins+1
	var rect := _menu_dialog("%s challenge   ·   Games %d–%d" % [
		Campaign.TIERS[step.tier],index+1,index+2],Vector2(792,634))
	var center := Vector2(rect.get_center().x,rect.position.y)
	var image := Rect2(center+Vector2(-210,157),Vector2(420,155))
	draw_texture_rect(PREVIEWS[step.environment],image,false)
	draw_rect(image,EDGE,false,1.)
	var title_line := "%s   •   %s   •   %s" % [ARMY_LABELS[step.army],
		Stage.ENVIRONMENTS[step.environment],"Night" if step.night else "Day"]
	_text(title_line,center+Vector2(0,345),22,GOLD,serif,true)
	_text("Your pieces  ·  %s        Time control  ·  %s" % [ARMY_LABELS[army],preset],
		center+Vector2(0,376),18,PALE,sans,true)
	_text("Game %d as White  ·  ≈ %d Elo        Game %d as Black  ·  ≈ %d Elo" % [
		index+1,step.elo,index+2,second.elo],center+Vector2(0,420),19,GOLD,sans,true)
	_text("Win both to complete games %d–%d." % [first,index+2],center+Vector2(0,458),18,PALE,sans,true)
	_text("A loss or draw resets the challenge and returns you to game %d." % first,
		center+Vector2(0,486),17,PALE,sans,true)
	center.y += 52
	var replace: bool = setup and table.campaign!=null
	if table.busy:
		_text("Preparing Stockfish…",center+Vector2(0,531),22,PALE,serif,true)
		return
	if table.engine_missing:
		_text("Stockfish unavailable",center+Vector2(0,465),17,RED,sans,true)
	elif replace:
		_text("This will replace your saved campaign.",center+Vector2(0,465),17,RED,sans,true)
	_button(Rect2(center+Vector2(-240,500),Vector2(230,48)),"cancel","Back")
	_button(Rect2(center+Vector2(10,500),Vector2(230,48)),"campaign_play",
		"Replace campaign" if replace else "Start challenge",true)


func _visuals_dialog() -> void:
	var rect := _menu_dialog("Visuals",Vector2(40+110+_army_row_width()+40,800))
	var x := rect.position.x+40
	var top := rect.position.y
	var cx := rect.get_center().x
	_text("ARMIES",Vector2(cx,top+166),13,GOLD,caption,true)
	for i in 2:
		var team := 1 if i==0 else -1
		var y := top+184+i*54
		_king(Vector2(x+16,y+22),team==1,14)
		_text(Chess.side(team),Vector2(x+44,y+28),18,PALE,sans)
		_army_choices(Vector2(x+110,y),team)
	_text("ENVIRONMENT",Vector2(cx,top+313),13,GOLD,caption,true)
	_environment_choices(cx,top+329)
	# Align the four settings with the environment cards above.
	var random_center := cx-423
	var lighting_center := cx-141
	var board_center := cx+141
	var speed_center := cx+423
	_text("ARMIES, ENVIRONMENT & LIGHTING",Vector2(random_center,top+644),13,GOLD,caption,true)
	_toggle(random_center-WIDTH*.5,top+665,"random_visuals","Random for new games",table.random_visuals)
	_text("LIGHTING",Vector2(lighting_center,top+644),13,GOLD,caption,true)
	_lighting_buttons(lighting_center-117,top+660)
	_text("BOARD",Vector2(board_center,top+644),13,GOLD,caption,true)
	_toggle(board_center-WIDTH*.5,top+665,"coordinates","Show coordinates",table.show_coordinates)
	_text("PIECE ANIMATION",Vector2(speed_center,top+644),13,GOLD,caption,true)
	_animation_slider(speed_center,top+682)
	_button(Rect2(cx-101,rect.end.y-76,202,48),"cancel","Back",true)


func _credits_dialog() -> void:
	var rect := _menu_dialog("Credits & licenses",Vector2(984,724))
	var top := rect.position.y
	var x := rect.position.x+40
	var y := top+181
	for key in Credits.PAGES:
		if key in ["credits","stockfish"]:
			if key=="stockfish":
				y += 36
			_text("WARBANNER CHESS" if key=="credits" else "THIRD PARTY",Vector2(x,y),13,GOLD,caption)
			y += 15
		var selected: bool = key==credits.page
		_choice(Rect2(x,y,202,44),key,selected)
		_text(Credits.PAGES[key],Vector2(x+18,y+28),18,GOLD if selected else PALE,sans)
		y += 52
	_button(Rect2(x,rect.end.y-88,202,48),"cancel","Back",true)
	credits.position = Vector2(x+244,top+165)
	var show_source := credits.page=="stockfish" and credits.has_archive
	credits.size = rect.end-Vector2(40,108 if show_source else 40)-credits.position
	if show_source:
		_button(Rect2(credits.position.x,rect.end.y-88,202,48),"source","Show source ZIP")
		_text(credits.source_error,Vector2(credits.position.x+218,rect.end.y-59),15,RED,sans)


func _dialog() -> void:
	hits.clear()
	draw_rect(Rect2(Vector2.ZERO,size),Color("03080aaf"))
	var c := size*.5
	var h := 270
	var timed_lan: bool = table.in_lan and table.clock.preset!=MatchClock.UNLIMITED and game.result.is_empty()
	if modal=="help":
		h = 490
		if table.allows_analysis():
			h += 33
		if table.can_show_threats():
			h += 33
		if timed_lan or (not table.in_campaign and not table.puzzle and not table.lesson and not table.in_lan):
			h += 33
	var rect := Rect2(c-Vector2(254,h*.5),Vector2(508,h))
	draw_rect(rect,BG)
	draw_rect(rect,GOLD,false,1.5)
	draw_rect(rect.grow(-7),EDGE,false,1)
	var y := rect.position.y+57
	var titles := {"help":"Controls","engine_error":"Computer unavailable","promote":"Promote your pawn",
		"lan_lost":"Game interrupted",
		"resign":"Resign as "+Chess.side(table.resigning_side())+"?"}
	_text(titles[modal],Vector2(c.x,y),29,PALE,serif,true)
	if modal=="help":
		var keys := [["Select and move","Click or drag"],["Queue up to 5 premoves","Move during animation"],
		["Look around","Right drag"],
		["Zoom at pointer","Scroll wheel"],["Pan while zoomed","Middle drag"],
		["Flip board / reset view","F  /  R"],["Review moves","Click a move or use ← →"],
		["Cancel, clear or exit review","Esc"],["Debug mode (FPS counter)","F2"]]
		if table.allows_analysis():
			keys.insert(7,["Show or hide hint","H"])
		if table.puzzle or table.lesson:
			keys[1] = ["Show or hide hint","H"]
			var back := "Back to review" if table.lesson else "Return to puzzles"
			keys[6] = [back if table.personal_entry.is_empty() else "Back to list","Esc with nothing selected"]
			keys[7] = ["Clear selection or hint","Esc"]
		elif table.in_lan:
			keys[1] = ["Queue up to 5 premoves","During their turn"]
			if timed_lan:
				keys.append(["Game clock","Runs in menus"])
		elif not table.in_campaign:
			keys.insert(8,["Undo a move","Ctrl + Z"])
		if table.can_show_threats():
			keys.insert(7,["Show threats / inspect","T  /  Hover a square"])
		for i in keys.size():
			_text(keys[i][0],Vector2(c.x-203,y+53+i*33),17,MUTED,sans)
			_text(keys[i][1],Vector2(c.x+32,y+53+i*33),17,PALE,sans)
		_button(Rect2(c.x-107,rect.end.y-82,214,46),"cancel","Return to game",true)
	elif modal=="resign":
		_text(Chess.side(-table.resigning_side())+" will win the game.",c+Vector2(0,-17),18,MUTED,sans,true)
		if timed_lan:
			_text("The clock keeps running.",c+Vector2(0,12),16,GOLD,sans,true)
		_button(Rect2(c.x-207,c.y+37,199,49),"cancel","Cancel")
		_button(Rect2(c.x+8,c.y+37,199,49),"confirm_resign","Resign",true)
	elif modal=="lan_lost":
		_text(table.lan_error,c+Vector2(0,-17),18,MUTED,sans,true)
		_button(Rect2(c.x-107,rect.end.y-82,214,46),"lan_leave","Leave game",true)
	elif modal=="engine_error":
		_text(table.engine.error,c+Vector2(0,-17),18,MUTED,sans,true)
		if table.in_campaign:
			_button(Rect2(c.x-207,c.y+37,199,49),"main_menu","Main menu")
		else:
			_button(Rect2(c.x-207,c.y+37,199,49),"continue_local","Play locally")
		_button(Rect2(c.x+8,c.y+37,199,49),"retry","Retry",true)
	else:
		for i in 4:
			var kind: int = Chess.PROMOTIONS[i]
			var x := c.x-172.5+115*i
			_text(GLYPHS[kind],Vector2(x,c.y-3),45,GOLD,symbols,true)
			_button(Rect2(x-51,c.y+22,102,47),str(kind),Chess.NAMES[kind])
		_text("Esc to cancel",c+Vector2(0,106),15,MUTED,sans,true)


func _threat_focus() -> int:
	return table.selected if table.selected>=0 else table.hover


func _threat_key(rect: Rect2) -> void:
	draw_rect(rect,BG)
	draw_rect(rect,EDGE,false)
	var at := rect.position+Vector2(0,22)
	var sq := _threat_focus()
	_king(at+Vector2(23,0),_threat_side==1,13)
	_text(Chess.side(_threat_side),at+Vector2(43,6),16,PALE,sans)
	draw_line(at+Vector2(100,-12),at+Vector2(100,12),EDGE)
	if sq<0:
		draw_rect(Rect2(at+Vector2(117,-6),Vector2(12,12)),Color("b84b41"))
		_text("Control",at+Vector2(136,6),16,PALE,sans)
		draw_arc(at+Vector2(207,0),6,0,TAU,24,RED,2.,true)
		_text("Attacked",at+Vector2(220,6),16,PALE,sans)
		_diamond(at+Vector2(299,0),7,GOLD)
		_text("Undefended",at+Vector2(312,6),16,PALE,sans)
		for sign_x in [-1,1]:
			var side := at+Vector2(414+sign_x*6,0)
			var tip := Vector2(-sign_x*4,0)
			draw_polyline(PackedVector2Array([side+tip+Vector2.UP*6,side+Vector2.UP*6,
				side+Vector2.DOWN*6,side+tip+Vector2.DOWN*6]),VIOLET,2.)
		_text("Pinned",at+Vector2(428,6),16,PALE,sans)
		return
	_text(Chess.square_name(sq),at+Vector2(127,6),18,GOLD,sans,true)
	var enemy := _threat_map.attackers[sq].size()
	var friendly := _threat_map.defenders[sq].size()
	var piece := _threat_board[sq]
	var theirs := piece*_threat_side<0
	var attacks := friendly if theirs else enemy
	var guards := enemy if theirs else friendly
	_text(str(attacks)+(" attacker" if attacks==1 else " attackers"),at+Vector2(203,6),16,GREEN if theirs else RED,sans,true)
	_text(str(guards)+(" defender" if guards==1 else " defenders"),at+Vector2(310,6),16,RED if theirs else GREEN,sans,true)
	var flags := _threat_map.flags[sq]
	var note := at+Vector2(423,6)
	if flags&ThreatMap.PINNED:
		_text("Pin from "+Chess.square_name(_threat_map.pinners[sq]),note,16,VIOLET,sans,true)
	elif flags&ThreatMap.NEW_ATTACK:
		_text("New attack",note,16,RED,sans,true)
	elif flags&ThreatMap.LOOSE:
		_text("Undefended",note,16,GOLD,sans,true)
	elif flags&ThreatMap.ATTACKED:
		_text("Attacked",note,16,RED,sans,true)
	elif piece:
		_text(Chess.side(signi(piece))+" "+Chess.NAMES[absi(piece)].to_lower(),note,16,PALE,sans,true)
	else:
		_text("Empty square",note,16,MUTED,sans,true)


func _threat_line(src: int, sq: int, tint: Color) -> void:
	var start := Stage.center(src)
	var end := Stage.center(sq)
	var dir := start.direction_to(end)
	var a := stage.project(start+dir*.17)
	var b := stage.project(end-dir*.24)
	var heading := a.direction_to(b)
	var head := minf(10.,a.distance_to(b)*.3)
	var wing := heading.orthogonal()*head*.55
	var base := b-heading*head
	var arrow := PackedVector2Array([base+wing,b,base-wing])
	draw_line(a,b,Color(INK,.85),5.,true)
	draw_polyline(arrow,INK,5.,true)
	draw_line(a,b,tint,2.5,true)
	draw_polyline(arrow,tint,2.5,true)
	var progress := fmod(Time.get_ticks_msec()*.00085,1.)
	draw_circle(a.lerp(base,progress),3.5,Color.WHITE,true,-1.,true)


func _update_threats() -> void:
	if not table.threats_visible():
		if _threat_map:
			_threat_map = null
			_threat_board = PackedInt32Array()
			var clear := PackedInt32Array()
			clear.resize(64)
			stage.earth.set_shader_parameter("threats",clear)
		return
	var side: int = -table.opponent_side()
	if side==0:
		side = table.lesson.original.turn if table.lesson else table.view_turn
	# Chess replaces the board on each move. Hovering and orbiting only reproject the lines.
	if side!=_threat_side or not is_same(_threat_board,table.view_board):
		_threat_side = side
		_threat_board = table.view_board
		var position: Chess = table.view_position
		_threat_map = ThreatMap.new(position,position.history.size(),side)
		stage.earth.set_shader_parameter("threats",_threat_map.flags)
	var sq := _threat_focus()
	if sq>=0:
		for source in _threat_map.attackers[sq]:
			_threat_line(source,sq,RED)
		for source in _threat_map.defenders[sq]:
			_threat_line(source,sq,GREEN)


func _field() -> void:
	_update_threats()
	if table.show_coordinates and not banner.visible and stage.zoom<1.45 and stage.elevation>37:
		var s := 1 if cos(stage.yaw)>=0 else -1
		for i in 8:
			var file := stage.project(Vector3(i-3.5,0,4.19*s))
			var rank := stage.project(Vector3(-4.21*s,0,3.5-i))
			_text("ABCDEFGH"[i],file+Vector2(0,6),17,PALE,serif,true,5)
			_text(str(i+1),rank+Vector2(0,6),17,PALE,serif,true,5)
	var cells := PackedInt32Array()
	cells.resize(64)
	if not table.view_position.history.is_empty():
		var last: Dictionary = table.view_position.history.back().move
		cells[last.src]=1
		cells[last.to]=1
	for move in table.premoves:
		cells[move.src]=6
		cells[move.to]=7
	if table.selected>=0:
		cells[table.selected]=2
		for sq in table.targets:
			cells[sq]=5 if table.targets[sq][0].captured else 3
	if not table.busy and table.view_check:
		cells[table.view_board.find(table.view_turn*Chess.KING)]=4
	for sq in stage.pieces:
		cells[sq]+=8
	stage.earth.set_shader_parameter("cells",cells)
	stage.earth.set_shader_parameter("hover",table.hover if modal=="" else -1)
	_update_hint(table.hint_move)


func _draw() -> void:
	if not game or size.x<1:
		return
	hits.clear()
	var board_width := size.x-stage.panel_width
	vignette.material.set_shader_parameter("board_width",board_width/size.x)
	_field()
	if stage.panel_width>0:
		_sidebar(board_width)
		if stage.panel_width<WIDTH:
			hits.clear()
	if modal=="":
		var right := board_width-20. if table.lesson else _panel_toggle(board_width)-10.
		if table.can_show_eval_bar() and table.show_eval_bar:
			_eval_bar()
		if table.exploring:
			right -= 182.
			_button(Rect2(right,20,182,44),"continue_review","Continue review",true)
			right -= 10.
		elif table.in_history():
			right = _history_button(right)-10.
		if table.can_hint():
			right = _hint_button(right)-10.
			if table.puzzle and stage.panel_width==0.:
				var turn := Chess.side(table.puzzle.side)+" to move"
				var width := sans.get_string_size(turn,0,-1,18).x
				_text(turn,Vector2(right-width,48),18,PALE,sans,false,5)
		elif table.puzzle and table.puzzle.solved and stage.panel_width==0.:
			if _puzzle_next_button(Rect2(right-140,20,140,44),table.puzzle):
				right -= 150.
		if not table.premoves.is_empty():
			_premoves(board_width)
		elif table.show_opening:
			_opening(board_width,right)
		if table.in_lan:
			if stage.panel_width==0. and not table.in_history() and game.result.is_empty():
				_lan_status(board_width)
		elif table.save_failed and not table.puzzle:
			_text("Could not save game",Vector2(board_width*.5,size.y-32),18,RED,sans,true,5)
		else:
			_move_grade(board_width)
	elif modal=="lan":
		_lan_dialog()
		return
	elif modal=="openings":
		_opening_dialog()
		return
	elif modal=="puzzles":
		_puzzle_dialog()
		return
	elif modal=="personal":
		_personal_dialog()
		return
	elif modal=="challenge":
		_challenge_dialog()
		return
	elif modal in ["campaign_setup","campaign"]:
		_campaign_dialog()
		return
	elif not setup_open:
		_dialog()
	var show_clocks: bool = modal!="new" and table.clock.preset!=MatchClock.UNLIMITED
	if show_clocks:
		_clocks()
	if debug_mode:
		_text("%d FPS" % Engine.get_frames_per_second(),Vector2(20,112 if show_clocks else 40),18,PALE,sans,false,5)
	if volume_open:
		_volume_popup()
	elif visuals_open:
		_visuals_dialog()
	elif credits.visible:
		_credits_dialog()

