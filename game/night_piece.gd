extends Node3D
## Night equipment follows the animated grip, weapon or siege engine.

const Chess = preload("res://game/chess.gd")
const FireTrail = preload("res://game/fire_trail.gd")
const SWING_START := 32.
const SWING_END := 43.

# Grip and shaft direction in the moving part's local space, mirrored across X.
const ROOK_TORCHES := {
	"knights":["Fighting_top",Vector3(.217,.292,-.295),Vector3(.16,1,-.12)],
	"japanese":["Gatehouse",Vector3(.194,.035,-.365),Vector3(.18,1,-.35)],
	"vikings":["Oak_yoke",Vector3(.211,.103,-.193),Vector3(.22,1,-.12)],
	"egyptians":["Sanctuary",Vector3(.210,.199,-.242),Vector3(.16,1,-.12)],
	"celts":["Roundhouse",Vector3(.175,.043,-.253),Vector3(.42,1,-.77)],
}
# Each tongue of fire is [local x, local y, height] in the plane of the weapon.
const SHOTS := {
	# Wrap the stone's upper arc and trace the steel point from tip to barbs.
	"eastern":[[-.11,.036,.17],[-.084,.078,.23],[-.045,.105,.28],[0,.114,.38],
		[.045,.105,.25],[.084,.078,.24],[.11,.036,.17]],
	"romans":[[0,.022,.14],[0,.063,.23],[0,.104,.3],[-.043,.122,.18],[.043,.122,.18]],
}
const SCEPTERS := {
	"knights":[[-.029,.357,.15],[0,.381,.29],[.029,.357,.17]],
	"eastern":[[-.041,.38,.17],[0,.368,.27],[.041,.38,.17]],
	"japanese":[[-.063,.35,.13],[-.035,.373,.19],[0,.385,.26],[.035,.373,.17],[.063,.35,.14]],
	"vikings":[[-.104,.321,.13],[-.104,.354,.17],[-.095,.39,.23],[-.06,.38,.14],
		[.06,.38,.14],[.095,.39,.23],[.104,.354,.17],[.104,.321,.13]],
	"romans":[[-.115,.423,.19],[-.086,.396,.17],[-.054,.375,.14],
		[.054,.375,.14],[.086,.396,.17],[.115,.423,.19]],
	"egyptians":[[0,.344,.13],[.01,.373,.15],[.034,.397,.2],[.067,.406,.23],
		[.10,.397,.18],[.125,.373,.16],[.134,.344,.12]],
	"celts":[[-.078,.374,.13],[-.05,.397,.18],[-.021,.407,.24],[.006,.41,.21],[.03,.402,.14]],
}
const STAVES := {
	"knights":[[-.078,.721,.16],[0,.793,.29],[.078,.721,.16]],
	"eastern":[[-.08,.797,.21],[0,.756,.26],[.08,.797,.21]],
	"romans":[[-.19,.807,.19],[-.154,.81,.23],[-.118,.802,.18],[-.084,.786,.14],
		[.084,.786,.14],[.118,.802,.18],[.154,.81,.23],[.19,.807,.19]],
	"egyptians":[[-.153,.711,.14],[-.12,.721,.19],[-.083,.724,.14],[0,.744,.29],
		[.083,.724,.14],[.12,.721,.19],[.153,.711,.14]],
}


