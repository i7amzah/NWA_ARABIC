extends Node3D

const MAP_SCENE_PATH := "res://Assets/phoenix-map.glb"
const PLAYER_SCRIPT := preload("res://Scripts/map_player.gd")
const REMOTE_AVATAR_SCRIPT := preload("res://Scripts/remote_avatar.gd")

var status_label: Label
var task_prompt_label: Label
var task_panel: PanelContainer
var task_title_label: Label
var task_instruction_label: Label
var puzzle_container: VBoxContainer
var puzzle_status_label: Label
var puzzle_solved := false
var puzzle_sequence: Array[int] = []
var puzzle_sequence_input: Array[int] = []
var puzzle_slider: HSlider
var puzzle_target_value := 0
var puzzle_switch_states: Array[bool] = []
var puzzle_switch_buttons: Array[Button] = []
var task_complete_button: Button
var active_task_id := ""
var map_bounds := AABB()
var map_instance: Node3D
var collision_mesh_count := 0
var local_player_id := 1
var remote_avatars: Dictionary = {}
var current_task_station_id := ""

func _ready() -> void:
	_build_interface()
	NetworkManager.player_position_received.connect(_on_player_position_received)
	NetworkManager.lobby_roster_received.connect(_on_roster_updated)
	NetworkManager.private_tasks_received.connect(_on_private_tasks_received)
	NetworkManager.task_completion_received.connect(_on_task_completion_received)
	NetworkManager.task_completion_rejected.connect(_on_task_completion_rejected)
	NetworkManager.round_state_received.connect(_on_task_round_state_changed)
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

	task_prompt_label = Label.new()
	task_prompt_label.text = "اقترب من إحدى محطات المهام"
	task_prompt_label.anchor_left = 0.12
	task_prompt_label.anchor_top = 0.82
	task_prompt_label.anchor_right = 0.88
	task_prompt_label.anchor_bottom = 0.90
	task_prompt_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	task_prompt_label.add_theme_font_size_override("font_size", 20)
	task_prompt_label.add_theme_color_override("font_color", Color("#ffffff"))
	ui.add_child(task_prompt_label)

	task_panel = PanelContainer.new()
	task_panel.name = "TaskPanel"
	task_panel.anchor_left = 0.28
	task_panel.anchor_top = 0.28
	task_panel.anchor_right = 0.72
	task_panel.anchor_bottom = 0.72
	task_panel.visible = false
	ui.add_child(task_panel)

	var task_layout := VBoxContainer.new()
	task_layout.add_theme_constant_override("separation", 14)
	task_panel.add_child(task_layout)

	task_title_label = Label.new()
	task_title_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	task_title_label.add_theme_font_size_override("font_size", 26)
	task_title_label.add_theme_color_override("font_color", Color("#f1f5f9"))
	task_layout.add_child(task_title_label)

	task_instruction_label = Label.new()
	task_instruction_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	task_instruction_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	task_instruction_label.add_theme_font_size_override("font_size", 18)
	task_instruction_label.add_theme_color_override("font_color", Color("#c5ced8"))
	task_layout.add_child(task_instruction_label)

	puzzle_container = VBoxContainer.new()
	puzzle_container.add_theme_constant_override("separation", 8)
	task_layout.add_child(puzzle_container)

	puzzle_status_label = Label.new()
	puzzle_status_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	puzzle_status_label.add_theme_color_override("font_color", Color("#dbeafe"))
	puzzle_container.add_child(puzzle_status_label)

	task_complete_button = Button.new()
	task_complete_button.text = "تأكيد إتمام المهمة"
	task_complete_button.disabled = true
	task_complete_button.custom_minimum_size = Vector2(0, 46)
	task_complete_button.pressed.connect(_confirm_task_completion)
	task_layout.add_child(task_complete_button)

	var task_close_button := Button.new()
	task_close_button.text = "إغلاق"
	task_close_button.pressed.connect(_close_task_interface)
	task_layout.add_child(task_close_button)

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
	spawn_position = _get_spawn_position_for_peer(spawn_position, local_player_id)
	var local_player := CharacterBody3D.new()
	local_player.name = "LocalPlayer"
	local_player.set_script(PLAYER_SCRIPT)
	add_child(local_player)
	local_player.global_position = spawn_position
	_spawn_roster_players(spawn_position)
	_create_task_stations()
	_update_task_prompt()
	status_label.text = "الخريطة جاهزة — %d مجسم تصادم — اللاعبون متصلون" % collision_mesh_count

func _get_spawn_position_for_peer(base_position: Vector3, peer_id: int) -> Vector3:
	var spawn_slot := maxi(0, peer_id - 1)
	if spawn_slot == 0:
		return base_position
	var spawn_angle := float(spawn_slot) * 2.39996323
	return base_position + Vector3(cos(spawn_angle) * 2.2, 0.0, sin(spawn_angle) * 2.2)

