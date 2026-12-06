@tool
extends Node3D
## Module 4 -- forward & inverse kinematics for a 3-bone planar arm (Lab 1 & Lab 3).
## Scale: 1 Godot unit = 10 cm (30 cm -> 3.0, 26 cm -> 2.6, 18 cm -> 1.8).
## (@tool: the arm and its IK target are also drawn in the editor.)
##
## Controls (when run in the Godot editor / an exported build):
##   [Space] toggles between the Lab 1 FK pose (40, 50, -15 deg; ESTIMASI)
##   and the IK pose (solved so the fingertip reaches ik_target).

@export var shoulder_length: float = 3.0
@export var elbow_length: float = 2.6
@export var wrist_length: float = 1.8
@export var shoulder_angle_deg: float = 40.0
@export var elbow_angle_deg: float = 50.0
@export var wrist_angle_deg: float = -15.0
@export var ik_target: Vector3 = Vector3(4.0, 2.0, 0.0)

var _shoulder_mesh: MeshInstance3D
var _elbow_mesh: MeshInstance3D
var _wrist_mesh: MeshInstance3D
var _target_mesh: MeshInstance3D
var _use_ik := false


func _ready() -> void:
	_shoulder_mesh = _make_bone(shoulder_length, Color(0.2, 0.6, 1.0))
	_elbow_mesh = _make_bone(elbow_length, Color(1.0, 0.6, 0.1))
	_wrist_mesh = _make_bone(wrist_length, Color(0.2, 0.85, 0.55))
	add_child(_shoulder_mesh)
	add_child(_elbow_mesh)
	add_child(_wrist_mesh)

	_target_mesh = MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 0.15
	sphere.height = 0.3
	_target_mesh.mesh = sphere
	_target_mesh.position = ik_target
	add_child(_target_mesh)

	_apply_fk(shoulder_angle_deg, elbow_angle_deg, wrist_angle_deg)


func _make_bone(length: float, color: Color) -> MeshInstance3D:
	var mesh_instance := MeshInstance3D.new()
	var capsule := CapsuleMesh.new()
	capsule.radius = 0.12
	capsule.height = length
	mesh_instance.mesh = capsule
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mesh_instance.material_override = mat
	return mesh_instance


func _unhandled_input(event: InputEvent) -> void:
	if Engine.is_editor_hint():
		return  # the Space toggle is for the running game, not the editor
	if event is InputEventKey and event.pressed and event.keycode == KEY_SPACE:
		_use_ik = not _use_ik
		if _use_ik:
			# Solve 2-bone IK for the wrist joint, keeping the 3rd link pointing toward ik_target.
			var target_2d := Vector2(ik_target.x, ik_target.y)
			var dir_2d := target_2d.normalized() if target_2d.length() > 1e-4 else Vector2.RIGHT
			var wrist_target := target_2d - dir_2d * wrist_length
			var angles := solve_two_bone_ik(shoulder_length, elbow_length, wrist_target)
			var tip_global_deg := rad_to_deg(atan2(dir_2d.y, dir_2d.x))
			var local_3 := tip_global_deg - (angles.x + angles.y)
			_apply_fk(angles.x, angles.y, local_3)
		else:
			_apply_fk(shoulder_angle_deg, elbow_angle_deg, wrist_angle_deg)


## Same convention as fk.py: local_angle is relative to the parent link.
func _apply_fk(local_1_deg: float, local_2_deg: float, local_3_deg: float) -> void:
	var global1 := local_1_deg
	var global2 := global1 + local_2_deg
	var global3 := global2 + local_3_deg

	var rad1 := deg_to_rad(global1)
	var elbow_pos := Vector3(shoulder_length * cos(rad1), shoulder_length * sin(rad1), 0)

	var rad2 := deg_to_rad(global2)
	var wrist_pos := elbow_pos + Vector3(elbow_length * cos(rad2), elbow_length * sin(rad2), 0)

	var rad3 := deg_to_rad(global3)
	var tip_pos := wrist_pos + Vector3(wrist_length * cos(rad3), wrist_length * sin(rad3), 0)

	# Capsules are authored along +Y; rotate so each points from its start
	# joint to its end joint, and position it at the segment midpoint.
	_place_bone(_shoulder_mesh, Vector3.ZERO, elbow_pos)
	_place_bone(_elbow_mesh, elbow_pos, wrist_pos)
	_place_bone(_wrist_mesh, wrist_pos, tip_pos)


func _place_bone(mesh_instance: MeshInstance3D, from: Vector3, to: Vector3) -> void:
	var mid := (from + to) * 0.5
	var dir := (to - from).normalized()
	mesh_instance.position = mid
	if dir.length() > 0.0001:
		mesh_instance.basis = Basis(Quaternion(Vector3.UP, dir))


## Analytic 2-bone IK, law of cosines -- identical formula to ik.py.
func solve_two_bone_ik(l1: float, l2: float, target: Vector2) -> Vector2:
	var d := target.length()
	d = clamp(d, abs(l1 - l2) + 1e-6, l1 + l2 - 1e-6)  # clamp instead of raising, for interactive use

	var cos_theta2 := (d * d - l1 * l1 - l2 * l2) / (2.0 * l1 * l2)
	cos_theta2 = clamp(cos_theta2, -1.0, 1.0)
	var theta2 := rad_to_deg(acos(cos_theta2))

	var angle_to_target := rad_to_deg(atan2(target.y, target.x))
	var theta2_rad := deg_to_rad(theta2)
	var adjust := rad_to_deg(atan2(l2 * sin(theta2_rad), l1 + l2 * cos(theta2_rad)))
	var theta1 := angle_to_target - adjust

	return Vector2(theta1, theta2)
