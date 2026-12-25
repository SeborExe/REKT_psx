extends Node
## Próba walki: bot stoi na placu, a kolejne zombie idą na niego z różnych stron.
## Mierzy, ile strzałów trafia, jak często zombie wstają i rzucają się oraz ile zdrowia kosztuje jedno spotkanie.
##   godot --headless --path . --fixed-fps 30 res://tests/combat.tscn -- --rounds=30
##   z --shots=KATALOG robi zrzuty kolejnych stanów zombie (bez --headless)

const PLACE := Vector2(692, 661)

var world: World
var rounds := 30
var shots := ""
var stats := {"strzały": 0, "trafione": 0, "upadki": 0, "podcięcia": 0, "kończyny": 0, "czołganie": 0, "powroty": 0, "skoki": 0, "chwyty": 0, "obrażenia": 0}
var _snapped := {}


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--rounds="):
			rounds = int(a.trim_prefix("--rounds="))
		if a.begins_with("--shots="):
			shots = a.trim_prefix("--shots=")
			DirAccess.make_dir_recursive_absolute(shots)
	seed(11)
	Game.reset()
	Game.give("revolver")
	world = World.new()
	add_child(world)
	world.build()
	var at := World.px(PLACE)
	world.add_player(Vector3(at.x, 0, at.y), 0.0)
	world.player.fired.connect(func(_o: Vector3, _d: Vector3, target: Zombie) -> void:
		stats["strzały"] += 1
		stats["trafione"] += int(target != null))
	await get_tree().create_timer(0.5).timeout
	for i in rounds:
		await _round(i)
	print("rund: ", rounds, "  ", stats)
	var ok: bool = stats["trafione"] >= stats["strzały"] * 0.85 and stats["powroty"] > rounds * 0.25 and stats["skoki"] > rounds * 0.15 \
		and stats["kończyny"] > rounds * 0.1 and stats["kończyny"] < rounds * 0.8
	print("OK, walka" if ok else "BŁĄD: walka poza założeniami")
	get_tree().quit(0 if ok else 1)


func _round(i: int) -> void:
	var pl := world.player
	var at := World.px(PLACE)
	pl.position = Vector3(at.x, 0, at.y)
	pl.state = Player.State.FREE
	pl.yaw = randf() * TAU
	Game.hp = 100
	var from := Vector3.INF
	while from == Vector3.INF or world.free_spot(from).distance_to(from) > 0.12 or not world.sees(from + Vector3.UP, pl.position + Vector3.UP):
		from = pl.position + Vector3(4.6, 0, 0).rotated(Vector3.UP, randf() * TAU)
	var z := world.add_zombie(str(i), Vector2(from.x, from.z), randf_range(-180, 180), false)
	var last := z.state
	var falls := 0
	var t := 0.0
	var hit_once := false
	Input.action_press("aim")
	while t < 90.0:
		Game.loaded = 6
		if Game.hp < 60:
			stats["obrażenia"] += 100 - Game.hp
			Game.hp = 100
		await get_tree().physics_frame
		t += 1.0 / 30.0
		if z.state != last:
			match z.state:
				Zombie.State.FALL, Zombie.State.DEAD: stats["upadki" if z._falls > falls or z.state == Zombie.State.DEAD else "podcięcia"] += 1
				Zombie.State.CRAWL: stats["czołganie"] += 1
				Zombie.State.RISING: stats["powroty"] += 1
				Zombie.State.LEAP: stats["skoki"] += 1
				Zombie.State.BITE: stats["chwyty"] += 1
			last = z.state
			falls = z._falls
			_snap(Zombie.State.keys()[z.state])
		if z.state == Zombie.State.DEAD:
			break
		var tick := int(t * 30.0) % 12
		if pl.state == Player.State.GRABBED:
			Input.action_press("back") if tick % 4 < 2 else Input.action_release("back")
		else:
			Input.action_release("back")
			# co druga runda to gracz, który pozwala zombie podejść, a co trzecia taki, który strzela dopiero po ataku
			if i % 3 == 2 and not hit_once and Game.hp == 100 and t < 30.0:
				continue
			hit_once = true
			if tick == 0 and not z.lying() and z.global_position.distance_to(pl.position) < (Player.AUTO_RANGE if i % 2 == 0 and shots == "" else 3.2) and randf() < 0.6:
				Input.action_press("action")
				_snap("STRZAL")
			elif tick == 3:
				Input.action_release("action")
	stats["obrażenia"] += 100 - Game.hp
	stats["kończyny"] += z._lost.size()
	Input.action_release("aim")
	if t >= 90.0:
		print("runda %d: zombie wciąż żyje, stan %s, odległość %.1f" % [i, Zombie.State.keys()[z.state], z.global_position.distance_to(pl.position)])
	await get_tree().create_timer(0.3).timeout
	world.zombies.erase(z)
	z.queue_free()


func _snap(label: String) -> void:
	_snapped[label] = _snapped.get(label, 0) + 1
	if shots == "" or _snapped[label] > 2:
		return
	for k in 3:
		await get_tree().create_timer(0.18).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s_%d_%d.png" % [shots, label, _snapped[label], k])
