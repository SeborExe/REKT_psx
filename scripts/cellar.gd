class_name Cellar
extends Scenes
## Piwnica willi (17): korytarz, cztery składy i izba służby z tablicą dzwonków, gdzie ojciec schował medalion.
## Flagi: open_villa_cellar (kłódka zdjęta), bell_heart_put (serce założone, Niemy zszedł na dół), bells_missed (ile było pomyłek), bells_done (schowek otwarty, Niemego można zabić).

const HALL := "willa_podziemie"
const SERVANTS := "willa_izba"
const ROOMS := [HALL, "willa_winiarnia", "willa_kotlownia", "willa_pralnia", "willa_spizarnia", SERVANTS]
const OMENS := ["dzwonek"]

## Tablica: środek, dolny rząd, odstęp między dzwonkami i między rzędami, tak samo jak w tools/blender/villa_cellar.py.
const BOARD := [10.7, 1.02, 0.50, 0.80]
const WALL := 0.3              # południowa ściana izby
const HANGS := 0.22            # tak daleko od niej wiszą dzwonki
const DAUGHTER := 0            # ten nie ma serca
const NIGHT := [0, 2, 4, 0, 1] # kolejność z tamtej nocy: córka, szycie, gabinet, córka, sypialnia
const PITCH := [1.26, 1.0, 1.12, 0.84, 0.75, 0.94, 1.06, 0.89]
const STANDS := [Vector2(9.7, 7.6), Vector2(10.0, 5.9), Vector2(10.25, 4.3), Vector2(10.45, 2.9)]   # tu stoi Niemy: po założeniu serca i po każdej kolejnej pomyłce
const MAREK := Vector2(10.75, 1.45)
const BEHIND := Vector2(10.62, 2.05)      # a tu po ostatniej
const LONE := Vector2(5.0, 11.33)         # dzwonek, który ktoś powiesił na korytarzu
const NOOK := Vector2(14.0, 0.05)

var _room := ""
var _bells: Array[Gib] = []
var _sway: Array[float] = []   # jak mocno kołysze się każdy dzwonek, ostatni to ten z korytarza
var _clock := 0.0
var _rings := 0                # ile razy odezwie się jeszcze dzwonek na korytarzu
var _ring := 0.0


func setup() -> void:
	_room = ""
	_bells = []
	_sway = []
	_rings = 0
	for i in 9:
		var g := Gib.new()
		_world.add_child(g)
		g.place("servant_bell")
		g.position = _hook(i) if i < 8 else spot(LONE, HALL) + Vector3(0, 1.875, 0)
		_world.gibs.append(g)
		_bells.append(g)
		_sway.append(0.0)
	_lay_medal()


## Medalion leży na poduszce w schowku, dopóki Marek go nie zabierze.
func _lay_medal() -> void:
	if Game.flags.get("bells_done", false) and not Game.flags.get("medal_willa", false):
		_world.add_prop("nook_medal", "medal", Transform3D(Basis(Vector3.UP, PI) * Basis(Vector3.RIGHT, deg_to_rad(48.0)), spot(NOOK, SERVANTS) + Vector3(0, 1.235, 0)))


func crossed(room: String) -> void:
	_room = room


func watch(delta: float) -> void:
	_swing(delta)
	if _rings > 0:
		_ring -= delta
		if _ring <= 0.0:
			_ring = randf_range(1.5, 1.9)
			_rings -= 1
			_sway[8] = 1.0
			Sfx.play("servant_bell", -2.0 - 0.7 * absf(_hero.position.x - _bells[8].position.x), PITCH[DAUGHTER])
			if _rings == 0:
				_main.villa._over("dzwonek")


func repaint() -> void:
	if Game.flags.get("bells_done", false):
		for c: String in ["wizb_tablica", "wizb_wschod"]:
			_world.changed[c] = c + "_otw"


func fits(omen: String, cam: String, _p: Vector2) -> bool:
	return omen == "dzwonek" and _room == HALL and cam == "wpod_kociol" and not Game.flags.get("bell_heart_put", false)


## Na pustym korytarzu dzwoni dzwonek córki. Zwraca false, bo jeszcze trwa.
func show(_omen: String) -> bool:
	_rings = 4
	_ring = 0.0
	return false


# ---------------------------------------------------------------- dzwonki ---
## Miejsce na taśmie, na której wisi ten dzwonek.
static func _hook(i: int) -> Vector3:
	var at := Vector2(BOARD[0] + (1.5 - i % 4) * BOARD[2], WALL + HANGS)
	return spot(at, SERVANTS) + Vector3(0, BOARD[1] + 0.135 + (BOARD[3] if i < 4 else 0.0), 0)


