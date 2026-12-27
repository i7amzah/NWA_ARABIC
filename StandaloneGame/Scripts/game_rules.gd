extends Node
class_name GameRulesState

signal phase_changed(phase: int)
signal roster_changed(roster: Dictionary)
signal round_message(message: String)
signal game_finished(winner: String, reason: String)

enum Phase { MENU, LOBBY, PLAYING, MEETING, ENDED }
enum Role { CREWMATE, IMPOSTOR }

var phase: Phase = Phase.MENU
var players: Dictionary = {}
var completed_tasks: int = 0
var total_tasks: int = 0
var meeting_votes: Dictionary = {}
var ejected_player_id: int = 0
var round_winner: String = ""
var round_end_reason: String = ""
const TASK_IDS: Array[String] = ["task_01", "task_02", "task_03", "task_04", "task_05", "task_06", "task_07", "task_08", "task_09", "task_10", "task_11", "task_12", "task_13", "task_14", "task_15"]
const TASK_STATION_BY_ID := {
	"task_01": "central", "task_02": "central", "task_03": "central", "task_04": "central",
	"task_05": "bar", "task_06": "bar", "task_07": "bar", "task_08": "bar",
	"task_09": "toilet", "task_10": "toilet", "task_11": "toilet", "task_12": "toilet",
	"task_13": "ladder", "task_14": "ladder", "task_15": "ladder"
}
const TASK_STATION_POSITIONS := {
	"central": Vector3(25.37299, 2.017519, -3.142944),
	"bar": Vector3(29.20, 2.89625, 13.73),
	"toilet": Vector3(-1.65, 2.017513, -0.24),
	"ladder": Vector3(-20.88, 2.017519, 2.61)
}
const TASK_STATION_NAMES := {
	"central": "المنطقة الوسطى",
	"bar": "البار",
	"toilet": "دورة المياه",
	"ladder": "السلالم"
}

func reset_lobby() -> void:
	players.clear()
	completed_tasks = 0
	total_tasks = 0
	meeting_votes.clear()
	ejected_player_id = 0
	round_winner = ""
	round_end_reason = ""
	_set_phase(Phase.LOBBY)
	roster_changed.emit(get_public_roster())

func register_player(peer_id: int, player_name: String) -> void:
	if phase != Phase.LOBBY or peer_id <= 0:
		return
	if players.has(peer_id):
		return
	var clean_name := player_name.strip_edges().substr(0, 16)
	if clean_name.is_empty():
		clean_name = "Player %d" % peer_id
	players[peer_id] = {
		"name": clean_name,
		"alive": true,
		"role": Role.CREWMATE,
		"tasks_done": 0,
		"tasks_total": 0,
		"assigned_tasks": [],
		"completed_task_ids": [],
		"vote": -1
	}
	roster_changed.emit(get_public_roster())

func remove_player(peer_id: int) -> void:
	if not players.has(peer_id):
		return
	var departing: Dictionary = players[peer_id]
	if phase == Phase.MEETING:
		var departing_vote := int(departing.get("vote", -1))
		if departing_vote != -1:
			_remove_meeting_vote(departing_vote)
		# Votes for a disconnected candidate must not resolve against a missing player.
		for other_id in players:
			if int(other_id) == peer_id:
				continue
			var other: Dictionary = players[other_id]
			if int(other.get("vote", -1)) == peer_id:
				_remove_meeting_vote(peer_id)
				other.vote = -1
				players[other_id] = other
	if phase == Phase.PLAYING or phase == Phase.MEETING:
		total_tasks -= int(departing.get("tasks_total", 0))
		completed_tasks -= int(departing.get("tasks_done", 0))
	players.erase(peer_id)
	roster_changed.emit(get_public_roster())
	if phase == Phase.MEETING and _all_alive_players_voted():
		_resolve_vote()
	if phase == Phase.PLAYING or phase == Phase.MEETING:
		_check_victory()

func _remove_meeting_vote(target_id: int) -> void:
	var remaining := int(meeting_votes.get(target_id, 0)) - 1
	if remaining <= 0:
		meeting_votes.erase(target_id)
	else:
		meeting_votes[target_id] = remaining

func get_public_roster() -> Dictionary:
	var result: Dictionary = {}
	for peer_id in players:
		var p: Dictionary = players[peer_id]
		result[peer_id] = {"name": p.name, "alive": p.alive, "has_voted": p.vote != -1, "tasks_done": p.tasks_done, "tasks_total": p.tasks_total}
	return result

