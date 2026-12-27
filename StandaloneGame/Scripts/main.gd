extends Control

var status_label: Label
var roster_label: Label
var name_input: LineEdit
var address_input: LineEdit

func _ready() -> void:
	_build_interface()
	NetworkManager.connection_status.connect(_set_status)
	NetworkManager.lobby_roster_received.connect(_show_roster)
	GameRules.round_message.connect(_set_status)

func _build_interface() -> void:
	var background := ColorRect.new()
	background.color = Color("#111418")
	background.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(background)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)

	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(520, 570)
	center.add_child(panel)

	var layout := VBoxContainer.new()
	layout.add_theme_constant_override("separation", 14)
	panel.add_child(layout)

	var title := Label.new()
	title.text = "PHOENIX NWA"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 46)
	title.add_theme_color_override("font_color", Color("#e5e7eb"))
	layout.add_child(title)

	var subtitle := Label.new()
	subtitle.text = "خريطة الحي — النسخة المستقلة"
	subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	subtitle.add_theme_font_size_override("font_size", 20)
	subtitle.add_theme_color_override("font_color", Color("#aeb4bd"))
	layout.add_child(subtitle)

	var map_button := Button.new()
	map_button.text = "استعراض خريطة Phoenix NWA"
	map_button.custom_minimum_size = Vector2(0, 48)
	map_button.pressed.connect(_open_map_preview)
	layout.add_child(map_button)

	name_input = LineEdit.new()
	name_input.placeholder_text = "اسم اللاعب"
	name_input.text = "Player"
	layout.add_child(name_input)

	var host_button := Button.new()
	host_button.text = "إنشاء غرفة"
	host_button.pressed.connect(_on_host_pressed)
	layout.add_child(host_button)

	address_input = LineEdit.new()
	address_input.placeholder_text = "عنوان المضيف للانضمام"
	address_input.text = "127.0.0.1"
	layout.add_child(address_input)

	var join_button := Button.new()
	join_button.text = "الانضمام إلى غرفة"
	join_button.pressed.connect(_on_join_pressed)
	layout.add_child(join_button)

	status_label = Label.new()
	status_label.text = "النسخة المستقلة قيد التطوير."
	status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	layout.add_child(status_label)

	roster_label = Label.new()
	roster_label.text = "اللاعبون: —"
	roster_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	layout.add_child(roster_label)

func _open_map_preview() -> void:
	get_tree().change_scene_to_file("res://Scenes/PhoenixMap.tscn")

func _on_host_pressed() -> void:
	NetworkManager.host_game(name_input.text)

func _on_join_pressed() -> void:
	NetworkManager.join_game(address_input.text, name_input.text)

func _set_status(message: String) -> void:
	if is_instance_valid(status_label):
		status_label.text = message

func _show_roster(roster: Dictionary) -> void:
	var names: PackedStringArray = []
	for peer_id in roster:
		var player: Dictionary = roster[peer_id]
		names.append("%s (#%s)" % [player.name, str(peer_id)])
	if is_instance_valid(roster_label):
		roster_label.text = "اللاعبون (%d): %s" % [names.size(), "، ".join(names)]