func _swing(delta: float) -> void:
	_clock += delta
	for i in _bells.size():
		if _sway[i] <= 0.0:
			continue
		_sway[i] = maxf(0.0, _sway[i] * exp(-1.3 * delta) - 0.02 * delta)
		_bells[i].rotation = Vector3(0.10 * _sway[i] * sin(_clock * 11.0 + i), 0, 0.55 * _sway[i] * sin(_clock * 15.0 + 2.0 * i))


## Pociąga za drut. Dzwonek córki bez serca tylko się kołysze.
func _pull(i: int) -> void:
	_sway[i] = 1.0
	if i == DAUGHTER and not Game.flags.get("bell_heart_put", false):
		Sfx.play("tick", -8.0, 1.5)
	else:
		Sfx.play("servant_bell", 0.0, PITCH[i])


func board() -> void:
	if Game.flags.get("bells_done", false):
		await _ui.say(Story.LOOK["izb_board_done"])
		return
	if _world.in_danger(8.0):
		await _ui.say(Story.LINES["too_close"])
		return
	await _close_up()
	if not Game.flags.get("izb_board", false):
		_main._freeze()
		await _ui.say(Story.LOOK["izb_board"])
		Game.flags["izb_board"] = true
		await _main._thaw()
	if "servant" not in Game.docs:  # bez zeszytu gospodyni kolejności nie da się odgadnąć
		_main._freeze()
		await _ui.say(Story.LINES["bells_unread"])
		await _main._thaw()
	if not Game.flags.get("bell_heart_put", false) and Game.has("bell_heart"):
		_main._freeze()
		await _ui.say(Story.LINES["bell_heart"])
		Game.take("bell_heart")
		Game.flags["bell_heart_put"] = true
		await _main._thaw()
		_pull(DAUGHTER)
		await _still(1.7)
		await _comes_down()
		if _main.world == null:
			return
	var end := await _play()
	if end == "gone":
		await _put_down()
	elif end == "done":
		await _wakes()
	elif end == "dead":
		await _taken()


func _close_up() -> void:
	await _main.fade(0.0, 0.3)
	_hero.visible = false
	_shot("wizb_dzwonki")
	_world._torchlight(0.0)
	await _main.fade(1.0, 0.4)


func _put_down() -> void:
	await _main.fade(0.0, 0.3)
	_hero.visible = true
	_main._free_camera()
	await _main._thaw()
	await _main.fade(1.0, 0.4)


## Jedna klatka. Póki trwa rozmowa z tablicą, nikt inny nie kołysze dzwonkami.
func _beat() -> float:
	await _ui.frame()
	var delta := _ui.get_process_delta_time()
	if _main.world:
		_swing(delta)
		if not _world.can_process():
			_world.move_door(delta)
	return delta


## Czeka, a dzwonki się kołyszą.
func _still(seconds: float) -> void:
	while seconds > 0.0:
		seconds -= await _beat()


func _frame(i: int) -> Rect2:
	var at := _hook(i)
	var a := _world.camera.unproject_position(at + Vector3(0.19, 0.06, 0))
	var b := _world.camera.unproject_position(at + Vector3(-0.19, -0.33, 0))
	var from := a.min(b)
	return Rect2(from, a.max(b) - from)


