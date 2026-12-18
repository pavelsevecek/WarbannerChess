extends Control
## All the chess overlay geometry is drawn in viewport coordinates, at UI resolution.

const Chess = preload("res://game/chess.gd")
const Stage = preload("res://game/stage.gd")
const Stockfish = preload("res://game/stockfish.gd")
const MatchClock = preload("res://game/match_clock.gd")
const GOLD = Color("dfbb76")
const PALE = Color("f3e8cf")
const MUTED = Color("a6aba8")
const EDGE = Color("66604d")
const BG = Color("10191d")
const INK = Color("081014")
const RED = Color("ff7956")
const GLYPHS = ["","♟","♞","♝","♜","♛","♚"]
const WIDTH := 334.
const SLIDE_SECONDS := .28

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
var modal := "":
	set(value):
		modal = value
		hits.clear()
var panel_open := false
var _panel_progress := 0.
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
	title.spacing_glyph = 3
	vignette.mouse_filter = MOUSE_FILTER_IGNORE
	vignette.material = ShaderMaterial.new()
	vignette.material.shader = preload("res://game/vignette.gdshader")
	vignette.show_behind_parent = true
	add_child(vignette)
	vignette.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_slide_panel(SLIDE_SECONDS)


func _process(delta: float) -> void:
	mouse = get_global_mouse_position()
	_slide_panel(delta)
	queue_redraw()


func _slide_panel(delta: float) -> void:
	var target := 1. if modal in ["new","resume"] or panel_open else 0.
	if _panel_progress==target:
		return
	# A second click reverses the same curve from the current position.
	_panel_progress = move_toward(_panel_progress,target,delta/SLIDE_SECONDS)
	stage.panel_width = WIDTH*smoothstep(0.,1.,_panel_progress)
	stage.frame()


func over_panel(at: Vector2) -> bool:
	return at.x >= size.x-stage.panel_width or action_at(at) in ["panel","hint"]


func action_at(at: Vector2) -> String:
	for name in hits:
		if hits[name].has_point(at):
			return name
	return ""


func scroll_moves(amount: int) -> void:
	scroll = clampi(scroll+amount,0,maxi(0,ceil_div_moves()-rows()))


func ceil_div_moves() -> int:
	return (game.history.size()+1)>>1


func rows() -> int:
	return 5+floori((size.y-900.)/32.)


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


func _crown(at: Vector2) -> void:
	for s in [-1,1]:
		draw_line(at+Vector2(41*s,0),at+Vector2(117*s,0),EDGE,1)
		_diamond(at+Vector2(42*s,0),3.6,GOLD)
		_diamond(at+Vector2(113*s,0),2.6,GOLD)
		for i in range(5):
			var p := at+Vector2(s*(53+i*7),0)
			draw_colored_polygon(PackedVector2Array([p,p+Vector2(11*s,-8+i),
				p+Vector2(8*s,-2)]),Color("a08552"))
	var line := PackedVector2Array()
	for v in [Vector2(-26,-9),Vector2(-12,1),Vector2(0,-18),Vector2(12,1),
		Vector2(26,-9),Vector2(20,11),Vector2(-20,11)]:
		line.append(at+v)
	draw_colored_polygon(line,GOLD)
	for x in [-26,0,26]:
		_diamond(at+Vector2(x,-20 if x==0 else -11),3.8,GOLD)
	_diamond(at+Vector2(0,2),5,INK)
	draw_line(at+Vector2(-20,16),at+Vector2(20,16),GOLD,3)


func _button(rect: Rect2, action: String, label: String, primary := false, enabled := true) -> void:
	if enabled and (not table.busy or action in ["reset","flip","sound","panel"]):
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
	_text(label,rect.get_center()+Vector2(0,6),18,fg,sans,true)


func _section(x: float, y: float, label: String) -> void:
	_text(label,Vector2(x+30,y),13,GOLD,caption)
	var length := caption.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,13).x
	draw_line(Vector2(x+44+length,y-5),Vector2(x+WIDTH-32,y-5),EDGE)
	_diamond(Vector2(x+WIDTH-32,y-5),3.4,GOLD)


func _king(at: Vector2, light: bool, radius: int) -> void:
	draw_circle(at,radius,PALE if light else INK)
	draw_arc(at,radius+2,0,TAU,64,GOLD,1.2,true)
	_text("♚",at+Vector2(0,radius*.46),roundi(radius*1.34),INK if light else PALE,symbols,true)