class Gear:
	var parts: Dictionary[StringName,Mesh] = {}
	var fire := BoxMesh.new()
	var _weapons := {Chess.KING:{},Chess.BISHOP:{},Chess.QUEEN:{},Chess.ROOK:{}}
	var swing_points: Dictionary[String,PackedVector3Array] = {}

	func _init() -> void:
		var kit := preload("res://assets/night_gear.glb").instantiate()
		for part: MeshInstance3D in kit.get_children():
			parts[part.name] = part.mesh
		kit.free()
		var flame := ShaderMaterial.new()
		flame.shader = preload("res://game/flame.gdshader")
		fire.material = flame

	func weapon_fire(role: int, army: String) -> MultiMesh:
		if _weapons[role].has(army):
			return _weapons[role][army]
		var profile: Array
		match role:
			Chess.KING: profile = SCEPTERS[army]
			Chess.BISHOP: profile = STAVES[army]
			Chess.QUEEN: profile = _blade(army)
			Chess.ROOK: profile = SHOTS[army]
		# One draw per weapon, with a shared mesh for matching pieces on both sides.
		var flames := MultiMesh.new()
		flames.transform_format = MultiMesh.TRANSFORM_3D
		flames.mesh = fire
		flames.instance_count = profile.size()
		for i in profile.size():
			var point: Array = profile[i]
			var base := Vector3(point[0],point[1],0)
			var scale := Vector3.ONE*float(point[2])
			flames.set_instance_transform(i,Transform3D(Basis.IDENTITY.scaled(scale),base))
		_weapons[role][army] = flames
		return flames

	func _blade(army: String) -> Array:
		var edge := []
		if army=="vikings":
			for side in [-1.,1.]:
				for i in 13:
					var t := i/12.
					edge.append([side*(.11+.05*t+.28*t*(1.-t)),.29+.36*t,.154+.041*sin(edge.size()*2.4)])
		else:
			# Outer edge of the khopesh in art/egyptians_queen.py, sampled from guard to tip.
			const KHOPESH := [.015,.015,.014,.014,.014,.014,.014,.014,.022,.038,.062,.093,
				.119,.141,.161,.172,.181,.182,.179,.173,.161,.146,.125,.090]
			var count := KHOPESH.size() if army=="egyptians" else 20
			for i in count:
				var d := .05+.615*i/(count-1)
				var x := .024*(1.-d/.665)
				if army=="egyptians":
					x = KHOPESH[i]
				elif army in ["japanese","eastern"]:
					x += .09*pow(maxf(0.,d-.351)/.314,2)
				edge.append([x,-d,.154+.041*sin(i*2.4)])
		# Trace every flame along the sword or both cutting edges of the axe.
		var points := PackedVector3Array()
		for point in edge:
			points.append(Vector3(point[0],point[1],0))
		swing_points[army] = points
		return edge


var light := OmniLight3D.new()
var opacity := 1.
var flight_frames := Vector2.ZERO
var _energy := .62
var _shield: MeshInstance3D
var _day_mesh: Mesh
var _scabbard: Node3D
var _projectile: Node3D
var _flame: GeometryInstance3D
var _player: AnimationPlayer
var _last_position: Vector3
var _last_frame := 0.
var _flight_step := Vector3.ZERO
var _trail: FireTrail
var _swing_points := PackedVector3Array()
var _last_pose: Transform3D
var _trail_width := 1.
var _stone := false
var _time := 0.


