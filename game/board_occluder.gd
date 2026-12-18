extends RefCounted
## Test a freestanding mesh in board coordinates against the player's view.

# The paving is at y=0. Allow for roundoff along the vertical axis only.
const BOARD := AABB(Vector3(-4,-.01,-4),Vector3(8,.02,8))
const BATCH := 32*3
var bounds: AABB
var faces: PackedVector3Array
var batches: Array[AABB] = []


func _init(mesh: Mesh) -> void:
	bounds = mesh.get_aabb()
	faces = mesh.get_faces()
	# Nearby triangles share a box so orbiting rarely needs individual tests.
	for start in range(0,faces.size(),BATCH):
		var box := AABB(faces[start],Vector3.ZERO)
		for i in range(start+1,mini(start+BATCH,faces.size())):
			box = box.expand(faces[i])
		batches.append(box)


static func _overlaps(eye: Vector3, box: AABB) -> bool:
	# The footprint and the projection of the top enclose the entire solid.
	var scale := eye.y/(eye.y-box.end.y)
	var top := Vector3(box.position.x,box.end.y,box.position.z)
	return BOARD.intersects(box.expand(eye.lerp(top,scale)).expand(eye.lerp(box.end,scale)))


func obstructs_board(eye: Vector3) -> bool:
	if eye.y<=bounds.end.y or not _overlaps(eye,bounds):
		return false
	for batch in batches.size():
		if not _overlaps(eye,batches[batch]):
			continue
		# Project the actual stones onto the board. An edge can cross a
		# corner even if the vertices on both ends land outside the board.
		var start := batch*BATCH
		for i in range(start,mini(start+BATCH,faces.size()),3):
			var a := eye.lerp(faces[i],eye.y/(eye.y-faces[i].y))
			var b := eye.lerp(faces[i+1],eye.y/(eye.y-faces[i+1].y))
			var c := eye.lerp(faces[i+2],eye.y/(eye.y-faces[i+2].y))
			if BOARD.has_point(a) or BOARD.intersects_segment(a,b)!=null \
					or BOARD.intersects_segment(b,c)!=null or BOARD.intersects_segment(c,a)!=null:
				return true
	return false
