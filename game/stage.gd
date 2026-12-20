extends Node3D
## The camera, light rig and all imported Blender models.

signal piece_sound(cue: StringName)

const Chess = preload("res://game/chess.gd")
const NightPiece = preload("res://game/night_piece.gd")
const BoardOccluder = preload("res://game/board_occluder.gd")
# Keep the original "coast" and "volcanic" keys in saved matches and settings.
const ENVIRONMENTS := {
	"forest":"Forest", "desert":"Desert", "tundra":"Snowy tundra",
	"coast":"Roman forum", "castle":"Castle courtyard", "volcanic":"Japanese garden",
	"garden":"Persian palace",
}
const ARMIES = {
	"knights": [null, preload("res://assets/pawn.glb"), preload("res://assets/knight.glb"),
		preload("res://assets/bishop.glb"), preload("res://assets/rook.glb"),
		preload("res://assets/queen.glb"), preload("res://assets/king.glb")],
	"eastern": [null, preload("res://assets/eastern_pawn.glb"), preload("res://assets/eastern_knight.glb"),
		preload("res://assets/eastern_bishop.glb"), preload("res://assets/eastern_rook.glb"),
		preload("res://assets/eastern_queen.glb"), preload("res://assets/eastern_king.glb")],
	"japanese": [null, preload("res://assets/japanese_pawn.glb"), preload("res://assets/japanese_knight.glb"),
		preload("res://assets/japanese_bishop.glb"), preload("res://assets/japanese_rook.glb"),
		preload("res://assets/japanese_queen.glb"), preload("res://assets/japanese_king.glb")],
	"vikings": [null, preload("res://assets/vikings_pawn.glb"), preload("res://assets/vikings_knight.glb"),
		preload("res://assets/vikings_bishop.glb"), preload("res://assets/vikings_rook.glb"),
		preload("res://assets/vikings_queen.glb"), preload("res://assets/vikings_king.glb")],
	"romans": [null, preload("res://assets/romans_pawn.glb"), preload("res://assets/romans_knight.glb"),
		preload("res://assets/romans_bishop.glb"), preload("res://assets/romans_rook.glb"),
		preload("res://assets/romans_queen.glb"), preload("res://assets/romans_king.glb")],
	"egyptians": [null, preload("res://assets/egyptians_pawn.glb"), preload("res://assets/egyptians_knight.glb"),
		preload("res://assets/egyptians_bishop.glb"), preload("res://assets/egyptians_rook.glb"),
		preload("res://assets/egyptians_queen.glb"), preload("res://assets/egyptians_king.glb")],
	"celts": [null, preload("res://assets/celts_pawn.glb"), preload("res://assets/celts_knight.glb"),
		preload("res://assets/celts_bishop.glb"), preload("res://assets/celts_rook.glb"),
		preload("res://assets/celts_queen.glb"), preload("res://assets/celts_king.glb")]
}
const SIZE = [0., .94, .95, 1., 1., 1.10, 1.08]
const REST_ELEVATION := 49.0
const MAX_3D_PIXELS := 1920 * 1200
const SWORD_REACH := .965*SIZE[Chess.PAWN]
const SPEAR_TIP := Vector3(0,.683,-.031) # Relative to the right wrist.
const AXE_HEAD := Vector3(-.027,.378,-.243)
const SHORT_SWORD_TIP := Vector3(0,.49367,-.20030)
const KHOPESH_EDGE := Vector3(.124,.35,-.109)
# Center of the sashimono, relative to the bamboo frame's mounting point.
const BANNER_CENTER := Vector3(-.045,.35,.068)
const GUARD_TURN := -.57
const OPEN_GUARD := .42
const SHIELD_TURN := .65
const IMPACT_FRAME := 17.
const STAFF_IMPACT := 18.
const STAFF_REACH := 1.16
const STAFF_GUARD := .55
const LONGBOW_RELEASE := 25.
const LONGBOW_IMPACT := 34.
const GREATSWORD_IMPACT := 38.
const GREATSWORD_REACH := 1.11
const BATTLE_AXE_REACH := 1.25
const BATTLE_AXE_GUARD := -.76
const SCEPTER_IMPACT := 22.
const SCEPTER_REACH := .926
# One wheel revolution in the 30-frame roll. The iron shoe reaches .857 at impact.
const WHEEL_RADIUS := .144
const SIEGE_RELEASE := 15.
const RAM_IMPACT := 21.
const BOLT_SPENT := 25.
const STONE_SPENT := 34.
const RAM_REACH := .916
const TOWER_CLEARANCE := .18
# Mount distances are authored in the local space of the Blender rig.
const TROT_STRIDE := 1.28
const MOUNTED_REACH := .94
const MOUNTED_TURN := .29
const MOUNTED_IMPACT := 24.
# The mounted archer shoots past the left side of the dromedary's neck.
const BOW_RELEASE := 16.
const BOW_TURN := -22.*PI/180.
const BOW_REACH := 1.20
const DIST := 27.
const CUTAWAY_SECONDS := .18
const MIN_ANIMATION_SPEED := .5
const MAX_ANIMATION_SPEED := 3.
const ANIMATION_SPEED_STEP := .1
var animation_speed := 1.:
	set(value):
		animation_speed = snappedf(clampf(value,MIN_ANIMATION_SPEED,MAX_ANIMATION_SPEED),ANIMATION_SPEED_STEP)
var skip_animations := false:
	set(value):
		if skip_animations==value:
			return
		skip_animations = value
		for model: Node3D in pieces.values():
			_rest_pose(model)
var panel_width := 0.
var pieces := {}
var _piece_sets: Dictionary[int,String] = {1:"knights", -1:"knights"}
var _mated_side := 0
var camera := Camera3D.new()
var elevation := REST_ELEVATION
var yaw := 0.
var zoom := 1.
var focus := Vector3.ZERO
var flipped := false
var materials := {}
var soldier_materials := {}
var vestments := {}
var bishop_portrait := StandardMaterial3D.new()
var guard_portrait: StandardMaterial3D
var siege_materials := {}
var regalia := {}
var portraits := {}
var sovereign := {}
var king_portraits := {}
var earth := ShaderMaterial.new()
var _scree := ShaderMaterial.new()
var _temple := ShaderMaterial.new()
var _scenery: Dictionary[MeshInstance3D,Array] = {}
var _occluders: Dictionary[MeshInstance3D,BoardOccluder] = {}
var _buildings: Dictionary[MeshInstance3D,Vector3] = {}
var _cutaway: Dictionary[MeshInstance3D,float] = {}
var _fading: Dictionary[MeshInstance3D,bool] = {}
var environment := "forest":
	set(value):
		if value not in ENVIRONMENTS or value==environment:
			return
		environment = value
		if is_node_ready():
			_apply_environment()
			_apply_lighting()