func begin_round(impostor_count: int = 1, tasks_per_player: int = 5) -> bool:
	if phase != Phase.LOBBY or players.size() < 4:
		round_message.emit("تحتاج الجولة إلى أربعة لاعبين على الأقل.")
		return false
	var ids: Array = players.keys()
	ids.shuffle()
	var safe_impostor_count := clampi(impostor_count, 1, mini(3, ids.size() - 1))
	total_tasks = 0
	completed_tasks = 0
	meeting_votes.clear()
	for index in ids.size():
		var peer_id: int = ids[index]
		var p: Dictionary = players[peer_id]
		p.role = Role.IMPOSTOR if index < safe_impostor_count else Role.CREWMATE
		p.alive = true
		p.vote = -1
		p.tasks_done = 0
		var available_tasks := TASK_IDS.duplicate()
		available_tasks.shuffle()
		p.assigned_tasks = available_tasks.slice(0, clampi(tasks_per_player, 0, TASK_IDS.size())) if p.role == Role.CREWMATE else []
		p.completed_task_ids = []
		p.tasks_total = p.assigned_tasks.size()
		total_tasks += p.tasks_total
		players[peer_id] = p
	_set_phase(Phase.PLAYING)
	round_message.emit("بدأت الجولة.")
	return true

func get_role(peer_id: int) -> int:
	if not players.has(peer_id):
		return Role.CREWMATE
	return int(players[peer_id].role)

func get_assigned_tasks(peer_id: int) -> Array:
	if not players.has(peer_id):
		return []
	return (players[peer_id].assigned_tasks as Array).duplicate()

func get_task_station_id(task_id: String) -> String:
	return str(TASK_STATION_BY_ID.get(task_id, ""))

func get_task_station_position(task_id: String) -> Vector3:
	var station_id := get_task_station_id(task_id)
	var position: Vector3 = TASK_STATION_POSITIONS.get(station_id, Vector3.ZERO)
	return position

func get_task_station_name(station_id: String) -> String:
	return str(TASK_STATION_NAMES.get(station_id, "محطة مهمة"))

const TASK_TITLES := {
	"task_01": "فحص لوحة الطاقة", "task_02": "معايرة الإضاءة", "task_03": "اختبار الإشارة", "task_04": "مراجعة المؤشرات",
	"task_05": "فحص تجهيزات البار", "task_06": "ضبط لوحة التحكم", "task_07": "معايرة الضغط", "task_08": "اختبار التنبيه",
	"task_09": "فحص تدفق المياه", "task_10": "مراجعة الأنابيب", "task_11": "تشغيل المضخة", "task_12": "اختبار المستشعرات",
	"task_13": "معايرة المصعد", "task_14": "ضبط جهاز الإرسال", "task_15": "فحص مسار الحركة"
}
const TASK_INSTRUCTIONS := {
	"task_01": "تحقق من مؤشر الطاقة ثم أكد أن القراءة مستقرة.",
	"task_02": "راجع إضاءة اللوحة وتأكد من ظهور المؤشرات بوضوح.",
	"task_03": "افحص اتصال الإشارة وسجل نجاح الاختبار.",
	"task_04": "راجع المؤشرات الثلاثة ثم أكد اكتمال الفحص.",
	"task_05": "تحقق من تجهيزات المحطة وسجل نتيجة المراجعة.",
	"task_06": "راجع عناصر لوحة التحكم وتأكد من جاهزيتها.",
	"task_07": "تأكد من ثبات قراءة الضغط ضمن النطاق المحدد.",
	"task_08": "اختبر مؤشر التنبيه وتأكد من استجابته.",
	"task_09": "تحقق من تدفق المياه وأكد سلامة القراءة.",
	"task_10": "راجع حالة الأنابيب وسجل نتيجة الفحص.",
	"task_11": "تحقق من جاهزية المضخة وأكد نجاح الاختبار.",
	"task_12": "راجع المستشعرات وتأكد من ظهور قراءاتها.",
	"task_13": "افحص لوحة المصعد وتأكد من استقرارها.",
	"task_14": "راجع جهاز الإرسال وأكد وصول الإشارة.",
	"task_15": "تحقق من خلو المسار وأكد إتمام المراجعة."
}

func get_task_title(task_id: String) -> String:
	return str(TASK_TITLES.get(task_id, "مهمة المحطة"))

