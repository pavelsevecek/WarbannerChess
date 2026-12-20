extends Node3D
## Night equipment follows the animated grip, weapon or siege engine.

const Chess = preload("res://game/chess.gd")

# Local centers of the lamp panes on the five rooks without projectiles.
const LANTERNS := {
	"knights":["Fighting_top",Vector3(.217,.338,-.295)],
	"japanese":["Gatehouse",Vector3(.194,-.139,-.378)],
	"vikings":["Oak_yoke",Vector3(.211,.141,-.193)],
	"egyptians":["Sanctuary",Vector3(.210,.238,-.242)],
	"celts":["Thatch",Vector3(.175,-.110,-.309)],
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
	var glass := StandardMaterial3D.new()
	var _weapons := {Chess.KING:{},Chess.BISHOP:{},Chess.QUEEN:{},Chess.ROOK:{}}

	func _init() -> void:
		var kit := preload("res://assets/night_gear.glb").instantiate()
		for part: MeshInstance3D in kit.get_children():
			parts[part.name] = part.mesh
		kit.free()
		var flame := ShaderMaterial.new()
		flame.shader = preload("res://game/flame.gdshader")
		fire.material = flame
		glass.emission_enabled = true
		glass.emission = Color("ffb64d")
		glass.emission_energy_multiplier = 6.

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
		return edge


var light := OmniLight3D.new()
var opacity := 1.
var _energy := .62
var _shield: MeshInstance3D
var _day_mesh: Mesh
var _scabbard: Node3D
var _projectile: Node3D
var _flame: GeometryInstance3D
var _last_position: Vector2
var _stone := false
var _flicker := .18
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
		_fire(gear,.23,0.)
		_energy = .43
	elif role in [Chess.PAWN,Chess.KNIGHT]:
		joint = _torch(model,army,role==Chess.KNIGHT,gear,metal)
	elif role==Chess.ROOK and not model.has_meta("shot"):
		joint = model.find_child(LANTERNS[army][0],true,false)
		var mount: Vector3 = LANTERNS[army][1]
		position = Vector3(0,mount.y,mount.z)
		for x in [mount.x,-mount.x]:
			_part("Lantern",gear.parts.Lantern,metal).position.x = x
			_part("Panes",gear.parts.Panes,gear.glass).position.x = x
		light.light_color = Color("ffad54")
		_energy = .87
	else:
		if role==Chess.ROOK:
			_projectile = model.get_meta("shot")
			joint = _projectile
			if model.has_meta("ballista"):
				# The bolt's pivot is the tip. Its shaft runs along local +Z.
				rotation_degrees.x = 90.
				position.y = .014
				light.position = Vector3(0,.084,-.06)
			else:
				_stone = true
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
	if _projectile:
		# Sample flight and reload after the animation player updates the projectile.
		process_priority = 1
		_last_position = Vector2(global_position.x,global_position.z)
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
	_fire(gear,.34,.32)
	_energy = .76 if rider else .57
	return hand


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
	add_child(part)
	return part


func _fire(gear: Gear, size: float, height: float) -> void:
	var flame := _part("Flame",gear.fire)
	flame.scale = Vector3.ONE*size
	flame.position.y = height
	light.position.y = height+size*.25
	_ignite(flame,size*.5)


func _ignite(flame: GeometryInstance3D, margin: float) -> void:
	_flame = flame
	flame.extra_cull_margin = .8 if _projectile else margin
	flame.set_instance_shader_parameter(&"phase",_time)
	light.light_color = Color("ff942f")
	_flicker = 1.


func _process(delta: float) -> void:
	_time += delta
	var flicker := .065*sin(9.7*_time)+.035*sin(15.1*_time)+.02*sin(24.3*_time)
	# The animation shrinks spent ammunition before replacing it on the weapon.
	var strength := _projectile.scale.x if _projectile else 1.
	light.light_energy = _energy*opacity*strength*(1.+_flicker*flicker)
	if _projectile:
		visible = strength>.01
		if _stone:
			# The round shot turns with the scoop. Keep the fire on its upper surface.
			rotation.x = -_projectile.rotation.x
		var current := Vector2(global_position.x,global_position.z)
		var velocity := (_last_position-current)/maxf(delta,.0001)
		_last_position = current
		# Ignore the slow sway of a loaded weapon and cap the longest shot's trail.
		var trail := (velocity.move_toward(Vector2.ZERO,1.5)*.22).limit_length(2.2)
		_flame.set_instance_shader_parameter(&"trail",trail)