var view_height: float
var rotating: Tween
var env := Environment.new()
var sky := ProceduralSkyMaterial.new()
var key := DirectionalLight3D.new()
var rim := DirectionalLight3D.new()
var _gear: NightPiece.Gear
var night := false:
	set(value):
		if night==value:
			return
		night = value
		if is_node_ready():
			_apply_lighting()
			# A moving piece temporarily has no entry in the square map.
			for model in get_children():
				if model.has_meta("piece") and not model.is_queued_for_deletion():
					_dress(model)


func _ready() -> void:
	bishop_portrait.albedo_texture = preload("res://assets/bishop_portrait.png")
	bishop_portrait.roughness = .59
	bishop_portrait.emission_enabled = true
	bishop_portrait.emission = Color.BLACK
	bishop_portrait.emission_texture = bishop_portrait.albedo_texture
	bishop_portrait.emission_energy_multiplier = .17
	guard_portrait = bishop_portrait.duplicate()
	guard_portrait.albedo_color = Color("dcaa86")
	for color in [1,-1]:
		var m := StandardMaterial3D.new()
		m.albedo_texture = preload("res://assets/ivory.png") if color==1 else preload("res://assets/obsidian.png")
		m.metallic_texture = preload("res://assets/finish.png")
		m.roughness_texture = m.metallic_texture
		m.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.metallic = 1.
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		materials[color]=m
		var steel: StandardMaterial3D = m.duplicate()
		steel.albedo_texture = preload("res://assets/soldier_light.png") if color==1 else preload("res://assets/soldier_dark.png")
		steel.roughness_texture = preload("res://assets/soldier_finish.png")
		steel.metallic_texture = steel.roughness_texture
		steel.normal_enabled = true
		steel.normal_texture = preload("res://assets/soldier_normal.png")
		steel.vertex_color_use_as_albedo = true
		soldier_materials[color] = steel
		var robe: StandardMaterial3D = steel.duplicate()
		robe.albedo_texture = preload("res://assets/brocade_light.png") if color==1 else preload("res://assets/brocade_dark.png")
		robe.roughness_texture = preload("res://assets/brocade_finish.png")
		robe.metallic_texture = robe.roughness_texture
		robe.normal_texture = preload("res://assets/brocade_normal.png")
		vestments[color] = robe
		var timber: StandardMaterial3D = steel.duplicate()
		timber.albedo_texture = preload("res://assets/siege_light.png") if color==1 else preload("res://assets/siege_dark.png")
		timber.roughness_texture = preload("res://assets/siege_finish.png")
		timber.metallic_texture = timber.roughness_texture
		timber.normal_texture = preload("res://assets/siege_normal.png")
		siege_materials[color] = timber
		var royal: StandardMaterial3D = steel.duplicate()
		royal.albedo_texture = preload("res://assets/regalia_light.png") if color==1 else preload("res://assets/regalia_dark.png")
		royal.roughness_texture = preload("res://assets/regalia_finish.png")
		royal.metallic_texture = royal.roughness_texture
		royal.normal_texture = preload("res://assets/regalia_normal.png")
		regalia[color] = royal
		# A little warm fill keeps the eyelids and nose readable under the crown.
		var skin: StandardMaterial3D = royal.duplicate()
		skin.emission_enabled = true
		skin.emission = Color.BLACK
		skin.emission_texture = royal.albedo_texture
		skin.emission_energy_multiplier = .17
		portraits[color] = skin
		var velvet: StandardMaterial3D = steel.duplicate()
		velvet.albedo_texture = preload("res://assets/sovereign_light.png") if color==1 else preload("res://assets/sovereign_dark.png")
		velvet.roughness_texture = preload("res://assets/sovereign_finish.png")
		velvet.metallic_texture = velvet.roughness_texture
		velvet.normal_texture = preload("res://assets/sovereign_normal.png")
		sovereign[color] = velvet
		var face: StandardMaterial3D = velvet.duplicate()
		face.emission_enabled = true
		face.emission = Color.BLACK
		face.emission_texture = velvet.albedo_texture
		face.emission_energy_multiplier = .17
		king_portraits[color] = face
	_battlefield()
	add_child(camera)
	camera.current=true
	camera.near=.2
	camera.far=85.
	_lights()
	get_window().size_changed.connect(_resize)
	_resize()


func _resize() -> void:
	# Budget physical pixels for the 3D pass. FSR 2 reconstructs larger
	# frames while the HUD and picking keep their original coordinates.
	var window := get_window()
	var pixels := window.size.x * window.size.y
	if pixels <= 0:
		return
	window.scaling_3d_scale = minf(1.,sqrt(float(MAX_3D_PIXELS)/pixels))
	frame()


func _foliage(atlas: Texture2D, grain: Texture2D, cherry := false) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://game/sakura.gdshader")
	mat.set_shader_parameter("grain",grain)
	mat.set_shader_parameter("atlas",atlas)
	mat.set_shader_parameter("cherry",cherry)
	return mat


