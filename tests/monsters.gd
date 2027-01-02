extends Node
## Próba ścierwa, wieprza, rzeźnika, pająka i Niemego: ile znoszą, jak biją i czy da się ich ominąć.
##   godot --headless --path . --fixed-fps 30 res://tests/monsters.tscn
##   nazwy potworów po -- ograniczają próbę do nich, a --tylko pomija próby osobnych sztuczek
##   z --shots=KATALOG robi zrzuty (bez --headless)

const PLACE := Vector2(692, 661)

var world: World
var shots := ""
var failed := 0
var _n := 0
var _hurts := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			shots = a.trim_prefix("--shots=")
			DirAccess.make_dir_recursive_absolute(shots)
	seed(7)
	Game.reset()
	for item: String in ["shotgun", "revolver", "pipe"]:
		Game.give(item)
	Game.give("shells", 200)
	Game.give("ammo", 900)
	world = World.new()
	add_child(world)
	world.build()
	var at := World.px(PLACE)
	world.add_player(Vector3(at.x, 0, at.y), 0.0)
	await wait(0.4)
	var only := Array(OS.get_cmdline_user_args()).filter(func(a: String) -> bool: return not a.begins_with("--"))
	for kind: String in only if only else ["meat", "pig", "butcher", "spider", "mute"]:
		await _toughness(kind)
		await _duel(kind)
		await _passive(kind)
	if "--tylko" in OS.get_cmdline_user_args():
		get_tree().quit()
		return
	await _climbing()
	await _around()
	await _chops()
	await _dodge()
	await _wall()
	await _stains()
	print("OK, potwory" if failed == 0 else "BŁĄD: potwory, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func check(ok: bool, what: String) -> void:
	print("ok  " if ok else "ŹLE ", what)
	failed += int(not ok)


func snap(what: String) -> void:
	if shots == "":
		return
	await RenderingServer.frame_post_draw
	_n += 1
	get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [shots, _n, what])


func _clean(weapon: String, yaw := PI) -> void:
	for e in world.enemies:
		e.queue_free()
	world.enemies.clear()
	for a: String in ["aim", "action", "forward", "run", "left", "right"]:
		Input.action_release(a)
	Game.hp = 100
	Game.poison = 0.0  # jad z poprzedniej próby zabierałby zdrowie w tej
	Game.weapon = weapon
	Game.loaded = {"revolver": 6, "shotgun": 2}
	var at := World.px(PLACE)
	world.player.position = Vector3(at.x, 0, at.y)
	world.player.yaw = yaw
	world.player.state = Player.State.FREE
	world.player.grace = 0.0
	await wait(0.2)


func _add(kind: String, ahead: float, mode := "wander") -> Enemy:
	var p := world.player
	var at := p.position + p.facing() * ahead
	return world.add_enemy(kind, "proba", Vector2(at.x, at.z), rad_to_deg(p.yaw) + 180.0, mode)


## Ile ciosów każdą bronią trzeba, żeby zabić.
func _toughness(kind: String) -> void:
	var means := {}
	for how: String in ["shot", "cut", "club", "heavy", "chop", "hew", "blast", "slug"]:
		var total := 0
		var tries := 30 if how in ["club", "chop"] else 10  # te dwie porównuje się ze sobą, więc przypadek nie może ich zamienić miejscami
		for i in tries:
			await _clean("revolver")
			var e := _add(kind, 5.0)
			var n := 0
			while not e.dead() and n < 60:
				var d := (e.position - world.player.position).normalized()
				if e.lying() and how not in ["blast", "slug"]:
					e.stab(d, how in ["club", "heavy", "chop", "hew"])
				elif how == "club" or how == "heavy":
					e.club(d, how == "heavy")
				elif how == "chop" or how == "hew":
					e.chop(d, how == "hew")
				elif how == "blast":
					e.blast(8.0, d, 0.9)
				elif how == "slug":
					e.blast(World.RIFLE, d, 0.42)
				else:
					e.call(how, 1, d) if how == "shot" else e.call(how, d)
				n += 1
				await wait(0.1)
			total += n
		means[how] = total / float(tries)
	print(kind, " ciosów do śmierci: ", means)
	var want: Array = {"meat": [2.0, 4.0], "pig": [11.0, 15.0], "butcher": [16.0, 21.0], "spider": [4.0, 8.0], "mute": [15.0, 20.0]}[kind]
	check(means["shot"] >= want[0] and means["shot"] <= want[1], "%s ginie po %.1f strzałach z rewolweru" % [kind, means["shot"]])
	check(means["slug"] <= {"meat": 1.0, "pig": 3.2, "butcher": 4.0, "spider": 2.0, "mute": 4.0}[kind], "%s: %.1f strzałów ze strzelby myśliwskiej" % [kind, means["slug"]])
	check(means["chop"] < means["club"] or kind == "meat", "%s: siekiera bije mocniej niż rura" % kind)
	check(means["blast"] <= {"meat": 1.0, "pig": 2.3, "butcher": 3.2, "spider": 1.5, "mute": 3.2}[kind], "%s: %.1f strzałów z dwururki" % [kind, means["blast"]])


