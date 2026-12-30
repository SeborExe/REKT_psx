class_name Parish
extends RefCounted
## Droga do medalionu z kościoła, zanim gracz otworzy kościół: wejście po linie na balkon księdza, pierwszy pająk, kasetka na klucz i groby ze znakami.

const HOME := "ksiadz_gora"
const LOW_HOOK := "pietnastka_balkon"
const SPIDER := "priest_spider"  # flaga i początek nazwy pająka, patrz Story.LATE
const ATTIC := 3.5         # stąd pająk spuszcza się na nici przez dziurę w suficie
const UNFOLDS := 1.4       # na tej wysokości, już pod sufitem, rozkłada nogi
const BODY := Vector2(2.75, 1.55)
const BEHIND := Vector2(1.02, -1.87)  # środek dziury (HOLE w tools/blender/parish.py), za plecami Marka
const STANDS := Vector2(1.45, -0.35)  # i gdzie Marek wtedy stoi

var _main: Node


func _init(main: Node) -> void:
	_main = main


static func climbed() -> bool:
	return Game.flags.get("climbed", false)


## Woła to główna pętla w każdej klatce: pająk czeka, aż Marek podejdzie do tego, co wisi w kącie.
func watch() -> void:
	var world: World = _main.world
	if not climbed() or Game.flags.get(SPIDER, false) or _main._busy or world.player.state != Player.State.FREE:
		return
	var p := world.player.position
	if World.room_name(p) != HOME:
		return
	var at := Vector2(p.x, p.z)
	if at.distance_to(World.in_room(HOME, BODY)) < 2.75 or at.y < World.in_room(HOME, Vector2(0, -1.15)).y or at.x < World.in_room(HOME, Vector2(-0.6, 0)).x:
		await _spider_comes_down()


## Balkon od strony ulicy. Potrzebna jest lina, a przy linie hak.
func balcony() -> void:
	var ui: Ui = _main.ui
	if climbed():
		await ui.say(Story.LINES["balcony_done"])
		return
	await ui.say(Story.LOOK["balcony"])
	if not Game.has("rope_hook"):
		var parts := int(Game.has("rope")) + int(Game.has("hay_hook"))
		await ui.say(Story.LINES[["balcony_blind", "balcony_half", "balcony_parts"][parts] if parts != 1 or Game.has("rope") else "balcony_hook"])
		return
	if _main.world.in_danger(8.0):
		await ui.say(Story.LINES["too_close"])
		return
	await _climb()


func _climb() -> void:
	var world: World = _main.world
	var ui: Ui = _main.ui
	var hero := world.player
	await _main.fade(0.0, 0.35)
	var at := World.px(Vector2(734, 379.5))
	hero.position = Vector3(at.x, 0, at.y)
	hero.yaw = PI
	hero.reset_physics_interpolation()
	var bars := ui.bars()
	_main._scene(LOW_HOOK)
	await _main._thaw()
	await _main.fade(1.0, 0.45)
	await ui.wait(0.5)
	Sfx.play("heave", -4.0)
	hero.play("throw", 1.0, 0.12, true)
	await ui.wait(0.45)
	Sfx.play("swing", -2.0, 0.8)
	await ui.wait(0.45)
	Sfx.play("clang", -7.0, 1.35)
	world.changed[LOW_HOOK] = LOW_HOOK + "_lina"
	world.set_camera(LOW_HOOK)
	hero.play("idle", 1.0, 0.3)
	await ui.wait(0.7)
	Sfx.play("pry", -9.0, 1.5)
	await ui.wait(0.9)
	await _main.fade(0.0, 0.5)
	for i in 4:
		Sfx.play_any("step_wood", 3, -6.0)
		Sfx.play("heave", -9.0, randf_range(0.95, 1.1))
		await ui.wait(0.42)
	world.changed.erase(LOW_HOOK)
	Game.flags["climbed"] = true
	_main._done("balcony")
	var start: Array = World.data()["rooms"][HOME]["start"]
	world.move_player(Vector2(start[0], start[1]), PI)
	_main._end_scene()
	world._choose_camera()
	bars.queue_free()
	Sfx.play("glass", -16.0, 1.2)
	await _main.fade(1.0, 0.6)
	_main._freeze()
	await ui.say(Story.LINES["balcony_up"])
	Game.save_checkpoint(hero.position, hero.yaw)