func _battlefield() -> void:
	var board := preload("res://assets/board.glb").instantiate()
	add_child(board)
	_paint(board,1)
	board.add_child(preload("res://assets/landscapes.glb").instantiate())
	earth.shader = preload("res://game/field.gdshader")
	earth.set_shader_parameter("soil",preload("res://assets/field.png"))
	earth.set_shader_parameter("relief",preload("res://assets/field_normal.png"))
	earth.set_shader_parameter("wear",preload("res://assets/field_surface.png"))
	earth.set_shader_parameter("drifts",preload("res://assets/drifts.png"))
	var grain := preload("res://assets/field_grain.png")
	earth.set_shader_parameter("grain",grain)
	_temple.shader = preload("res://game/masonry.gdshader")
	_temple.set_shader_parameter("grain",grain)
	var blossoms := _foliage(preload("res://assets/blossoms.png"),grain,true)
	var cedars := _foliage(preload("res://assets/cedars.png"),grain)
	var azaleas := _foliage(preload("res://assets/canopy.png"),grain)
	for mesh: MeshInstance3D in board.find_children("*","MeshInstance3D",true,false):
		var ruin := mesh.name.begins_with("Arch") or mesh.name.begins_with("Pillar")
		var cypress := mesh.name.begins_with("Cypress")
		var street := mesh.name in ["ForumNorth","ForumWest","ForumSouth","ForumEast"]
		var hall := mesh.name in ["TempleNorth","TempleWest","TempleSouth","TempleEast"]
		var grove := mesh.name.begins_with("Cedars")
		var cherry := mesh.name.begins_with("Sakura")
		match mesh.name:
			"Meadow","Canopy","Grove":
				_scenery[mesh] = ["forest"]
			"Sandstone","Scrub","Palms":
				_scenery[mesh] = ["desert"]
			"Slate","Sedge":
				_scenery[mesh] = ["tundra"]
			"Debris","ForumWeeds":
				_scenery[mesh] = ["coast"]
			_ when ruin or cypress or cherry:
				_scenery[mesh] = ["volcanic" if cherry else "coast"]
				_occluders[mesh] = BoardOccluder.new(mesh.mesh)
			_ when street or hall or grove:
				_scenery[mesh] = ["coast" if street else "volcanic"]
				var center := mesh.get_aabb().get_center()
				# Each grove follows the wall in front of it, even with asymmetric trees.
				var direction := Vector3(center.x,0,center.z).normalized()
				_buildings[mesh] = direction.snapped(Vector3.ONE) if grove else direction
			"Fortress","Court":
				_scenery[mesh] = ["castle"]
			"TemplePaths","GardenStones","Irises","Azaleas","KoiPonds","CherryPetals":
				_scenery[mesh] = ["volcanic"]
			"Palace","PoolEdges","GardenWater","Fountains","FountainJets","GardenBeds","GardenTrees":
				_scenery[mesh] = ["garden"]
			"Markers","Scree":
				_scenery[mesh] = ["forest","desert","tundra"]
			_ when mesh.name in ["Outworks","Brushwood","Camp_N","Camp_S"] or mesh.name.begins_with("Standard"):
				_scenery[mesh] = ["forest","desert","tundra"]
		if mesh.name == "Field":
			mesh.material_override = earth
		elif hall or mesh.name=="TemplePaths":
			mesh.material_override = _temple
		elif cherry or grove or mesh.name=="Azaleas":
			mesh.material_override = blossoms if cherry else (cedars if grove else azaleas)
			mesh.custom_aabb = mesh.get_aabb().grow(.1)
		elif mesh.name=="GardenStones":
			var granite := ShaderMaterial.new()
			granite.shader = preload("res://game/garden_stone.gdshader")
			granite.set_shader_parameter("grain",grain)
			mesh.material_override = granite
		elif mesh.name=="CherryPetals":
			var petals := ShaderMaterial.new()
			petals.shader = preload("res://game/petals.gdshader")
			mesh.material_override = petals
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mesh.custom_aabb = mesh.get_aabb().grow(.46)
		elif mesh.name=="KoiPonds":
			var pond := ShaderMaterial.new()
			pond.shader = preload("res://game/pond.gdshader")
			pond.set_shader_parameter("grain",grain)
			mesh.material_override = pond
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif mesh.name in ["GardenWater","FountainJets"]:
			var water := ShaderMaterial.new()
			if mesh.name=="FountainJets":
				water.shader = preload("res://game/fountain_jets.gdshader")
				mesh.custom_aabb = mesh.get_aabb().grow(.12)
				# Keep the small spray quads intact until they recede from view.
				mesh.lod_bias = 6.
			else:
				water.shader = preload("res://game/fountain.gdshader")
			water.set_shader_parameter("grain",grain)
			mesh.material_override = water
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif ruin or street or mesh.name in ["Debris","Fortress","Court",
				"Palace","PoolEdges","Fountains","GardenBeds"]:
			var masonry := ShaderMaterial.new()
			masonry.shader = preload("res://game/masonry.gdshader")
			masonry.set_shader_parameter("grain",grain)
			masonry.set_shader_parameter("fountain",mesh.name=="Fountains")
			if mesh.name in ["Fortress","Palace"]:
				masonry.set_shader_parameter("cutaway",3.6)
			mesh.material_override = masonry
		elif mesh.name in ["Scree","Sandstone","Slate"]:
			var stone := _scree if mesh.name=="Scree" else ShaderMaterial.new()
			stone.shader = preload("res://game/flint.gdshader")
			stone.set_shader_parameter("grain",grain)
			stone.set_shader_parameter("outcrop",mesh.name!="Scree")
			stone.set_shader_parameter("snow",mesh.name=="Slate")
			mesh.material_override = stone
		elif mesh.name in ["Outworks","Brushwood"]:
			mesh.material_override = siege_materials[1]
		elif mesh.name.begins_with("Standard") or mesh.name in ["Meadow","Scrub","Sedge","ForumWeeds","Irises"]:
			var mat := ShaderMaterial.new()
			mat.shader = preload("res://game/wind.gdshader")
			var team := -1 if mesh.name.begins_with("Standard_N") else 1
			mat.set_shader_parameter("atlas",materials[team].albedo_texture)
			mat.set_shader_parameter("banner",mesh.name.begins_with("Standard"))
			mesh.material_override = mat
			mesh.custom_aabb = mesh.get_aabb().grow(.12)
		elif cypress or mesh.name in ["Canopy","Grove","Camp_N","Camp_S","Palms","GardenTrees"]:
			var backdrop := ShaderMaterial.new()
			backdrop.shader = preload("res://game/backdrop.gdshader")
			var atlas: Texture2D = materials[-1 if mesh.name=="Camp_N" else 1].albedo_texture
			if mesh.name=="Canopy":
				atlas = preload("res://assets/canopy.png")
				backdrop.set_shader_parameter("foliage",true)
			elif cypress or mesh.name in ["Palms","GardenTrees"]:
				backdrop.set_shader_parameter("palms",true)
				backdrop.set_shader_parameter("cutaway",not cypress)
			backdrop.set_shader_parameter("atlas",atlas)
			mesh.material_override = backdrop
	_apply_environment()


func _set_cutaway(mesh: MeshInstance3D, amount: float) -> void:
	_cutaway[mesh] = amount
	mesh.visible = amount<1.
	mesh.set_instance_shader_parameter(&"cutaway_fade",smoothstep(0.,1.,amount))


func _target_cutaway(mesh: MeshInstance3D, hidden: bool, immediate: bool) -> void:
	if immediate:
		_set_cutaway(mesh,float(hidden))
	elif _cutaway[mesh]==float(hidden):
		_fading.erase(mesh)
	else:
		_fading[mesh] = hidden


func _process(delta: float) -> void:
	# Keep fading after the orbit stops. Reversals continue from the current
	# opacity, even if several camera updates arrive in a single frame.
	if _fading.is_empty():
		return
	for mesh: MeshInstance3D in _fading.keys():
		var target := float(_fading[mesh])
		var amount := move_toward(_cutaway[mesh],target,delta/CUTAWAY_SECONDS)
		_set_cutaway(mesh,amount)
		if amount==target:
			_fading.erase(mesh)


func _frame_scenery(immediate := false) -> void:
	if environment not in ["coast","volcanic"]:
		return
	var eye := camera.position
	for mesh in _buildings:
		if environment in _scenery[mesh]:
			# Look through the near buildings once outside the courtyard.
			var hidden := _buildings[mesh].dot(eye)>=(9. if environment=="volcanic" else 11.5)
			_target_cutaway(mesh,hidden,immediate)
	for mesh in _occluders:
		if environment in _scenery[mesh]:
			_target_cutaway(mesh,_occluders[mesh].obstructs_board(eye),immediate)


func _apply_environment() -> void:
	env.ssr_enabled = environment in ["garden","volcanic"]
	# Keep the same Field and its move, hover and hint uniforms across changes.
	_fading.clear()
	_cutaway.clear()
	for mesh in _scenery:
		mesh.visible = environment in _scenery[mesh]
	_frame_scenery(true)
	for landscape in ENVIRONMENTS:
		if landscape!="forest":
			earth.set_shader_parameter(landscape,landscape==environment)
	_scree.set_shader_parameter("snow",environment=="tundra")
	_scree.set_shader_parameter("sandstone",environment=="desert")