func _choice(rect: Rect2, action: String, chosen: bool) -> void:
	hits[action] = rect
	var hover := rect.has_point(mouse)
	draw_rect(rect,Color("33352e") if chosen else (Color("29383b") if hover else Color("182429")))
	draw_rect(rect,GOLD if chosen or hover else EDGE,false,1.5 if chosen else 1.)


func _time_control(x: float, cx: float) -> void:
	_section(x,546,"TIME CONTROL")
	var i := 0
	for preset in MatchClock.PRESETS:
		var rect := Rect2(x+28+(i%3)*95,558+floori(i/3.)*38,88,32)
		var chosen: bool = table.menu_time==preset
		_choice(rect,"time_"+preset,chosen)
		_text(preset,rect.get_center()+Vector2(0,5),16,GOLD if chosen else PALE,sans,true)
		i += 1
	if table.engine_missing:
		_text("Stockfish unavailable",Vector2(cx,727),17,RED,sans,true)
		var hint := "See README for setup." if OS.has_feature("editor") else "Check disk space or play locally."
		_text(hint,Vector2(cx,749),16,MUTED,sans,true)
		return
	var settings: Vector2i = MatchClock.PRESETS[table.menu_time]
	var note := "White moves first"
	if table.menu_computer:
		note = "You move first" if table.menu_color==1 else "Stockfish moves first"
	if settings.x:
		note = "%d min per player" % settings.x
		if settings.y:
			note += "  ·  +%d sec per move" % settings.y
	_text(note,Vector2(cx,728),16,MUTED,sans,true)
	if not game.history.is_empty() and game.result=="":
		_text("Starting replaces your saved game.",Vector2(cx,size.y-151),15,PALE,sans,true)


func _setup(x: float, cx: float) -> void:
	if table.busy:
		var center := Vector2(cx,size.y*.5)
		var angle := Time.get_ticks_msec()*.004
		draw_arc(center,32,0,TAU,64,EDGE,2,true)
		draw_arc(center,32,angle,angle+PI*.7,32,GOLD,3,true)
		_text("♚",center+Vector2(0,13),38,PALE,symbols,true)
		_text("Preparing Stockfish…",center+Vector2(0,88),23,PALE,serif,true)
		return
	_section(x,172,"OPPONENT")
	_button(Rect2(x+28,184,134,42),"computer","Computer",table.menu_computer)
	_button(Rect2(x+172,184,134,42),"local","Local player",not table.menu_computer)
	if table.menu_computer:
		_section(x,254,"PLAY AS")
		for i in 2:
			var rect := Rect2(x+28+i*144,266,134,46)
			var color := 1 if i==0 else -1
			var chosen: bool = table.menu_color==color
			_choice(rect,Chess.side(color).to_lower(),chosen)
			_king(rect.position+Vector2(32,23),i==0,16)
			_text(Chess.side(color),rect.position+Vector2(61,29),18,PALE,sans)
		_section(x,340,"DIFFICULTY")
		for i in Stockfish.LEVELS.size():
			var level: Dictionary = Stockfish.LEVELS[i]
			var rect := Rect2(x+28,352+i*43,278,37)
			var chosen: bool = table.menu_level==i
			_choice(rect,"level"+str(i),chosen)
			_text(level.name,rect.position+Vector2(20,25),18,GOLD if chosen else PALE,sans)
			_text("≈ %d Elo" % level.elo,rect.position+Vector2(166,25),16,PALE if chosen else MUTED,sans,true)
			for bar in 4:
				var h := 6+bar*4
				draw_rect(Rect2(rect.position+Vector2(230+bar*8,28-h),Vector2(5,h)),GOLD if bar<=i else EDGE)
	else:
		_king(Vector2(cx-61,302),true,32)
		_king(Vector2(cx+61,302),false,32)
		_diamond(Vector2(cx,302),4,GOLD)
		_text("Two players",Vector2(cx,379),26,PALE,serif,true)
		_text("Take turns on this computer.",Vector2(cx,410),17,MUTED,sans,true)
		_section(x,458,"CONTROLS")
		_text("Click or drag to move.",Vector2(cx,489),17,PALE,sans,true)
		_text("Press F to flip the board.",Vector2(cx,515),17,PALE,sans,true)
	_time_control(x,cx)
	_button(Rect2(x+28,size.y-137,278,50),"confirm","Start game",true)
	if table.started:
		_button(Rect2(x+28,size.y-75,278,46),"cancel","Return to game")
	elif not game.history.is_empty():
		_button(Rect2(x+28,size.y-75,278,46),"cancel","Back to saved game")
	elif table.menu_computer:
		_text("Powered by Stockfish",Vector2(cx,size.y-39),15,MUTED,sans,true)