## Gracz stoi i strzela, jak najszybciej się da.
func _duel(kind: String) -> void:
	var won := 0
	var hp := 0
	var used := 0
	var time := 0.0
	for i in 16:
		await _clean("revolver")
		var e := _add(kind, 7.0)
		var before := Game.rounds() + int(Game.counts["ammo"])
		Input.action_press("aim")
		while not e.dead() and Game.hp > 0 and time < 1800.0:
			Input.action_press("action")
			await get_tree().physics_frame
			await get_tree().physics_frame
			Input.action_release("action")
			await wait(0.2)
			time += 0.27
			if i == 0 and _n < 40 and randf() < 0.25:
				await snap("walka_%s_%s" % [kind, e.state_name()])
		won += int(e.dead())
		hp += Game.hp
		used += before - Game.rounds() - int(Game.counts.get("ammo", 0))
		if Game.hp == 0:
			world.player.state = Player.State.FREE
	print("%s, pojedynek z rewolwerem: wygrane %d/16, średnio HP %.0f, naboje %.1f, %.1f s" % [kind, won, hp / 16.0, used / 16.0, time / 16.0])
	if kind == "meat":
		check(won == 16, "jedno ścierwo da się zestrzelić, stojąc w miejscu")
	else:  # z wieprzem trzeba się ruszać albo mieć mocniejszą broń
		check(hp / 16.0 < 70.0, "%s: kto stoi w miejscu, ten przegrywa" % kind)


## Gracz nic nie robi: przeciwnik musi do niego dojść i go zranić, ale nie zabić w mgnieniu oka.
func _passive(kind: String) -> void:
	await _clean("knife")
	var e := _add(kind, 7.0)
	if kind == "mute":  # sam z siebie nikogo nie ruszy, od tego jest osobna próba
		e.provoke()
	var t := 0.0
	var first := -1.0
	var seen := {}
	while Game.hp > 25 and t < 60.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if not seen.has(e.state_name()):
			seen[e.state_name()] = snappedf(t, 0.1)
			await snap("%s_%s" % [kind, e.state_name()])
		if first < 0.0 and Game.hp < 100:
			first = t
	print("%s, bez obrony: pierwszy cios po %.1f s, prawie śmierć po %.1f s, stany %s" % [kind, first, t, seen])
	check(first > 1.0 and first < 14.0 and t > 5.0 and t < 59.0, "%s rani tego, kto stoi" % kind)