func _lights() -> void:
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.background_energy_multiplier = .65
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = .87
	env.tonemap_white = 4.
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_density = .92
	env.fog_sky_affect = .05
	env.ssao_enabled = true
	env.ssao_radius = .38
	env.ssao_intensity = 3.5
	env.ssao_power = 1.55
	env.ssao_light_affect = .8
	env.ssao_detail = .9
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	env.glow_hdr_threshold = 2.
	env.glow_intensity = .43
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	add_child(key)
	key.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	key.directional_shadow_max_distance = 39.
	key.shadow_bias = .022
	key.shadow_normal_bias = .43
	add_child(rim)
	_apply_lighting()


func _apply_lighting() -> void:
	sky.sky_top_color = Color("36558a") if night else Color("7c99ba")
	sky.sky_horizon_color = Color("86ace3") if night else Color("ffe7bf")
	sky.ground_horizon_color = Color("354972") if night else Color("ceb495")
	sky.ground_bottom_color = Color("14172c") if night else Color("36303a")
	env.fog_light_color = Color("243758") if night else Color("b4b4a4")
	env.fog_depth_begin = 32.
	env.fog_depth_end = 47.
	# A little blue fill keeps empty squares readable even with just two kings.
	env.ambient_light_color = Color("779ef8") if night else Color.BLACK
	env.ambient_light_sky_contribution = .68 if night else 1.
	env.ambient_light_energy = 1.4 if night else .38
	env.glow_enabled = night
	# At night only the pieces cast light against the cool ambient sky.
	key.visible = not night
	key.shadow_enabled = not night
	rim.visible = not night
	key.rotation_degrees = Vector3(-38,-56,0)
	key.light_color = Color("ffdfaf")
	key.light_energy = 2.35
	key.shadow_blur = 1.
	rim.rotation_degrees = Vector3(-33,145,0)
	rim.light_color = Color("b2d9ff")
	rim.light_energy = .71
	if environment=="desert":
		env.fog_light_color = Color("40364b") if night else Color("efbb85")
		if not night:
			sky.sky_top_color = Color("6297bf")
			sky.sky_horizon_color = Color("ffe0b0")
			key.light_color = Color("ffdcac")
			key.rotation_degrees.x = -49.
	elif environment=="tundra":
		env.fog_light_color = Color("2b4867") if night else Color("b4cde3")
		if not night:
			sky.sky_top_color = Color("688ebc")
			sky.sky_horizon_color = Color("d7e7fa")
			sky.ground_horizon_color = Color("a5b6c8")
			key.light_color = Color("fff0dc")
			key.light_energy = 2.
			key.shadow_blur = 1.4
	elif environment=="coast":
		env.fog_depth_end = 55.
		env.fog_light_color = Color("243050") if night else Color("c9b6a6")
		sky.sky_horizon_color = Color("253556") if night else Color("ffdfbc")
		sky.ground_horizon_color = sky.sky_horizon_color
		if not night:
			sky.sky_top_color = Color("457fae")
			key.light_color = Color("fff0cb")
			key.rotation_degrees.x = -52.
	elif environment=="castle":
		env.fog_light_color = Color("352f49") if night else Color("d8bc98")
		if not night:
			key.light_color = Color("ffdcaa")
			key.rotation_degrees.x = -54.
	elif environment=="volcanic":
		env.fog_light_color = Color("323152") if night else Color("ebcbd0")
		env.fog_depth_end = 57.
		sky.sky_horizon_color = Color("514776") if night else Color("ffe2db")
		if not night:
			sky.sky_top_color = Color("6496c8")
			key.light_color = Color("fff1de")
			key.rotation_degrees = Vector3(-58,-37,0)
			key.shadow_blur = 1.3
	elif environment=="garden":
		env.fog_light_color = Color("243859") if night else Color("efceac")
		sky.sky_horizon_color = Color("587abc") if night else Color("c3e5f8")
		sky.ground_horizon_color = sky.sky_horizon_color
		sky.ground_bottom_color = Color("253256") if night else Color("b0c9d9")
		if not night:
			sky.sky_top_color = Color("377fc3")
			key.light_color = Color("ffe8be")
			key.rotation_degrees = Vector3(-55,-34,0)
			key.shadow_blur = 1.25
	_temple.set_shader_parameter("lit",night)


func frame() -> void:
	var size := get_viewport().get_visible_rect().size
	var rad := deg_to_rad(elevation)
	var back := Vector3(sin(yaw),0,cos(yaw))
	var span := absf(sin(yaw)) + absf(cos(yaw))
	view_height = maxf(9.55*span*sin(rad)+1.18,10.4*span*size.y/(size.x-panel_width)) / zoom
	var target := focus + Vector3.UP*.06 + back*(.36*sin(rad))
	camera.position = target + (back*cos(rad)+Vector3.UP*sin(rad))*DIST
	camera.look_at(target)
	var near_h := view_height*camera.near/DIST
	camera.set_frustum(near_h,Vector2(near_h*.5*panel_width/size.y,0),camera.near,camera.far)
	_frame_scenery()


func _paint(model: Node, team: int) -> void:
	var surface_material: Material = soldier_materials[team] if model.has_node("AnimationPlayer") else materials[team]
	if model.has_meta("siege"):
		surface_material = siege_materials[team]
	elif model.has_meta("queen"):
		surface_material = regalia[team]
	elif model.has_meta("king"):
		surface_material = sovereign[team]
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		var portrait: StringName = mesh.get_parent().name if mesh.name.ends_with("Eyelid") else mesh.name
		if mesh.name == "Vestments":
			mesh.material_override = vestments[team]
		elif mesh.name == "DruidLocks":
			# The light atlas has gray hair fibers for both druids.
			mesh.material_override = soldier_materials[1]
		elif mesh.name.begins_with("EgyptianSkin_") or portrait in ["GuardPortrait","EgyptianPortrait"]:
			mesh.material_override = guard_portrait
		elif mesh.name.begins_with("RomanSkin_") or mesh.name.begins_with("CelticSkin_") or (
				portrait in ["BishopPortrait","NorsePortrait","RomanPortrait","CelticPortrait"]):
			mesh.material_override = bishop_portrait
		elif model.has_meta("king") and (mesh.name == "KingPortrait" or mesh.name.ends_with("Eyelid") or mesh.name.ends_with("Hand")):
			mesh.material_override = king_portraits[team]
		elif mesh.name == "QueenPortrait" or mesh.name.ends_with("Eyelid"):
			mesh.material_override = portraits[team]
		else:
			mesh.material_override = surface_material


static func center(sq: int) -> Vector3:
	return Vector3(sq%8-3.5,0,3.5-(sq>>3))


static func facing(sq: int, color: int, mounted := false) -> float:
	var angle := .64 if mounted else .34
	return (0. if color==1 else PI) + signf(sq%8-3.5)*angle*color


func piece_set(team: int) -> String:
	return _piece_sets[team]