func _spawn_roster_players(_spawn_position: Vector3) -> void:
	_on_roster_updated(NetworkManager.get_latest_roster())

func _on_roster_updated(roster: Dictionary) -> void:
	for existing_id in remote_avatars.keys():
		if not roster.has(existing_id):
			remote_avatars[existing_id].queue_free()
			remote_avatars.erase(existing_id)
	for peer_id in roster:
		var id := int(peer_id)
		if id == local_player_id:
			continue
		if remote_avatars.has(id):
			remote_avatars[id].set_player_name(str(roster[peer_id].get("name", "Player")))
			continue
		var avatar := Node3D.new()
		avatar.name = "RemotePlayer_%d" % id
		avatar.set_script(REMOTE_AVATAR_SCRIPT)
		add_child(avatar)
		avatar.set_player_name(str(roster[peer_id].get("name", "Player")))
		remote_avatars[id] = avatar
		if NetworkManager.latest_positions.has(id):
			avatar.apply_network_state(
				NetworkManager.latest_positions[id],
				float(NetworkManager.latest_yaws.get(id, 0.0))
			)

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

func _process(_delta: float) -> void:
	if not current_task_station_id.is_empty() and Input.is_action_just_pressed("interact"):
		_open_task_interface()
	if task_panel.visible and Input.is_action_just_pressed("ui_cancel"):
		_close_task_interface()

func _create_task_stations() -> void:
	for station_id_variant in GameRules.TASK_STATION_POSITIONS.keys():
		var station_id := str(station_id_variant)
		var station_position: Vector3 = GameRules.TASK_STATION_POSITIONS[station_id]
		var station_root := Node3D.new()
		station_root.name = "TaskStation_%s" % station_id
		station_root.position = station_position
		add_child(station_root)

		var base_mesh := MeshInstance3D.new()
		var base_shape := CylinderMesh.new()
		base_shape.top_radius = 0.58
		base_shape.bottom_radius = 0.72
		base_shape.height = 0.16
		var base_material := StandardMaterial3D.new()
		base_material.albedo_color = Color("#59636f")
		base_material.roughness = 0.55
		base_shape.material = base_material
		base_mesh.mesh = base_shape
		base_mesh.position.y = 0.08
		station_root.add_child(base_mesh)

		var beacon := MeshInstance3D.new()
		var beacon_shape := SphereMesh.new()
		beacon_shape.radius = 0.22
		beacon_shape.height = 0.44
		var beacon_material := StandardMaterial3D.new()
		beacon_material.albedo_color = Color("#c5ced8")
		beacon_material.emission_enabled = true
		beacon_material.emission = Color("#7f8b98")
		beacon_material.emission_energy_multiplier = 0.35
		beacon_shape.material = beacon_material
		beacon.mesh = beacon_shape
		beacon.position.y = 0.55
		station_root.add_child(beacon)

		var station_label := Label3D.new()
		station_label.text = GameRules.get_task_station_name(station_id)
		station_label.position.y = 1.45
		station_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		station_label.font_size = 28
		station_label.modulate = Color("#ffffff")
		station_root.add_child(station_label)

		var area := Area3D.new()
		area.name = "InteractionArea"
		area.collision_layer = 0
		area.collision_mask = 1
		area.monitoring = true
		area.position.y = 1.0
		var area_shape := CollisionShape3D.new()
		var sphere := SphereShape3D.new()
		sphere.radius = TASK_STATION_INTERACTION_RADIUS
		area_shape.shape = sphere
		area.add_child(area_shape)
		station_root.add_child(area)
		area.body_entered.connect(_on_task_station_body_entered.bind(station_id))
		area.body_exited.connect(_on_task_station_body_exited.bind(station_id))

const TASK_STATION_INTERACTION_RADIUS := 4.5

func _on_task_station_body_entered(body: Node3D, station_id: String) -> void:
	if body.name != "LocalPlayer":
		return
	current_task_station_id = station_id
	_update_task_prompt()

func _on_task_station_body_exited(body: Node3D, station_id: String) -> void:
	if body.name != "LocalPlayer" or current_task_station_id != station_id:
		return
	current_task_station_id = ""
	_close_task_interface()
	_update_task_prompt()

func _get_pending_tasks_for_station(station_id: String) -> Array[String]:
	var pending: Array[String] = []
	for task_variant in NetworkManager.local_private_tasks:
		var task_id := str(task_variant)
		if GameRules.get_task_station_id(task_id) == station_id and not NetworkManager.local_completed_task_ids.has(task_id):
			pending.append(task_id)
	return pending

