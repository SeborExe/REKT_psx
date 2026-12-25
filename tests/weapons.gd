extends Node
## Próba noża, rury, siekiery, dwururki i strzelby myśliwskiej: ustawia zombie w znanych miejscach i sprawdza, co robi z nimi jeden cios albo strzał.
##   godot --headless --path . --fixed-fps 30 res://tests/weapons.tscn
##   z --shots=KATALOG robi zrzuty kolejnych klatek (bez --headless)

const PLACE := Vector2(692, 661)
const TRIES := 12
const YAW := PI  # w stronę placu, żeby odrzut było widać z boku

var world: World
var shots := ""
var failed := 0
var _n := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			shots = a.trim_prefix("--shots=")
			DirAccess.make_dir_recursive_absolute(shots)
	seed(5)
	Game.reset()
	Game.give("shotgun")
	Game.give("shells", 200)
	Game.give("pipe")
	Game.give("axe")
	Game.give("rifle")
	Game.give("slugs", 200)
	world = World.new()
	add_child(world)
	world.build()
	var at := World.px(PLACE)
	world.add_player(Vector3(at.x, 0, at.y), 0.0)
	await wait(0.4)
	await _shotgun()
	await _knife()
	await _pipe()
	await _axe()
	await _held()
	await _rifle()
	await _breath()
	print("OK, broń" if failed == 0 else "BŁĄD: broń, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func check(ok: bool, what: String) -> void:
	print("ok  " if ok else "ŹLE ", what)
	failed += int(not ok)


## Ustawia zombie w podanych odległościach (do przodu, w lewo) i zwraca je po chwili, już przy podniesionej broni.
func _face(weapon: String, places: Array) -> Array[Zombie]:
	for z in world.enemies.duplicate():
		world.enemies.erase(z)
		z.queue_free()
	Input.action_release("aim")
	Input.action_release("action")
	Game.hp = 100
	Game.weapon = weapon
	Game.loaded["shotgun"] = 2
	Game.loaded["rifle"] = 3
	var pl := world.player
	var at := World.px(PLACE)
	pl.position = Vector3(at.x, 0, at.y)
	pl.yaw = YAW
	pl._tired = 0.0
	await wait(0.2)
	var out: Array[Zombie] = []
	for p: Vector2 in places:
		var side := Vector3(p.y, 0, p.x).rotated(Vector3.UP, YAW)
		var z := world.add_enemy("zombie", "proba", at + Vector2(side.x, side.z), rad_to_deg(YAW) + 180.0, "still", out.size()) as Zombie
		z.wakes = 0.0
		z._life = 7.0
		z._nerve = 3.0
		out.append(z)
	Input.action_press("aim")
	await wait(0.6)
	return out


func _tap() -> void:
	Input.action_press("action")
	await get_tree().physics_frame
	await get_tree().physics_frame
	Input.action_release("action")


func _shotgun() -> void:
	var single := 0.0
	var fell := 0
	var dead := 0
	for i in TRIES:
		var z := (await _face("shotgun", [Vector2(1.7, 0)]))[0]
		var from := z.position
		if i == 0:
			_film("sam", 12)
		await _tap()
		await wait(1.0)
		single += z.position.distance_to(from) / TRIES
		fell += int(z.lying())
		dead += int(z.dead())
		if i == 0:
			check(Game.rounds("shotgun") == 0, "jeden strzał zużywa oba naboje")
			await wait(0.4)
			_film("ladowanie", 13)
			await _tap()  # pusta broń, więc zaczyna ładować
			await wait(0.2)
			check(world.player.state == Player.State.RELOAD and Game.rounds("shotgun") == 0, "po strzale trzeba załadować")
			await wait(2.2)
			check(Game.rounds("shotgun") == 2 and Game.counts["shells"] == 198, "przeładowanie bierze dwa naboje z kieszeni")
	print("z bliska: odrzut średnio %.2f m, na ziemi %d z %d, martwe %d" % [single, fell, TRIES, dead])
	check(single > 1.2 and fell == TRIES, "z bliska zombie odlatuje i pada")
	var pair := 0.0
	var both := 0
	var killed := 0
	for i in TRIES:
		var two := await _face("shotgun", [Vector2(1.8, 0.4), Vector2(1.8, -0.4)])
		var from := [two[0].position, two[1].position]
		if i == 0:
			_film("dwa", 12)
		await _tap()
		await wait(1.0)
		pair += (two[0].position.distance_to(from[0]) + two[1].position.distance_to(from[1])) / 2.0 / TRIES
		both += int(two[0].lying() and two[1].lying())
		killed += int(two[0].dead()) + int(two[1].dead())
	print("dwa obok siebie: trafione oba %d z %d, odrzut średnio %.2f m, martwe %d" % [both, TRIES, pair, killed])
	check(both == TRIES and pair < single * 0.8 and pair > 0.4, "ładunek dzieli się na dwóch, a odrzut maleje")
	var far := 0.0
	for i in TRIES:
		var z := (await _face("shotgun", [Vector2(6.0, 0)]))[0]
		var from := z.position
		await _tap()
		await wait(0.8)
		far += z.position.distance_to(from) / TRIES
	print("z sześciu metrów: odrzut średnio %.2f m" % far)
	check(far < 0.7, "z daleka tylko się zatacza")


func _knife() -> void:
	var cuts := 0
	for i in TRIES:
		var z := (await _face("knife", [Vector2(1.2, 0)]))[0]
		if i == 0:
			_film("ciecie", 9)
		var n := 0
		while z.upright() and n < 30:
			await _tap()
			await wait(0.75)
			n += 1
			Game.hp = 100
			world.player.grace = 5.0
		cuts += n
	print("nóż: powalenie zajmuje średnio %.1f cięć" % (float(cuts) / TRIES))
	check(cuts > 4 * TRIES and cuts < 12 * TRIES, "nóż jest słaby na stojącego")
	var stabs := 0
	for i in TRIES:
		var z := (await _face("knife", [Vector2(1.5, 0)]))[0]
		z._fall(world.player.facing(), true)
		z._timer = 1.2
		z._patience = 60.0
		await wait(1.4)
		if i == 0:
			_film("dobijanie", 14)
		var n := 0
		while not z.dead() and n < 20:
			await _tap()
			await wait(1.0)
			n += 1
		stabs += n
	print("nóż: leżącego dobija średnio %.1f pchnięć" % (float(stabs) / TRIES))
	check(stabs <= 3 * TRIES, "nóż szybko dobija leżącego")
	check(Game.counts["shells"] == 198, "nóż nie zużywa nabojów")


func _pipe() -> void:
	var blows := 0
	var bites := 0
	for i in TRIES:
		var z := (await _face("pipe", [Vector2(1.6, 0)]))[0]
		if i == 0:
			_film("zamach", 16)
		var n := 0
		while z.upright() and n < 30:
			await _tap()
			await wait(0.5)
			n += 1
			bites += int(world.player.state == Player.State.GRABBED)
			Game.hp = 100
		blows += n
	print("rura: powalenie zajmuje średnio %.1f zamachów, uściski %d" % [float(blows) / TRIES, bites])
	check(blows > 2 * TRIES and blows < 5 * TRIES, "rura powala szybciej niż nóż")
	var felled := 0
	for i in TRIES:
		var z := (await _face("pipe", [Vector2(1.5, 0)]))[0]
		if i == 0:
			_film("znad_glowy", 14)
		Input.action_press("action")
		await wait(0.9)
		Input.action_release("action")
		felled += int(z.lying())
	print("rura: cios znad głowy powala %d z %d" % [felled, TRIES])
	check(felled >= TRIES / 2, "przytrzymany cios zwykle zwala z nóg")
	var both := 0
	for i in TRIES:
		var two := await _face("pipe", [Vector2(1.3, 0.4), Vector2(1.3, -0.4)])
		await _tap()
		await wait(0.5)
		both += int(two[0]._life < 7.0 and two[1]._life < 7.0)
	print("rura: jeden zamach trafia dwóch %d z %d" % [both, TRIES])
	check(both >= TRIES - 2, "zamach trafia dwóch obok siebie")
	var smashes := 0
	for i in TRIES:
		var z := (await _face("pipe", [Vector2(1.5, 0)]))[0]
		z._fall(world.player.facing(), true)
		z._timer = 1.2
		z._patience = 60.0
		await wait(1.4)
		if i == 0:
			_film("dobijanie_rura", 14)
		var n := 0
		while not z.dead() and n < 20:
			await _tap()
			await wait(1.0)
			n += 1
		smashes += n
	print("rura: leżącego dobija średnio %.1f ciosów" % (float(smashes) / TRIES))
	check(smashes <= 2 * TRIES, "rura szybko dobija leżącego")
	await _face("pipe", [])
	world.player._tired = 0.0
	for i in 14:
		await _tap()
		await wait(0.5)
	check(world.player._tired > 0.45, "od machania rurą brakuje tchu")


## Przytrzymany cios idzie prosto znad głowy, a krótki tylko w bok: żadnego kawałka drugiej animacji.
func _held() -> void:
	for weapon: String in ["pipe", "axe"]:
		var set_: Array = Player.SETS[weapon].map(func(b: String) -> String: return Player.BLOWS[b]["clip"])
		for held: bool in [true, false]:
			var z := (await _face(weapon, [Vector2(1.3, 0)]))[0]
			z.process_mode = Node.PROCESS_MODE_DISABLED
			var seen := {}
			Input.action_press("action")
			for i in 24:
				await get_tree().physics_frame
				if i == 2 and not held:
					Input.action_release("action")
				seen[world.player.anim.current_animation] = true
			Input.action_release("action")
			var side: bool = seen.has(set_[0]) or seen.has(set_[1])
			check(side != held and seen.has(set_[2]) == held, "%s, cios %s: %s" % [weapon, "przytrzymany" if held else "krótki", seen.keys()])
			await wait(1.0)


func _axe() -> void:
	var blows := 0
	for i in TRIES:
		var z := (await _face("axe", [Vector2(1.45, 0)]))[0]
		if i == 0:
			_film("rabanie", 16)
		var n := 0
		while z.upright() and n < 30:
			await _tap()
			await wait(0.42)
			n += 1
			Game.hp = 100
		blows += n
	print("siekiera: powalenie zajmuje średnio %.1f rąbnięć" % (float(blows) / TRIES))
	check(blows > 1.5 * TRIES and blows < 4.5 * TRIES, "siekiera powala szybciej niż rura")
	var reach := {}
	for weapon: String in ["pipe", "axe"]:
		reach[weapon] = 0.0
		for i in 20:
			var z := (await _face(weapon, [Vector2(1.0 + i * 0.05, 0)]))[0]
			z.process_mode = Node.PROCESS_MODE_DISABLED
			await _tap()
			await wait(0.5)
			if z._life < 7.0:
				reach[weapon] = 1.0 + i * 0.05
	print("zasięg: ", reach)
	check(reach["axe"] < reach["pipe"] - 0.1, "siekiera sięga bliżej niż rura")
	var one := 0
	for i in TRIES:
		var two := await _face("axe", [Vector2(1.2, 0.4), Vector2(1.2, -0.4)])
		await _tap()
		await wait(0.4)
		one += int((two[0]._life < 7.0) != (two[1]._life < 7.0))
	check(one >= TRIES - 2, "siekiera trafia jednego: %d z %d" % [one, TRIES])
	var hews := 0
	for i in TRIES:
		var z := (await _face("axe", [Vector2(1.3, 0)]))[0]
		z._fall(world.player.facing(), true)
		z._timer = 1.2
		z._patience = 60.0
		await wait(1.4)
		if i == 0:
			_film("dobijanie_siekiera", 14)
		var n := 0
		while not z.dead() and n < 20:
			await _tap()
			await wait(0.9)
			n += 1
		hews += n
	check(hews <= 2 * TRIES, "siekiera dobija leżącego: średnio %.1f" % (float(hews) / TRIES))
	Input.action_release("aim")


func _rifle() -> void:
	var fell := 0
	var dead := 0
	var other := 0
	for i in TRIES:
		var two := await _face("rifle", [Vector2(5.0, 0), Vector2(6.2, 0.3)])
		if i == 0:
			_film("mysliwska", 14)
		await _tap()
		await wait(1.1)
		fell += int(two[0].lying())
		dead += int(two[0].dead())
		other += int(two[1]._life < 7.0)
	print("strzelba myśliwska z pięciu metrów: na ziemi %d z %d, martwe %d, trafiony drugi %d" % [fell, TRIES, dead, other])
	check(fell >= TRIES - 2 and other == 0, "jedna kula zwala z nóg jednego")
	await _face("rifle", [])
	Game.loaded["rifle"] = 3
	var had: int = Game.counts["slugs"]
	for i in 3:
		await _tap()
		await wait(1.1)
	check(Game.rounds("rifle") == 0, "mieści trzy naboje")
	_film("ladowanie", 14)
	await _tap()
	await wait(0.2)
	check(world.player.state == Player.State.RELOAD, "po trzech strzałach trzeba załadować")
	await wait(2.6)
	check(Game.rounds("rifle") == 3 and Game.counts["slugs"] == had - 3, "wchodzą trzy naboje z kieszeni")
	Game.weapon = "revolver"
	Input.action_release("aim")


func _heard(sound: String) -> bool:
	return Sfx._pool.any(func(p: AudioStreamPlayer) -> bool: return p.stream and p.stream.resource_path.contains(sound))


## Dyszy po długim biegu, przestaje po odpoczynku, a ranny oddycha chrapliwie nawet w miejscu.
func _breath() -> void:
	await _face("shotgun", [])
	Input.action_release("aim")
	world.player._tired = 0.0
	for p in Sfx._pool:
		p.stream = null
	Input.action_press("forward")
	Input.action_press("run")
	await wait(3.0)
	check(world.player._tired < 0.45, "po krótkim biegu ma jeszcze siły")
	await wait(8.0)
	check(world.player._tired > 0.45, "po długim biegu brakuje mu tchu")
	Input.action_release("forward")
	Input.action_release("run")
	await wait(0.5)
	check(world.player.anim.current_animation == "long_idle_tired", "zmęczony stoi pochylony i łapie oddech")
	await wait(9.0)
	for p in Sfx._pool:
		p.stream = null
	await wait(4.0)
	check(not _heard("pant") and not _heard("wheeze"), "po odpoczynku oddech cichnie")
	Game.hp = 20
	await wait(3.0)
	check(not _heard("pant") and not _heard("wheeze"), "sapanie jest wyłączone")


## Kilkanaście kolejnych klatek do obejrzenia, co 0,07 sekundy, a przy ładowaniu rzadziej.
func _film(label: String, count: int) -> void:
	if shots == "":
		return
	_n += 1
	for k in count:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%d_%s_%02d.png" % [shots, _n, label, k])
		await wait(0.07 if label != "ladowanie" else 0.18)