func set_piece_set(team: int, army: String) -> void:
	if army not in ARMIES or piece_set(team)==army:
		return
	_piece_sets[team] = army
	# The displayed board may be an earlier ply. Keep the other army's poses.
	for sq in pieces.keys():
		var old: Node3D = pieces[sq]
		var piece: int = old.get_meta("piece")
		if signi(piece)==team:
			old.queue_free()
			spawn(sq,piece)


func spawn(sq: int, piece: int) -> Node3D:
	var team := signi(piece)
	var army := piece_set(team)
	var model: Node3D = ARMIES[army][absi(piece)].instantiate()
	add_child(model)
	model.set_meta("piece",piece)
	if absi(piece)==Chess.PAWN:
		model.set_meta("foot_soldier",true)
		if army in ["eastern","japanese"]:
			model.set_meta("spear",model.find_child("RightGauntlet",true,false))
		elif army=="vikings":
			model.set_meta("axe",model.find_child("RightGauntlet",true,false))
		elif army in ["romans","egyptians","celts"]:
			model.set_meta("short_sword",model.find_child("RightGauntlet",true,false))
			if army=="egyptians":
				model.set_meta("khopesh",true)
		if army=="japanese":
			model.set_meta("banner",model.find_child("Sashimono",true,false))
	elif absi(piece)==Chess.BISHOP:
		var bow := model.find_child("Longbow",true,false)
		if bow:
			model.set_meta("bishop",bow)
			model.set_meta("archer",model.find_child("FlightArrow",true,false))
		else:
			model.set_meta("bishop",model.find_child("BattleStaff",true,false))
		if army=="romans":
			model.set_meta("aquila",true)
		elif army=="egyptians":
			model.set_meta("ankh",true)
	elif absi(piece)==Chess.QUEEN:
		model.set_meta("queen",true)
		if army=="vikings":
			model.set_meta("battle_axe",model.find_child("BattleAxe",true,false))
	elif absi(piece)==Chess.KING:
		model.set_meta("king",true)
	elif absi(piece)==Chess.KNIGHT:
		model.set_meta("mounted",true)
		if army=="egyptians":
			model.set_meta("camel",model.find_child("CamelHead",true,false))
	elif absi(piece)==Chess.ROOK:
		model.set_meta("siege",model.find_children("Wheel_*","MeshInstance3D",true,false))
		if army in ["eastern","romans"]:
			model.set_meta("shot",model.find_child("Shot",true,false))
		if army=="romans":
			model.set_meta("ballista",model.find_child("Vexillum",true,false))
	_paint(model,team)
	model.scale = Vector3.ONE*SIZE[absi(piece)]
	_place(model,sq)
	var player: AnimationPlayer = model.get_node("AnimationPlayer")
	for clip in ["walk","idle"]:
		player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	_rest_pose(model)
	if night:
		_dress(model)
	return model


func _dress(model: Node3D) -> void:
	if night:
		if not _gear:
			_gear = NightPiece.Gear.new()
		var team := signi(model.get_meta("piece"))
		var equipment := NightPiece.new()
		if model.has_meta("shot"):
			equipment.flight_frames = Vector2(SIEGE_RELEASE,RAM_IMPACT)
		elif model.has_meta("archer"):
			equipment.flight_frames = Vector2(LONGBOW_RELEASE,LONGBOW_IMPACT)
		elif model.has_meta("camel"):
			equipment.flight_frames = Vector2(BOW_RELEASE,MOUNTED_IMPACT)
		equipment.equip(model,piece_set(team),_gear,soldier_materials[team])
	else:
		var equipment: NightPiece = model.get_meta("night_piece")
		model.remove_meta("night_piece")
		equipment.restore_day_equipment()
		equipment.free()


func _place(model: Node3D, sq: int) -> void:
	model.position = center(sq)
	model.rotation.y = facing(sq,signi(model.get_meta("piece")),model.has_meta("mounted"))
	pieces[sq] = model


func _rest_pose(model: Node3D, play_kneel := false) -> void:
	var player: AnimationPlayer = model.get_node("AnimationPlayer")
	if signi(model.get_meta("piece"))==_mated_side and not model.has_meta("siege"):
		if play_kneel and not skip_animations:
			animate(model,"kneel")
		else:
			# Show the final pose without replaying the bow.
			player.play("kneel",0.)
			player.seek(player.current_animation_length,true)
			player.pause()
	elif skip_animations:
		# Use a neutral pose instead of freezing the character mid-blink.
		player.play("idle",0.)
		player.seek(0.,true)
		player.pause()
	elif player.current_animation!="idle":
		player.play("idle",0.,randf_range(.76,1.18))
		player.seek(randf()*player.current_animation_length,true)


func kneel(team: int) -> void:
	_mated_side = team
	for model: Node3D in pieces.values():
		_rest_pose(model,true)


func animate(model: Node3D, clip: String, speed := 1.) -> void:
	var player: AnimationPlayer = model.get_node("AnimationPlayer")
	# The articulated clips key every joint, allowing direct blends.
	if clip=="idle" and player.current_animation=="idle":
		return
	# Keep resting poses natural between moves, even at the fastest setting.
	if clip!="idle":
		speed *= animation_speed
	var blend := (.12 if clip!="die" else .055)/animation_speed
	player.play(clip,blend if player.is_playing() else 0.,speed)
	player.advance(0)


func populate(board: PackedInt32Array, mated_side := 0) -> void:
	# Keep unchanged models and their idle poses when stepping through history.
	var pose_changed := _mated_side!=mated_side
	_mated_side = mated_side
	for sq in 64:
		if pieces.has(sq):
			if pieces[sq].get_meta("piece")==board[sq]:
				if pose_changed:
					_rest_pose(pieces[sq])
				continue
			pieces[sq].queue_free()
			pieces.erase(sq)
		if board[sq]:
			spawn(sq,board[sq])


# Keep picking and the 2D move markers aligned with the off-centre frustum,
# including on high-DPI displays and during orbit / flip.
func _screen_center() -> Vector2:
	return (get_viewport().get_visible_rect().size - Vector2(panel_width,0))*.5


func project(point: Vector3) -> Vector2:
	var rel := camera.to_local(point)
	var scale_factor := get_viewport().get_visible_rect().size.y*DIST/view_height
	return _screen_center() + Vector2(rel.x,-rel.y)*scale_factor / maxf(.01,-rel.z)


func surface(mouse: Vector2, height := 0.) -> Vector3:
	var dp := (mouse - _screen_center())*view_height/get_viewport().get_visible_rect().size.y
	var ray := camera.basis * Vector3(dp.x,-dp.y,-DIST)
	return camera.position + ray*((height-camera.position.y)/ray.y)


func square_at(mouse: Vector2) -> int:
	var pt := surface(mouse)
	return Chess.square(Vector2i(floori(pt.x+4),floori(4-pt.z)))


