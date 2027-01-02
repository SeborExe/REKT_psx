class_name Road
extends Scenes
## Droga do klucza do willi: korba na zaworze basenu, krata na dnie, zejście po linie i doktor, który trzyma klucz w kieszeni.
## Flagi po kolei: pool_dry (woda spuszczona), grate_open (krata podważona), met_doctor (wstał), dead_jaskinia_basen_0, doctor_key (klucz zabrany).

const CAVE := "jaskinia_basen"
const BASIN := "basen"           # ujęcie z góry na basen, tylko do scenek
const LEVELS := 8                # tyle klatek ma opadająca woda
const DOCTOR := CAVE + "_0"
const BY_VALVE := Vector2(532.9, 921)
const BY_POOL := Vector2(531.5, 929)
const BODY := Vector2(8.75, -0.70)      # tu unosi się ciało, patrz road.py
const REACHES := Vector2(8.55, 0.22)    # a tu staje Marek, gdy sięga do kieszeni
const RECOILS := Vector2(6.95, 0.30)    # stąd zaczyna walkę: między filarem a ścianą, plecami do wyjścia
const HANGS := Vector2(-7.64, -1.66)    # tu wisi na linie ten, kto schodzi
const CLOSE := "jb_doktor"

var _seen_dead := false


## Woła to gra po zbudowaniu świata: zabity doktor zostaje w wodzie, dopóki Marek nie zabierze klucza.
func setup() -> void:
	_seen_dead = Game.flags.get("dead_" + DOCTOR, false)
	if not _seen_dead:
		return
	_world.remove_spot("doctor")
	var at := World.in_room(CAVE, BODY)
	var body := _world.add_figure("doctor", "death", at + Vector2(-0.9, 0), -90.0)
	body.position.y = Doctor.FLOAT
	body.anim.seek(body.anim.current_animation_length, true)


## Woła to główna pętla w każdej klatce.
func watch() -> void:
	if _seen_dead or World.room_name(_hero.position) != CAVE:
		return
	var e := _doctor()
	if e == null:
		return
	if not e.asleep():
		Game.flags["met_doctor"] = true
		_world.remove_spot("doctor")  # inaczej przy jego krześle przeszukiwanie zabierałoby ciosy
	if e.dead():  # klucz jest tam, gdzie padł
		_seen_dead = true
		var at := e.aim_point()
		for spot: Dictionary in Story.ROOMS[CAVE]["spots"]:
			if spot["id"] == "doctor_key":
				_main._add_spot(spot, Vector2(at.x, at.z), CAVE)


func _doctor() -> Doctor:
	for e in _world.enemies:
		if e is Doctor:
			return e
	return null


## Trzpień zaworu na brzegu. Bez korby ani drgnie.
func valve() -> void:
	if Game.flags.get("pool_dry", false):
		await _ui.say(Story.LINES["valve_done"])
		return
	await _ui.say(Story.LOOK["valve"])
	if not Game.has("crank"):
		_main._mark("pool", "puzzle")
		return
	if _world.in_danger(8.0):
		await _ui.say(Story.LINES["too_close"])
		return
	await _ui.say(Story.LINES["valve_fits"])
	Game.take("crank")
	await _drain()
	_main._freeze()
	await _ui.say(Story.LINES["pool_drained"])


func _drain() -> void:
	await _main.fade(0.0, 0.35)
	var bars := _begin()
	_place(BY_VALVE, PI / 2.0)
	_hero.reset_physics_interpolation()
	_shot(BASIN)
	await _main._thaw()
	await _main.fade(1.0, 0.45)
	await _ui.wait(0.4)
	Sfx.play("pry", -5.0, 1.1)
	_hero.play("push", 0.7, 0.2, true)
	await _ui.wait(0.9)
	Sfx.play("clang", -8.0, 0.7)
	_hero.play("push", 0.7, 0.2, true)
	await _ui.wait(0.7)
	Sfx.play("drain", 0.0)
	_hero.play("idle", 1.0, 0.3)
	for k in LEVELS:
		_world.show_frame(BASIN, k)
		await _ui.wait(0.74)
	_main._done("pool_dry")
	_shot(BASIN)
	await _ui.wait(1.2)
	await _main.fade(0.0, 0.35)
	_finish(bars)
	_world._choose_camera()
	_hero.hold(Game.weapon)
	await _main.fade(1.0, 0.4)


