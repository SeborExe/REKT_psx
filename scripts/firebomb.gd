class_name Firebomb
extends Node3D
## Rzucony koktajl Mołotowa: leci łukiem, obraca się i rozbija o pierwszą rzecz, której dotknie.

const SPEED := 8.5
const GRAVITY := 9.0

var world: World
var velocity := Vector3.ZERO

var _bottle := Gib.new()
var _wick := Flames.new()
var _spin := Vector3.ZERO
var _age := 0.0


## Rzuca z miejsca from tak, żeby trafić w miejsce to.
static func toss(owner_world: World, from: Vector3, to: Vector3) -> Firebomb:
	var b := Firebomb.new()
	b.world = owner_world
	owner_world.add_child(b)
	b.global_position = from
	var time := maxf(0.28, from.distance_to(to) / SPEED)
	b.velocity = (to - from) / time + Vector3.UP * GRAVITY * time / 2.0
	b._spin = Vector3.UP.cross(b.velocity).normalized()
	return b


func _ready() -> void:
	add_child(_bottle)
	_bottle.place("molotov")
	add_child(_wick)
	_wick.add(Vector3.ZERO, 0.34)
	_wick.add(Vector3.ZERO, 0.22)
	world.gibs.append(_bottle)


func _physics_process(delta: float) -> void:
	_age += delta
	var from := global_position
	velocity.y -= GRAVITY * delta
	var to := from + velocity * delta
	_bottle.rotate(_spin, 11.0 * delta)
	var neck := _bottle.global_basis.z
	_wick.move(0, from + neck * 0.2)
	_wick.move(1, from + neck * 0.2 - velocity * 0.02)
	_wick.burn(delta)
	for e in world.enemies:
		if e.touched_by(to):
			_break(to, e)
			return
	var space := get_world_3d().direct_space_state
	var wall := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, 1))
	if wall and to.y > 0.9:  # nad niskimi meblami przelatuje, a o mur się rozbija
		wall = space.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, 2))
	if wall:
		_break(wall["position"] + wall["normal"] * 0.25, null)
	elif to.y <= 0.06 or _age > 4.0:
		_break(to, null)
	else:
		global_position = to


func _break(at: Vector3, hit: Enemy) -> void:
	world.gibs.erase(_bottle)
	world.explode(at, hit, Vector3(velocity.x, 0, velocity.z).normalized())
	queue_free()
