extends Node
## Szuka miejsc, w których gracz może się zaklinować: wielu "graczy" biega na oślep po całym miasteczku,
## a na końcu każdy musi umieć odejść z miejsca, w którym stoi.
##   godot --headless --path . --fixed-fps 30 res://tests/monkey.tscn
## Kończy się kodem 1 i wypisuje położenia na mapie, jeśli ktoś utknął.

const WALKERS := 260
const SECONDS := 60.0

var world: World
var walkers: Array[Player] = []
var dirs: Array[float] = []


func _ready() -> void:
	seed(7)
	world = World.new()
	add_child(world)
	world.build()
	var free: Array[Vector3] = []
	for c: Dictionary in World.data()["cameras"].values():
		for r: Array in c["zone"]:
			for i in 3:
				free.append(Vector3(randf_range(r[0], r[2]), 0, randf_range(r[1], r[3])))
	free.shuffle()
	await get_tree().physics_frame
	for p in free:
		if walkers.size() == WALKERS:
			break
		if _overlaps(p):
			continue
		var w := Player.new()
		world.add_child(w)
		w.setup("hero", world)
		w.collision_layer = 0
		w.collision_mask = 1
		w.position = p
		w.set_physics_process(false)
		walkers.append(w)
		dirs.append(randf() * TAU)
	print("wędrowców: ", walkers.size())
	var steps := int(SECONDS * 30)
	for s in steps:
		for i in walkers.size():
			if s % 25 == i % 25 and randf() < 0.45:
				dirs[i] = randf() * TAU
			_step(walkers[i], dirs[i])
		await get_tree().physics_frame
	var stuck := 0
	for w in walkers:
		var from := w.position
		var best := 0.0
		for k in 16:
			w.position = from
			for s in 20:
				_step(w, k * TAU / 16.0)
			best = maxf(best, w.position.distance_to(from))
		if best < 0.5:
			stuck += 1
			print("UTKNĄŁ: mapa ", World.map_px(from), " świat ", from, " najdalej ", best)
	print("zaklinowanych: ", stuck)
	get_tree().quit(1 if stuck else 0)


func _step(w: Player, dir: float) -> void:
	w.velocity = Vector3(sin(dir), 0, cos(dir)) * Player.RUN
	w.move_and_slide()
	w.position.y = 0.0


func _overlaps(p: Vector3) -> bool:
	for c: Array in World.data()["colliders"]:
		if c[0] == "r":
			var d := Vector2(maxf(maxf(c[1] - p.x, p.x - c[3]), 0), maxf(maxf(c[2] - p.z, p.z - c[4]), 0))
			if d.length() < 0.3:
				return true
		elif Vector2(p.x - c[1], p.z - c[2]).length() < c[3] + 0.3:
			return true
	return false