## Pająk w domu przy placu: chodzi po ścianach, pluje, zeskakuje, wraca na ścianę, a trafiony spada na grzbiet. Krew ma zieloną.
func _climbing() -> void:
	await _clean("revolver")
	var home := World.in_room("dom", Vector2(1.6, 1.7))
	var states := {}
	var up := 0.0
	var acid := 0
	var last: Node = null
	var outside := 0
	var lost := 0
	for i in 4:
		for e in world.enemies:
			e.queue_free()
		world.enemies.clear()
		world.move_player(home, -PI / 2.0)
		var wall := World.in_room("dom", Vector2(-1.5, 2.86) if i % 2 == 0 else Vector2(-3.78, 0.9))  # tylko tę drugą ścianę widać z kamery, a spoza kadru pająk nie pluje
		var s := world.add_enemy("spider", "proba", wall, 0.0, "wall") as Spider
		check(s.perched() and s._spot.y > 1.0 and Vector2(s.global_position.x, s.global_position.z).distance_to(wall) < 0.6, "pająk czeka na ścianie")
		s.provoke()
		for k in 60 * 20:
			await get_tree().physics_frame
			Game.hp = 100
			states[s.state_name()] = true
			up += 1.0 / 60.0 if s.perched() else 0.0
			lost += int(s.perched() and s.state_name() == "CHASE")
			var p := s.global_position - World.vec(World.data()["rooms"]["dom"]["offset"])
			outside += int(absf(p.x) > 3.8 or absf(p.z) > 2.9 or s._spot.y < -0.01 or s._spot.y > 2.8)
			for a in world.get_children():
				if a is Acid and a != last:
					last = a
					acid += 1
	print("pająk przez 80 s: na ścianie %.0f s, plunięcia %d, stany %s" % [up, acid, states.keys()])
	check(up > 15.0 and up < 75.0, "pająk chodzi po ścianach i po podłodze")
	check(acid >= 1, "pająk pluje")
	check(["LEAP", "CLIMB", "BITE"].all(func(n: String) -> bool: return states.has(n)), "zeskakuje, wchodzi z powrotem i gryzie")
	check(lost == 0, "na ścianie nie goni jak po podłodze (%d)" % lost)
	check(outside == 0, "nie wychodzi poza pokój (%d)" % outside)
	for e in world.enemies:
		e.queue_free()
	world.enemies.clear()
	var s := world.add_enemy("spider", "proba", World.in_room("dom", Vector2(-1.5, 2.86)), 0.0, "wall") as Spider
	s._life = 20.0
	s.blast(3.0, Vector3.FORWARD, 0.2)
	check(world.get_children().any(func(n: Node) -> bool: return n is CPUParticles3D and ((n.mesh as QuadMesh).material as StandardMaterial3D).albedo_color == Spider.ICHOR), "krew pająka jest zielona")
	check(s.state_name() == "FALL", "trafiony spada ze ściany")
	await wait(1.2)
	check(s.state_name() == "DOWN" and s._spot.y == 0.0 and world.fits(s.position), "i leży na grzbiecie (%s)" % s.state_name())
	await wait(3.2)
	check(not s.lying(), "ale po chwili się odwraca (%s)" % s.state_name())
	# kwas: kto stoi, dostaje, a kto odejdzie, tego mija
	for e in world.enemies:
		e.queue_free()
	world.enemies.clear()
	world.move_player(home, -PI / 2.0)
	await wait(0.2)
	for dodge: bool in [false, true]:
		Game.hp = 100
		Game.poison = 0.0  # jad z pierwszego trafienia zabierałby zdrowie także temu, kto odskoczył
		world.player.grace = 0.0
		world.player.state = Player.State.FREE
		var to := world.player.position + Vector3(0, 1.15, 0)
		var a := Acid.spit(world, to + Vector3(-2.6, 0.3, 0.2), to)
		if dodge:
			world.player.position.z += 1.0
		await wait(1.6)
		check((Game.hp < 100) != dodge, "kwas %s" % ("mija tego, kto odskoczy" if dodge else "parzy tego, kto stoi"))
		if is_instance_valid(a):
			await wait(4.0)
		check(not is_instance_valid(a), "kałuża kwasu znika")


## Ścierwo lata z każdej strony gracza, a nie tylko przed nim, i nie w kółko tym samym tempem.
func _around() -> void:
	await _clean("knife")
	var e := _add("meat", 4.0) as Meat
	e.provoke()
	var sides := [0, 0, 0, 0]
	var nears: Array[float] = []
	var turns := 0
	var last := 0.0
	var way := 0.0
	for i in 60 * 40:
		await get_tree().physics_frame
		Game.hp = 100
		var gap := e.position - world.player.position
		var a := atan2(gap.x, gap.z)
		sides[int(fposmod(a - world.player.yaw + PI / 4, TAU) / (PI / 2)) % 4] += 1
		nears.append(Vector2(gap.x, gap.z).length())
		var step := wrapf(a - last, -PI, PI)
		if absf(step) > 0.008 and signf(step) != way:
			way = signf(step)
			turns += 1
		last = a
	nears.sort()
	print("ścierwo przez 40 s: strony %s, odległość %.1f do %.1f m, zmiany kierunku %d" % [sides, nears[120], nears[-120], turns])
	check(sides.min() > 100, "ścierwo pokazuje się z każdej strony")
	check(turns > 12, "ścierwo co chwilę zmienia kierunek")


## Rzeźnik bije seriami i doskakuje z kilku kroków. Gracz w ostatniej chwili znika mu spod tasaka.
func _chops() -> void:
	await _clean("knife")
	var e := _add("butcher", 5.0) as Butcher
	e.provoke()
	var home := world.player.position
	var chain := 0
	var leaps := 0
	var before := 0.0
	for i in 60 * 40:
		await get_tree().physics_frame
		Game.hp = 100
		if before == 0.0 and e._strike > 0.0:
			chain = maxi(chain, e._chain)
		if e._strike > 0.0 and e._strike < 0.08:
			world.player.position = home - e.facing() * 1.1 if world.player.position.distance_to(home) < 0.5 else home
		before = e._strike
	check(chain >= 2, "rzeźnik bije seriami do %d ciosów" % (chain + 1))
	for i in 8:
		await _clean("knife")
		e = _add("butcher", 3.3) as Butcher
		e._roared = true
		e._rest = 5.0
		e._leap = 0.0
		e.state = Pig.State.CHASE
		for k in 60:
			await get_tree().physics_frame
			if e._strike > 0.0:
				leaps += int(e._dash == Butcher.POUNCE_SPEED)
				break
	check(leaps >= 6, "rzeźnik doskakuje z trzech metrów: %d z 8" % leaps)


