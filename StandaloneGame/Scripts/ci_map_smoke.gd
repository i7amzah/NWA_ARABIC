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

	var collision_bodies := map_root.find_children("MapCollision_*", "StaticBody3D", true, false)
	if collision_bodies.is_empty():
		push_error("Phoenix map did not create any collision bodies.")
		quit(1)
		return

	await physics_frame
	var space_state := player.get_world_3d().direct_space_state
	var ground_query := PhysicsRayQueryParameters3D.create(
		player.global_position + Vector3.UP * 4.0,
		player.global_position - Vector3.UP * 4.0
	)
	ground_query.collision_mask = 1
	ground_query.exclude = [player.get_rid()]
	var ground_hit := space_state.intersect_ray(ground_query)
	if ground_hit.is_empty():
		push_error("No map collision surface was detected below the spawned player.")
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
		"; ground ray hit; movement distance=",
		movement_distance
	)
	quit(0)
