class_name Hole
extends RefCounted
## Drugi etap: dziura w kominku, jaskinia z żywego mięsa, ucieczka i przebudzenie.
## Tu są tylko sceny i to, co je uruchamia. Teksty są w Story, ruchy bohatera w tools/blender/characters.py (scene_anims),
## a jaskinia w tools/blender/cave.py. Flagi po kolei: cold (Marek zobaczył dziurę), hole (skoczył), chase (wieprze wyszły ze ściany), woke (ocknął się).

const CAVE := "jaskinia"
const DIM := {"dom_gardziel": 0.07, "dom_palenisko": 0.12, "dom_podloga": 0.25, "jaskinia_dziura": 0.6, "jaskinia_sciana": 0.25, "jaskinia_krzyk": 0.4, "jaskinia_butelka": 0.5, "jaskinia_rozdarta": 0.5}  # siła latarki w zbliżeniach
const FRONT := Vector2(-1.12, -1.72)     # tu kuca przed kominkiem
const MOUTH := Vector2(-0.86, -2.75)     # i tędy wchodzi do dziury
const BOTTLE := Vector2(9.05, -5.0)
const LOOKS := Vector2(9.16, -4.41)      # tu stoi, gdy podnosi butelkę
const ESCAPE := Vector2(6.7, -4.55)      # a tu gracz przejmuje ucieczkę
## Wieprze: skąd wychodzą, dokąd dochodzą w scence i skąd ruszają w pościg.
const PIGS := [
	{"id": "wieprz_1", "from": Vector2(9.72, -1.62), "to": Vector2(9.14, -2.55), "runs": Vector2(9.75, -3.75), "tear": Vector3(9.45, 1.05, -2.05)},
	{"id": "wieprz_2", "from": Vector2(11.05, -3.56), "to": Vector2(10.35, -3.83), "runs": Vector2(9.9, -5.35), "tear": Vector3(10.62, 1.05, -3.72)},
]
const NO_WAY := -7.0                     # kto w pierwszym korytarzu dobiegnie aż tu, ten widzi, że wyjścia nie ma

var _main: Node
var _world: World:
	get: return _main.world
var _ui: Ui:
	get: return _main.ui
var _hero: Player:
	get: return _main.world.player


func _init(main: Node) -> void:
	_main = main


static func _at(p: Vector2, room := CAVE) -> Vector3:
	var q := World.in_room(room, p)
	return Vector3(q.x, 0, q.y)


## Czy trwa ucieczka.
static func hunted() -> bool:
	return Game.flags.get("chase", false) and not Game.flags.get("woke", false)


func _place(p: Vector2, yaw: float, room := CAVE) -> void:
	_hero.position = _at(p, room)
	_hero.yaw = yaw
	_hero.lift = 0.0


## Idzie tam między meblami, tak jak poszedłby gracz.
func _walk(to: Vector2, room: String, pace := 0.95) -> void:
	var goal := _at(to, room)
	var path := _world.route(_hero.position, goal)
	path.append(Vector2(goal.x, goal.z))
	_hero.walk_to(path.slice(1) if path.size() > 2 else path, pace)


func _arrive() -> void:
	while _main.world and _hero.walking():
		await _ui.frame()


func _shot(camera: String) -> void:
	_world.camera_locked = true
	_world.set_camera(camera)
	_world.dim = DIM.get(camera, 1.0)


## Rusza scenę. Bohater chowa broń, bo potrzebuje rąk.
func _begin() -> Control:
	_main._busy = true
	_hero.state = Player.State.SCRIPTED
	_hero.play("idle", 1.0, 0.2)
	_hero.hold("")
	_world.camera_locked = true
	return _ui.bars()


func _finish(bars: Control) -> void:
	bars.queue_free()
	_main._end_scene()


func _move(property: String, to: Variant, seconds: float, ease := Tween.EASE_IN_OUT) -> Tween:
	var t := _main.create_tween()
	t.tween_property(_hero, property, to, seconds).set_trans(Tween.TRANS_SINE).set_ease(ease)
	return t


