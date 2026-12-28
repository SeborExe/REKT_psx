class_name Gib
extends Node3D
## Oderwana ręka albo noga: leci, odbija się od ziemi i zostaje na niej na płask.

const THICK := 0.05

var lit: Lit
var velocity := Vector3.ZERO

var _world: World
var _spin := Vector3.ZERO
var _points := PackedVector3Array()
var _along := Vector3.UP       # dłuższa oś w układzie kończyny
var _rest := Quaternion.IDENTITY
var _rest_y := 0.0
var _lying := false
var _still := false


## triangles i normals w układzie świata, bez wspólnych wierzchołków.
func setup(world: World, look: ShaderMaterial, points: PackedVector3Array, normals: PackedVector3Array, uvs: PackedVector2Array, along: Vector3, push: Vector3) -> void:
	_world = world
	var box := AABB(points[0], Vector3.ZERO)
	for p in points:
		box = box.expand(p)
	position = box.get_center()
	for p in points:
		_points.append(p - position)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = _points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var model := MeshInstance3D.new()
	model.mesh = mesh
	model.material_override = look
	add_child(model)
	lit = Lit.new(look)
	_along = along.normalized()
	velocity = push
	_spin = Vector3(randf_range(-1, 1), randf_range(-0.4, 0.4), randf_range(-1, 1)).normalized() * randf_range(5.0, 10.0)


## Zamiast części ciała: nieruchomy przedmiot z assets/models, z własną teksturą albo z teksturą bohatera.
func place(model: String) -> void:
	var look := ShaderMaterial.new()
	look.shader = Actor.SHADER
	var own := "res://assets/models/%s.png" % model
	look.set_shader_parameter("albedo_tex", load(own if ResourceLoader.exists(own) else "res://assets/models/hero.png"))
	var scene: Node3D = (load("res://assets/models/%s.glb" % model) as PackedScene).instantiate()
	add_child(scene)
	for m: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		m.material_override = look
	lit = Lit.new(look)
	_still = true


func _physics_process(delta: float) -> void:
	if _still:
		return
	if _lying:
		quaternion = quaternion.slerp(_rest, 1.0 - exp(-14.0 * delta))
		position.y = lerpf(position.y, _rest_y, 1.0 - exp(-14.0 * delta))
		position += velocity * delta
		velocity *= exp(-9.0 * delta)
		_still = quaternion.angle_to(_rest) < 0.01 and velocity.length() < 0.02
		return
	velocity.y -= 9.8 * delta
	var flat := Vector3(velocity.x, 0, velocity.z)
	var ray := PhysicsRayQueryParameters3D.create(position, position + flat.normalized() * (flat.length() * delta + 0.2), 1)
	if flat.length() > 0.05 and not get_world_3d().direct_space_state.intersect_ray(ray).is_empty():
		velocity.x *= -0.3
		velocity.z *= -0.3
	position += velocity * delta
	rotate(_spin.normalized(), _spin.length() * delta)
	var low := 0.0
	for p in _points:
		low = minf(low, (basis * p).y)
	if position.y + low > 0.0 or velocity.y > 0.0:
		return
	position.y = -low
	Sfx.play("thud", -10.0, randf_range(1.25, 1.45))
	if velocity.y < -1.8:
		_world.blood(position, 5)
		velocity = Vector3(velocity.x * 0.5, velocity.y * -0.28, velocity.z * 0.5)
		_spin *= 0.5
	else:
		_settle()


## Kładzie kończynę tak, żeby jej dłuższa oś była pozioma.
func _settle() -> void:
	_lying = true
	velocity.y = 0.0
	var axis := basis * _along
	var level := Vector3(axis.x, 0, axis.z)
	if level.length() < 0.05:
		level = Vector3.RIGHT
	_rest = (Quaternion(axis, level.normalized()) * quaternion).normalized()
	_rest_y = 0.0
	var b := Basis(_rest)
	for p in _points:
		_rest_y = maxf(_rest_y, -(b * p).y)
	_world.pool_of_blood(position, 0.3, true)