func _turn(x: float) -> void:
	var c := Vector2(x+61,213)
	var light := game.turn==-1 if game.reason in ["Checkmate","Time expired"] else game.turn==1
	draw_rect(Rect2(x+24,171,WIDTH-48,84),Color("1e282a"))
	draw_rect(Rect2(x+24,171,WIDTH-48,84),Color("514e40"),false)
	draw_rect(Rect2(x+24,171,3,84),Color("ba5841") if light else Color("5586ad"))
	_king(c,light,24)
	var status := Chess.side(game.turn)+" to move"
	var note := "Move "+str((game.history.size()>>1)+1)
	if table.computer_side!=0 and modal!="resume":
		status = "Your turn"
		if table.computer_turn():
			status = "Stockfish moves" if table.busy else "Thinking…"
		note = Chess.side(game.turn)+"   ·   "+note
	if game.check:
		note += "   ·   Check"
	if table.selected>=0 and not table.busy:
		note = Chess.NAMES[absi(game.board[table.selected])]+" on "+Chess.square_name(table.selected)
		if game.check:
			note += "   ·   Check"
	elif table.hover>=0 and game.board[table.hover] and not table.busy and not game.check:
		var piece: int = game.board[table.hover]
		note = Chess.side(signi(piece))+" "+Chess.NAMES[absi(piece)].to_lower()+" on "+Chess.square_name(table.hover)
	if not game.result.is_empty():
		status = game.result
		note = game.reason
	_text(status,Vector2(x+101,211),23,PALE,serif)
	_text(note,Vector2(x+102,235),15,RED if game.check else MUTED,sans)


func _ledger(x: float) -> void:
	_section(x,302,"MOVE HISTORY")
	_text("#",Vector2(x+51,340),15,MUTED,sans,true)
	_text("White (you)" if table.computer_side==-1 else "White",Vector2(x+131,340),16,PALE,sans,true)
	_text("Black (you)" if table.computer_side==1 else "Black",Vector2(x+247,340),16,PALE,sans,true)
	draw_line(Vector2(x+31,353),Vector2(x+WIDTH-31,353),Color("39403e"))
	if game.history.is_empty():
		_text("No moves yet",Vector2(x+WIDTH*.5,417),17,MUTED,sans,true)
		return
	var count := ceil_div_moves()
	var start := maxi(0,count-rows()-scroll)
	for row in range(mini(count,rows())):
		var number := row+start
		var y := 377+row*32
		if number*2+2>=game.history.size():
			draw_rect(Rect2(x+30,y-22,WIDTH-60,31),Color("233033"))
		_text(str(number+1)+".",Vector2(x+52,y),15,MUTED,sans,true)
		for column in 2:
			var idx := number*2+column
			if idx < game.history.size():
				_text(game.history[idx].san,Vector2(x+131+116*column,y),18,
					GOLD if idx==game.history.size()-1 else PALE,sans,true)
	if count>rows():
		var track := rows()*32
		draw_rect(Rect2(x+WIDTH-23,355,2,track),EDGE)
		draw_rect(Rect2(x+WIDTH-24,355+track*start/float(count),4,track*rows()/float(count)),GOLD)


func _prisoners(x: float, y: float) -> void:
	_section(x,y,"CAPTURED")
	for team in [1,-1]:
		var row := y+40 if team==1 else y+80
		_text("By "+Chess.side(team),Vector2(x+30,row),15,MUTED,sans)
		var taken := []
		for item in game.history:
			if item.move.captured*team<0:
				taken.append(absi(item.move.captured))
		taken.sort()
		taken.reverse()
		if taken.is_empty():
			_text("—", Vector2(x+119,row),16,EDGE,sans)
		for i in taken.size():
			var dx := minf(24,170./maxi(taken.size()-1,1))
			_text(GLYPHS[taken[i]],Vector2(x+122+dx*i,row+2),23,
				Color("9bbbd1") if team==1 else PALE,symbols,true,2)


func _panel_toggle(x: float) -> void:
	var rect := Rect2(x-64,20,44,44)
	_button(rect,"panel","")
	var c := rect.get_center()
	var tip := Vector2.LEFT.rotated(PI*stage.panel_width/WIDTH)*5.
	var wing := tip.orthogonal()*1.8
	draw_polyline(PackedVector2Array([c-tip+wing,c+tip,c-tip-wing]),GOLD,3.,true)