# ----------------------------------------------------------- dziura w kominku ---
## Marek schodzi z piętra, rozgląda się, widzi kominek, powoli podchodzi i kuca nad dziurą.
func discovery() -> void:
	Game.flags["cold"] = true
	var bars := _begin()
	Sfx.ambience("amb_flesh", -9.0)
	_shot("dom_schody")
	await _ui.wait(0.7)
	_hero.play("look_around", 0.9, 0.3, true)
	await _ui.wait(2.1)
	Sfx.play("mute_breath", -10.0, 0.55)
	await _ui.wait(2.2)
	_walk(Vector2(-0.75, -1.2), "dom", 0.72)
	await _ui.wait(2.4)
	_shot("dom_kominek")
	await _arrive()
	_shot("dom_gardziel")
	_place(Vector2(-0.6, -0.45), 0.0, "dom")
	_hero.walk_to(PackedVector2Array([World.in_room("dom", Vector2(-0.86, -1.22))]), 0.5)  # z głębi dziury widać go dopiero, gdy stoi kawałek dalej
	await _arrive()
	_hero.turn_towards(_at(MOUTH, "dom"), PI)
	_hero.play("crouch", 0.8, 0.25, true)
	await _ui.wait(1.9)
	_hero.play("crouch_idle", 1.0, 0.3)
	await _ui.wait(0.9)
	Sfx.play("squelch", -9.0, 0.8)
	await _ui.wait(0.8)
	await _ui.caption(Story.SCENES["hole"], 3.4)
	_shot("dom_palenisko")
	_place(FRONT, 0.0, "dom")
	_hero.turn_towards(_at(MOUTH, "dom"), PI)
	_hero.play("feel", 0.9, 0.3, true)
	await _ui.wait(1.95)
	Sfx.play("squelch", -4.0, 1.1)
	await _ui.wait(1.4)
	_hero.play("crouch_up", 0.9, 0.2, true)
	await _ui.wait(1.5)
	_finish(bars)
	Game.save_checkpoint(_hero.position, _hero.yaw)


## Dziura czeka, aż gracz sam się zdecyduje.
func offer() -> void:
	if not Game.flags.get("hole_seen", false):
		Game.flags["hole_seen"] = true
		await _ui.say(Story.LINES["hole"])
	if await _ui.ask("Skoczyć do dziury?", false):
		await _jump()


func _jump() -> void:
	Game.flags["hole"] = true
	await _main.fade(0.0, 0.35)
	var bars := _begin()
	_place(Vector2(-0.87, -1.85), 0.0, "dom")
	_shot("dom_palenisko")
	await _main._thaw()
	_hero.play("crouch", 1.3, 0.0, true)
	await _main.fade(1.0, 0.5)
	await _ui.wait(0.75)
	_hero.play("crawl_in", 1.0, 0.2, true)
	await _ui.wait(0.5)
	_move("position:z", _hero.position.z + 0.55, 1.5)
	await _ui.wait(1.35)
	Sfx.play("squelch", -3.0, 0.9)
	_shot("dom_gardziel")
	_move("position:z", _hero.position.z + 1.15, 2.2, Tween.EASE_IN)
	_move("lift", 0.12, 0.7)
	await _ui.wait(1.0)
	Sfx.play("squelch", -1.0, 0.75)
	await _ui.wait(0.75)
	await _main.fade(0.0, 0.35)
	Sfx.play("swallow", 0.0)
	_place(Vector2(-8.9, 7.5), PI / 2.0)
	_world.camera_name = ""
	await _ui.wait(1.7)
	await _fall_in()
	_finish(bars)
	await _ui.wait(0.1)
	_main._freeze()
	await _ui.say(Story.LINES["cave"])
	Game.save_checkpoint(_hero.position, _hero.yaw)


## Dziura wypluwa go pod drugiej stronie, półtora metra nad ziemią.
func _fall_in() -> void:
	_shot("jaskinia_dziura")
	_place(Vector2(-9.35, 7.5), PI / 2.0)
	_hero.play("tumble_in", 0.0, 0.0, true)
	_main.fade(1.0, 0.5)
	await _ui.wait(0.6)
	Sfx.play("squelch", 0.0, 1.0)
	_move("position:x", _hero.position.x + 0.75, 0.55, Tween.EASE_IN)
	await _ui.wait(0.45)
	_hero.play("tumble_in", 1.0, 0.0, true)
	_move("position:x", _hero.position.x + 0.1, 0.6, Tween.EASE_OUT)
	await _ui.wait(0.52)
	Sfx.play("thud", -1.0, 0.8)
	Sfx.play("squelch", -6.0, 0.7)
	await _ui.wait(2.6)
	_shot("jaskinia_wejscie")
	_hero.position.x = _at(Vector2(-6.3, 0)).x
	await _ui.wait(2.9)
	_hero.play("look_around", 1.15, 0.3, true)
	await _ui.wait(3.7)


# ------------------------------------------------------------- pusta butelka ---
func bottle() -> void:
	var bars := _begin()
	await _main._thaw()
	_walk(LOOKS, CAVE)
	await _arrive()
	_hero.turn_towards(_at(BOTTLE), PI)
	_shot("jaskinia_butelka")
	_hero.play("take_bottle", 1.0, 0.25, true)
	await _ui.wait(1.1)
	_world.remove_prop("cave_bottle")
	Game.flags["cave_bottle"] = true
	for id: String in ["cave_bottle", "cave_hole", "cave_helmet"]:  # potem nie ma już czasu na oglądanie
		_world.remove_spot(id)
	_hero.prop = "bottle"
	Sfx.play("clink", -9.0)
	await _ui.wait(3.9)
	_hero.play("bottle_idle", 1.0, 0.4)
	_world.hush = true  # serce staje i przez chwilę jest zupełnie cicho
	Sfx.ambience("")
	await _ui.caption(Story.SCENES["empty"], 2.6)
	await _burst()
	bars.queue_free()
	_escape()


