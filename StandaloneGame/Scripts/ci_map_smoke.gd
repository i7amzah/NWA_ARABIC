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

	var player: Node = null
	for _frame in range(180):
		await process_frame
		player = map_root.get_node_or_null("LocalPlayer")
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

	print("PHOENIX MAP SMOKE TEST PASSED: player spawned; collision bodies=", collision_bodies.size())
	quit(0)
