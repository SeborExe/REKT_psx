extends Node
## Próba noża, rury i dwururki: ustawia zombie w znanych miejscach i sprawdza, co robi z nimi jeden cios albo strzał.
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
	world = World.new()
	add_child(world)
	world.build()
	var at := World.px(PLACE)
	world.add_player(Vector3(at.x, 0, at.y), 0.0)
	await wait(0.4)
	await _shotgun()
	await _knife()
	await _pipe()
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
	for z in world.zombies.duplicate():
		world.zombies.erase(z)
		z.queue_free()
	Input.action_release("aim")
	Input.action_release("action")
	Game.hp = 100
	Game.weapon = weapon
	Game.loaded["shotgun"] = 2
	var pl := world.player
	var at := World.px(PLACE)
	pl.position = Vector3(at.x, 0, at.y)
	pl.yaw = YAW
	pl._tired = 0.0
	await wait(0.2)
	var out: Array[Zombie] = []
	for p: Vector2 in places:
		var side := Vector3(p.y, 0, p.x).rotated(Vector3.UP, YAW)
		var z := world.add_zombie("proba", at + Vector2(side.x, side.z), rad_to_deg(YAW) + 180.0, "still", out.size())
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
		dead += int(z.state == Zombie.State.DEAD)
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
		killed += int(two[0].state == Zombie.State.DEAD) + int(two[1].state == Zombie.State.DEAD)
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
		while z.state != Zombie.State.DEAD and n < 20:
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
		while z.state != Zombie.State.DEAD and n < 20:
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
	check(world.player._tired > 0.45 and _heard("pant"), "od machania rurą brakuje tchu")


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
	check(not _heard("pant"), "po krótkim biegu nie dyszy")
	await wait(8.0)
	check(_heard("pant"), "po długim biegu dyszy")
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
	check(_heard("wheeze"), "ranny oddycha chrapliwie")


## Kilkanaście kolejnych klatek do obejrzenia, co 0,07 sekundy, a przy ładowaniu rzadziej.
func _film(label: String, count: int) -> void:
	if shots == "":
		return
	_n += 1
	for k in count:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%d_%s_%02d.png" % [shots, _n, label, k])
		await wait(0.07 if label != "ladowanie" else 0.18)
