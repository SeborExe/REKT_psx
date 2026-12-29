extends "res://tests/molotov.gd"
## Próba bicia tych, którzy leżą: trafiony na ziemi albo w połowie wstawania ma na niej zostać, a nie znaleźć się nagle na nogach.
##   godot --headless --path . --fixed-fps 30 res://tests/lying.tscn [-- zombie pig butcher wstaje]

const BLOWS := {
	"rura z góry": "smash", "zamach rurą": "club", "siekiera": "chop", "nóż": "cut", "strzał": "shot", "śrut": "blast", "śmierć": "perish",
}
const JUMP := 0.25  # o tyle metrów głowa może się unieść w jednej klatce, reszta to już przeskok

var _worst := {}


func _join() -> void:
	var only := Array(OS.get_cmdline_user_args())  # nazwy przeciwników i „wstaje”, żeby puścić części osobno
	for kind: String in ["zombie", "pig", "butcher"]:
		if only and kind not in only:
			continue
		_worst = {}
		var stood := 0
		for blow: String in BLOWS:
			for clip: String in ["rise_back", "rise_front"]:
				for part: float in [0.05, 0.25, 0.45, 0.65]:
					for luck in 3:
						stood += await _case(kind, blow, clip, part)
			for part: float in [0.0, 0.3]:
				stood += await _case(kind, blow, "rise" if part > 0.0 else "feed", part)
		print("     %s, największy przeskok w klatce: %s" % [kind, _worst])
		check(_worst.values().all(func(w: float) -> bool: return w < JUMP), "%s po ciosie nie przeskakuje do innej pozy" % kind)
		check(stood == 0, "%s trafiony z góry przy ziemi zostaje na ziemi (wyjątków: %d)" % [kind, stood])
	if only.is_empty() or "wstaje" in only:
		await _down()
		await _rises()


## Powalony wieprz, w którego rura uderza bez przerwy, ma mimo to wstać i zaatakować.
func _rises() -> void:
	for kind: String in ["pig", "butcher"]:
		var slowest := 0.0
		for i in 6:
			var z := _spawn(kind) as Pig
			z._fall(z.facing() * (1.0 if i % 2 else -1.0))
			var t := 0.0
			var next := 0.0
			while z.state not in [Pig.State.CLAW, Pig.State.CHARGE, Pig.State.SNORT] and t < 12.0:
				await get_tree().physics_frame
				t += get_physics_process_delta_time()
				if z.state == Pig.State.DOWN or z.state == Pig.State.RISING or z._grit > 0.0:
					next -= get_physics_process_delta_time()
					if next <= 0.0:
						next = 0.6
						z._life = 9.0
						if z.lying():
							z.stab(Vector3.BACK, true)
						else:
							z.club(-z.facing(), i % 3 == 0)
			slowest = maxf(slowest, t)
			_drop(z)
		print("     %s bity rurą bez przerwy atakuje najpóźniej po %.1f s od upadku" % [kind, slowest])
		check(slowest < 7.0, "%s bity rurą wstaje i atakuje" % kind)


## Leżący dostaje rurą przez grę, tak jak bije gracz: ma leżeć jeszcze co najmniej pół sekundy.
func _down() -> void:
	for kind: String in ["zombie", "pig", "butcher"]:
		var up := 0
		for i in 8:
			var z := _spawn(kind)
			Game.flags["riser"] = false  # ten na pewno jeszcze wstanie
			z._fall(Vector3.FORWARD.rotated(Vector3.UP, i))
			while not (z.dead() or z.state_name() == "DOWN"):
				await get_tree().physics_frame
			if z.dead():
				_drop(z)
				continue
			z._timer = 0.0
			z._life = maxf(z._life, 5.0)
			z.stab(Vector3.BACK, true)
			for f in 12:
				await get_tree().physics_frame
				up += int(z.bone_position("head").y > 0.8)
			_drop(z)
		check(up == 0, "%s uderzony na ziemi nie wstaje od razu" % kind)


func _spawn(kind: String) -> Enemy:
	var at := World.px(PLACE)
	var z := world.add_enemy(kind, "proba", at, 0.0, "still", 0)
	z.wakes = 0.0
	z._life = 9.0
	return z


func _drop(z: Enemy) -> void:
	world.enemies.erase(z)
	z.queue_free()


## Zwraca 1, jeśli po ciosie rurą z góry przeciwnik mimo wszystko wstał.
func _case(kind: String, blow: String, clip: String, part: float) -> int:
	world.unseen = false
	var z := _spawn(kind)
	if clip.begins_with("rise_"):
		z._go_down(clip == "rise_back", true) if z is Zombie else z._fall(-z.facing() if clip == "rise_back" else z.facing())
		z.play("death" if clip == "rise_back" and z is Zombie else ("fall_front" if clip == "rise_front" else "fall_back"), 1.0, 0.0, true)
		z.anim.seek(1.5, true)
		z._get_up()
	else:
		z.begin("feed")
		z.wakes = 0.0
		if clip == "rise":
			z.rise()
	while part > 0.0 and z.anim.current_animation == clip and z.anim.current_animation_position < part * z.anim.current_animation_length:
		await get_tree().physics_frame
	await get_tree().physics_frame
	var before := z.bone_position("head")
	var way := z.facing().rotated(Vector3.UP, randf_range(-PI, PI))
	match BLOWS[blow]:
		"smash":
			z.club(way, true)
		"club":
			z.club(way, false)
		"chop":
			z.chop(way, true)
		"cut":
			z.cut(way)
		"shot":
			z.shot(1, way)
		"blast":
			z.blast(4.0, way, 0.9)
		"perish":
			z.perish()
	z._jolts.clear()  # samo szarpnięcie od ciosu to nie zmiana pozy
	z._push = Vector3.ZERO
	var high := 0.0
	for f in 20:
		await get_tree().physics_frame
		var now := z.bone_position("head")
		var jump := maxf(now.y - before.y, Vector2(now.x - before.x, now.z - before.z).length() - 0.1)
		if jump > _worst.get(blow, 0.0):
			_worst[blow] = snappedf(jump, 0.001)
			if jump > JUMP:
				print("     przeskok %s %s %s %.2f: %.2f w klatce %d, %s, %s" % [kind, blow, clip, part, jump, f, z.state_name(), z.anim.assigned_animation])
		before = now
		high = maxf(high, now.y)
	var stood := int(blow == "rura z góry" and clip.begins_with("rise_") and not z.lying() and kind == "zombie")
	_drop(z)
	return stood


func _direct() -> void:
	pass


func _roast() -> void:
	pass


func _ground() -> void:
	pass


func _miss() -> void:
	pass


func _others() -> void:
	pass


func _hurt() -> void:
	pass