func _update_task_prompt() -> void:
	if not is_instance_valid(task_prompt_label):
		return
	if current_task_station_id.is_empty():
		task_prompt_label.text = "اقترب من إحدى محطات المهام"
		return
	if NetworkManager.latest_phase != GameRules.Phase.PLAYING:
		_close_task_interface()
		task_prompt_label.text = "ابدأ الجولة أولاً لتفعيل المهام"
		return
	var pending := _get_pending_tasks_for_station(current_task_station_id)
	if pending.is_empty():
		task_prompt_label.text = "لا توجد مهام متبقية لك في %s" % GameRules.get_task_station_name(current_task_station_id)
	else:
		task_prompt_label.text = "اضغط E لإكمال مهمة في %s — المتبقي هنا: %d" % [
			GameRules.get_task_station_name(current_task_station_id),
			pending.size()
		]

func _open_task_interface() -> void:
	if NetworkManager.latest_phase != GameRules.Phase.PLAYING:
		_update_task_prompt()
		return
	if task_panel.visible:
		return
	var pending := _get_pending_tasks_for_station(current_task_station_id)
	if pending.is_empty():
		_update_task_prompt()
		return
	active_task_id = pending[0]
	task_title_label.text = GameRules.get_task_title(active_task_id)
	task_instruction_label.text = GameRules.get_task_instruction(active_task_id)
	_setup_task_minigame(active_task_id)
	task_complete_button.disabled = true
	task_complete_button.text = "تأكيد إتمام المهمة"
	task_panel.visible = true
	task_prompt_label.text = "المهمة مفتوحة — أكمل التحدي ثم أكد"

func _setup_task_minigame(task_id: String) -> void:
	for child in puzzle_container.get_children():
		child.queue_free()
	puzzle_sequence.clear()
	puzzle_sequence_input.clear()
	puzzle_switch_states.clear()
	puzzle_switch_buttons.clear()
	puzzle_slider = null
	puzzle_solved = false
	if is_instance_valid(task_complete_button):
		task_complete_button.disabled = true
		task_complete_button.text = "تأكيد إتمام المهمة"
	puzzle_status_label = Label.new()
	puzzle_status_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	puzzle_status_label.add_theme_color_override("font_color", Color("#dbeafe"))
	puzzle_container.add_child(puzzle_status_label)
	var task_number := int(task_id.trim_prefix("task_"))
	match task_number % 3:
		1:
			_build_sequence_puzzle(task_number)
		2:
			_build_calibration_puzzle(task_number)
		0:
			_build_switch_puzzle(task_number)

func _build_sequence_puzzle(task_number: int) -> void:
	var numbers: Array[int] = [1, 2, 3, 4]
	if task_number % 2 == 0:
		numbers.reverse()
	var shift := task_number % numbers.size()
	for index in range(shift):
		numbers.push_back(numbers.pop_front())
	puzzle_sequence = numbers
	var target_label := Label.new()
	target_label.text = "أدخل الترتيب التالي: %s" % "  →  ".join(numbers.map(func(value): return str(value)))
	target_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	puzzle_container.add_child(target_label)
	var button_row := HBoxContainer.new()
	button_row.alignment = BoxContainer.ALIGNMENT_CENTER
	puzzle_container.add_child(button_row)
	for value in [1, 2, 3, 4]:
		var sequence_button := Button.new()
		sequence_button.text = str(value)
		sequence_button.custom_minimum_size = Vector2(54, 48)
		sequence_button.pressed.connect(_on_sequence_number_pressed.bind(value))
		button_row.add_child(sequence_button)
	puzzle_status_label.text = "اضغط الأرقام بالترتيب الصحيح."

func _on_sequence_number_pressed(value: int) -> void:
	if puzzle_solved:
		return
	var expected_index := puzzle_sequence_input.size()
	if expected_index >= puzzle_sequence.size():
		return
	if value != puzzle_sequence[expected_index]:
		puzzle_sequence_input.clear()
		puzzle_status_label.text = "الترتيب غير صحيح. أعد المحاولة من البداية."
		return
	puzzle_sequence_input.append(value)
	if puzzle_sequence_input.size() == puzzle_sequence.size():
		_mark_puzzle_solved("تم إدخال الترتيب بنجاح.")
	else:
		puzzle_status_label.text = "صحيح — %d من %d" % [puzzle_sequence_input.size(), puzzle_sequence.size()]

