extends Node3D

var target_position := Vector3.ZERO
var target_yaw := 0.0
var name_label: Label3D
var has_received_state := false

func _ready() -> void:
	visible = false
	var capsule := CapsuleMesh.new()
	capsule.radius = 0.38
	capsule.height = 1.65
	var material := StandardMaterial3D.new()
	material.albedo_color = Color("#8e9aa8")
	material.roughness = 0.72
	capsule.material = material
	var visual := MeshInstance3D.new()
	visual.mesh = capsule
	visual.position.y = 0.85
	add_child(visual)
	name_label = Label3D.new()
	name_label.position.y = 2.0
	name_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	name_label.font_size = 32
	name_label.modulate = Color("#ffffff")
	add_child(name_label)

func set_player_name(value: String) -> void:
	if is_instance_valid(name_label):
		name_label.text = value

func apply_network_state(position: Vector3, yaw: float) -> void:
	if not has_received_state:
		global_position = position
		rotation.y = yaw
		has_received_state = true
		visible = true
	target_position = position
	target_yaw = yaw

func _process(delta: float) -> void:
	if not has_received_state:
		return
	var blend := 1.0 - exp(-delta * 14.0)
	global_position = global_position.lerp(target_position, blend)
	rotation.y = lerp_angle(rotation.y, target_yaw, blend)
