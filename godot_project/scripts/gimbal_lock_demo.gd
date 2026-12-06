@tool
extends Node3D
## Module 4 -- Euler (gimbal lock) vs Quaternion (slerp) side by side.
## (@tool: the cubes are drawn in the editor too, standing still there.)
## Mirrors code/Module4/quaternion.py's gimbal_lock_demo(): two cubes driven
## by Euler angles with yaw pinned at 90 deg fight each other for the same
## visual rotation (only pitch - roll is observable), while a third cube
## driven by slerp between two quaternions rotates smoothly with no lock.

var _euler_cube: MeshInstance3D
var _quat_cube: MeshInstance3D
var _lock_label: Label3D
var _t := 0.0


func _ready() -> void:
	_euler_cube = _make_cube(Vector3(-2, 1.5, 0), Color(0.9, 0.3, 0.2))
	_quat_cube = _make_cube(Vector3(2, 1.5, 0), Color(0.2, 0.7, 0.9))
	_lock_label = Label3D.new()
	_lock_label.position = Vector3(-2, 2.8, 0)
	_lock_label.pixel_size = 0.008
	_lock_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	add_child(_lock_label)

	var diff := _verify_gimbal_lock_diff()
	var diff_str := String.num_scientific(diff)
	_lock_label.text = "ZYX max |M diff| = %s" % diff_str
	if not Engine.is_editor_hint():
		print("gimbal_lock_demo (EULER_ORDER_ZYX, yaw=90): max |M diff| = %s" % diff_str)


func _basis_zyx(pitch_deg: float, yaw_deg: float, roll_deg: float) -> Basis:
	# Match quaternion.py: M = Rz(roll) * Ry(yaw) * Rx(pitch)
	return Basis.from_euler(
		Vector3(deg_to_rad(pitch_deg), deg_to_rad(yaw_deg), deg_to_rad(roll_deg)),
		EULER_ORDER_ZYX
	)


func _basis_max_diff(a: Basis, b: Basis) -> float:
	var m := 0.0
	for col in range(3):
		var va: Vector3 = a[col]
		var vb: Vector3 = b[col]
		m = max(m, abs(va.x - vb.x), abs(va.y - vb.y), abs(va.z - vb.z))
	return m


func _verify_gimbal_lock_diff() -> float:
	var b1 := _basis_zyx(20.0, 90.0, 10.0)
	var b2 := _basis_zyx(15.0, 90.0, 5.0)
	var b3 := _basis_zyx(10.0, 90.0, 0.0)
	return max(_basis_max_diff(b1, b2), _basis_max_diff(b1, b3))


func _make_cube(pos: Vector3, color: Color) -> MeshInstance3D:
	var mesh_instance := MeshInstance3D.new()
	mesh_instance.mesh = BoxMesh.new()
	mesh_instance.position = pos
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mesh_instance.material_override = mat
	add_child(mesh_instance)
	return mesh_instance


func _process(delta: float) -> void:
	if Engine.is_editor_hint():
		return  # show the cubes in the editor, but only spin them while playing
	_t += delta

	# Euler cube: yaw pinned at 90 deg (the lock condition) using EULER_ORDER_ZYX
	# so it matches Rz(roll) * Ry(yaw) * Rx(pitch) in quaternion.py.
	var pitch := 20.0 * sin(_t)
	var roll := 20.0 * sin(_t) - 10.0  # pitch - roll = 10 deg, constant -> locked
	_euler_cube.basis = _basis_zyx(pitch, 90.0, roll)

	# Quaternion cube: smooth slerp between two independent orientations,
	# never loses a degree of freedom.
	var q0 := Quaternion(Vector3.UP, deg_to_rad(0.0))
	var q1 := Quaternion(Vector3(1, 1, 0).normalized(), deg_to_rad(120.0))
	var s := (sin(_t) + 1.0) * 0.5
	_quat_cube.basis = Basis(q0.slerp(q1, s))
