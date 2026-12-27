extends Control

var status_label: Label
var roster_label: Label
var phase_label: Label
var role_label: Label
var tasks_label: Label
var name_input: LineEdit
var address_input: LineEdit
var start_round_button: Button
var meeting_button: Button
var vote_box: VBoxContainer

func _ready() -> void:
	_build_interface()
	NetworkManager.connection_status.connect(_set_status)
	NetworkManager.lobby_roster_received.connect(_show_roster)
	NetworkManager.round_state_received.connect(_show_round_state)
	NetworkManager.private_role_received.connect(_show_private_role)
	NetworkManager.private_tasks_received.connect(_show_private_tasks)
	GameRules.round_message.connect(_set_status)
	NetworkManager.game_finished_received.connect(_show_game_finished)

func _build_interface() -> void:
	var background := ColorRect.new()
	background.color = Color("#111418")
	background.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(background)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)

	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(520, 660)
	center.add_child(panel)

	var layout := VBoxContainer.new()
	layout.add_theme_constant_override("separation", 12)
	panel.add_child(layout)

	var title := Label.new()
	title.text = "PHOENIX NWA"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 42)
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
	map_button.custom_minimum_size = Vector2(0, 44)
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

	start_round_button = Button.new()
	start_round_button.text = "بدء الجولة"
	start_round_button.disabled = true
	start_round_button.visible = false
	start_round_button.pressed.connect(_on_start_round_pressed)
	layout.add_child(start_round_button)

	meeting_button = Button.new()
	meeting_button.text = "طلب اجتماع"
	meeting_button.visible = false
	meeting_button.pressed.connect(_on_call_meeting_pressed)
	layout.add_child(meeting_button)

	vote_box = VBoxContainer.new()
	vote_box.visible = false
	vote_box.add_theme_constant_override("separation", 5)
	layout.add_child(vote_box)

	phase_label = Label.new()
	phase_label.text = "الحالة: القائمة الرئيسية"
	layout.add_child(phase_label)

	role_label = Label.new()
	role_label.text = "الدور: لم تبدأ الجولة"
	role_label.add_theme_color_override("font_color", Color("#e5e7eb"))
	layout.add_child(role_label)

	tasks_label = Label.new()
	tasks_label.text = "مهامك: لم يتم استلامها بعد"
	tasks_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	layout.add_child(tasks_label)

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
	var result: Error = NetworkManager.host_game(name_input.text)
	if result == OK:
		start_round_button.visible = true
		start_round_button.disabled = false
		role_label.text = "الدور: ينتظر بدء الجولة"

func _on_join_pressed() -> void:
	start_round_button.visible = false
	NetworkManager.join_game(address_input.text, name_input.text)

func _on_start_round_pressed() -> void:
	start_round_button.disabled = true
	NetworkManager.start_round()

func _on_call_meeting_pressed() -> void:
	meeting_button.disabled = true
	NetworkManager.call_meeting()

func _set_status(message: String) -> void:
	if is_instance_valid(status_label):
		status_label.text = message
	var connection_ended := (
		message.contains("انقطع اتصال المضيف")
		or message.contains("فشل الاتصال بالغرفة")
		or message.contains("بدأت الجولة بالفعل")
		or message.contains("الغرفة مكتملة")
		or message.contains("تعذّر تسجيلك في الغرفة")
	)
	if connection_ended:
		if is_instance_valid(start_round_button):
			start_round_button.visible = false
			start_round_button.disabled = true
		if is_instance_valid(meeting_button):
			meeting_button.visible = false
			meeting_button.disabled = true
		if is_instance_valid(vote_box):
			vote_box.visible = false
		if is_instance_valid(phase_label):
			phase_label.text = "الحالة: غير متصل"
		if is_instance_valid(role_label):
			role_label.text = "الدور: لم تبدأ الجولة"
		if is_instance_valid(tasks_label):
			tasks_label.text = "مهامك: ستظهر بعد الانضمام وبدء الجولة."
		if is_instance_valid(roster_label):
			roster_label.text = "اللاعبون: —"

func _show_roster(roster: Dictionary) -> void:
	var names: PackedStringArray = []
	for peer_id in roster:
		var player: Dictionary = roster[peer_id]
		names.append("%s (#%s) — مهام %d/%d" % [player.name, str(peer_id), int(player.get("tasks_done", 0)), int(player.get("tasks_total", 0))])
	if is_instance_valid(roster_label):
		roster_label.text = "اللاعبون (%d): %s" % [names.size(), "، ".join(names)]
	if is_instance_valid(start_round_button) and NetworkManager.is_host:
		start_round_button.disabled = names.size() < 4