func _near_detail(mouse: Vector2, point: Vector3, radius: float, span := Vector3.ZERO) -> bool:
	var at := project(point)
	var nearest := at
	if span != Vector3.ZERO:
		nearest = Geometry2D.get_closest_point_to_segment(mouse,project(point-span),project(point+span))
	return mouse.distance_to(nearest)<at.distance_to(project(point+camera.basis.x*radius))


func pick(mouse: Vector2, targets: Array) -> int:
	var tile := square_at(mouse)
	# A rider's helmet can project almost a full square behind his mount.
	# Keep exact square centers usable even on a crowded back rank.
	if tile in targets or (tile >= 0 and surface(mouse).distance_to(center(tile)) < .055):
		return tile
	# Long weapons, back banners and catapult cups can project outside their square.
	for sq in pieces:
		var model: Node3D = pieces[sq]
		if model.has_meta("camel"):
			var camel: Node3D = model.get_meta("camel")
			var muzzle := camel.global_basis*Vector3(0,-.02,-.107)
			if _near_detail(mouse,camel.global_position+muzzle,.11,muzzle):
				return sq
			if _near_detail(mouse,model.to_global(Vector3(0,1.404,0)),.14,model.global_basis.y*.175):
				return sq
		if model.has_meta("banner"):
			var banner: Node3D = model.get_meta("banner")
			if _near_detail(mouse,banner.to_global(BANNER_CENTER),.09,banner.global_basis.y*.145):
				return sq
		if model.has_meta("shot"):
			var shot: Node3D = model.get_meta("shot")
			if _near_detail(mouse,shot.global_position,.16):
				return sq
		if model.has_meta("ballista"):
			var flag: MeshInstance3D = model.get_meta("ballista")
			if _near_detail(mouse,flag.to_global(flag.get_aabb().get_center()),.17):
				return sq
		var weapon: Node3D
		var offset: Vector3
		var radius := 1.
		if model.has_meta("spear"):
			weapon = model.get_meta("spear")
			offset = SPEAR_TIP
			radius = .43
		elif model.has_meta("axe"):
			weapon = model.get_meta("axe")
			offset = AXE_HEAD
			radius = .78
		elif model.has_meta("short_sword"):
			weapon = model.get_meta("short_sword")
			offset = SHORT_SWORD_TIP
			radius = .42
			if model.has_meta("khopesh") and _near_detail(mouse,weapon.to_global(KHOPESH_EDGE),.056,weapon.global_basis.y*.085):
				return sq
		elif model.has_meta("battle_axe"):
			weapon = model.get_meta("battle_axe")
			offset = Vector3.UP*.49
			# Project both bits. The head is much narrower when viewed edge-on.
			if _near_detail(mouse,weapon.to_global(offset),.105,weapon.global_basis.x*.155):
				return sq
		elif model.has_meta("bishop"):
			weapon = model.get_meta("bishop")
			if model.has_meta("archer"):
				# Use the actual nock-to-tip lengths for the asymmetrical yumi.
				for part in ["UpperString","LowerString"]:
					var cord: MeshInstance3D = weapon.get_node(part)
					var end := cord.to_global(2.*cord.get_aabb().get_center())
					var span := (end-weapon.global_position)*.5
					if _near_detail(mouse,end-span,.08,span):
						return sq
				continue
			offset = Vector3.UP*.705
			if model.has_meta("aquila") or model.has_meta("ankh"):
				# Spread wings extend either side of the shaft on both standards.
				if _near_detail(mouse,weapon.to_global(offset),.096,weapon.global_basis.x*.176):
					return sq
				if model.has_meta("ankh"):
					if _near_detail(mouse,weapon.to_global(Vector3.UP*.791),.076):
						return sq
				elif _near_detail(mouse,weapon.to_global(Vector3.UP*.44),.11):
					return sq
		else:
			continue
		var head := weapon.to_global(offset)
		var tip := project(head)
		var pixels := tip.distance_to(project(head+camera.basis.x*.1))
		var shaft := Geometry2D.get_closest_point_to_segment(mouse,project(weapon.global_position),tip)
		if mouse.distance_to(tip)<pixels*radius or mouse.distance_to(shaft)<.42*pixels:
			return sq
	for h in [1.28,1.06,0.,.82,.57,.32,.13]:
		var p := surface(mouse,h)
		var sq := Chess.square(Vector2i(floori(p.x+4),floori(4-p.z)))
		if not pieces.has(sq):
			continue
		var tower: bool = pieces[sq].has_meta("siege")
		if pieces[sq].has_meta("shot") and not pieces[sq].has_meta("ballista") and h>1.:
			continue
		if pieces[sq].has_meta("king") and h>1. and Vector2(p.x-center(sq).x,p.z-center(sq).z).length()<.19:
			return sq
		var crowned: bool = pieces[sq].has_meta("bishop") or pieces[sq].has_meta("queen")
		if h > 1. and not tower and not pieces[sq].has_meta("mounted") and not (h < 1.1 and crowned):
			continue
		var radius := .19 if h > 1. else (.38 if h == 0. else .30)
		if tower:
			radius = .35
		if Vector2(p.x-center(sq).x,p.z-center(sq).z).length() < radius:
			return sq
	return tile


func orbit(delta: Vector2) -> void:
	if rotating and rotating.is_running():
		rotating.kill()
	yaw -= delta.x*.006
	elevation = clampf(elevation+delta.y*.25,14.,87.)
	frame()


func magnify(mouse: Vector2, factor: float) -> void:
	if rotating and rotating.is_running():
		rotating.kill()
	var before := surface(mouse,.35)
	zoom = clampf(zoom*factor,1.,5.)
	frame()
	focus += before-surface(mouse,.35)
	_constrain()


func pan(mouse: Vector2, delta: Vector2) -> void:
	if rotating and rotating.is_running():
		rotating.kill()
	focus += surface(mouse-delta)-surface(mouse)
	_constrain()


func _constrain() -> void:
	var limit := minf((zoom-1.)*4.25,4.)
	focus = Vector3(clampf(focus.x,-limit,limit),0,clampf(focus.z,-limit,limit))
	frame()


func reset_view(flip := false) -> void:
	if rotating:
		rotating.kill()
	if flip:
		flipped = not flipped
	var angle := PI if flipped else 0.
	rotating = create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	rotating.tween_property(self,"yaw",yaw+wrapf(angle-yaw,-PI,PI),.55)
	rotating.tween_property(self,"elevation",REST_ELEVATION,.55)
	rotating.tween_property(self,"zoom",1.,.55)
	rotating.tween_property(self,"focus",Vector3.ZERO,.55)
	rotating.tween_method(func(_t: float): frame(),0.,1.,.55)


func _steer(angle: float, model: Node3D) -> void:
	var turn := wrapf(angle-model.rotation.y,-PI,PI)
	for wheel: Node3D in model.get_meta("siege"):
		var axle := wheel.get_parent_node_3d()
		wheel.rotate_x(-turn*axle.position.x/WHEEL_RADIUS)
	model.rotation.y = angle


func _piece_tween() -> Tween:
	return create_tween().set_speed_scale(animation_speed)


