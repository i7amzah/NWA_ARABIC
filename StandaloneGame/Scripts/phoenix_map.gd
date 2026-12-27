extends Node3D

const MAP_SCENE_PATH := "res://Assets/phoenix-map.glb"
const PLAYER_SCRIPT := preload("res://Scripts/map_player.gd")
const REMOTE_AVATAR_SCRIPT := preload("res://Scripts/remote_avatar.gd")

var status_label: Label
var map_bounds := AABB()
var map_instance: Node3D
var collision_mesh_count := 0
var local_player_id := 1
var remote_avatars: Dictionary = {}

func _ready() -> void:
	_build_interface()
	NetworkManager.player_position_received.connect(_on_player_position_received)
	NetworkManager.lobby_roster_received.connect(_on_roster_updated)
	_load_phoenix_map()

func _build_interface() -> void:
	var world_environment := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color("#10151c")
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("#d7e0eb")
	environment.ambient_light_energy = 0.8
	world_environment.environment = environment
	add_child(world_environment)

	var key_light := DirectionalLight3D.new()
	key_light.rotation_degrees = Vector3(-55.0, -25.0, 0.0)
	key_light.light_energy = 1.25
	add_child(key_light)

	var ui := CanvasLayer.new()
	add_child(ui)

	var top_bar := PanelContainer.new()
	top_bar.anchor_left = 0.02
	top_bar.anchor_top = 0.025
	top_bar.anchor_right = 0.98
	top_bar.anchor_bottom = 0.12
	ui.add_child(top_bar)

	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 18)
	top_bar.add_child(row)

	var back_button := Button.new()
	back_button.text = "رجوع"
	back_button.custom_minimum_size = Vector2(120, 42)
	back_button.pressed.connect(func(): get_tree().change_scene_to_file("res://Scenes/Main.tscn"))
	row.add_child(back_button)

	var title := Label.new()
	title.text = "PHOENIX NWA — ساحة اللعب"
	title.add_theme_font_size_override("font_size", 22)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(title)

	status_label = Label.new()
	status_label.text = "جاري تحميل الخريطة..."
	status_label.add_theme_font_size_override("font_size", 16)
	row.add_child(status_label)

	var help := Label.new()
	help.text = "WASD / الأسهم للحركة  •  Space للقفز  •  عجلة الفأرة للتقريب"
	help.anchor_left = 0.02
	help.anchor_top = 0.91
	help.anchor_right = 0.98
	help.anchor_bottom = 0.98
	help.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	help.add_theme_font_size_override("font_size", 17)
	ui.add_child(help)

func _load_phoenix_map() -> void:
	if not ResourceLoader.exists(MAP_SCENE_PATH):
		status_label.text = "ملف الخريطة غير موجود."
		return

	var packed_map := load(MAP_SCENE_PATH) as PackedScene
	if packed_map == null:
		status_label.text = "تعذّر فتح ملف Phoenix GLB."
		return

	map_instance = packed_map.instantiate()
	add_child(map_instance)
	await get_tree().process_frame

	map_bounds = _get_world_bounds(map_instance)
	if map_bounds.size.length() <= 0.001:
		status_label.text = "الخريطة لا تحتوي على مجسمات قابلة للعرض."
		return

	collision_mesh_count = _build_map_collisions(map_instance)
	await get_tree().physics_frame

	var spawn_position := _find_ground_spawn()
	local_player_id = multiplayer.get_unique_id() if multiplayer.multiplayer_peer else 1
	var local_player := CharacterBody3D.new()
	local_player.name = "LocalPlayer"
	local_player.set_script(PLAYER_SCRIPT)
	add_child(local_player)
	local_player.global_position = spawn_position
	_spawn_roster_players(spawn_position)
	status_label.text = "الخريطة جاهزة — %d مجسم تصادم — اللاعبون متصلون" % collision_mesh_count

func _spawn_roster_players(_spawn_position: Vector3) -> void:
	_on_roster_updated(NetworkManager.get_latest_roster())

