extends SceneTree

func _initialize() -> void:
	call_deferred("_run_smoke_test")

func _run_smoke_test() -> void:
	var packed_scene := load("res://Scenes/PhoenixMap.tscn") as PackedScene
	if packed_scene == null:
		push_error("PhoenixMap scene could not be loaded.")
		quit(1)
		return

	var map_root := packed_scene.instantiate()
	root.add_child(map_root)
	await process_frame
	for node in map_root.find_children("*", "MeshInstance3D", true, false):
		var mesh_node := node as MeshInstance3D
		var collision_name := mesh_node.name.to_lower()
		if collision_name.contains(".col") or collision_name.contains("_col") or collision_name.contains("bound"):
			print("PHOENIX_COLLISION_MESH: ", mesh_node.name, " | world_position=", mesh_node.global_position, " | world_bounds=", mesh_node.global_transform * mesh_node.get_aabb())
		var landmark_name := mesh_node.name.to_lower()
		if landmark_name.contains("bar") or landmark_name.contains("building") or landmark_name.contains("garage") or landmark_name.contains("toilet") or landmark_name.contains("shll") or landmark_name.contains("wall") or landmark_name.contains("ladder"):
			print("PHOENIX_LANDMARK: ", mesh_node.name, " | world_position=", mesh_node.global_position, " | world_bounds=", mesh_node.global_transform * mesh_node.get_aabb())

	var player: CharacterBody3D = null
	for _frame in range(240):
		await process_frame
		player = map_root.get_node_or_null("LocalPlayer") as CharacterBody3D
		if player != null:
			break

	if player == null:
		push_error("Phoenix map did not create the local player.")
		quit(1)
		return

	var base_spawn := Vector3(25.0, 3.1, -3.0)
	var first_spawn: Vector3 = map_root.call("_get_spawn_position_for_peer", base_spawn, 1)
	var second_spawn: Vector3 = map_root.call("_get_spawn_position_for_peer", base_spawn, 2)
	if first_spawn.distance_to(second_spawn) < 2.0:
		push_error("Phoenix spawn slots overlap.")
		quit(1)
		return
	var remote_avatar_script := load("res://Scripts/remote_avatar.gd")
	var remote_avatar := Node3D.new()
	remote_avatar.set_script(remote_avatar_script)
	map_root.add_child(remote_avatar)
	remote_avatar.apply_network_state(Vector3(4.0, 1.0, 4.0), 1.2)
	if not remote_avatar.visible or remote_avatar.global_position.distance_to(Vector3(4.0, 1.0, 4.0)) > 0.01:
		push_error("Remote avatar did not initialize at its first network position.")
		quit(1)
		return
	remote_avatar.queue_free()

	for task_number in range(1, 16):
		var task_id := "task_%02d" % task_number
		map_root.call("_setup_task_minigame", task_id)
		match task_number % 3:
			1:
				var sequence: Array = map_root.get("puzzle_sequence")
				for value in sequence:
					map_root.call("_on_sequence_number_pressed", int(value))
			2:
				var slider: HSlider = map_root.get("puzzle_slider")
				var target_value: int = map_root.get("puzzle_target_value")
				slider.value = target_value
				map_root.call("_check_calibration")
			0:
				var target_mask := (task_number * 5 + 3) % 16
				var target_states: Array = []
				for switch_index in range(4):
					var enabled := (target_mask & (1 << switch_index)) != 0
					target_states.append(enabled)
					if enabled:
						map_root.call("_toggle_task_switch", switch_index)
				map_root.call("_verify_task_switches", target_states)
		if not bool(map_root.get("puzzle_solved")):
			push_error("Interactive task puzzle did not solve for %s." % task_id)
			quit(1)
			return
		var completion_button: Button = map_root.get("task_complete_button")
		if completion_button.disabled:
			push_error("Solved task puzzle did not unlock completion for %s." % task_id)
			quit(1)
			return

	var task_stations := map_root.find_children("TaskStation_*", "Node3D", true, false)
	if task_stations.size() != 4:
		push_error("Phoenix map did not create all four task stations.")
		quit(1)
		return
	for station in task_stations:
		if station.get_node_or_null("InteractionArea") == null:
			push_error("A Phoenix task station is missing its interaction area.")
			quit(1)
			return

	print("PHOENIX_MAP_BOUNDS: ", map_root.get("map_bounds"))
	print("PHOENIX_PLAYER_SPAWN: ", player.global_position)

	for _frame in range(30):
		await physics_frame
	var spawn_space := player.get_world_3d().direct_space_state
	var spawn_ray := PhysicsRayQueryParameters3D.create(
		player.global_position + Vector3.UP * 0.5,
		player.global_position - Vector3.UP * 0.2
	)
	spawn_ray.collision_mask = 1
	spawn_ray.exclude = [player.get_rid()]
	var spawn_hit := spawn_space.intersect_ray(spawn_ray)
	if spawn_hit.is_empty():
		push_error("Player did not settle above a Phoenix collision surface.")
		quit(1)
		return
	var floor_gap: float = player.global_position.y - spawn_hit.position.y
	print("PHOENIX_PLAYER_FLOOR_GAP: ", floor_gap)
	if absf(floor_gap - 0.025) > 0.35:
		push_error("Player spawn height is not stable above the playable floor.")
		quit(1)
		return

	var shell_bounds := AABB()
	for node in map_root.find_children("*", "MeshInstance3D", true, false):
		var mesh_node := node as MeshInstance3D
		if mesh_node.name.to_lower().contains("shll"):
			shell_bounds = mesh_node.global_transform * mesh_node.get_aabb()
			break
	print("PHOENIX_SHELL_BOUNDS: ", shell_bounds)
	if shell_bounds.size.length() > 0.001:
		var state := player.get_world_3d().direct_space_state
		var top := shell_bounds.position.y + shell_bounds.size.y + 20.0
		var bottom := shell_bounds.position.y - 20.0
		for xi in range(5):
			for zi in range(5):
				var sample := Vector3(
					lerpf(shell_bounds.position.x, shell_bounds.end.x, float(xi) / 4.0),
					top,
					lerpf(shell_bounds.position.z, shell_bounds.end.z, float(zi) / 4.0)
				)
				var ray := PhysicsRayQueryParameters3D.create(sample, Vector3(sample.x, bottom, sample.z))
				ray.collision_mask = 1
				var sample_hit := state.intersect_ray(ray)
				if not sample_hit.is_empty():
					print("PHOENIX_SHELL_SAMPLE: ", sample_hit.position, " | collider=", sample_hit.collider.name)

		var station_candidates := [
			{"name": "central", "point": Vector2(25.37, -3.14)},
			{"name": "bar", "point": Vector2(29.20, 13.73)},
			{"name": "garage", "point": Vector2(-6.88, 11.27)},
			{"name": "toilet", "point": Vector2(-1.65, -0.24)},
			{"name": "ladder", "point": Vector2(-20.88, 2.61)}
		]
		for candidate in station_candidates:
			var point: Vector2 = candidate.point
			var candidate_origin := Vector3(point.x, top, point.y)
			var candidate_ray := PhysicsRayQueryParameters3D.create(candidate_origin, Vector3(point.x, bottom, point.y))
			candidate_ray.collision_mask = 1
			var candidate_hit := state.intersect_ray(candidate_ray)
			if candidate_hit.is_empty():
				print("PHOENIX_STATION_FLOOR: ", candidate.name, " | no floor hit")
			else:
				print("PHOENIX_STATION_FLOOR: ", candidate.name, " | position=", candidate_hit.position, " | collider=", candidate_hit.collider.name)

	var collision_bodies := map_root.find_children("MapCollision_*", "StaticBody3D", true, false)
	if collision_bodies.is_empty():
		push_error("Phoenix map did not create any collision bodies.")
		quit(1)
		return

	await physics_frame
	var map_bounds: AABB = map_root.get("map_bounds")
	var space_state := player.get_world_3d().direct_space_state
	var ray_top := map_bounds.position.y + map_bounds.size.y + maxf(30.0, map_bounds.size.y)
	var ray_bottom := map_bounds.position.y - maxf(30.0, map_bounds.size.y)
	var found_collision_surface := false
	for x_index in range(5):
		for z_index in range(5):
			var x_weight := float(x_index) / 4.0
			var z_weight := float(z_index) / 4.0
			var origin := Vector3(
				lerpf(map_bounds.position.x, map_bounds.end.x, x_weight),
				ray_top,
				lerpf(map_bounds.position.z, map_bounds.end.z, z_weight)
			)
			var query := PhysicsRayQueryParameters3D.create(
				origin,
				Vector3(origin.x, ray_bottom, origin.z)
			)
			query.collision_mask = 1
			if not space_state.intersect_ray(query).is_empty():
				found_collision_surface = true
				break
		if found_collision_surface:
			break

	if not found_collision_surface:
		push_error("No collision surface was detected in the Phoenix map sample grid.")
		quit(1)
		return

	var start_position := player.global_position
	Input.action_press("move_forward")
	for _frame in range(30):
		await physics_frame
	Input.action_release("move_forward")
	var movement_distance := Vector2(
		player.global_position.x - start_position.x,
		player.global_position.z - start_position.z
	).length()
	if movement_distance < 0.05:
		push_error("Player movement input did not produce horizontal movement.")
		quit(1)
		return

	print(
		"PHOENIX MAP TEST PASSED: player spawned; collision bodies=",
		collision_bodies.size(),
		"; sampled collision surface detected; movement distance=",
		movement_distance
	)
	quit(0)
