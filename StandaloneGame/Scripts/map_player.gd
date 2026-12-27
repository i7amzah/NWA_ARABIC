extends CharacterBody3D

@export var move_speed: float = 5.5
@export var acceleration: float = 18.0
@export var gravity_strength: float = 18.0

var camera_pivot: Node3D
var camera_3d: Camera3D
var camera_distance: float = 9.0
var camera_height: float = 5.0
var network_sync_timer: float = 0.0

func _ready() -> void:
	_build_player()
	_build_camera()
	_register_controls()

func _build_player() -> void:
	var capsule := CapsuleMesh.new()
	capsule.radius = 0.38
	capsule.height = 1.65
	var material := StandardMaterial3D.new()
	material.albedo_color = Color("#c7d0da")
	material.roughness = 0.72
	capsule.material = material

	var visual := MeshInstance3D.new()
	visual.name = "PlayerVisual"
	visual.mesh = capsule
	visual.position.y = 0.85
	add_child(visual)

	var collider := CollisionShape3D.new()
	var shape := CapsuleShape3D.new()
	shape.radius = 0.38
	shape.height = 1.65
	collider.shape = shape
	collider.position.y = 0.85
	add_child(collider)

func _build_camera() -> void:
	camera_pivot = Node3D.new()
	camera_pivot.name = "CameraPivot"
	add_child(camera_pivot)

	camera_3d = Camera3D.new()
	camera_3d.name = "FollowCamera"
	camera_3d.current = true
	camera_3d.position = Vector3(0.0, camera_height, camera_distance)
	camera_pivot.add_child(camera_3d)
	camera_3d.look_at(Vector3.ZERO, Vector3.UP)

func _register_controls() -> void:
	_add_key_action("move_forward", KEY_W)
	_add_key_action("move_back", KEY_S)
	_add_key_action("move_left", KEY_A)
	_add_key_action("move_right", KEY_D)
	_add_key_action("move_forward", KEY_UP)
	_add_key_action("move_back", KEY_DOWN)
	_add_key_action("move_left", KEY_LEFT)
	_add_key_action("move_right", KEY_RIGHT)
	_add_key_action("jump", KEY_SPACE)
	_add_key_action("interact", KEY_E)

func _add_key_action(action_name: String, key_code: Key) -> void:
	if not InputMap.has_action(action_name):
		InputMap.add_action(action_name)
	for existing in InputMap.action_get_events(action_name):
		if existing is InputEventKey and existing.physical_keycode == key_code:
			return
	var event := InputEventKey.new()
	event.physical_keycode = key_code
	InputMap.action_add_event(action_name, event)

func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= gravity_strength * delta
	elif Input.is_action_just_pressed("jump"):
		velocity.y = 5.0

	var input_vector := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var move_direction := Vector3(input_vector.x, 0.0, input_vector.y)
	move_direction = move_direction.rotated(Vector3.UP, camera_pivot.rotation.y)
	if move_direction.length_squared() > 1.0:
		move_direction = move_direction.normalized()

	var target_velocity := move_direction * move_speed
	velocity.x = move_toward(velocity.x, target_velocity.x, acceleration * delta)
	velocity.z = move_toward(velocity.z, target_velocity.z, acceleration * delta)
	move_and_slide()
	camera_pivot.global_position = global_position
	network_sync_timer += delta
	if network_sync_timer >= 0.08:
		network_sync_timer = 0.0
		NetworkManager.submit_player_position(global_position, rotation.y)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			camera_distance = maxf(4.0, camera_distance - 1.0)
			_update_camera()
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			camera_distance = minf(18.0, camera_distance + 1.0)
			_update_camera()

func _update_camera() -> void:
	camera_3d.position = Vector3(0.0, camera_height, camera_distance)
	camera_3d.look_at(Vector3.ZERO, Vector3.UP)