func _on_roster_updated(roster: Dictionary) -> void:
	for existing_id in remote_avatars.keys():
		if not roster.has(existing_id):
			remote_avatars[existing_id].queue_free()
			remote_avatars.erase(existing_id)
	for peer_id in roster:
		var id := int(peer_id)
		if id == local_player_id or remote_avatars.has(id):
			continue
		var avatar := Node3D.new()
		avatar.name = "RemotePlayer_%d" % id
		avatar.set_script(REMOTE_AVATAR_SCRIPT)
		add_child(avatar)
		avatar.set_player_name(str(roster[peer_id].get("name", "Player")))
		remote_avatars[id] = avatar
		if NetworkManager.latest_positions.has(id):
			avatar.apply_network_state(NetworkManager.latest_positions[id], 0.0)

func _on_player_position_received(peer_id: int, position: Vector3, yaw: float) -> void:
	if peer_id == local_player_id:
		return
	if not remote_avatars.has(peer_id):
		var avatar := Node3D.new()
		avatar.name = "RemotePlayer_%d" % peer_id
		avatar.set_script(REMOTE_AVATAR_SCRIPT)
		add_child(avatar)
		avatar.set_player_name("Player %d" % peer_id)
		remote_avatars[peer_id] = avatar
	remote_avatars[peer_id].apply_network_state(position, yaw)

func _build_map_collisions(root: Node) -> int:
	var created := 0
	for node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh_instance := node as MeshInstance3D
		if mesh_instance.mesh == null:
			continue
		var mesh_name := mesh_instance.name.to_lower()
		var is_collision_mesh := mesh_name.contains(".col") or mesh_name.contains("_col") or mesh_name.contains("bound")
		if not is_collision_mesh:
			continue
		var shape := mesh_instance.mesh.create_trimesh_shape()
		if shape == null:
			continue
		var body := StaticBody3D.new()
		body.name = "MapCollision_%d" % created
		body.collision_layer = 1
		body.collision_mask = 1
		body.global_transform = mesh_instance.global_transform
		var collision := CollisionShape3D.new()
		collision.shape = shape
		body.add_child(collision)
		add_child(body)
		created += 1
	return created

func _find_ground_spawn() -> Vector3:
	var space_state := get_world_3d().direct_space_state
	var best_hit: Dictionary = {}
	var best_distance_squared := INF
	var target := map_bounds.get_center()
	var samples := 5
	var ray_top := map_bounds.position.y + map_bounds.size.y + maxf(30.0, map_bounds.size.y)
	var ray_bottom := map_bounds.position.y - maxf(30.0, map_bounds.size.y)
	for x_index in range(samples):
		for z_index in range(samples):
			var x_weight := float(x_index) / float(samples - 1)
			var z_weight := float(z_index) / float(samples - 1)
			var origin := Vector3(
				lerpf(map_bounds.position.x, map_bounds.end.x, x_weight),
				ray_top,
				lerpf(map_bounds.position.z, map_bounds.end.z, z_weight)
			)
			var query := PhysicsRayQueryParameters3D.create(origin, Vector3(origin.x, ray_bottom, origin.z))
			query.collision_mask = 1
			var hit := space_state.intersect_ray(query)
			if not hit.is_empty():
				var horizontal_hit := Vector2(hit.position.x, hit.position.z)
				var horizontal_target := Vector2(target.x, target.z)
				var distance_squared := horizontal_hit.distance_squared_to(horizontal_target)
				if distance_squared < best_distance_squared:
					best_distance_squared = distance_squared
					best_hit = hit
	if not best_hit.is_empty():
		return best_hit.position + Vector3.UP * 1.1
	return map_bounds.get_center() + Vector3.UP * 2.0

func _get_world_bounds(root: Node) -> AABB:
	for node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh_instance := node as MeshInstance3D
		if mesh_instance.mesh == null:
			continue
		if mesh_instance.name.to_lower().contains("shll"):
			return mesh_instance.global_transform * mesh_instance.get_aabb()

	var result := AABB()
	var found_mesh := false
	for node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh_instance := node as MeshInstance3D
		if mesh_instance.mesh == null:
			continue
		var mesh_bounds: AABB = mesh_instance.global_transform * mesh_instance.get_aabb()
		if not found_mesh:
			result = mesh_bounds
			found_mesh = true
		else:
			result = result.merge(mesh_bounds)
	return result