func _build_calibration_puzzle(task_number: int) -> void:
	puzzle_target_value = ((task_number * 17 + 23) % 81) + 10
	var target_label := Label.new()
	target_label.text = "اضبط المؤشر على القيمة %d (السماح ±3)" % puzzle_target_value
	target_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	puzzle_container.add_child(target_label)
	puzzle_slider = HSlider.new()
	puzzle_slider.min_value = 0
	puzzle_slider.max_value = 100
	puzzle_slider.step = 1
	puzzle_slider.value = 50
	puzzle_slider.custom_minimum_size = Vector2(260, 32)
	puzzle_container.add_child(puzzle_slider)
	var value_label := Label.new()
	value_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	value_label.text = "القيمة الحالية: 50"
	puzzle_container.add_child(value_label)
	puzzle_slider.value_changed.connect(func(value: float): value_label.text = "القيمة الحالية: %d" % int(value))
	var check_button := Button.new()
	check_button.text = "فحص المعايرة"
	check_button.pressed.connect(_check_calibration)
	puzzle_container.add_child(check_button)
	puzzle_status_label.text = "حرّك المؤشر حتى تصل إلى القيمة المطلوبة."

func _check_calibration() -> void:
	if puzzle_slider == null:
		return
	if absf(puzzle_slider.value - float(puzzle_target_value)) <= 3.0:
		_mark_puzzle_solved("المعايرة مستقرة.")
	else:
		puzzle_status_label.text = "القراءة خارج النطاق. عدّل المؤشر وحاول مجدداً."

func _build_switch_puzzle(task_number: int) -> void:
	var target_mask := (task_number * 5 + 3) % 16
	var target_states: Array[bool] = []
	for index in range(4):
		target_states.append((target_mask & (1 << index)) != 0)
	var target_label := Label.new()
	var target_text := PackedStringArray()
	for index in range(4):
		target_text.append("تشغيل" if target_states[index] else "إيقاف")
	target_label.text = "اضبط المفاتيح بالترتيب: %s" % "  |  ".join(target_text)
	target_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	puzzle_container.add_child(target_label)
	for index in range(4):
		puzzle_switch_states.append(false)
		var switch_button := Button.new()
		switch_button.text = "المفتاح %d: إيقاف" % (index + 1)
		switch_button.custom_minimum_size = Vector2(0, 40)
		switch_button.pressed.connect(_toggle_task_switch.bind(index))
		puzzle_switch_buttons.append(switch_button)
		puzzle_container.add_child(switch_button)
	var verify_button := Button.new()
	verify_button.text = "التحقق من لوحة المفاتيح"
	verify_button.pressed.connect(_verify_task_switches.bind(target_states))
	puzzle_container.add_child(verify_button)
	puzzle_status_label.text = "بدّل المفاتيح حتى تطابق النمط المطلوب."

func _toggle_task_switch(index: int) -> void:
	if index < 0 or index >= puzzle_switch_states.size() or puzzle_solved:
		return
	puzzle_switch_states[index] = not puzzle_switch_states[index]
	puzzle_switch_buttons[index].text = "المفتاح %d: %s" % [
		index + 1,
		"تشغيل" if puzzle_switch_states[index] else "إيقاف"
	]

func _verify_task_switches(target_states: Array) -> void:
	for index in range(mini(target_states.size(), puzzle_switch_states.size())):
		if puzzle_switch_states[index] != bool(target_states[index]):
			puzzle_status_label.text = "النمط غير مطابق. راجع حالات المفاتيح."
			return
	_mark_puzzle_solved("تمت مطابقة لوحة المفاتيح.")

func _mark_puzzle_solved(message: String) -> void:
	puzzle_solved = true
	puzzle_status_label.text = message
	task_complete_button.disabled = false

func _confirm_task_completion() -> void:
	if active_task_id.is_empty() or not puzzle_solved:
		return
	if not GameRules.is_player_near_task_station(active_task_id, get_node("LocalPlayer").global_position, TASK_STATION_INTERACTION_RADIUS):
		task_instruction_label.text = "اقترب من المحطة لإتمام المهمة."
		return
	task_complete_button.disabled = true
	task_complete_button.text = "جارٍ تسجيل المهمة..."
	NetworkManager.complete_task(active_task_id)

func _close_task_interface() -> void:
	if is_instance_valid(task_panel):
		task_panel.visible = false
	active_task_id = ""
	if is_instance_valid(task_complete_button):
		task_complete_button.text = "تأكيد إتمام المهمة"
		task_complete_button.disabled = true

func _on_private_tasks_received(_tasks: Array) -> void:
	_update_task_prompt()

func _on_task_completion_received(task_id: String) -> void:
	if task_id == active_task_id:
		_close_task_interface()
	_update_task_prompt()

func _on_task_completion_rejected(reason: String) -> void:
	if task_panel.visible:
		task_instruction_label.text = reason
		task_complete_button.text = "إعادة المحاولة"
		task_complete_button.disabled = not puzzle_solved
	if is_instance_valid(task_prompt_label):
		task_prompt_label.text = reason

func _on_task_round_state_changed(_phase: int, _roster: Dictionary) -> void:
	_update_task_prompt()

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
