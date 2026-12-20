extends MultiMeshInstance3D
## One batch of world-space puffs per shot or swing. Only new samples need uploading.

var _spacing: float
var _next := PackedFloat32Array()
var _lifetime: float
var _elapsed := 0.
var _expires := 0.
var _size: Basis


func _init(width: float, strands := 1) -> void:
	name = "SwingTrail" if strands>1 else "ProjectileTrail"
	_lifetime = .5 if strands>1 else .72
	_next.resize(strands)
	top_level = true
	process_priority = 2
	layers = 2
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 1.
	# Adjacent blade flames overlap, so they need fewer puffs per unit of travel.
	_spacing = (.068 if strands>1 else .038)*width
	_size = Basis.IDENTITY.scaled(Vector3.ONE*width)
	var material := ShaderMaterial.new()
	material.shader = preload("res://game/fire_trail.gdshader")
	material.render_priority = -1 # Draw smoke before the additive flames.
	var puff := QuadMesh.new()
	puff.material = material
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	multimesh.mesh = puff
	# Allow just over four board squares of travel per blade sample.
	multimesh.instance_count = 64*strands if strands>1 else 288
	multimesh.visible_instance_count = 0


func emit_segment(start: Vector3, end: Vector3, delta: float, strand := 0, delay := 0.) -> void:
	# Space samples by distance, carrying the unused part of a step to the next frame.
	var length := start.distance_to(end)
	var count := multimesh.visible_instance_count
	var cursor := _next[strand]
	while cursor<length and count<multimesh.instance_count:
		var t := cursor/length
		multimesh.set_instance_transform(count,Transform3D(_size,start.lerp(end,t)))
		multimesh.set_instance_custom_data(count,Color((_elapsed+delay+t*delta)/_lifetime,0,0,0))
		count += 1
		cursor += _spacing
	_next[strand] = maxf(0.,cursor-length)
	multimesh.visible_instance_count = count
	_expires = _elapsed+delay+delta+_lifetime


func _process(delta: float) -> void:
	_elapsed += delta
	if _elapsed>=_expires:
		queue_free()
	else:
		set_instance_shader_parameter(&"elapsed",_elapsed/_lifetime)
