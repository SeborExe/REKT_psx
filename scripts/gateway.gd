class_name Gateway
extends RefCounted
## Wyłamane drzwi ratusza: przez próg przechodzi się bez ekranu ładowania, w obie strony, i przechodzą też ci, którzy gonią gracza.
## Plac i sala leżą w grze daleko od siebie, więc przejście to przeskok w chwili, gdy ktoś staje w progu.

const FLAG := "clock_runs"
const WIDTH := 1.1        # szerokość, na której da się przejść
const NEAR := 0.62        # tak blisko progu trzeba podejść
const BEYOND := 0.75      # i tyle za nim się staje
const FOLLOWS := 11.0     # z takiej odległości goniący idzie za graczem
const PACE := 1.05        # tyle metrów na sekundę liczy się na drogę do progu, gdy nikt nie patrzy

var _main: Node
var _behind: Array = []   # [kto, za ile sekund stanie w progu, czy ma wyjść w sali]


func _init(main: Node) -> void:
	_main = main


static func open() -> bool:
	return Game.flags.get(FLAG, false)


## Środek progu, w metrach świata. inside: od strony sali.
static func sill(inside: bool) -> Vector2:
	return World.in_room("ratusz", Vector2(-6.6, 0.0)) if inside else World.px(Vector2(718, 643))


## Miejsce po drugiej stronie, na tej samej wysokości progu. Wchodzi się na wschód, a wychodzi na zachód.
static func _across(p: Vector3, to_hall: bool) -> Vector3:
	var side := clampf(p.z - sill(not to_hall).y, -WIDTH * 0.4, WIDTH * 0.4)
	var at := sill(to_hall)
	return Vector3(at.x + (BEYOND if to_hall else -BEYOND), 0.0, at.y + side)


## Woła to główna pętla w każdej klatce.
func watch(delta: float) -> void:
	if not open():
		return
	var world: World = _main.world
	var hero := world.player
	var room := World.room_name(hero.position)
	if room not in ["", "ratusz"]:
		_behind.clear()
		return
	var inside := room == "ratusz"
	for w: Array in _behind.duplicate():
		w[1] -= delta
		var z: Enemy = w[0]
		if not is_instance_valid(z) or not z.dangerous() or w[2] != inside:
			_behind.erase(w)
		elif w[1] <= 0.0 and hero.position.distance_to(_across(z.position, inside)) > 1.0:
			_behind.erase(w)
			z.position = _across(z.position, inside)
			z.home = z.position
			z.yaw = PI / 2.0 if inside else -PI / 2.0
			z.reset_physics_interpolation()
			z.follow()
	if hero.state not in [Player.State.FREE, Player.State.AIM] or _main._busy:
		return
	var at := sill(inside)
	var away := absf(hero.position.x - at.x)
	var toward := hero.velocity.x * (-1.0 if inside else 1.0)
	if away > NEAR or absf(hero.position.z - at.y) > WIDTH / 2.0 or toward < 0.25:
		return
	_behind.clear()
	for z in world.enemies:
		var far := Vector2(z.position.x, z.position.z).distance_to(at)
		if z.dangerous() and far < FOLLOWS:
			_behind.append([z, 0.5 + far / (PACE * 0.5 if z.crawling() else PACE), not inside])
	hero.position = _across(hero.position, not inside)
	world.camera_name = ""
	world._choose_camera()
	if _behind.is_empty() and not world.in_danger():
		Game.save_checkpoint(hero.position, hero.yaw)