## Ściana za jego plecami puchnie, pęka i wychodzą z niej dwa wieprze.
func _burst() -> void:
	var tears: Array[Vector3] = []
	for p: Dictionary in PIGS:
		var t: Vector3 = p["tear"]
		var q := World.in_room(CAVE, Vector2(t.x, t.z))
		tears.append(Vector3(q.x, t.y, q.y))
	Sfx.play("swallow", -6.0, 1.2)
	var swell := func(k: float) -> void:
		_world.bulges.assign([Vector4(tears[0].x, tears[0].y, tears[0].z, k), Vector4(tears[1].x, tears[1].y, tears[1].z, k * k)])
	_main.create_tween().tween_method(swell, 0.0, 1.0, 1.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	await _ui.wait(0.7)
	Sfx.play_any("pig_grunt", 3, -8.0)
	await _ui.wait(0.8)
	Game.flags["chase"] = true
	Game.flags["met_pig"] = true
	_world.bulges.clear()
	_world.hush = false
	_world.rage = 1.0
	_main._repaint()
	_shot("jaskinia_rozdarta")
	Sfx.play("rip", 1.0, 0.7)
	Sfx.play("squelch", 1.0, 0.7)
	Sfx.music("music_chase", -4.0)
	for i in PIGS.size():
		var out: Vector2 = PIGS[i]["to"] - PIGS[i]["from"]
		_world.blood(tears[i], 26, Vector3(out.x, 0, -out.y).normalized(), 0.05)
	_spawn("from")
	for i in PIGS.size():
		_emerge(i)
	_hero.play("toss_bottle", 1.0, 0.05, true)
	await _ui.wait(0.3)
	Sfx.play("pig_squeal", 0.0, 0.9)
	await _ui.wait(0.42)
	_hero.prop = ""
	_throw_away()
	await _ui.caption(Story.SCENES["pigs"], 1.7)


## Przechodzi przez ścianę, więc prowadzi go scenka, a nie jego własny rozum.
func _emerge(i: int) -> void:
	var pig := _pig(i)
	var from := pig.position
	var to := _at(PIGS[i]["to"])
	var step := func(k: float) -> void:
		if not is_instance_valid(pig):
			return
		pig.position = from.lerp(to, k)
		pig.play("walk", 1.2, 0.2)
		pig.animate(_main.get_process_delta_time())
	var t := _main.create_tween()
	t.tween_interval(0.25 * i)
	t.tween_method(step, 0.0, 1.0, 1.5)


## Butelka leci łukiem pod nogi wieprzy i pęka.
func _throw_away() -> void:
	var g := Gib.new()
	_world.add_child(g)
	g.place("bottle")
	_world.gibs.append(g)
	var from := _hero.bone_position("hand.L")
	var to := _at(Vector2(8.3, -2.6)) + Vector3(0, 0.05, 0)
	var fly := func(k: float) -> void:
		g.position = from.lerp(to, k) + Vector3.UP * 0.7 * sin(k * PI)
		g.rotation = Vector3(k * 9.0, k * 3.0, 0)
	var t := _main.create_tween()
	t.tween_method(fly, 0.0, 1.0, 0.55)
	t.tween_callback(func() -> void:
		_world.gibs.erase(g)
		g.queue_free()
		Sfx.play("glass", -7.0, 1.3))


func _pig(i: int) -> Pig:
	for e in _world.enemies:
		if e.id == PIGS[i]["id"]:
			return e as Pig
	return null


## where: które z miejsc w PIGS. Wieprze stoją, dopóki ktoś ich nie puści.
func _spawn(where: String) -> void:
	for p: Dictionary in PIGS:
		var pig := _world.add_enemy("pig", p["id"], World.in_room(CAVE, p[where]), 0.0, "still") as Pig
		pig.hunts = true
		pig.charges = false
		pig.wakes = 0.0
		pig.voice = 0.92
		pig.yaw = -PI / 2.0
		pig.process_mode = Node.PROCESS_MODE_DISABLED
		if where == "from":
			var out: Vector2 = p["to"] - p["from"]
			pig.yaw = atan2(out.x, -out.y)


# ------------------------------------------------------------------ ucieczka ---
## Od tej chwili steruje gracz. Tu wraca też ten, kogo wieprze dopadły.
func _escape() -> void:
	_place(ESCAPE, -PI / 2.0)
	_world.camera_locked = false
	_world.camera_name = ""
	_hero.state = Player.State.FREE
	Game.save_checkpoint(_hero.position, _hero.yaw, 70)
	_release()


## Ustawia wieprze za plecami bohatera i puszcza je.
func _release() -> void:
	_world.rage = 1.0
	_world.camera_locked = false
	for i in PIGS.size():
		var pig := _pig(i)
		pig.position = _at(PIGS[i]["runs"])
		pig.process_mode = Node.PROCESS_MODE_INHERIT
		pig.turn_towards(_hero.position, PI)
		pig.roar()
		pig.anim.advance(0.35 * i)


## Świat wczytany od nowa w trakcie ucieczki.
func resume() -> void:
	_spawn("runs")
	_release()


## Woła to główna pętla w każdej klatce.
func watch() -> void:
	if not hunted() or _main._busy or _hero.state in [Player.State.DEAD, Player.State.SCRIPTED]:
		return
	var p := _hero.position - _at(Vector2.ZERO)
	if p.x < NO_WAY and -p.z > 5.0:
		await _dead_end()


## Dziury nie ma. Marek wali w ścianę, krzyczy, zasłania twarz i robi się ciemno.
func _dead_end() -> void:
	Game.flags["woke"] = true
	for e in _world.enemies:
		e.process_mode = Node.PROCESS_MODE_DISABLED
		e.visible = false  # biegły tuż za Markiem, więc stałyby przed samym obiektywem
	var bars := _begin()
	_shot("jaskinia_sciana")
	_place(Vector2(-6.5, 7.5), -PI / 2.0)
	_hero.walk_to(PackedVector2Array([World.in_room(CAVE, Vector2(-8.42, 7.5))]), 2.6, "run")
	await _arrive()
	_hero.play("pound", 1.0, 0.12)
	for i in 6:
		Sfx.play("thud", -5.0, randf_range(1.15, 1.4))
		Sfx.play("squelch", -12.0, randf_range(1.0, 1.3))
		await _ui.wait(0.34)
	Sfx.play_any("pig_grunt", 3, -3.0)
	_shot("jaskinia_krzyk")
	_place(Vector2(-6.75, 7.45), 0.0)
	_hero.turn_towards(_world.camera.global_position, PI)
	_hero.play("cower", 1.0, 0.0, true)
	for i in PIGS.size():
		_rush(i)
	await _ui.wait(0.35)
	Sfx.play("hero_scream", 1.0)
	await _ui.wait(0.75)
	Sfx.play("pig_squeal", 1.0, 0.85)
	await _ui.wait(0.75)
	_main._fade = 0.0
	Sfx.play("thud", 1.0, 0.6)
	Sfx.music("")
	Sfx.ambience("")
	bars.queue_free()
	await _ui.wait(2.8)
	await _wake()


## Biegnie na Marka od strony korytarza.
func _rush(i: int) -> void:
	var pig := _pig(i)
	var from := _at(Vector2(0.4 + 0.9 * i, 7.35 + 0.55 * i))
	var to := _at(Vector2(-5.75 + 0.35 * i, 7.25 + 0.75 * i))
	pig.yaw = -PI / 2.0
	pig.position = from
	pig.visible = true
	var step := func(k: float) -> void:
		if is_instance_valid(pig):
			pig.position = from.lerp(to, k)
			pig.play("run", 1.25, 0.1)
			pig.animate(_main.get_process_delta_time())
	_main.create_tween().tween_method(step, 0.0, 1.0, 1.85)


# ---------------------------------------------------------------- przebudzenie ---
## Kilka godzin później. Kominek jest zimny, cegły są całe, a za oknami jest noc.
func _wake() -> void:
	_world.rage = 0.0
	_world.clear_enemies()
	_main._repaint()
	_world.relight()
	_place(Vector2(0.15, -1.50), -1.9, "dom")
	_shot("dom_podloga")
	_hero.play("wake", 0.0, 0.0, true)
	var bars := _ui.bars()
	Sfx.ambience("amb_house", -8.0)
	_main.fade(1.0, 3.2)
	await _ui.wait(2.6)
	_hero.play("wake", 1.0, 0.0, true)
	await _ui.wait(6.2)
	_shot("dom_kominek")
	await _ui.wait(4.1)
	_hero.play("look_around", 0.85, 0.3, true)
	await _ui.wait(2.6)
	_shot("dom_schody")
	await _ui.wait(2.5)
	_hero.play("idle", 1.0, 0.3)
	await _ui.caption(Story.SCENES["awake"], 4.0)
	await _ui.wait(0.8)
	await _main.fade(0.0, 1.8)
	bars.queue_free()
	_main._leave = "end"