func _show_round_state(phase: int, roster: Dictionary) -> void:
	_show_roster(roster)
	var labels := {
		GameRules.Phase.MENU: "القائمة الرئيسية",
		GameRules.Phase.LOBBY: "انتظار اللاعبين",
		GameRules.Phase.PLAYING: "الجولة جارية",
		GameRules.Phase.MEETING: "اجتماع — التصويت",
		GameRules.Phase.ENDED: "انتهت الجولة"
	}
	phase_label.text = "الحالة: %s" % labels.get(phase, "غير معروفة")
	start_round_button.visible = NetworkManager.is_host and phase == GameRules.Phase.LOBBY
	start_round_button.disabled = roster.size() < 4 or phase != GameRules.Phase.LOBBY
	var local_id := multiplayer.get_unique_id()
	var local_is_alive := roster.has(local_id) and bool(roster[local_id].get("alive", false))
	meeting_button.visible = phase == GameRules.Phase.PLAYING and local_is_alive
	meeting_button.disabled = not local_is_alive
	vote_box.visible = phase == GameRules.Phase.MEETING
	for child in vote_box.get_children():
		child.queue_free()
	if phase == GameRules.Phase.MEETING:
		var local_has_voted := false
		var alive_count := 0
		var voted_count := 0
		if roster.has(local_id):
			local_has_voted = bool(roster[local_id].get("has_voted", false))
		for peer_id in roster:
			var meeting_player: Dictionary = roster[peer_id]
			if bool(meeting_player.get("alive", false)):
				alive_count += 1
				if bool(meeting_player.get("has_voted", false)):
					voted_count += 1
		var progress := Label.new()
		progress.text = "تقدم التصويت: %d / %d لاعب" % [voted_count, alive_count]
		progress.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		progress.add_theme_color_override("font_color", Color("#cbd5e1"))
		vote_box.add_child(progress)
		var heading := Label.new()
		if not local_is_alive:
			heading.text = "أنت خارج الجولة — يمكنك متابعة الاجتماع."
		elif local_has_voted:
			heading.text = "تم تسجيل صوتك. بانتظار بقية اللاعبين."
		else:
			heading.text = "اختر لاعباً للتصويت أو الامتناع:"
		vote_box.add_child(heading)
		if local_is_alive:
			for peer_id in roster:
				var player: Dictionary = roster[peer_id]
				if not bool(player.alive):
					continue
				var vote_button := Button.new()
				vote_button.text = "تصويت لـ %s" % player.name
				vote_button.disabled = local_has_voted
				var target_id := int(peer_id)
				vote_button.pressed.connect(func(): NetworkManager.cast_vote(target_id))
				vote_box.add_child(vote_button)
			var abstain_button := Button.new()
			abstain_button.text = "امتناع عن التصويت"
			abstain_button.disabled = local_has_voted
			abstain_button.pressed.connect(func(): NetworkManager.cast_vote(0))
			vote_box.add_child(abstain_button)

func _show_game_finished(winner: String, reason: String) -> void:
	var winner_name := "الطاقم" if winner == "CREWMATES" else "المحتالون"
	if is_instance_valid(status_label):
		status_label.text = "انتهت الجولة — فاز %s. %s" % [winner_name, reason]
	if is_instance_valid(meeting_button):
		meeting_button.visible = false
		meeting_button.disabled = true

func _show_private_role(role: int) -> void:
	var role_name := "المحتال" if role == GameRules.Role.IMPOSTOR else "فرد الطاقم"
	role_label.text = "دورك: %s" % role_name
	if role == GameRules.Role.IMPOSTOR and is_instance_valid(tasks_label):
		tasks_label.text = "مهامك: لا توجد مهام للقيام بها."

func _show_private_tasks(tasks: Array) -> void:
	if not is_instance_valid(tasks_label):
		return
	if tasks.is_empty():
		tasks_label.text = "مهامك: لا توجد مهام مسندة إليك."
		return
	var task_names: PackedStringArray = []
	for task_id_variant in tasks:
		var task_id := str(task_id_variant)
		var station_id := GameRules.get_task_station_id(task_id)
		task_names.append("• %s — %s" % [
			GameRules.get_task_title(task_id),
			GameRules.get_task_station_name(station_id)
		])
	tasks_label.text = "قائمة مهامك الخاصة:\n%s" % "\n".join(task_names)