func _face(model: Node3D, angle: float, seconds: float) -> void:
	var dest := model.rotation.y + wrapf(angle-model.rotation.y,-PI,PI)
	if model.has_meta("siege"):
		seconds = maxf(seconds,.08+.17*absf(dest-model.rotation.y))
		var turn := _piece_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		await turn.tween_method(_steer.bind(model),model.rotation.y,dest,seconds).finished
		return
	if model.has_meta("mounted"):
		seconds = maxf(seconds,.09+.13*absf(dest-model.rotation.y))
	await _piece_tween().tween_property(model,"rotation:y",dest,seconds).set_trans(Tween.TRANS_SINE).finished


func _knight_path(src: int, dst: int) -> Curve3D:
	# The two closest squares flank a knight's diagonal on opposite sides.
	# Bend away from each occupied one and thread the gap if both are busy.
	var chord := center(dst)-center(src)
	var step := -8*roundi(chord.z*.5) if absf(chord.z)>1. else roundi(chord.x*.5)
	var side := Vector3(-chord.z,0,chord.x).normalized()
	var away := side*signf(side.dot(center(src)-center(src+step)))
	var early := pieces.has(src+step)
	var late := pieces.has(dst-step)
	var bend := Vector3.ZERO
	var counter := Vector3.ZERO
	if early and late:
		bend = away*.36
		counter = -bend
	elif early or late:
		bend = away*(.18 if early else -.18)
		counter = bend
	var path := Curve3D.new()
	path.bake_interval = .03
	path.add_point(center(src),Vector3.ZERO,chord/3.0+bend)
	path.add_point(center(dst),-chord/3.0+counter)
	return path


static func _bearing(path: Curve3D, offset: float) -> float:
	var forward := path.sample_baked(minf(path.get_baked_length(),offset+.06))
	forward -= path.sample_baked(maxf(0.,offset-.06))
	return atan2(-forward.x,-forward.z)


func sound_lead() -> float:
	# Express real output latency in the time used by the movement and attack clips.
	return clampf(AudioServer.get_output_latency()+AudioServer.get_time_to_next_mix(),0.,.15)*animation_speed


func _contacts(travel: Tween, cue: StringName, seconds: float, count: float, first := 0.) -> void:
	# Schedule contacts on the motion tween so they finish with this leg of the move.
	var lead := sound_lead()
	for i in ceili(count-first):
		var progress := (i+first)/count
		if cue==&"wheel":
			# Invert the roll's sine easing to follow actual wheel revolutions.
			progress = acos(1.-2.*progress)/PI
		var delay := maxf(0.,seconds*progress-lead)
		travel.parallel().tween_callback(func(): piece_sound.emit(cue)).set_delay(delay)


func _ride(model: Node3D, path: Curve3D, dst: Vector3) -> void:
	var start := path.get_closest_offset(model.position)
	var end := path.get_closest_offset(dst)
	await _face(model,_bearing(path,start),.12)
	# Travel in units of arc length so planted hooves hold through the bends.
	var seconds := .10+.46*(end-start)
	var stride := TROT_STRIDE*model.scale.x
	animate(model,"walk",.8*(end-start)/(stride*seconds))
	var travel := _piece_tween()
	travel.tween_method(func(offset: float):
		model.position = path.sample_baked(offset)
		model.rotation.y = _bearing(path,offset)
	,start,end,seconds)
	# Two contacts per cycle for both the horse's trot and the camel's pace.
	_contacts(travel,&"hoof",seconds,2.*(end-start)/stride)
	await travel.finished
	model.position = dst
	animate(model,"idle")


func _roll(model: Node3D, path: Curve3D, seconds: float) -> void:
	var distance := path.get_baked_length()
	var stride := TAU*WHEEL_RADIUS*model.scale.x
	# Drive the baked wheel rotation by distance, including acceleration,
	# braking and the longer curved route around the king.
	var player: AnimationPlayer = model.get_node("AnimationPlayer")
	player.play("walk",0.)
	player.pause()
	var travel := _piece_tween()
	travel.tween_method(func(offset: float):
		model.position = path.sample_baked(offset)
		_steer(_bearing(path,offset),model)
		player.seek(fposmod(offset/stride,1.),true)
	,0.,distance,seconds).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_contacts(travel,&"wheel",seconds,distance/stride,.16)
	await travel.finished
	# Transfer the final bearing angle to the wheel before idling.
	for wheel: Node3D in model.get_meta("siege"):
		wheel.rotate_x(-TAU*distance/stride)
	player.seek(0.,true)
	model.position = path.get_point_position(path.point_count-1)
	animate(model,"idle")


func _march(model: Node3D, dst: Vector3, seconds: float, path: Curve3D = null) -> void:
	if path:
		await _ride(model,path,dst)
		return
	var src := model.position
	if model.has_meta("siege"):
		var road := Curve3D.new()
		road.add_point(src)
		road.add_point(dst)
		await _roll(model,road,.18+.47*src.distance_to(dst))
		return
	# All walkers plant each foot over .40 model units at frames 10 and 25.
	var distance := src.distance_to(dst)
	seconds = .12+distance*.71
	if model.has_meta("bishop") or model.has_meta("queen"):
		seconds -= maxf(0.,distance-2.)*.24
	elif model.has_meta("king"):
		# Finish the two-square castle before the tower finishes its arc.
		seconds = minf(1.08,seconds+.08)
	var stride_rate := distance / (.80*model.scale.x*seconds)
	animate(model,"walk",stride_rate)
	var travel := _piece_tween()
	travel.tween_property(model,"position",dst,seconds)
	var step := &"boot"
	if model.has_meta("bishop") and not model.has_meta("archer"):
		step = &"robe"
	elif model.has_meta("queen"):
		step = &"queen_step"
	elif model.has_meta("king"):
		step = &"king_step"
	_contacts(travel,step,seconds,seconds*stride_rate*2.,10./15.)
	await travel.finished
	model.position = dst
	animate(model,"idle")


func _castle(move: Dictionary, king: Node3D, heading: float) -> void:
	var tower: Node3D = pieces[move.rook]
	var dst: int = (move.src+move.to)>>1
	var color := signi(move.piece)
	pieces.erase(move.rook)
	pieces[dst] = tower
	var path := Curve3D.new()
	var chord := center(dst)-tower.position
	var clearance := Vector3.BACK*1.16*color
	path.bake_interval = .025
	path.add_point(tower.position,Vector3.ZERO,chord/3.+clearance)
	path.add_point(center(dst),-chord/3.+clearance)
	_face(king,heading,.17)
	await _face(tower,_bearing(path,0.),.31)
	_march(king,center(move.to),.88)
	await _roll(tower,path,1.08)
	await _face(tower,facing(dst,color),.15)


func _extend_shot(player: AnimationPlayer, arrow: Node3D, extra: float) -> void:
	# The imported shot spans one diagonal. Apply the remaining distance only
	# in flight, after the mixer has sampled the nocked arrow for this frame.
	var frame := player.current_animation_position*30.
	if frame>LONGBOW_RELEASE and frame<LONGBOW_IMPACT+1.:
		var u := clampf((frame-LONGBOW_RELEASE)/(LONGBOW_IMPACT-LONGBOW_RELEASE),0.,1.)
		arrow.position.z -= extra*u
		arrow.position.y += .065*extra*u*(1.-u)