## Basen: woda, potem krata na dnie, a pod nią studnia, do której da się zejść tylko po linie.
func pool() -> void:
	if not Game.flags.get("pool_dry", false):
		await _ui.say(Story.LOOK["pool"])
		_main._mark("pool", "puzzle")
		return
	if not Game.flags.get("grate_open", false):
		await _ui.say(Story.LINES["pool_grate"])
		if not Game.has("crowbar"):
			await _ui.say(Story.LINES["pool_no_crowbar"])
			return
		if _world.in_danger(8.0):
			await _ui.say(Story.LINES["too_close"])
			return
		await _pry()
		_main._freeze()
		await _ui.say(Story.LINES["pool_open"])
	if not Game.flags.get("pool_rope", false) and not Game.has("rope_hook"):
		var parts := int(Game.has("rope")) + int(Game.has("hay_hook"))
		await _ui.say(Story.LINES[["pool_deep", "pool_half", "pool_parts"][parts]])
		return
	if _world.in_danger(8.0):
		await _ui.say(Story.LINES["too_close"])
		return
	if await _ui.ask("Zejść po linie?"):
		if Game.has("rope_hook") and Game.flags.get("open_priest_stairs", false):  # zostaje tu na dobre, ale tylko gdy nie jest już potrzebna pod balkonem księdza
			Game.take("rope_hook")
			Game.flags["pool_rope"] = true
		await _descend()


func _pry() -> void:
	await _main.fade(0.0, 0.4)
	var bars := _begin()
	_hero.visible = false
	_shot(BASIN)
	for i in 3:
		Sfx.play_any("step_stone", 3, -5.0)
		await _ui.wait(0.34)
	await _main._thaw()
	await _main.fade(1.0, 0.4)
	Sfx.play("pry", -2.0)
	await _ui.wait(1.5)
	Sfx.play("heave", -4.0)
	await _ui.wait(0.4)
	await _main.fade(0.0, 0.25)
	Sfx.play("clang", 0.0, 0.6)
	_main._done("grate_open")
	_shot(BASIN)
	await _main.fade(1.0, 0.35)
	await _ui.wait(1.5)
	await _main.fade(0.0, 0.35)
	_hero.visible = true
	_finish(bars)
	_world._choose_camera()
	_hero.hold(Game.weapon)
	await _main.fade(1.0, 0.4)


func _descend() -> void:
	await _main.fade(0.0, 0.5)
	Sfx.play("clang", -7.0, 1.35)
	await _ui.wait(0.6)
	for i in 4:
		Sfx.play("heave", -10.0, randf_range(0.95, 1.1))
		Sfx.play_any("step_stone", 3, -9.0)
		await _ui.wait(0.45)
	var start: Array = World.data()["rooms"][CAVE]["start"]
	_world.move_player(Vector2(start[0], start[1]), PI / 2.0)
	if Game.eyes:
		await _down_the_rope()
	else:
		Sfx.play("splash", -4.0, 1.1)
		await _main._thaw()
		await _main.fade(1.0, 0.7)
	if not Game.flags.get("cave_down", false):
		Game.flags["cave_down"] = true
		_main._freeze()
		await _ui.say(Story.LINES["cave_down"])
		if _world.eyes.active:
			_ui.toast(Game.keys("{look}"))
	Game.save_checkpoint(_hero.position, _hero.yaw)


## Obraz wraca już z oczu Marka: najpierw krata nad głową, potem ostatnie metry liny i woda.
func _down_the_rope() -> void:
	var bars := _begin()
	var eyes := _world.eyes
	_world.camera_locked = false
	eyes.bare = true
	_place(HANGS, PI / 2.0, CAVE)
	_hero.lift = 2.7
	await _main._thaw()
	_world._choose_camera()
	eyes.still = 1.0
	eyes.pitch = 1.15
	_main.fade(1.0, 1.1)
	var fall := _move("lift", 0.0, 3.4, Tween.EASE_IN)
	_main.create_tween().tween_property(eyes, "pitch", -0.10, 3.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT).set_delay(0.6)
	for i in 3:
		await _ui.wait(0.75)
		Sfx.play("heave", -12.0, randf_range(0.95, 1.1))
		Sfx.play_any("step_stone", 3, -11.0)
	if fall.is_running():
		await fall.finished
	Sfx.play("splash", -4.0, 1.1)
	eyes.ripple(_hero.position, 2.5)
	var start: Array = World.data()["rooms"][CAVE]["start"]
	_move("position", Vector3(start[0], 0, start[1]), 0.9, Tween.EASE_OUT)
	await _ui.wait(1.0)
	eyes.still = 0.0
	eyes.bare = false
	_finish(bars)
	_hero.hold(Game.weapon)


