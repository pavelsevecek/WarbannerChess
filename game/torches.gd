extends Node3D
## The fire baskets and garden lanterns share the same twelve lights.

const OAK := 2
const BRONZE := 5
const IRON := 9
const GILT := 15
const SIDES := 16
const FIRE_BASE := .8
const FIRE_SIZE := .68
const SHADOW_CASTERS := 1 << 2
var lights: Array[OmniLight3D] = []
var fixtures: Array[MeshInstance3D] = []
var flames: Array[MeshInstance3D] = []
var elapsed := 0.
var _post: ArrayMesh
var _lantern: ArrayMesh
var _toro: ArrayMesh
var _lanterns := false


func setup(timber: Material) -> void:
	_post = _torch_mesh()
	_post.surface_set_material(0,timber)
	var fire := BoxMesh.new()
	var flame := ShaderMaterial.new()
	flame.shader = preload("res://game/flame.gdshader")
	fire.material = flame
	for edge in [Vector3.LEFT,Vector3.RIGHT,Vector3.FORWARD,Vector3.BACK]:
		for offset in [-1,0,1]:
			var fixture := MeshInstance3D.new()
			fixture.mesh = _post
			fixture.layers = 2
			if edge.z!=0.:
				# Lower the baskets behind the armies to clear the back ranks
				# and keep the far flames inside the opening view.
				fixture.position = Vector3(offset*2.08,-.52,edge.z*4.92)
			else:
				fixture.position = Vector3(edge.x*(4.68 if offset==0 else 4.56),0,offset*2.76)
			add_child(fixture)
			fixtures.append(fixture)
			var plume := MeshInstance3D.new()
			plume.mesh = fire
			plume.scale = Vector3.ONE*FIRE_SIZE
			plume.position.y = FIRE_BASE+FIRE_SIZE*.5
			plume.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			fixture.add_child(plume)
			flames.append(plume)
			var light := OmniLight3D.new()
			light.position = fixture.position+Vector3.UP*1.1
			# Exclude the basket itself, only a hand's breadth from the source.
			light.light_cull_mask = 1
			light.shadow_enabled = true
			light.shadow_caster_mask = SHADOW_CASTERS
			light.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID
			light.shadow_bias = .035
			light.shadow_normal_bias = .6
			# Filter the shadow map directly. A nonzero light_size would add
			# a blocker search for each light affecting a pixel.
			light.shadow_blur = 3.
			light.light_color = Color("ff963b")
			light.light_specular = .5
			light.omni_range = 3.25
			light.omni_attenuation = 1.9
			add_child(light)
			lights.append(light)


func set_environment(environment: String) -> void:
	var model := _post
	if environment=="volcanic":
		if not _toro:
			_toro = _toro_mesh()
		model = _toro
	elif environment=="garden":
		if not _lantern:
			_lantern = _lantern_mesh(_post.surface_get_material(0))
		model = _lantern
	if fixtures[0].mesh==model:
		return
	_lanterns = model!=_post
	for i in fixtures.size():
		fixtures[i].mesh = model
		flames[i].visible = not _lanterns
		lights[i].position = fixtures[i].position+Vector3.UP*1.1


func frame(eye: Vector3) -> void:
	# Fade out a near torch as its tip approaches the playing area.
	# Keep its light on so orbiting never changes the lighting on a piece.
	for i in fixtures.size():
		var fixture := fixtures[i]
		var tip := fixture.position+Vector3.UP*(FIRE_BASE+FIRE_SIZE)
		var ground := eye.lerp(tip,eye.y/(eye.y-tip.y))
		var axis := Vector3.AXIS_X if absf(tip.x)>4. else Vector3.AXIS_Z
		var fade := 1.-smoothstep(4.1,4.4,ground[axis]*signf(tip[axis]))
		fixture.visible = fade<1.
		fixture.transparency = fade
		flames[i].transparency = fade