func _hint_button(x: float) -> void:
	var move: Dictionary = table.hint_move
	var width := 96.
	if table.hint_pending:
		width = 166.
	elif not move.is_empty():
		width = 182. if move.promote else 150.
	var rect := Rect2(x-74-width,20,width,44)
	_button(rect,"hint","")
	var icon := rect.position+Vector2(24,22)
	if table.hint_pending:
		var angle := Time.get_ticks_msec()*.005
		draw_arc(icon,8,angle,angle+PI*1.5,24,GOLD,2.,true)
		_text("Analyzing…",icon+Vector2(19,6),18,PALE,sans)
	elif not move.is_empty():
		var label := Chess.square_name(move.src)+" → "+Chess.square_name(move.to)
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
		return
	_text("×",Vector2(x-93,48),19,MUTED,sans,true)


func _hint_arrow(move: Dictionary) -> void:
	var start := stage.project(Stage.center(move.src))
	var tip := stage.project(Stage.center(move.to))
	var direction := start.direction_to(tip)
	var head := direction*minf(25.,start.distance_to(tip)*.45)
	var wing := head.orthogonal()*.64
	var base := tip-head
	var shaft := wing*.32
	var arrow := PackedVector2Array([start+shaft,base+shaft,base+wing,tip,
		base-wing,base-shaft,start-shaft,start+shaft])
	draw_polyline(arrow,INK,4.,true)
	draw_colored_polygon(arrow,Color("ffcf6a"))
	draw_circle(start,shaft.length()+4.,INK,true,-1.,true)
	draw_circle(start,shaft.length()+2.,Color("ffcf6a"),true,-1.,true)


func _clocks() -> void:
	var clock: MatchClock = table.clock
	var bottom := 1 if cos(stage.yaw)>=0 else -1
	for side in [1,-1]:
		var at := Vector2(20,size.y-84 if side==bottom else 20)
		var rect := Rect2(at,Vector2(150,64))
		var ms: int = clock.remaining[side]
		var active: bool = game.turn==side and game.result.is_empty() and not table.busy and modal in ["","promote"]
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


func _sidebar(x: float) -> void:
	var cx := x+WIDTH*.5
	var bottom := size.y
	draw_rect(Rect2(x,0,WIDTH,bottom),BG)
	draw_rect(Rect2(x,0,2,bottom),Color("aa8954"))
	draw_rect(Rect2(x+6,0,1,bottom),Color("514934"))
	for i in [26.,bottom-26.]:
		_diamond(Vector2(x+6,i),5,GOLD)
	_crown(Vector2(cx,53))
	_text("CROWNFALL",Vector2(cx,111),32,PALE,title,true)
	if modal=="new":
		_text("NEW GAME",Vector2(cx,139),13,GOLD,caption,true)
		_setup(x,cx)
		return
	var mode := "LOCAL  •  TWO PLAYERS"
	if table.computer_side!=0:
		mode = "STOCKFISH  •  "+Stockfish.LEVELS[table.difficulty].name.to_upper()
	_text(mode,Vector2(cx,139),13,GOLD,caption,true)
	_turn(x)
	_ledger(x)
	_prisoners(x,bottom-337)
	draw_line(Vector2(x+30,bottom-220),Vector2(x+WIDTH-30,bottom-220),EDGE)
	if modal=="resume":
		if table.engine_missing and not table.busy:
			_text("Stockfish unavailable",Vector2(cx,bottom-170),17,RED,sans,true)
			_button(Rect2(x+28,bottom-137,134,50),"continue_local","Play locally")
			_button(Rect2(x+172,bottom-137,134,50),"resume","Retry",true)
		else:
			var label := "Preparing Stockfish…" if table.busy else "Saved game"
			_text(label,Vector2(cx,bottom-170),23,PALE,serif,true)
			_button(Rect2(x+28,bottom-137,278,50),"resume","Continue game",true)
		_button(Rect2(x+28,bottom-75,278,46),"new","New game")
		return
	_button(Rect2(x+28,bottom-196,134,47),"undo","↶  Undo",false,table.can_undo())
	_button(Rect2(x+172,bottom-196,134,47),"flip","⇄  Flip board")
	_button(Rect2(x+28,bottom-137,278,50),"new","New game",true)
	for i in 3:
		var action: String = ["help","reset","sound"][i]
		var label: String = ["Controls","Reset view","Sound "+("on" if table.sound else "off")][i]
		var box := Rect2(x+23+i*96,bottom-71,96,45)
		hits[action]=box
		_text(label,box.get_center()+Vector2(0,6),15,GOLD if box.has_point(mouse) else MUTED,sans,true)