func equip(model: Node3D, army: String, gear: Gear, metal: Material) -> void:
	name = "NightPiece"
	_time = model.position.dot(Vector3(1.7,0,3.1))
	var joint: Node3D
	var role := absi(model.get_meta("piece"))
	if model.has_meta("archer") or model.has_meta("camel"):
		_projectile = model.find_child("FlightArrow",true,false)
		joint = _projectile
		position.z = -.442 if model.has_meta("camel") else -.477
		_fire(gear,.23,Vector3.ZERO)
		_energy = .43
	elif role in [Chess.PAWN,Chess.KNIGHT]:
		joint = _torch(model,army,role==Chess.KNIGHT,gear,metal)
	elif role==Chess.ROOK and not model.has_meta("shot"):
		joint = _rook_torches(model,army,gear,metal)
	else:
		if role==Chess.ROOK:
			_projectile = model.get_meta("shot")
			joint = _projectile
			if model.has_meta("ballista"):
				# The bolt's pivot is the tip. Its shaft runs along local +Z.
				rotation_degrees.x = 90.
				position.y = .014
				light.position = Vector3(0,.084,-.06)
				_trail_width = 1.25
			else:
				_stone = true
				_trail_width = 1.8
				light.position.y = .16
				_energy = .85
		elif role==Chess.KING:
			joint = model.find_child("Scepter",true,false)
			light.position = Vector3(.067 if army=="egyptians" else 0.,.44,0)
		elif role==Chess.BISHOP:
			joint = model.get_meta("bishop")
			light.position.y = .82
		elif model.has_meta("battle_axe"):
			joint = model.get_meta("battle_axe")
			light.position = Vector3(0,.48,.06)
		else:
			joint = model.find_child("Greatsword",true,false)
			_scabbard = model.find_child("BackScabbard",true,false)
			_scabbard.hide()
			# Undo the angle baked into the blade so local -Y runs from guard to tip.
			rotation_degrees.z = -25.
			light.position = Vector3(.04,-.28,.07)
			_energy = .49
		var flames := MultiMeshInstance3D.new()
		flames.name = "WeaponFire"
		flames.multimesh = gear.weapon_fire(role,army)
		if role==Chess.QUEEN:
			_swing_points = gear.swing_points[army]
		flames.layers = 2
		flames.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		flames.set_instance_shader_parameter(&"wrap_weapon",true)
		add_child(flames)
		_ignite(flames,.2)
	light.shadow_enabled = false
	light.light_cull_mask = 1
	light.light_specular = .22
	light.omni_range = 2.1
	light.omni_attenuation = 1.1
	light.light_energy = _energy
	add_child(light)
	joint.add_child(self)
	if _projectile or role==Chess.QUEEN:
		# Sample the weapon after the animation player updates its pose.
		process_priority = 1
		_player = model.get_node("AnimationPlayer")
		_last_position = light.global_position
	model.set_meta("night_piece",self)


func _torch(model: Node3D, army: String, rider: bool, gear: Gear, metal: Material) -> Node3D:
	var hand := model.find_child("LeftRiderGauntlet" if rider else "LeftGauntlet",true,false) as MeshInstance3D
	if army!="japanese":
		_shield = hand.get_parent() if rider else hand
		_day_mesh = _shield.mesh
		if rider:
			_shield.mesh = gear.parts[army+"_bracer"]
		else:
			# Bare hands on the light infantry are separate children of the shield.
			_shield.mesh = null if army in ["romans","egyptians","celts"] else gear.parts.Gauntlet
	# Lean outwards to clear helmets, and keep the basket behind the horse's ears.
	position = Vector3(0,.002,-.031)
	var shaft := Vector3(-.46,1,0) if rider else Vector3(-.42,1,-.29)
	quaternion = Quaternion(Vector3.UP,shaft.normalized())
	_part("Torch",gear.parts.Torch,metal)
	_fire(gear,.34,Vector3.UP*.32)
	_energy = .76 if rider else .57
	return hand


func _rook_torches(model: Node3D, army: String, gear: Gear, metal: Material) -> Node3D:
	var mount: Array = ROOK_TORCHES[army]
	var grip: Vector3 = mount[1]
	var shaft: Vector3 = mount[2]
	for side in [-1.,1.]:
		var mirror := Vector3(side,1,1)
		var torch := _part("Torch",gear.parts.MountedTorch,metal)
		torch.position = grip*mirror
		torch.quaternion = Quaternion(Vector3.UP,shaft.normalized()*mirror)
		torch.scale = Vector3.ONE*.75
		_fire(gear,.29,torch.transform*(Vector3.UP*.32),side*.37)
	# Both baskets share a single light midway between the flames.
	light.position.x = 0.
	_energy = .87
	return model.find_child(mount[0],true,false)


func restore_day_equipment() -> void:
	if _shield:
		_shield.mesh = _day_mesh
	if _scabbard:
		_scabbard.show()


