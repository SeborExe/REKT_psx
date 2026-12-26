class_name Blaze
extends Node3D
## Ogień na ziemi po rozbitym koktajlu. Kto w niego wejdzie, zajmuje się na chwilę, ale słabiej niż ten, w kogo trafiła butelka.

const RADIUS := 1.15
const LASTS := 9.0
const FADES := 2.0       # przez tyle ostatnich sekund przygasa
const CATCH := 3.0       # tyle sekund płonie ten, kto wszedł w ogień
const HEAT := 0.75       # i tyle życia traci na sekundę
const HURTS := 5         # tyle zabiera bohaterowi
const EVERY := 0.8       # co tyle sekund

var world: World
var strength := 0.0      # jak mocno teraz świeci i huczy, od 0 do 1

var _flames := Flames.new()
var _age := 0.0
var _burn := 0.25
var _smoke := 0.0


func _ready() -> void:
	add_child(_flames)
	_flames.add(Vector3.ZERO, 1.25)
	for ring: Array in [[4, 0.45, 0.95], [7, 0.88, 0.62]]:  # ile płomieni, jak daleko od środka i jak wysokie
		var turn := randf() * TAU
		for i: int in ring[0]:
			var at := Vector3(ring[1] * RADIUS * randf_range(0.8, 1.05), 0, 0).rotated(Vector3.UP, turn + TAU * i / ring[0])
			if world.sees(global_position + Vector3(0, 0.4, 0), global_position + at + Vector3(0, 0.4, 0)):  # nie pali się po drugiej stronie muru
				_flames.add(at, ring[2] * randf_range(0.8, 1.15))


func _physics_process(delta: float) -> void:
	_age += delta
	strength = clampf(_age / 0.25, 0.0, 1.0) * clampf((LASTS - _age) / FADES, 0.0, 1.0)
	_flames.power = strength
	_flames.swell = 1.0 + 0.9 * exp(-_age * 5.0)
	_flames.burn(delta)
	_smoke -= delta
	if _smoke <= 0.0 and strength > 0.3:
		_smoke = 0.28
		world.soot_smoke(global_position + Vector3(randf_range(-0.5, 0.5), randf_range(0.7, 1.1), randf_range(-0.5, 0.5)))
	_burn -= delta
	if strength > 0.25:
		for e in world.enemies:
			if e.burning < CATCH * 0.5 and reaches(e.near_point(global_position)) and e.touches_ground():
				e.ignite(CATCH, HEAT)
		var p := world.player
		if _burn <= 0.0 and reaches(p.global_position) and p.state not in [Player.State.DEAD, Player.State.SCRIPTED] and not world.unseen:
			_burn = EVERY
			p.damage(HURTS, false)
	if _age > LASTS:
		world.blazes.erase(self)
		queue_free()


func reaches(p: Vector3) -> bool:
	return Vector2(p.x - global_position.x, p.z - global_position.z).length() < RADIUS