## Pierwszy pająk: najpierw widać koloratkę, potem coś schodzi na nici za plecami Marka.
func _spider_comes_down() -> void:
	var world: World = _main.world
	var ui: Ui = _main.ui
	var hero := world.player
	_main._busy = true
	Game.flags[SPIDER] = true
	var bars := ui.bars()
	hero.visible = false
	_main._scene("ksg_cialo")
	await ui.wait(0.6)
	await ui.caption(Story.LINES["collar"][0], 2.4)
	Sfx.play("spider_tap1", -8.0, 0.8)
	await ui.wait(0.35)
	Sfx.play("spider_tap2", -6.0, 0.8)
	await ui.wait(0.5)
	var stands := World.in_room(HOME, STANDS)
	hero.position = Vector3(stands.x, 0, stands.y)
	var body := World.in_room(HOME, BODY)
	hero.yaw = atan2(body.x - stands.x, body.y - stands.y)
	hero.reset_physics_interpolation()
	hero.visible = true
	_main._scene("ksg_za_plecami")
	Game.flags["met_spider"] = true
	var at := World.in_room(HOME, BEHIND)
	var spider := _main._add_enemy("spider", SPIDER + "_0", at, 0.0, "still") as Spider
	if spider == null:  # już kiedyś zginął
		bars.queue_free()
		_main._end_scene()
		_main._busy = false
		return
	spider.set_physics_process(false)
	var thread := _thread(world)
	var low := 1.0
	var hang := func(y: float) -> void:
		spider.hang(Vector3(at.x, y, at.y), stands)
		thread.position = Vector3(at.x, (y + ATTIC + 0.6) / 2.0, at.y)
		(thread.mesh as BoxMesh).size.y = ATTIC + 0.6 - y
	hang.call(ATTIC)
	spider.reset_physics_interpolation()
	spider.play("dead", 1.0, 0.0)  # zwinięty mieści się w dziurze, rozłożone nogi przechodziłyby przez deski
	for k in 90:
		var t := (k + 1) / 90.0
		var y := lerpf(ATTIC, low, t * t * (3.0 - 2.0 * t))
		hang.call(y)
		if y < UNFOLDS:
			spider.play("idle", 0.6, 0.7)
		spider.animate(_main.get_process_delta_time())
		if k in [18, 45, 66]:
			Sfx.play_any("spider_tap", 3, -9.0)
		await ui.wait(0.026)
	Sfx.play("spider_hiss", -3.0, 0.9)
	await ui.wait(0.35)
	hero.turn_towards(Vector3(at.x, 0, at.y), PI)
	Sfx.play("sting", -4.0)
	await ui.wait(0.5)
	thread.queue_free()
	for k in 7:
		spider.drop(Vector3(at.x, low, at.y), atan2(stands.x - at.x, stands.y - at.y), (k + 1) / 7.0)
		await ui.wait(0.026)
	spider.land(atan2(stands.x - at.x, stands.y - at.y))
	Sfx.play("thud", -4.0, 1.3)
	spider.set_physics_process(true)
	spider.provoke()
	await ui.wait(1.0)
	_main._end_scene()
	world._choose_camera()
	bars.queue_free()
	_main._busy = false


func _thread(world: World) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(0.008, 1.0, 0.008)
	m.mesh = box
	var skin := StandardMaterial3D.new()
	skin.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	skin.albedo_color = Color(0.55, 0.55, 0.52)
	m.material_override = skin
	world.add_child(m)
	return m


## Rygiel jest od strony schodów, więc pierwszy raz odsuwa się go z góry.
func bolt() -> void:
	if Game.flags.get("open_priest_stairs", false):
		return
	await _main.ui.say(Story.LINES["bolt"])
	Sfx.play("unlock", 0.0, 0.7)
	await _main.ui.wait(0.4)
	Game.flags["open_priest_stairs"] = true


func casket() -> void:
	var ui: Ui = _main.ui
	if Game.flags.get("casket", false):
		await ui.say(Story.LOOK["casket_empty"])
		return
	if not Game.flags.get("casket_open", false):
		await _show("ksg_kasetka")
		_main._freeze()
		await ui.say(Story.LOOK["casket"])
		Game.flags["seen_casket"] = true
		var solved := await ui.casket()
		await _hide()
		if not solved:
			return
		Game.flags["casket_open"] = true
		_main._repaint()
	_main._freeze()
	await ui.say(Story.LOOK["casket_take"])
	await _main._take("casket", "church_key", 1)


## Zbliżenie na znak na grobie: deska z bliska i jedna kwestia.
func grave(spot: Dictionary) -> void:
	await _show(spot["camera"])
	_main._freeze()
	await _main.ui.say(Story.LOOK[spot["id"]])
	Game.flags[spot["id"]] = true
	await _hide()


func _show(camera: String) -> void:
	await _main.fade(0.0, 0.3)
	_main.world.player.visible = false
	_main.world.camera_locked = true
	_main.world.set_camera(camera)
	await _main.fade(1.0, 0.4)


func _hide() -> void:
	await _main.fade(0.0, 0.3)
	_main.world.player.visible = true
	_main._free_camera()
	await _main._thaw()
	await _main.fade(1.0, 0.35)