func _process(delta: float) -> void:
	elapsed += delta
	for i in lights.size():
		var t := elapsed+i*1.73
		var base := fixtures[i].position
		var energy := 2.35 if absf(base.z)>4. else 4.
		var flicker := .07*sin(9.7*t)+.04*sin(15.1*t)+.0225*sin(24.3*t)
		if _lanterns:
			# Enclosed oil lamps flicker gently without shifting the shadows.
			lights[i].light_energy = energy*(1.+.22*flicker)
			continue
		# Share the flame's lean and rise with the light so shadows dance with it.
		var drift := Vector3(.036*sin(5.*t)+.012*sin(12.3*t),.38*flicker,.032*sin(6.7*t))
		flames[i].set_instance_shader_parameter(&"drift",drift/FIRE_SIZE)
		lights[i].position = base+Vector3.UP*1.1+drift
		lights[i].light_energy = energy*(1.+flicker)


static func _torch_mesh() -> ArrayMesh:
	var mesh := SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	_band(mesh,OAK,-.12,.042,.72,.034)
	_band(mesh,IRON,.06,.05,.15,.048)
	_band(mesh,BRONZE,.15,.049,.166,.049)
	_band(mesh,IRON,.58,.043,.72,.047)
	_band(mesh,BRONZE,.61,.046,.63,.046)
	_band(mesh,BRONZE,.69,.054,.72,.054)
	_band(mesh,IRON,.72,.048,.81,.096)
	_band(mesh,BRONZE,.79,.097,.817,.097)
	_band(mesh,IRON,.81,.096,.81,.001)
	_band(mesh,IRON,.81,.094,.96,.13,true)
	_band(mesh,IRON,.91,.126,.943,.134)
	_band(mesh,BRONZE,.943,.134,.943,.113)
	mesh.generate_normals()
	mesh.generate_tangents()
	return mesh.commit()


static func _lantern_mesh(metal: Material) -> ArrayMesh:
	# A turned brass stem, octagonal case and flared cap with a pointed finial.
	var frame := SurfaceTool.new()
	frame.begin(Mesh.PRIMITIVE_TRIANGLES)
	frame.set_material(metal)
	_band(frame,BRONZE,-.1,.105,.06,.105)
	_band(frame,GILT,.06,.105,.14,.045)
	_band(frame,BRONZE,.14,.045,.64,.036)
	_band(frame,GILT,.64,.036,.72,.074)
	_band(frame,BRONZE,.72,.074,.77,.052)
	_band(frame,GILT,.77,.052,.86,.157)
	_band(frame,GILT,.86,.157,.89,.157)
	_band(frame,GILT,.89,.157,.89,.132)
	_band(frame,BRONZE,.89,.146,1.18,.146,false,8)
	_band(frame,GILT,1.18,.132,1.18,.164)
	_band(frame,GILT,1.18,.164,1.21,.164)
	_band(frame,BRONZE,1.21,.164,1.26,.14)
	_band(frame,GILT,1.26,.14,1.31,.063)
	_band(frame,BRONZE,1.31,.063,1.35,.024)
	_band(frame,GILT,1.35,.024,1.38,.046)
	_band(frame,GILT,1.38,.046,1.47,.001)
	frame.generate_normals()
	frame.generate_tangents()
	var lantern := frame.commit()

	# One luminous pointed window on each facet, just clear of the brass.
	var glass := StandardMaterial3D.new()
	glass.emission_enabled = true
	glass.emission = Color("ffb343")
	glass.emission_energy_multiplier = 6.
	var panes := SurfaceTool.new()
	panes.begin(Mesh.PRIMITIVE_TRIANGLES)
	panes.set_material(glass)
	for i in 8:
		var a := TAU*(i+.5)/8.
		var center := Vector3(.138*cos(a),.904,.138*sin(a))
		var side := Vector3(-sin(a),0,cos(a))*.046
		var shoulder := center+Vector3.UP*.191
		panes.add_triangle_fan(PackedVector3Array([center-side,center+side,
			shoulder+side,center+Vector3.UP*.269,shoulder-side]))
	panes.generate_normals()
	return panes.commit(lantern)


