extends Node3D

const MAP_SCENE_PATH := "res://Assets/phoenix-map.glb"

var status_label: Label
var camera_3d: Camera3D

func _ready() -> void:
	_build_view()
	_load_phoenix_map()

func _build_view() -> void:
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

	camera_3d = Camera3D.new()
	camera_3d.current = true
	camera_3d.fov = 48.0
	add_child(camera_3d)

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
	title.text = "PHOENIX NWA — خريطة الحي"
	title.add_theme_font_size_override("font_size", 22)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(title)

	status_label = Label.new()
	status_label.text = "جاري تحميل الخريطة..."
	status_label.add_theme_font_size_override("font_size", 16)
	row.add_child(status_label)

func _load_phoenix_map() -> void:
	if not ResourceLoader.exists(MAP_SCENE_PATH):
		status_label.text = "ملف الخريطة غير موجود — شغّل فحص المشروع لتنزيله."
		return

	var packed_map := load(MAP_SCENE_PATH) as PackedScene
	if packed_map == null:
		status_label.text = "تعذّر فتح ملف Phoenix GLB."
		return

	var map_instance := packed_map.instantiate()
	add_child(map_instance)
	await get_tree().process_frame

	var bounds := _get_world_bounds(map_instance)
	if bounds.size.length() <= 0.001:
		status_label.text = "تم تحميل الملف، لكن لم أتمكن من تحديد أبعاد الخريطة."
		return

	var center := bounds.get_center()
	var largest_dimension := maxf(bounds.size.x, maxf(bounds.size.y, bounds.size.z))
	largest_dimension = maxf(largest_dimension, 10.0)
	camera_3d.global_position = center + Vector3(0.0, largest_dimension * 1.35, largest_dimension * 0.42)
	camera_3d.far = largest_dimension * 8.0
	camera_3d.look_at(center, Vector3(0.0, 0.0, -1.0))
	status_label.text = "تم تحميل خريطة Phoenix NWA"

func _get_world_bounds(root: Node) -> AABB:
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
