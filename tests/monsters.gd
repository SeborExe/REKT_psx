extends Node
## Próba ścierwa i wieprza: ile znoszą, jak biją i czy da się ich ominąć.
##   godot --headless --path . --fixed-fps 30 res://tests/monsters.tscn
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
	for kind: String in ["meat", "pig"]:
		await _toughness(kind)
		await _duel(kind)
		await _passive(kind)
	await _dodge()
	await _wall()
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
	for how: String in ["shot", "cut", "club", "heavy", "blast"]:
		var total := 0
		for i in 10:
			await _clean("revolver")
			var e := _add(kind, 5.0)
			var n := 0
			while not e.dead() and n < 60:
				var d := (e.position - world.player.position).normalized()
				if e.lying() and how != "blast":
					e.stab(d, how in ["club", "heavy"])
				elif how == "club" or how == "heavy":
					e.club(d, how == "heavy")
				elif how == "blast":
					e.blast(8.0, d, 0.9)
				else:
					e.call(how, 1, d) if how == "shot" else e.call(how, d)
				n += 1
				await wait(0.1)
			total += n
		means[how] = total / 10.0
	print(kind, " ciosów do śmierci: ", means)
	var want: Array = [2.0, 4.0] if kind == "meat" else [11.0, 15.0]
	check(means["shot"] >= want[0] and means["shot"] <= want[1], "%s ginie po %.1f strzałach z rewolweru" % [kind, means["shot"]])
	check(means["blast"] <= (1.0 if kind == "meat" else 2.3), "%s: %.1f strzałów z dwururki" % [kind, means["blast"]])


## Gracz stoi i strzela, jak najszybciej się da.
func _duel(kind: String) -> void:
	var won := 0
	var hp := 0
	var used := 0
	var time := 0.0
	for i in 8:
		await _clean("revolver")
		var e := _add(kind, 7.0)
		var before := Game.rounds() + int(Game.counts["ammo"])
		Input.action_press("aim")
		while not e.dead() and Game.hp > 0 and time < 900.0:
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
	print("%s, pojedynek z rewolwerem: wygrane %d/8, średnio HP %.0f, naboje %.1f, %.1f s" % [kind, won, hp / 8.0, used / 8.0, time / 8.0])
	if kind == "meat":
		check(won == 8, "jedno ścierwo da się zestrzelić, stojąc w miejscu")
	else:  # z wieprzem trzeba się ruszać albo mieć dwururkę
		check(won > 0 and hp / 8.0 < 70.0, "stanie w miejscu przed wieprzem to loteria")


## Gracz nic nie robi: przeciwnik musi do niego dojść i go zranić, ale nie zabić w mgnieniu oka.
func _passive(kind: String) -> void:
	await _clean("knife")
	var e := _add(kind, 7.0)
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