func get_task_instruction(task_id: String) -> String:
	return str(TASK_INSTRUCTIONS.get(task_id, "أكمل الفحص المطلوب في هذه المحطة."))

func is_player_near_task_station(task_id: String, player_position: Vector3, max_distance: float = 4.5) -> bool:
	var station_position := get_task_station_position(task_id)
	if station_position == Vector3.ZERO:
		return false
	var player_xz := Vector2(player_position.x, player_position.z)
	var station_xz := Vector2(station_position.x, station_position.z)
	return player_xz.distance_to(station_xz) <= max_distance

func complete_task(peer_id: int, task_id: String) -> bool:
	if phase != Phase.PLAYING or not players.has(peer_id):
		return false
	var p: Dictionary = players[peer_id]
	if not p.alive or p.role != Role.CREWMATE:
		return false
	if not p.assigned_tasks.has(task_id) or p.completed_task_ids.has(task_id):
		return false
	p.completed_task_ids.append(task_id)
	p.tasks_done = p.completed_task_ids.size()
	players[peer_id] = p
	completed_tasks += 1
	round_message.emit("اكتملت مهمة. %d / %d" % [completed_tasks, total_tasks])
	roster_changed.emit(get_public_roster())
	_check_victory()
	return true

func call_meeting(caller_id: int) -> bool:
	if phase != Phase.PLAYING or not players.has(caller_id):
		return false
	if not players[caller_id].alive:
		return false
	meeting_votes.clear()
	for peer_id in players:
		var p: Dictionary = players[peer_id]
		p.vote = -1
		players[peer_id] = p
	_set_phase(Phase.MEETING)
	round_message.emit("بدأ الاجتماع.")
	return true

func cast_vote(voter_id: int, target_id: int) -> bool:
	if phase != Phase.MEETING or not players.has(voter_id):
		return false
	if not players[voter_id].alive or players[voter_id].vote != -1:
		return false
	if target_id != 0 and (not players.has(target_id) or not players[target_id].alive):
		return false
	var p: Dictionary = players[voter_id]
	p.vote = target_id
	players[voter_id] = p
	meeting_votes[target_id] = int(meeting_votes.get(target_id, 0)) + 1
	if _all_alive_players_voted():
		_resolve_vote()
	return true

func _all_alive_players_voted() -> bool:
	for peer_id in players:
		var p: Dictionary = players[peer_id]
		if p.alive and p.vote == -1:
			return false
	return true

func _resolve_vote() -> void:
	var highest := 0
	var leaders: Array[int] = []
	for target_id in meeting_votes:
		var count: int = meeting_votes[target_id]
		if count > highest:
			highest = count
			leaders = [int(target_id)]
		elif count == highest:
			leaders.append(int(target_id))
	ejected_player_id = 0
	if leaders.size() == 1 and leaders[0] != 0:
		ejected_player_id = leaders[0]
		var ejected: Dictionary = players[ejected_player_id]
		ejected.alive = false
		players[ejected_player_id] = ejected
		round_message.emit("%s خرج من الجولة." % ejected.name)
	else:
		round_message.emit("لم يتم إخراج أي لاعب.")
	roster_changed.emit(get_public_roster())
	_set_phase(Phase.PLAYING)
	_check_victory()

func _check_victory() -> void:
	if phase != Phase.PLAYING and phase != Phase.MEETING:
		return
	var impostors_alive := 0
	var crew_alive := 0
	for peer_id in players:
		var p: Dictionary = players[peer_id]
		if not p.alive:
			continue
		if p.role == Role.IMPOSTOR:
			impostors_alive += 1
		else:
			crew_alive += 1
	if impostors_alive == 0:
		_finish_game("CREWMATES", "تم إبعاد جميع المحتالين.")
	elif impostors_alive >= crew_alive:
		_finish_game("IMPOSTORS", "تساوى عدد المحتالين مع أفراد الطاقم.")
	elif total_tasks > 0 and completed_tasks >= total_tasks:
		_finish_game("CREWMATES", "أكمل الطاقم جميع المهام.")

func _finish_game(winner: String, reason: String) -> void:
	round_winner = winner
	round_end_reason = reason
	_set_phase(Phase.ENDED)
	game_finished.emit(winner, reason)
	round_message.emit(reason)

func _set_phase(next_phase: Phase) -> void:
	phase = next_phase
	phase_changed.emit(phase)
