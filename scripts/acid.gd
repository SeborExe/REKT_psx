class_name Acid
extends Node3D
## Kwas wypluty przez pająka: leci łukiem, a tam, gdzie spadnie, przez chwilę skwierczy na podłodze.

const COLOR := Color(0.42, 0.78, 0.10)
const SPEED := 6.5
const GRAVITY := 6.0
const HIT := 7          # prosto w ciało
const BURN := 3         # co sekundę temu, kto stoi w kałuży
const PUDDLE := 0.55    # jej promień
const LASTS := 3.2
const VENOM := 0.75     # szansa, że trafienie prosto w ciało zatruje
const VENOM_LEFT := 0.3 # i że zrobi to każde oparzenie w kałuży

var world: World
var velocity := Vector3.ZERO

var _drops: Array[MeshInstance3D] = []
var _puddle: Sprite3D
var _age := 0.0
var _burn := 0.0
var _drip := 0.0


## Pluje z miejsca from tak, żeby trafić w miejsce to.
static func spit(owner_world: World, from: Vector3, to: Vector3) -> Acid:
	var a := Acid.new()
	a.world = owner_world
	owner_world.add_child(a)
	a.global_position = from
	var time := maxf(0.22, from.distance_to(to) / SPEED)
	a.velocity = (to - from) / time + Vector3.UP * GRAVITY * time / 2.0
	return a


func _ready() -> void:
	var ball := SphereMesh.new()
	ball.radius = 0.10
	ball.height = 0.20
	ball.radial_segments = 6
	ball.rings = 3
	for i in 4:  # duża kropla i trzy mniejsze za nią
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = COLOR.lightened(0.25) if i == 0 else COLOR.darkened(0.12 * i)
		var d := MeshInstance3D.new()
		d.mesh = ball
		d.material_override = m
		d.scale = Vector3.ONE * (1.0 - 0.2 * i)
		add_child(d)
		_drops.append(d)


func _physics_process(delta: float) -> void:
	_age += delta
	if _puddle:
		_sizzle(delta)
		return
	var from := global_position
	velocity.y -= GRAVITY * delta
	var to := from + velocity * delta
	for i in _drops.size():
		_drops[i].position = -velocity * 0.028 * i + Vector3(0, 0.03 * sin(_age * 30.0 + i * 2.0), 0)
	var p := world.player
	var gap := p.global_position - to
	if Vector2(gap.x, gap.z).length() < 0.42 and to.y < 1.75 and p.grace == 0.0 and p.state not in [Player.State.DEAD, Player.State.SCRIPTED]:
		world.blood(to, 16, -velocity.normalized() * 0.5, 0.036, COLOR)
		Sfx.play("acid", -2.0, randf_range(0.95, 1.1))
		var push := Vector3(velocity.x, 0, velocity.z).normalized()
		p.damage(HIT, true, push * 0.8)
		p.envenom(VENOM)
		p.grace = 0.8
		queue_free()
		return
	var wall := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, 1))
	if wall and to.y > 0.9:  # nad niskimi meblami przelatuje, a o mur się rozbija
		wall = get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, 2))
	if wall:
		to = wall["position"] + wall["normal"] * 0.1
		velocity = Vector3(0, minf(velocity.y, 0.0), 0)
	global_position = to
	if to.y <= 0.05:
		_land()


func _land() -> void:
	for d in _drops:
		d.queue_free()
	_drops.clear()
	world.blood(global_position + Vector3.UP * 0.05, 14, Vector3.ZERO, 0.036, COLOR)
	Sfx.play("acid", -4.0, randf_range(0.9, 1.05))
	_puddle = world.pool_of_blood(global_position, PUDDLE, false, "acid")
	_age = 0.0
	_burn = 0.35


func _sizzle(delta: float) -> void:
	_burn = maxf(0.0, _burn - delta)
	_drip -= delta
	if _drip <= 0.0 and _age < LASTS - 0.6:  # bąble i para
		_drip = 0.16
		var at := global_position + Vector3(randf_range(-0.3, 0.3), 0.04, randf_range(-0.3, 0.3))
		world.blood(Vector3(at.x, 0.04, at.z), 2, Vector3.ZERO, 0.022, COLOR.lightened(0.3))
	var p := world.player
	var gap := p.global_position - global_position
	if _burn == 0.0 and Vector2(gap.x, gap.z).length() < PUDDLE and p.state not in [Player.State.DEAD, Player.State.SCRIPTED]:
		_burn = 1.0
		p.damage(BURN, false)
		p.envenom(VENOM_LEFT)
		Sfx.play("acid", -8.0, 1.25)
	_puddle.modulate.a = clampf((LASTS - _age) / 0.8, 0.0, 1.0)
	if _age > LASTS:
		_puddle.queue_free()
		queue_free()
