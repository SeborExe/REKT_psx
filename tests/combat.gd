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
var _off_target: Array[float] = []  # o ile stopni w poziomie lufa mija cel przy każdym strzale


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
	Game.weapon = "revolver"
	world = World.new()
	add_child(world)
	world.build()
	var at := World.px(PLACE)
	world.add_player(Vector3(at.x, 0, at.y), 0.0)
	world.player.fired.disconnect(world._on_fired)
	world.player.fired.connect(func(_o: Vector3, _d: Vector3, target: Enemy) -> void:
		stats["strzały"] += 1
		stats["trafione"] += int(target != null)
		if target and target.position.distance_to(world.player.position) > 1.0:  # bliżej dłonie mijają już cel
			_off_target.append(_barrel_error(target)))
	world.player.fired.connect(world._on_fired)  # po pomiarze, bo trafiony zombie od razu się przesuwa
	await get_tree().create_timer(0.5).timeout
	for i in rounds:
		await _round(i)
	print("rund: ", rounds, "  ", stats)
	_off_target.sort()
	var typical := _off_target[_off_target.size() / 2]
	print("lufa mija cel: zwykle o %.1f st., najwyżej o %.1f st." % [typical, _off_target[-1]])
	var ok: bool = typical < 4.0 and _off_target[-1] < 15.0 and stats["trafione"] >= stats["strzały"] * 0.85 and stats["powroty"] > rounds * 0.25 and stats["skoki"] > rounds * 0.15 \
		and stats["kończyny"] > rounds * 0.1 and stats["kończyny"] < rounds * 0.95  # zależnie od losu wychodzi od 16 do 25 na 30 rund
	print("OK, walka" if ok else "BŁĄD: walka poza założeniami")
	get_tree().quit(0 if ok else 1)


## Prawdziwy kierunek lufy, odczytany z dłoni w bieżącej klatce animacji. W pozie spoczynkowej lufa patrzy w dół.
func _barrel_error(target: Enemy) -> float:
	var s := world.player.skeleton
	var hand := world.player.bone_index("hand.R")
	var now := s.global_transform * s.get_bone_global_pose(hand)
	var rest := s.global_transform * s.get_bone_global_rest(hand)
	var barrel := now.basis.orthonormalized() * rest.basis.orthonormalized().inverse() * Vector3.DOWN
	var to := target.aim_point() - now.origin
	return rad_to_deg(absf(Vector2(barrel.x, barrel.z).angle_to(Vector2(to.x, to.z))))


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
	var z := world.add_enemy("zombie", str(i), Vector2(from.x, from.z), randf_range(-180, 180), "wander", i) as Zombie
	var last := z.state
	var falls := 0
	var t := 0.0
	var hit_once := false
	Input.action_press("aim")
	while t < 90.0:
		Game.loaded["revolver"] = 6
		if Game.hp < 60:
			stats["obrażenia"] += 100 - Game.hp
			Game.hp = 100
		await get_tree().physics_frame
		t += 1.0 / 30.0
		if z.state != last:
			match z.state:
				Zombie.State.FALL, Zombie.State.DEAD: stats["upadki" if z._falls > falls or z.dead() else "podcięcia"] += 1
				Zombie.State.CRAWL: stats["czołganie"] += 1
				Zombie.State.RISING: stats["powroty"] += 1
				Zombie.State.LEAP: stats["skoki"] += 1
				Zombie.State.BITE: stats["chwyty"] += 1
			last = z.state
			falls = z._falls
			_snap(z.state_name())
		if z.dead():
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
		print("runda %d: zombie wciąż żyje, stan %s, odległość %.1f" % [i, z.state_name(), z.global_position.distance_to(pl.position)])
	await get_tree().create_timer(0.3).timeout
	world.enemies.erase(z)
	z.queue_free()


func _snap(label: String) -> void:
	_snapped[label] = _snapped.get(label, 0) + 1
	if shots == "" or _snapped[label] > 2:
		return
	for k in 3:
		await get_tree().create_timer(0.18).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s_%d_%d.png" % [shots, label, _snapped[label], k])
