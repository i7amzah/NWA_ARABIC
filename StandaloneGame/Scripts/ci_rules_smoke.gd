extends SceneTree

func _initialize() -> void:
	call_deferred("_run_rules_test")

func _run_rules_test() -> void:
	var rules_script = load("res://Scripts/game_rules.gd")
	if rules_script == null:
		push_error("Game rules script could not be loaded.")
		quit(1)
		return
	var rules = rules_script.new()
	root.add_child(rules)

	var mapped_stations: Dictionary = {}
	for task_id in rules.TASK_IDS:
		if rules.get_task_title(task_id).is_empty() or rules.get_task_instruction(task_id).is_empty():
			push_error("Task %s is missing its title or instruction." % task_id)
			quit(1)
			return
		var station_id: String = rules.get_task_station_id(task_id)
		if station_id.is_empty():
			push_error("Task %s is not assigned to a Phoenix station." % task_id)
			quit(1)
			return
		if rules.get_task_station_position(task_id) == Vector3.ZERO:
			push_error("Task %s has no valid Phoenix station position." % task_id)
			quit(1)
			return
		mapped_stations[station_id] = true
	if mapped_stations.size() != 4:
		push_error("Expected four verified Phoenix task stations.")
		quit(1)
		return

	var central_task_position: Vector3 = rules.get_task_station_position("task_01")
	if not rules.is_player_near_task_station("task_01", central_task_position):
		push_error("A player standing at a task station was rejected.")
		quit(1)
		return
	if rules.is_player_near_task_station("task_01", central_task_position + Vector3(10.0, 0.0, 0.0)):
		push_error("A distant player was allowed to use a task station.")
		quit(1)
		return

	rules.reset_lobby()
	for index in range(4):
		rules.register_player(index + 1, "Tester %d" % (index + 1))
	if rules.players.size() != 4:
		push_error("Lobby did not register four players.")
		quit(1)
		return
	if not rules.begin_round(1, 1):
		push_error("Round did not start with four registered players.")
		quit(1)
		return

	var impostor_count := 0
	var impostor_id := 0
	for peer_id in rules.players:
		if rules.get_role(int(peer_id)) == rules.Role.IMPOSTOR:
			impostor_count += 1
			impostor_id = int(peer_id)
	if impostor_count != 1:
		push_error("Expected exactly one impostor in the four-player test.")
		quit(1)
		return

	var public_roster: Dictionary = rules.get_public_roster()
	for peer_id in public_roster:
		if public_roster[peer_id].has("role"):
			push_error("Public roster exposes a private role.")
			quit(1)
			return

	for peer_id in rules.players:
		if rules.get_role(int(peer_id)) == rules.Role.CREWMATE:
			var assigned: Array = rules.get_assigned_tasks(int(peer_id))
			if assigned.size() != 1:
				push_error("Crewmate did not receive exactly one assigned task.")
				quit(1)
				return
			if not rules.complete_task(int(peer_id), str(assigned[0])):
				push_error("A valid assigned task was rejected.")
				quit(1)
				return
			if rules.complete_task(int(peer_id), str(assigned[0])):
				push_error("Duplicate task completion was accepted.")
				quit(1)
				return
			if rules.complete_task(int(peer_id), "not_assigned"):
				push_error("An unassigned task completion was accepted.")
				quit(1)
				return
	if rules.phase != rules.Phase.ENDED:
		push_error("Completing all crew tasks did not end the test round.")
		quit(1)
		return

	rules.reset_lobby()
	for index in range(4):
		rules.register_player(index + 1, "Meeting Tester %d" % (index + 1))
	if not rules.begin_round(1, 1):
		push_error("Meeting test round failed to start.")
		quit(1)
		return
	impostor_id = 0
	for peer_id in rules.players:
		if rules.get_role(int(peer_id)) == rules.Role.IMPOSTOR:
			impostor_id = int(peer_id)
	if not rules.call_meeting(1):
		push_error("Living player could not call a meeting.")
		quit(1)
		return
	if not rules.cast_vote(1, 0):
		push_error("Abstain vote was rejected.")
		quit(1)
		return
	if rules.cast_vote(1, impostor_id):
		push_error("Duplicate vote was accepted.")
		quit(1)
		return
	for voter_id in [2, 3, 4]:
		if not rules.cast_vote(voter_id, impostor_id):
			push_error("A valid meeting vote was rejected.")
			quit(1)
			return
	if rules.ejected_player_id != impostor_id:
		push_error("Meeting vote did not eject the player with the most votes.")
		quit(1)
		return



	# A dead player cannot call a meeting or cast a vote.
	rules.reset_lobby()
	for index in range(4):
		rules.register_player(index + 1, "Safety Tester %d" % (index + 1))
	if not rules.begin_round(1, 0):
		push_error("Safety test round failed to start.")
		quit(1)
		return
	rules.players[4].alive = false
	if rules.call_meeting(4):
		push_error("A dead player was allowed to call a meeting.")
		quit(1)
		return
	if not rules.call_meeting(1):
		push_error("Living player could not call the safety test meeting.")
		quit(1)
		return
	if rules.cast_vote(4, 1):
		push_error("A dead player was allowed to vote.")
		quit(1)
		return
	if rules.cast_vote(1, 999):
		push_error("Vote for a nonexistent player was accepted.")
		quit(1)
		return

	# A tied vote must not eject either candidate.
	rules.reset_lobby()
	for index in range(4):
		rules.register_player(index + 1, "Tie Tester %d" % (index + 1))
	if not rules.begin_round(1, 0):
		push_error("Tie test round failed to start.")
		quit(1)
		return
	var tie_impostor := 0
	for peer_id in rules.players:
		if rules.get_role(int(peer_id)) == rules.Role.IMPOSTOR:
			tie_impostor = int(peer_id)
	if not rules.call_meeting(1):
		push_error("Tie test meeting failed to start.")
		quit(1)
		return
	var tie_crew_id := 0
	for peer_id in rules.players:
		if int(peer_id) != tie_impostor:
			tie_crew_id = int(peer_id)
			break
	var tie_votes := {1: tie_impostor, 2: tie_impostor, 3: tie_crew_id, 4: tie_crew_id}
	for voter_id in tie_votes:
		if not rules.cast_vote(int(voter_id), int(tie_votes[voter_id])):
			push_error("A valid tie-test vote was rejected.")
			quit(1)
			return
	if rules.ejected_player_id != 0 or rules.phase != rules.Phase.PLAYING:
		push_error("A tied vote incorrectly ejected a player.")
		quit(1)
		return

	# A meeting in which everyone abstains must finish without ejection.
	if not rules.call_meeting(1):
		push_error("Abstain-only meeting failed to start.")
		quit(1)
		return
	for voter_id in [1, 2, 3, 4]:
		if not rules.cast_vote(voter_id, 0):
			push_error("An abstain-only vote was rejected.")
			quit(1)
			return
	if rules.ejected_player_id != 0 or rules.phase != rules.Phase.PLAYING:
		push_error("An all-abstain vote incorrectly ejected a player.")
		quit(1)
		return

	# Disconnecting an unvoted player must not leave a meeting waiting forever.
	rules.reset_lobby()
	for index in range(4):
		rules.register_player(index + 1, "Disconnect Tester %d" % (index + 1))
	if not rules.begin_round(1, 0):
		push_error("Disconnect test round failed to start.")
		quit(1)
		return
	# Fix roles for a deterministic disconnect scenario; player 4 is already dead.
	rules.players[1].role = rules.Role.IMPOSTOR
	rules.players[2].role = rules.Role.CREWMATE
	rules.players[3].role = rules.Role.CREWMATE
	rules.players[4].role = rules.Role.CREWMATE
	rules.players[4].alive = false
	if not rules.call_meeting(1):
		push_error("Disconnect test meeting failed to start.")
		quit(1)
		return
	if not rules.cast_vote(1, 0) or not rules.cast_vote(2, 0):
		push_error("Disconnect test voters could not abstain.")
		quit(1)
		return
	rules.remove_player(3)
	if rules.phase == rules.Phase.MEETING:
		push_error("Meeting remained open after the last unvoted living player disconnected.")
		quit(1)
		return

	# A departing player's already-cast vote must be removed from the tally.
	rules.reset_lobby()
	for index in range(4):
		rules.register_player(index + 1, "Vote Disconnect Tester %d" % (index + 1))
	if not rules.begin_round(1, 0):
		push_error("Vote-disconnect test round failed to start.")
		quit(1)
		return
	rules.players[1].role = rules.Role.IMPOSTOR
	rules.players[2].role = rules.Role.CREWMATE
	rules.players[3].role = rules.Role.CREWMATE
	rules.players[4].role = rules.Role.CREWMATE
	rules.players[4].alive = false
	if not rules.call_meeting(1):
		push_error("Vote-disconnect meeting failed to start.")
		quit(1)
		return
	if not rules.cast_vote(1, 0) or not rules.cast_vote(2, 0) or not rules.cast_vote(3, 1):
		push_error("Vote-disconnect test votes were rejected.")
		quit(1)
		return
	rules.remove_player(3)
	if rules.ejected_player_id != 0 or rules.phase == rules.Phase.MEETING:
		push_error("A disconnected player's vote was incorrectly retained in the tally.")
		quit(1)
		return

	print("GAME RULES TEST PASSED: round start; private roles; task victory; meeting; abstain; duplicate vote rejection; vote resolution; dead-player restrictions; invalid target; tie; all-abstain resolution; disconnect during meeting; departing vote removal.")
	rules.queue_free()
	quit(0)