func _part(label: String, mesh: Mesh, material: Material = null) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.name = label
	part.mesh = mesh
	part.material_override = material
	part.layers = 2
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(part,true)
	return part


func _fire(gear: Gear, size: float, wick: Vector3, phase := 0.) -> void:
	var flame := _part("Flame",gear.fire)
	flame.scale = Vector3.ONE*size
	flame.position = wick
	light.position = wick+Vector3.UP*size*.25
	_ignite(flame,size*.5,phase)


func _ignite(flame: GeometryInstance3D, margin: float, phase := 0.) -> void:
	if _projectile:
		_flame = flame
	flame.extra_cull_margin = .8 if _projectile else margin
	flame.set_instance_shader_parameter(&"phase",_time+phase)
	light.light_color = Color("ff942f")


func _process(delta: float) -> void:
	_time += delta
	var flicker := .065*sin(9.7*_time)+.035*sin(15.1*_time)+.02*sin(24.3*_time)
	# The animation shrinks spent ammunition before replacing it on the weapon.
	var strength := _projectile.scale.x if _projectile else 1.
	light.light_energy = _energy*opacity*strength*(1.+flicker)
	if not _player:
		return
	var frame := _player.current_animation_position*30. if _player.assigned_animation==&"attack" else 0.
	frame = snappedf(frame,.0001)
	if _projectile:
		# Smoke already in the air keeps drifting while the next shot loads.
		light.visible = strength>.01
		_flame.visible = light.visible
		_update_flight(frame,delta)
	elif frame>0.:
		_update_swing(frame,delta)
	_last_frame = frame


func _update_swing(frame: float, delta: float) -> void:
	var start := maxf(_last_frame,SWING_START)
	var end := minf(frame,SWING_END)
	var pose := global_transform
	if _last_frame>0. and end>start:
		if not is_instance_valid(_trail):
			_trail = FireTrail.new(1.,_swing_points.size())
			add_child(_trail)
		# Interpolate the rotating weapon, so even at 3x speed the tips follow an arc.
		var steps := ceili((end-start)*2.)
		var first := (start-_last_frame)/(frame-_last_frame)
		var step := (end-start)/(frame-_last_frame)/steps
		var previous := _last_pose.interpolate_with(pose,first)
		for i in steps:
			var next := _last_pose.interpolate_with(pose,first+(i+1)*step)
			for j in _swing_points.size():
				var point := _swing_points[j]
				_trail.emit_segment(previous*point,next*point,step*delta,j,(first+i*step)*delta)
			previous = next
	_last_pose = pose


func _update_flight(frame: float, delta: float) -> void:
	if _stone:
		# The round shot turns with the scoop. Keep the fire on its upper surface.
		rotation.x = -_projectile.rotation.x
	var current := light.global_position
	var motion := current-_last_position
	if frame>flight_frames.x and frame<=flight_frames.y and frame>_last_frame and light.visible:
		_flight_step = motion/(frame-maxf(_last_frame,flight_frames.x))
		var wind := -Vector2(motion.x,motion.z)*.22/maxf(delta,.0001)
		_flame.set_instance_shader_parameter(&"trail",wind.limit_length(1.6))
		if not is_instance_valid(_trail):
			_trail = FireTrail.new(_trail_width)
			add_child(_trail)
		_trail.emit_segment(_last_position,current,delta)
	elif is_instance_valid(_trail):
		if _last_frame>flight_frames.x and _last_frame<flight_frames.y and frame>flight_frames.y:
			# Fast playback can skip impact. Finish at the target before the shot
			# shrinks or jumps back to the launcher for the reload.
			var hit := _last_position+_flight_step*(flight_frames.y-_last_frame)
			if _projectile.name==&"Shot" and frame<flight_frames.y+2.:
				hit = current
			_trail.emit_segment(_last_position,hit,delta)
		_flame.set_instance_shader_parameter(&"trail",Vector2.ZERO)
	_last_position = current