static func _toro_mesh() -> ArrayMesh:
	# A stone garden lantern with a round shaft and square, upswept eaves.
	var granite := StandardMaterial3D.new()
	granite.vertex_color_use_as_albedo = true
	granite.roughness = .92
	var stone := SurfaceTool.new()
	stone.begin(Mesh.PRIMITIVE_TRIANGLES)
	stone.set_material(granite)
	stone.set_uv(Vector2.ZERO)
	var pale := Color("cec8b6").srgb_to_linear()
	var grey := Color("95968b").srgb_to_linear()
	var moss := Color("737950").srgb_to_linear()
	stone.set_color(grey)
	_square_band(stone,-.06,.158,.065,.158)
	stone.set_color(moss)
	_square_band(stone,.065,.158,.116,.103)
	_square_band(stone,.116,.103,.116,.065)
	stone.set_color(pale)
	_band(stone,IRON,.11,.103,.16,.082)
	_band(stone,IRON,.16,.082,.65,.061)
	_band(stone,IRON,.65,.061,.73,.102)
	_square_band(stone,.705,.093,.804,.157)
	stone.set_color(grey)
	_square_band(stone,.804,.157,.851,.157)
	_square_band(stone,.851,.157,.851,.124)
	# The darker stone between the glowing panes forms the window lattice.
	stone.set_color(Color("625d51").srgb_to_linear())
	_square_band(stone,.851,.124,1.143,.124)
	stone.set_color(grey)
	_square_band(stone,1.143,.124,1.154,.213,0.,.042)
	_square_band(stone,1.154,.213,1.206,.213,.042,.042)
	stone.set_color(moss)
	_square_band(stone,1.206,.213,1.224,.167,.042,.015)
	stone.set_color(pale)
	_square_band(stone,1.224,.167,1.266,.098,.015,0.)
	_square_band(stone,1.266,.098,1.33,.041)
	_band(stone,IRON,1.317,.059,1.348,.059)
	_band(stone,IRON,1.348,.059,1.367,.033)
	_band(stone,IRON,1.367,.033,1.401,.054)
	_band(stone,IRON,1.401,.054,1.47,.001)
	stone.generate_normals()
	var lantern := stone.commit()

	var paper := StandardMaterial3D.new()
	paper.emission_enabled = true
	paper.emission = Color("ffad48")
	paper.emission_energy_multiplier = 4.
	var panes := SurfaceTool.new()
	panes.begin(Mesh.PRIMITIVE_TRIANGLES)
	panes.set_material(paper)
	for face in [Vector3.RIGHT,Vector3.BACK,Vector3.LEFT,Vector3.FORWARD]:
		var along: Vector3 = face.cross(Vector3.UP)
		for column in [-1,0,1]:
			for row in 2:
				var base: Vector3 = face*.126+along*(.071*column)+Vector3.UP*(.877+row*.126)
				var side := along*.03
				var top := base+Vector3.UP*.113
				panes.add_triangle_fan(PackedVector3Array([base-side,base+side,top+side,top-side]))
	panes.generate_normals()
	return panes.commit(lantern)


static func _square_band(mesh: SurfaceTool, y0: float, r0: float, y1: float, r1: float,
		lift0 := 0., lift1 := 0.) -> void:
	# Curve the roof up at its four corners while keeping the shaft straight.
	var steps := 6 if lift0>0. or lift1>0. else 1
	for face in [Vector3.RIGHT,Vector3.BACK,Vector3.LEFT,Vector3.FORWARD]:
		var along: Vector3 = face.cross(Vector3.UP)
		for i in steps:
			for corner in [0,1,2,2,1,3]:
				var u := 2.*float(i+(corner&1))/steps-1.
				var top: bool = corner>=2
				var height := (y1 if top else y0)+u*u*(lift1 if top else lift0)
				mesh.add_vertex((face+along*u)*(r1 if top else r0)+Vector3.UP*height)


static func _band(mesh: SurfaceTool, tile: int, y0: float, r0: float, y1: float, r1: float,
		slotted := false, sides := SIDES) -> void:
	# The Blender atlas counts rows from the bottom.
	var origin := Vector2(tile%4,3-(tile>>2))
	for i in range(0,sides,2 if slotted else 1):
		for corner in [0,1,2, 2,1,3]:
			var u := float(i+(corner&1))/sides
			var top: bool = corner>=2
			var r := r1 if top else r0
			mesh.set_uv((origin+Vector2(.05+.9*u,.06 if top else .94))*.25)
			mesh.add_vertex(Vector3(r*cos(TAU*u),y1 if top else y0,r*sin(TAU*u)))