## Szarża: kto w porę odbiegnie w bok, tego mija.
func _dodge() -> void:
	var missed := 0
	var charges := 0
	for i in 10:
		await _clean("knife")
		var e := _add("pig", 6.0) as Pig
		e._roared = true
		e.state = Pig.State.CHASE
		e._rest = 0.0
		var t := 0.0
		while e.state != Pig.State.CHARGE and t < 4.0:
			await get_tree().physics_frame
			t += 1.0 / 60.0
		if e.state != Pig.State.CHARGE:
			continue
		charges += 1
		var hp := Game.hp
		world.player.yaw = e.yaw + PI / 2.0 * (1 if i % 2 else -1)
		Input.action_press("forward")
		Input.action_press("run")
		while e.state == Pig.State.CHARGE:
			await get_tree().physics_frame
		missed += int(Game.hp == hp)
		Input.action_release("forward")
		Input.action_release("run")
	check(charges >= 8 and missed >= charges - 2, "bieg w bok omija szarżę: %d z %d" % [missed, charges])


## Szarża w mur ogłusza.
func _wall() -> void:
	await _clean("knife")
	world.unseen = true
	var walls := world.get_world_3d().direct_space_state
	var from := world.player.position + Vector3.UP
	var best := {}
	var yaw := 0.0
	for i in 32:
		var d := Vector3(sin(i * TAU / 32), 0, cos(i * TAU / 32))
		var w := walls.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + d * 14.0, 1))
		if w and w["normal"].dot(-d) > 0.9:
			best = w
			yaw = i * TAU / 32
			break
	if best.is_empty():
		check(false, "brak muru do próby")
		return
	var d := Vector3(sin(yaw), 0, cos(yaw))
	var at: Vector3 = best["position"] - d * 3.0
	var e := world.add_enemy("pig", "proba", Vector2(at.x, at.z), rad_to_deg(yaw)) as Pig
	e._hit = true
	e.state = Pig.State.CHARGE
	e._timer = 1.5
	e.play("charge")
	world.player.position = at + d * 2.0
	e._hit = false
	world.player.state = Player.State.SCRIPTED
	world.player.collision_layer = 0
	var t := 0.0
	while e.state == Pig.State.CHARGE and t < 2.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	check(e.state == Pig.State.STUN, "szarża w mur ogłusza (%s)" % e.state_name())
	await wait(0.4)
	await snap("ogluszony")
	world.player.collision_layer = 4
	world.player.state = Player.State.FREE
	world.unseen = false


## Krew zostaje na otoczeniu: za trafionym, na zielono po pająku, a budynek ją zatrzymuje.
func _stains() -> void:
	await _clean("shotgun")
	world.stains.clear()
	var forward := world.player.facing()
	var z := _add("zombie", 1.6)
	await wait(0.1)
	z.blast(8.0, forward, 0.8)
	await wait(0.2)
	var made := world.stains.all.duplicate()
	check(made.size() > 0 and made.any(func(s: Dictionary) -> bool: return s["way"].dot(forward) > 0.6 and not s["green"]), "strzał w zombie zostawia czerwony ślad za nim (%d)" % made.size())
	check(world.stains.shown.size() == made.size(), "ślady widać z tej kamery")
	await wait(4.0)
	check(world.stains.all.size() >= made.size(), "ślady nie znikają")
	await _clean("shotgun")
	world.stains.clear()
	var s := _add("spider", 1.6)
	await wait(0.1)
	s.shot(1, forward)
	check(world.stains.all.size() == 1 and world.stains.all[0]["green"], "krew pająka jest zielona")
	# lotem prosto w ratusz: ślad kończy się na ścianie
	var hall := world.player.position + Vector3.UP
	var q := PhysicsRayQueryParameters3D.new()
	q.collision_mask = 2
	for i in 32:
		var way := Vector3.FORWARD.rotated(Vector3.UP, TAU * i / 32.0)
		q.from = hall
		q.to = hall + way * 40.0
		var hit := world.get_world_3d().direct_space_state.intersect_ray(q)
		if hit:
			world.stain(hit["position"] - way, 18, way)
			var last: Dictionary = world.stains.all[-1]
			check(last["reach"] < 2.0, "budynek zatrzymuje krew (%.1f m)" % last["reach"])
			break
	for i in Stains.KEPT + 40:
		world.stain(hall, 18, forward)
	check(world.stains.all.size() == Stains.KEPT and world.stains.shown.size() == Stains.SHOWN, "najstarsze ślady ustępują miejsca nowym")
	world.stains.clear()