func _extend_siege_shot(player: AnimationPlayer, model: Node3D, extra: float) -> void:
	var frame := player.current_animation_position*30.
	var bolt := model.has_meta("ballista")
	# Keep the spent bolt or bouncing stone at the target until the clip hides it to reload.
	if frame<=SIEGE_RELEASE or frame>=(BOLT_SPENT if bolt else STONE_SPENT):
		return
	var u := minf((frame-SIEGE_RELEASE)/(RAM_IMPACT-SIEGE_RELEASE),1.)
	var rise := (.065 if bolt else .6)*extra*u*(1.-u)
	var shot: Node3D = model.get_meta("shot")
	# The launcher pitches during recoil. Extend along the rook's fixed bearing.
	shot.global_position += model.global_basis*Vector3(0,rise,-extra*u)


func perform(move: Dictionary) -> void:
	var model: Node3D = pieces[move.src]
	var color := signi(move.piece)
	pieces.erase(move.src)
	if skip_animations:
		if move.captured:
			pieces[move.capture].queue_free()
			pieces.erase(move.capture)
		if move.rook>=0:
			_place(pieces[move.rook],(move.src+move.to)>>1)
			pieces.erase(move.rook)
		if move.promote:
			model.queue_free()
			spawn(move.to,move.promote*color)
		else:
			_place(model,move.to)
		return
	var dx := center(move.to)-model.position
	var distance := dx.length()
	var heading := atan2(-dx.x,-dx.z)
	var mounted := model.has_meta("mounted")
	var path := _knight_path(move.src,move.to) if mounted else null
	var duration := .24 + .166*distance
	if not mounted and move.rook < 0:
		await _face(model,heading,.13)
	if move.rook >= 0:
		await _castle(move,model,heading)
	elif move.captured:
		var victim: Node3D = pieces[move.capture]
		var dest := center(move.capture)
		var swordsman := model.has_meta("foot_soldier")
		var archer := model.has_meta("archer")
		var reach := SWORD_REACH if swordsman else SCEPTER_REACH*model.scale.x
		var contact := IMPACT_FRAME/30. if swordsman else SCEPTER_IMPACT/30.
		var attack := &"slash" if swordsman else &"scepter"
		if mounted:
			attack = &"bow_shot" if model.has_meta("camel") else &"mounted_cut"
			reach = (BOW_REACH if model.has_meta("camel") else MOUNTED_REACH)*model.scale.x
			contact = MOUNTED_IMPACT/30.
		elif archer:
			attack = &"longbow"
			contact = LONGBOW_IMPACT/30.
		elif model.has_meta("bishop"):
			attack = &"staff"
			reach = STAFF_REACH*model.scale.x
			contact = STAFF_IMPACT/30.
		elif model.has_meta("queen"):
			attack = &"greatsword"
			reach = (BATTLE_AXE_REACH if model.has_meta("battle_axe") else GREATSWORD_REACH)*model.scale.x
			contact = GREATSWORD_IMPACT/30.
		elif model.has_meta("siege"):
			attack = &"ram"
			reach = RAM_REACH
			contact = RAM_IMPACT/30.
		if victim.has_meta("mounted"):
			reach += .085
		elif victim.has_meta("siege"):
			reach += TOWER_CLEARANCE
		reach = minf(reach,distance)
		var player: AnimationPlayer = model.get_node("AnimationPlayer")
		var flight: Callable
		var stop := model.position
		if archer:
			flight = _extend_shot.bind(player,model.get_meta("archer"),distance-sqrt(2.))
		elif model.has_meta("shot"):
			flight = _extend_siege_shot.bind(player,model,distance-reach)
		elif mounted:
			stop = path.sample_baked(path.get_baked_length()-reach)
		elif move.capture != move.to:
			stop = center(move.to)
		else:
			stop = dest - model.position.direction_to(dest)*reach
		# A broadside strike keeps the horse's head or the defender's ram clear.
		var guard := GUARD_TURN if swordsman else 0.
		if victim.has_meta("spear"):
			# Turn the defender's spear out of the line of the attack.
			guard = SHIELD_TURN
		elif victim.has_meta("axe") or victim.has_meta("short_sword"):
			# Leave a gap between the weapon and shield for the incoming cut.
			guard = OPEN_GUARD
		elif victim.has_meta("battle_axe"):
			guard = BATTLE_AXE_GUARD
		elif victim.has_meta("bishop"):
			guard = STAFF_GUARD
		if victim.has_meta("mounted") or victim.has_meta("siege"):
			guard = PI*.5
		if model.position.distance_to(stop) > (.02 if model.has_meta("siege") else .2):
			await _march(model,stop,duration,path)
		_face(victim,atan2(dest.x-stop.x,dest.z-stop.z)+guard,.29)
		var strike := dest-model.position
		var aim := atan2(-strike.x,-strike.z)
		if mounted:
			aim += BOW_TURN if model.has_meta("camel") else MOUNTED_TURN
		await _face(model,aim,.08)
		if flight.is_valid():
			player.mixer_applied.connect(flight)
		animate(model,"attack")
		# The clip includes the wind-up. Its strike is at the contact time above.
		piece_sound.emit(attack)
		await get_tree().create_timer(contact/animation_speed).timeout
		animate(victim,"die")
		var fall := _piece_tween()
		# Give the collapse time to settle on the ground before fading.
		var settle := 1.12 if victim.has_meta("foot_soldier") else 1.4
		fall.tween_interval(1.5 if victim.has_meta("siege") or victim.has_meta("queen") else settle)
		fall.tween_method(func(fade: float):
			# A lighting change during the fall can swap the victim's equipment.
			for mesh in victim.find_children("*","GeometryInstance3D",true,false):
				mesh.transparency = fade
			if victim.has_meta("night_piece"):
				victim.get_meta("night_piece").opacity = 1.-fade
		,0.,1.,.23)
		await fall.finished
		if flight.is_valid():
			player.mixer_applied.disconnect(flight)
		victim.queue_free()
		pieces.erase(move.capture)
		if model.has_meta("queen"):
			# Finish returning the blade to its scabbard before moving on.
			if player.is_playing() and player.current_animation == "attack":
				await player.animation_finished
		if model.position.distance_to(center(move.to)) > .02:
			await _march(model,center(move.to),.29,path)
	else:
		await _march(model,center(move.to),duration,path)
	pieces[move.to] = model
	animate(model,"idle",randf_range(.76,1.18))
	await _face(model,facing(move.to,color,mounted),.14)
	if move.promote:
		model.queue_free()
		var promoted := spawn(move.to,move.promote*color)
		var full := promoted.scale
		promoted.scale = full*.05
		await _piece_tween().tween_property(promoted,"scale",full,.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).finished