## I z powrotem: wzrok idzie w górę za liną, a potem robi się ciemno.
func _up_the_rope() -> void:
	var bars := _begin()
	var eyes := _world.eyes
	eyes.still = 1.0
	eyes.bare = true
	await _main._thaw()
	_move("position", spot(HANGS, CAVE), 0.6)
	_main.create_tween().tween_property(eyes, "pitch", 1.1, 0.9).set_trans(Tween.TRANS_SINE)
	await _ui.wait(0.7)
	_move("lift", 2.4, 2.2, Tween.EASE_IN)
	for i in 3:
		if i == 1:
			_main.fade(0.0, 1.1)
		Sfx.play("heave", -8.0, randf_range(0.95, 1.1))
		Sfx.play_any("step_stone", 3, -8.0)
		await _ui.wait(0.65)
	eyes.still = 0.0
	eyes.bare = false
	_hero.lift = 0.0
	_finish(bars)
	_hero.hold(Game.weapon)


## Lina wisi tam, gdzie się po niej zeszło.
func rope() -> void:
	if _world.in_danger(4.0):
		await _ui.say(Story.LINES["too_close"])
		return
	if _world.eyes.active:
		await _up_the_rope()
	else:
		await _main.fade(0.0, 0.4)
		for i in 4:
			Sfx.play("heave", -8.0, randf_range(0.95, 1.1))
			Sfx.play_any("step_stone", 3, -8.0)
			await _ui.wait(0.45)
	_world.move_player(World.px(BY_POOL), -PI / 2.0)
	await _main._thaw()
	await _main.fade(1.0, 0.5)
	Game.save_checkpoint(_hero.position, _hero.yaw)


## Marek sięga do kieszeni fartucha, a ręka doktora zamyka się na jego nadgarstku.
func doctor() -> void:
	var e := _doctor()
	if e == null or not e.asleep():
		return
	await _ui.say(Story.LOOK["doctor"])
	if not await _ui.ask(Story.LINES["doctor_pocket"]):
		return
	await _main.fade(0.0, 0.35)
	var bars := _begin()
	_place(REACHES, 0.0, CAVE)
	_hero.reset_physics_interpolation()
	var eyes := _world.eyes
	if eyes.active:
		eyes.pitch = -0.62
	else:
		_shot(CLOSE)
	Sfx.music("")
	await _main._thaw()
	await _main.fade(1.0, 0.5)
	_hero.play("crouch", 1.0, 0.2, true)
	if eyes.active:
		_main.create_tween().tween_property(eyes, "pitch", -0.50, 1.2)
	await _ui.wait(1.5)
	_hero.play("crouch_idle", 1.0, 0.2)
	Sfx.play("squelch", -12.0, 1.3)
	await _ui.wait(1.3)
	Sfx.play("splash", -2.0)
	Sfx.play("sting", -3.0)
	Game.flags["met_doctor"] = true
	e.wake()
	_hero.play("hurt", 1.0, 0.05, true)
	Sfx.play("zombie_scream", -2.0, 0.85)
	_move("position", spot(RECOILS, CAVE), 0.7, Tween.EASE_OUT)
	if eyes.active:  # cofa się, nie spuszczając go z oczu
		_main.create_tween().tween_property(eyes, "pitch", -0.16, 0.35)
		var to := spot(BODY, CAVE) - spot(RECOILS, CAVE)
		_move("yaw", atan2(to.x, to.z), 0.7, Tween.EASE_OUT)
		await _ui.wait(1.5)
	else:
		await _ui.wait(1.7)
		_hero.yaw = PI / 2.0
	_finish(bars)
	_world._choose_camera()
	_hero.hold(Game.weapon)
	_hero.grace = maxf(_hero.grace, 1.2)