func _dialog() -> void:
	hits.clear()
	draw_rect(Rect2(Vector2.ZERO,size),Color("03080aaf"))
	var c := size*.5
	var h := 424 if modal=="help" else 270
	var rect := Rect2(c-Vector2(254,h*.5),Vector2(508,h))
	draw_rect(rect,BG)
	draw_rect(rect,GOLD,false,1.5)
	draw_rect(rect.grow(-7),EDGE,false,1)
	var y := rect.position.y+57
	var titles := {"help":"Controls","engine_error":"Computer unavailable","promote":"Promote your pawn"}
	_text(titles[modal],Vector2(c.x,y),29,PALE,serif,true)
	if modal=="help":
		var keys := [["Select and move","Click or drag"],["Look around","Right drag"],
		["Zoom at pointer","Scroll wheel"],["Pan while zoomed","Middle drag"],
		["Flip board / reset view","F  /  R"],["Undo a move","Ctrl + Z"],["Cancel selection","Esc"]]
		for i in keys.size():
			_text(keys[i][0],Vector2(c.x-203,y+53+i*33),17,MUTED,sans)
			_text(keys[i][1],Vector2(c.x+32,y+53+i*33),17,PALE,sans)
		_button(Rect2(c.x-107,y+285,214,46),"cancel","Return to game",true)
	elif modal=="engine_error":
		_text(table.engine.error,c+Vector2(0,-17),18,MUTED,sans,true)
		_button(Rect2(c.x-207,c.y+37,199,49),"continue_local","Play locally")
		_button(Rect2(c.x+8,c.y+37,199,49),"retry","Retry",true)
	else:
		for i in 4:
			var kind: int = Chess.PROMOTIONS[i]
			var x := c.x-172.5+115*i
			_text(GLYPHS[kind],Vector2(x,c.y-3),45,GOLD,symbols,true)
			_button(Rect2(x-51,c.y+22,102,47),str(kind),Chess.NAMES[kind])
		_text("Esc to cancel",c+Vector2(0,106),15,MUTED,sans,true)


func _field() -> void:
	if stage.zoom<1.45 and stage.elevation>37:
		var s := 1 if cos(stage.yaw)>=0 else -1
		for i in 8:
			var file := stage.project(Vector3(i-3.5,0,4.19*s))
			var rank := stage.project(Vector3(-4.21*s,0,3.5-i))
			_text("ABCDEFGH"[i],file+Vector2(0,6),17,PALE,serif,true,5)
			_text(str(i+1),rank+Vector2(0,6),17,PALE,serif,true,5)
	var cells := PackedInt32Array()
	cells.resize(64)
	if not game.history.is_empty():
		var last: Dictionary = game.history.back().move
		cells[last.src]=1
		cells[last.to]=1
	if not table.busy:
		if table.selected>=0:
			cells[table.selected]=2
			for sq in table.targets:
				cells[sq]=5 if table.targets[sq][0].captured else 3
		if game.check:
			cells[game.board.find(game.turn*Chess.KING)]=4
	for sq in stage.pieces:
		cells[sq]+=8
	stage.earth.set_shader_parameter("cells",cells)
	stage.earth.set_shader_parameter("hover",table.hover if modal=="" and not table.busy else -1)


func _draw() -> void:
	if not game or size.x<1:
		return
	hits.clear()
	var board_width := size.x-stage.panel_width
	vignette.material.set_shader_parameter("board_width",board_width/size.x)
	_field()
	if not table.hint_move.is_empty():
		_hint_arrow(table.hint_move)
	if stage.panel_width>0:
		_sidebar(board_width)
		if stage.panel_width<WIDTH:
			hits.clear()
	elif not game.result.is_empty():
		_text(game.result+"  ·  "+game.reason,Vector2(size.x*.5,50),24,PALE,serif,true,5)
	if modal=="":
		_panel_toggle(board_width)
		if table.can_hint():
			_hint_button(board_width)
		if table.save_failed:
			_text("Could not save game",Vector2(board_width*.5,size.y-32),18,RED,sans,true,5)
	elif modal not in ["new","resume"]:
		_dialog()
	if modal!="new" and table.clock.preset!=MatchClock.UNLIMITED:
		_clocks()