## Strzałki przenoszą ramkę, akcja pociąga za drut. Zwraca "gone", "done" albo "dead".
func _play() -> String:
	var ui := _ui
	ui.puzzle = true
	ui.modal = true
	var layer := Control.new()
	ui.add_child(layer)
	var text := ui.label(ui.panel(Rect2(4, 218, 312, 19), layer), "", Rect2(0, 1, 312, 16), Ui.CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	var at := 0
	var rung := 0              # ile dzwonków z rzędu było dobrych
	var end := ""
	var marker := ui._marker(layer, _frame(at))
	await ui.frame()
	while end == "":
		await _beat()
		if _main.world == null:
			return "gone"
		marker.set_meta("bells_marker", at)
		ui._aim(marker, _frame(at))
		text.text = Story.BELLS[at]
		var side := int(ui.pressed("right")) - int(ui.pressed("left"))
		if side != 0:
			at = at / 4 * 4 + posmod(at % 4 + side, 4)
			Sfx.play("ui_move")
		if ui.pressed("back") or ui.pressed("forward"):
			at = (at + 4) % 8
			Sfx.play("ui_move")
		if ui.pressed("cancel"):
			Sfx.play("ui_back")
			end = "gone"
		elif ui.pressed("action"):
			_pull(at)
			if not Game.flags.get("bell_heart_put", false):
				continue
			if at == NIGHT[rung]:
				rung += 1
				if rung == NIGHT.size():
					end = "done"
				continue
			rung = 0
			var missed := int(Game.flags.get("bells_missed", 0)) + 1
			Game.flags["bells_missed"] = missed
			if missed >= STANDS.size():
				end = "dead"
				continue
			layer.visible = false
			ui.puzzle = false
			ui.modal = false
			await _nears(missed)
			if _main.world == null:
				return "gone"
			ui.puzzle = true
			ui.modal = true
			layer.visible = true
	ui.puzzle = false
	layer.queue_free()
	await ui.frame()
	ui.modal = false
	return end


# ------------------------------------------------------------------ Niemy ---
## Gdzie teraz stoi i czeka.
static func stand() -> Vector3:
	return spot(STANDS[clampi(int(Game.flags.get("bells_missed", 0)), 0, STANDS.size() - 1)], SERVANTS)


## W scenkach porusza się tylko tak, jak każe scena.
func _posed(from: Vector2) -> Haunt:
	var him: Haunt = _main.villa.summon_to_cellar()
	him.process_mode = Node.PROCESS_MODE_DISABLED
	him.global_position = spot(from, SERVANTS)
	him.visible = true
	him.turn_towards(_hero.position, PI)
	him.play("hush", 1.0, 0.0)
	him.animate(0.1)
	return him


func _creep(him: Haunt, to: Vector3, pace: float) -> void:
	him.play("hush_walk", pace, 0.15)
	var step := 0.0
	while _main.world and him.global_position.distance_to(to) > 0.02:
		var delta: float = await _beat()
		him.turn_towards(to if him.global_position.distance_to(to) > 0.3 else _hero.position, 4.0 * delta)
		him.global_position = him.global_position.move_toward(to, pace * 1.05 * delta)
		him.animate(delta)
		step -= delta
		if step <= 0.0:
			step = 0.62 / pace
			Sfx.play_any("mute_step", 2, -3.0)
	him.play("hush", 1.0, 0.3)


func _holds(him: Haunt, seconds: float) -> void:
	while seconds > 0.0 and _main.world:
		var delta: float = await _beat()
		seconds -= delta
		him.turn_towards(_hero.position, 2.0 * delta)
		him.animate(delta)


## Marek stoi przy tablicy, a kamera patrzy znad niej na niego i na to, co ma za plecami.
func _over_shoulder() -> void:
	_hero.visible = true
	_place(MAREK, 0.0, SERVANTS)
	_hero.play("idle", 1.0, 0.0)
	_shot("wizb_plecy")
	_world._torchlight(0.0)


## Serce jest na miejscu i dzwonek odzywa się pierwszy raz. Ktoś schodzi na dół.
func _comes_down() -> void:
	var bars := _begin()
	for i in 4:
		Sfx.play_any("mute_step", 2, -20.0 + 3.0 * i)
		await _ui.wait(0.62)
	await _main.fade(0.0, 0.25)
	var him := _posed(Vector2(10.7, 10.3))
	_hero.visible = false
	_shot("wizb_drzwi")
	_world._torchlight(0.0)
	await _main.fade(1.0, 0.3)
	Sfx.play("door_open", -4.0, 0.8)
	_world.open_door(SERVANTS, him.position, 0.8)
	await _holds(him, 0.8)
	await _creep(him, spot(Vector2(10.6, 8.15), SERVANTS), 0.9)
	_world.shut_door(0.8)
	Sfx.play("door_shut", -7.0, 0.85)
	await _creep(him, spot(STANDS[0], SERVANTS), 0.9)
	Sfx.play("mute_breath", 0.0, 0.9)
	await _holds(him, 1.5)
	await _main.fade(0.0, 0.3)
	him.process_mode = Node.PROCESS_MODE_INHERIT
	him.return_home(_hero.position)
	_finish(bars)
	_main._busy = true
	_place(MAREK, 0.0, SERVANTS)
	Game.save_checkpoint(_hero.position, PI)
	_shot("wizb_dzwonki")
	_hero.visible = false
	_world._torchlight(0.0)
	await _main.fade(1.0, 0.4)
	_main._freeze()
	await _ui.say(Story.LINES["bells_guest"])
	await _main._thaw()


## Zły dzwonek. Wszystkie milkną, a on robi kilka kroków.
func _nears(missed: int) -> void:
	await _still(0.45)
	Sfx.play("tick", -2.0, 0.55)
	_sway.fill(0.0)
	for b in _bells:
		b.rotation = Vector3.ZERO
	await _still(0.55)
	await _main.fade(0.0, 0.12)
	var bars := _ui.bars()
	var him := _posed(STANDS[missed - 1])
	_over_shoulder()
	await _main.fade(1.0, 0.2)
	await _holds(him, 0.5)
	await _creep(him, spot(STANDS[missed], SERVANTS), 0.95)
	Sfx.play("mute_breath", 1.0 + missed, 0.94 - 0.04 * missed)
	await _holds(him, 1.0)
	await _main.fade(0.0, 0.25)
	bars.queue_free()
	him.process_mode = Node.PROCESS_MODE_INHERIT
	him.return_home(_hero.position)
	_hero.visible = false
	_shot("wizb_dzwonki")
	_world._torchlight(0.0)
	await _main.fade(1.0, 0.35)


## Ostatnia pomyłka: stoi już za plecami Marka i odejmuje ręce od twarzy.
func _taken() -> void:
	await _still(0.5)
	_sway.fill(0.0)
	await _main.fade(0.0, 0.12)
	var bars := _begin()
	var him := _posed(STANDS[-1])
	_over_shoulder()
	await _main.fade(1.0, 0.2)
	await _holds(him, 0.4)
	await _creep(him, spot(BEHIND, SERVANTS), 0.8)
	await _holds(him, 0.9)
	him.play("roar", 1.0, 0.1, true)
	Sfx.play("mute_call", 2.0, 0.9)
	await _holds(him, 0.95)
	Sfx.play("hero_scream", 0.0)
	await _main.fade(0.0, 0.12)
	Sfx.play("bite", 0.0, 0.8)
	await _ui.wait(0.7)
	Game.flags["bells_missed"] = 0
	him.process_mode = Node.PROCESS_MODE_INHERIT
	him.return_home(_hero.position)
	_finish(bars)
	_main._busy = false
	if Game.god:             # z konsoli nie da się zginąć, więc zagadka zaczyna się od nowa
		_hero.visible = true
		_main._free_camera()
		await _main.fade(1.0, 0.4)
		return
	_hero.damage(999, false)


## Ostatni dzwonek. Odzywają się wszystkie, w ścianie puszcza cegła, a Niemy przestaje być cicho.
func _wakes() -> void:
	var bars := _begin()
	_hero.visible = false
	_shot("wizb_dzwonki")
	await _still(0.9)
	for k in 15:
		var i := (k * 3) % 8
		_pull(i)
		if k > 8:
			_pull((i + 4) % 8)
		await _still(0.24 - 0.008 * k)
	Game.flags["bells_done"] = true
	await _main.fade(0.0, 0.15)
	_shot("wizb_schowek")
	_world._torchlight(0.0)
	await _main.fade(1.0, 0.2)
	await _still(0.7)
	Sfx.play("slab", -2.0, 1.25)
	await _main.fade(0.0, 0.25)
	_main._repaint()
	_lay_medal()
	for s: Dictionary in Story.ROOMS[SERVANTS]["spots"]:
		if s["id"] == "medal_willa":
			_main._add_spot(s, World.in_room(SERVANTS, s["at"]), SERVANTS)
	_shot("wizb_medal")
	_world._torchlight(0.0)
	_world.relight_things()
	await _main.fade(1.0, 0.4)
	await _still(1.6)
	await _main.fade(0.0, 0.2)
	var him := _posed(STANDS[1])
	_over_shoulder()
	await _main.fade(1.0, 0.25)
	await _holds(him, 0.8)
	_move("yaw", PI, 0.7)
	him.play("roar", 1.0, 0.1, true)
	await _holds(him, 0.55)
	Sfx.play("mute_call", 3.0, 0.92)
	await _holds(him, him.length_of("roar") - 0.6)
	await _main.fade(0.0, 0.15)
	him.process_mode = Node.PROCESS_MODE_INHERIT
	_finish(bars)
	_hero.hold(Game.weapon)
	_main._free_camera()
	Game.flags["bells_missed"] = 0
	Game.save_checkpoint(_hero.position, PI)
	him.free_at_last()
	await _main.fade(1.0, 0.25)
	_main._busy = false


# --------------------------------------------------------------- medalion ---
func medal_taken() -> void:
	_world.remove_prop("nook_medal")
