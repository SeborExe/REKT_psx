extends Node
## Próba Niemego: stoi, gdy się na niego patrzy, idzie za plecami, a bieg, strzał i cios budzą jego i wszystkich wokół.
##   godot --headless --path . --fixed-fps 30 res://tests/mute.tscn

const PLACE := Vector2(692, 661)

var world: World
var failed := 0


func _ready() -> void:
	seed(5)
	Game.reset()
	Game.give("revolver")
	Game.give("ammo", 60)
	Game.weapon = "revolver"
	world = World.new()
	add_child(world)
	world.build()
	var at := World.px(PLACE)
	world.add_player(Vector3(at.x, 0, at.y), 0.0)
	await wait(0.4)
	await _stare()
	await _through()
	await _calls()
	await _blow()
	await _villa()
	print("OK, Niemy" if failed == 0 else "BŁĄD: Niemy, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func check(ok: bool, what: String) -> void:
	print("ok  " if ok else "ŹLE ", what)
	failed += int(not ok)


func _clean(at: Vector2, yaw := PI) -> void:
	for e in world.enemies:
		e.queue_free()
	world.enemies.clear()
	for a: String in ["aim", "action", "forward", "run"]:
		Input.action_release(a)
	Game.hp = 100
	Game.loaded = {"revolver": 6}
	world.move_player(at, yaw)
	world.player.state = Player.State.FREE
	world.player.grace = 0.0
	await wait(0.3)


func _add(kind: String, ahead: float, side := 0.0, mode := "wander") -> Enemy:
	var p := world.player
	var at := p.position + p.facing() * ahead + p.facing().rotated(Vector3.UP, PI / 2.0) * side
	return world.add_enemy(kind, "proba", Vector2(at.x, at.z), rad_to_deg(p.yaw) + 180.0, mode)


func _gap(e: Enemy) -> float:
	return e.position.distance_to(world.player.position)


func _stare() -> void:
	await _clean(World.px(PLACE))
	var m := _add("mute", 5.0) as Mute
	var from := m.position
	await wait(3.0)
	check(m.position.distance_to(from) < 0.02 and m.anim.speed_scale == 0.0, "stoi jak wryty, gdy Marek na niego patrzy")
	check(not m.dangerous() and not world.in_danger(), "i nic nie zapowiada niebezpieczeństwa")
	world.player.yaw += PI
	await wait(1.6)
	var midway := _gap(m)
	check(midway < 4.6 and midway > 2.0, "rusza, gdy Marek się odwróci (%.1f m)" % midway)
	world.player.yaw += PI
	await wait(0.2)
	from = m.position
	await wait(1.0)
	check(m.position.distance_to(from) < 0.02, "zatrzymuje się w pół kroku, gdy Marek znów spojrzy")
	world.player.yaw += PI
	var nearest := 9.0
	for i in 200:
		await wait(0.1)
		nearest = minf(nearest, _gap(m))
	check(nearest > Mute.KEEP - 0.2 and _gap(m) < Mute.KEEP + 0.5 and Game.hp == 100, "czai się w oddaleniu i nic nie robi (%.2f m, najbliżej %.2f m)" % [_gap(m), nearest])
	Input.action_press("back")  # Marek się do niego cofa, więc ustępuje
	await wait(2.5)
	Input.action_release("back")
	check(_gap(m) > 1.6 and m.state_name() == "WAIT", "nie daje na siebie wejść (%.2f m)" % _gap(m))
	Input.action_press("forward")  # zwykły marsz go nie drażni
	await wait(2.5)
	Input.action_release("forward")
	check(m.state_name() == "WAIT" and _gap(m) < Mute.KEEP + 1.4, "idzie za Markiem krok w krok (%.1f m, %s)" % [_gap(m), m.state_name()])
	Input.action_press("forward")
	Input.action_press("run")
	await wait(0.7)
	Input.action_release("run")
	Input.action_release("forward")
	check(m.dangerous(), "bieg go budzi (%s)" % m.state_name())
	var t := 0.0
	while Game.hp == 100 and t < 15.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	check(Game.hp < 100 and t > 1.0, "odrywa ręce od twarzy i atakuje (po %.1f s)" % t)
	m.release()
	check(m.state_name() == "WAIT" and m.position == m.start and not m.dangerous(), "za drzwiami wraca na swoje miejsce i zasłania twarz")


## Spokojny Niemy nie zagradza drogi.
func _through() -> void:
	await _clean(World.px(PLACE))
	var m := _add("mute", 1.6) as Mute
	var from := world.player.position
	Input.action_press("forward")
	await wait(2.5)
	Input.action_release("forward")
	check(world.player.position.distance_to(from) > 2.6, "da się obok niego przejść (%.1f m)" % world.player.position.distance_to(from))
	check(m.state_name() == "WAIT", "i dalej jest spokojny")


func _calls() -> void:
	await _clean(World.px(PLACE))
	var m := _add("mute", 5.0)
	var pig := _add("pig", 9.0, 3.0)
	var dead := _add("zombie", 8.0, -3.0, "lurk")
	pig.collision_layer = 0
	world.unseen = true  # nikt nie ma go zauważyć sam z siebie
	await wait(0.5)
	world.unseen = false
	Input.action_press("aim")
	await wait(0.6)
	Input.action_press("action")
	await wait(0.1)
	Input.action_release("action")
	Input.action_release("aim")
	check(m.state_name() in ["ROAR", "HIT", "FALL"], "strzał go budzi (%s)" % m.state_name())
	await wait(3.0)
	check(pig.dangerous(), "wieprz przychodzi na wołanie (%s)" % pig.state_name())
	check(not dead.lying(), "ten, który udawał martwego, wstaje (%s)" % dead.state_name())


func _blow() -> void:
	await _clean(World.px(PLACE))
	var m := _add("mute", 1.2)
	m.cut(world.player.facing())
	await wait(0.3)
	check(m.state_name() in ["ROAR", "HIT"], "cios go budzi (%s)" % m.state_name())
	var shots := 0
	m.state = Pig.State.CHASE
	while not m.dead() and shots < 60:
		m.shot(1, world.player.facing())
		shots += 1
	check(shots >= 15, "wytrzymuje %d strzałów z rewolweru" % shots)
	await wait(2.0)
	check(m.dead() and m.lying(), "umiera")


## Willa: czeka w bibliotece, idzie za Markiem przez cały parter, a obudzony podnosi oba ciała i wszyscy trafiają na miejsce.
func _villa() -> void:
	var spots: Array = Story.ROOMS["willa"]["zombies"]
	await _clean(World.in_room("willa", Vector2(0.0, -7.5)))
	var all: Array[Enemy] = []
	for z: Dictionary in spots:
		all.append(world.add_enemy(z.get("kind", "zombie"), "proba", World.in_room("willa", z["at"]), z["yaw"], z["mode"], 0))
	var m := all[0]
	check(all.size() == 4 and all[1].kind == "zombie" and not all[1].lying(), "jeden zombie chodzi po jadalni")
	await wait(3.0)
	check(m.position == m.start, "w willi czeka na swoim miejscu, dopóki Marek go nie zobaczy")
	for body: Enemy in [all[2], all[3]]:
		world.player.position = Vector3(body.position.x, 0, body.position.z)
		await wait(2.0)
		check(body.lying(), "zwłoki nie wstają, gdy Marek nad nimi stoi")
	world.player.position = _in(Vector2(-6.6, 1.6))
	world.player.yaw = PI
	await wait(0.5)
	var stood := m.position
	await wait(1.5)
	check(m.position.distance_to(stood) < 0.02, "i stoi, gdy Marek na niego patrzy")
	Game.hp = 100000
	world.player.position = _in(Vector2(3.0, -4.5))
	world.player.yaw = PI / 2.0
	await wait(18.0)
	check(_gap(m) < Mute.KEEP + 0.6, "przechodzi za nim z biblioteki do holu (%.1f m)" % _gap(m))
	check(all[2].lying() and all[3].lying(), "zwłoki dalej leżą")
	m.hear()
	await wait(6.0)
	check(all.all(func(e: Enemy) -> bool: return not e.lying()), "na wołanie wstają wszyscy")
	world.player.position = _in(Vector2(6.6, 3.3))
	for i in 45:
		await wait(1.0)
		if all.all(func(e: Enemy) -> bool: return _gap(e) < 2.6):
			break
	for e in all:
		check(_gap(e) < 2.6, "%s trafia do pokoju z kominkiem (%.1f m, %s)" % [e.kind, _gap(e), e.state_name()])


func _in(p: Vector2) -> Vector3:
	var at := World.in_room("willa", p)
	return Vector3(at.x, 0, at.y)
