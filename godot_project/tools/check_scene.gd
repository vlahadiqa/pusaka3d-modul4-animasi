extends SceneTree
## Headless scene verification script for Module 4 (run via:
##   godot --headless --path godot_project --script res://tools/check_scene.gd
## ). Loads Main.tscn, steps 300 frames, and verifies PathCamera, curve points,
## gimbal lock matrix diff, and zero foot-slide configuration.


func _initialize() -> void:
	var packed := load("res://scenes/Main.tscn") as PackedScene
	if packed == null:
		push_error("Failed to load res://scenes/Main.tscn")
		quit(1)
		return

	var main := packed.instantiate()
	root.add_child(main)

	for _i in range(300):
		await process_frame

	var path_cam := main.get_node_or_null("CameraPath/PathFollow3D/PathCamera") as Camera3D
	var cam_path := main.get_node_or_null("CameraPath") as Path3D
	var gimbal := main.get_node_or_null("GimbalLockDemo")
	var walker := main.get_node_or_null("Walker")

	var ok := true
	if path_cam == null or not path_cam.current:
		push_error("PathCamera is missing or not current")
		ok = false
	else:
		print("[ok] PathCamera is current")

	if cam_path == null or cam_path.curve == null or cam_path.curve.get_point_count() != 41:
		push_error("CameraPath curve point count expected 41")
		ok = false
	else:
		print("[ok] CameraPath curve has 41 sampled points")

	if gimbal == null or not gimbal.has_method("_verify_gimbal_lock_diff"):
		push_error("GimbalLockDemo missing _verify_gimbal_lock_diff")
		ok = false
	else:
		var diff: float = gimbal._verify_gimbal_lock_diff()
		if diff > 1e-6:
			push_error("Gimbal lock matrix diff too large: %s" % String.num_scientific(diff))
			ok = false
		else:
			print("[ok] GimbalLockDemo ZYX diff = %s" % String.num_scientific(diff))

	if walker == null:
		push_error("Walker node missing")
		ok = false
	else:
		var speed_gap: float = abs(walker.scripted_speed - walker.stride_per_cycle * walker.cycle_rate)
		if speed_gap > 1e-6:
			push_error("Walker foot-slide speed mismatch: %s" % str(speed_gap))
			ok = false
		else:
			print("[ok] Walker footfall speed gap = 0.0 m/s")

	quit(0 if ok else 1)
