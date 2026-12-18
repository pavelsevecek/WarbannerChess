extends Node3D
## Reuse the stockade's oak and metal textures for the fire baskets.

const OAK := 2
const BRONZE := 5
const IRON := 9
const SIDES := 16
const FIRE_BASE := .8
const FIRE_SIZE := .68
const SHADOW_CASTERS := 1 << 2
var lights: Array[OmniLight3D] = []
var fixtures: Array[MeshInstance3D] = []
var flames: Array[MeshInstance3D] = []
var elapsed := 0.


func setup(timber: Material) -> void:
	var post := _torch_mesh()
	var fire := BoxMesh.new()
	var flame := ShaderMaterial.new()
	flame.shader = preload("res://game/flame.gdshader")
	fire.material = flame
	for edge in [Vector3.LEFT,Vector3.RIGHT,Vector3.FORWARD,Vector3.BACK]:
		for offset in [-1,0,1]:
			var fixture := MeshInstance3D.new()
			fixture.mesh = post
			fixture.material_override = timber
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


static func _band(mesh: SurfaceTool, tile: int, y0: float, r0: float, y1: float, r1: float, slotted := false) -> void:
	# The Blender atlas counts rows from the bottom.
	var origin := Vector2(tile%4,3-(tile>>2))
	for i in range(0,SIDES,2 if slotted else 1):
		for corner in [0,1,2, 2,1,3]:
			var u := float(i+(corner&1))/SIDES
			var top: bool = corner>=2
			var r := r1 if top else r0
			mesh.set_uv((origin+Vector2(.05+.9*u,.06 if top else .94))*.25)
			mesh.add_vertex(Vector3(r*cos(TAU*u),y1 if top else y0,r*sin(TAU*u)))
