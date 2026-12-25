extends Control
## Przebieg gry: tytuł, wstęp i swobodne chodzenie po Salt Town.
## Tła i napisy mają 320x240, postacie 640x480 (jak w pecetowym Resident Evil 2) albo też 320x240.
## Na końcu wszystko przechodzi przez shaders/screen.gdshader.

var world: World
var ui: Ui

var _view: SubViewport
var _screen: TextureRect
var _shader: ShaderMaterial
var _fade := 0.0
var _busy := false
var _leave := ""  # "dead" albo "title"


func _ready() -> void:
	RenderingServer.set_default_clear_color(Color.BLACK)
	_view = SubViewport.new()
	_view.size_2d_override = Vector2i(320, 240)
	_view.size_2d_override_stretch = true
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_view.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	_view.msaa_3d = Viewport.MSAA_DISABLED
	_view.audio_listener_enable_3d = false
	add_child(_view)
	_screen = TextureRect.new()
	_screen.texture = _view.get_texture()
	_screen.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_screen.stretch_mode = TextureRect.STRETCH_SCALE
	_shader = ShaderMaterial.new()
	_shader.shader = preload("res://shaders/screen.gdshader")
	_shader.set_shader_parameter("source", _view.get_texture())
	_screen.material = _shader
	add_child(_screen)
	var layer := CanvasLayer.new()
	_view.add_child(layer)
	ui = Ui.new()
	layer.add_child(ui)
	resized.connect(_fit)
	_fit()
	_run()


## Obraz zawsze 4:3, czarne pasy po bokach.
func _fit() -> void:
	var s := minf(size.x / 4.0, size.y / 3.0)
	_screen.size = Vector2(s * 4.0, s * 3.0).floor()
	_screen.position = ((size - _screen.size) / 2.0).floor()


func _process(delta: float) -> void:
	_shader.set_shader_parameter("fade", _fade)
	_shader.set_shader_parameter("crt", Game.crt)
	var pixels := Vector2i(640, 480) if Game.sharp else Vector2i(320, 240)
	if _view.size != pixels:
		_view.size = pixels
		_shader.set_shader_parameter("resolution", Vector2(pixels))
	if world and _leave == "":
		Game.played += delta
	if world == null or world.player == null or _busy:
		return
	if world.player.state == Player.State.DEAD:
		return
	if world.player.state == Player.State.FREE:
		if Input.is_action_just_pressed("inventory"):
			_inventory()
		elif Input.is_action_just_pressed("map"):
			_map()
		elif Input.is_action_just_pressed("cancel"):
			_pause()


func fade(to: float, seconds: float) -> void:
	var t := create_tween()
	t.tween_property(self, "_fade", to, seconds)
	await t.finished


func _clear_ui() -> void:
	for n in ui.get_children():
		n.queue_free()


func _run() -> void:
	await get_tree().process_frame
	while true:
		if await _title():
			await _intro()
			Game.reset()
		await _play()
		while _leave == "dead" and await _game_over():
			await _play()


# ------------------------------------------------------------------- tytuł ---
## Zwraca true, gdy zaczyna się nowa gra, a false po wczytaniu zapisu.
func _title() -> bool:
	_fade = 0.0
	Sfx.ambience("amb_port", -12.0)
	Sfx.music("music_title", -3.0)
	ui.picture(ui, "res://assets/backgrounds/tytul.png", Vector2.ZERO).modulate = Color(0.58, 0.58, 0.62)
	ui.picture(ui, "res://assets/ui/logo.png", Vector2(32, 24))
	ui.label(ui, "SALT TOWN", Rect2(0, 112, 320, 16), Ui.CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	ui.label(ui, "demo 0.6", Rect2(200, 222, 114, 16), Ui.DIM, HORIZONTAL_ALIGNMENT_RIGHT)
	fade(1.0, 1.5)
	var fresh := true
	var entries := ["NOWA GRA", "WCZYTAJ GRĘ", "OPCJE", "STEROWANIE", "WYJŚCIE"]
	if not Game.any_save():
		entries.erase("WCZYTAJ GRĘ")
	var at := entries.size() - 4  # gdy jest zapis, od razu wskazuje wczytanie
	while true:
		at = await ui.menu(func() -> Array: return entries, Vector2(0, 144), at, false)
		match entries[at]:
			"NOWA GRA": break
			"WCZYTAJ GRĘ":
				if await _load_menu():
					fresh = false
					break
			"OPCJE": await _options()
			"STEROWANIE": await _controls()
			"WYJŚCIE":
				await fade(0.0, 0.5)
				get_tree().quit()
	Sfx.play("gunshot", -8.0, 0.7)
	Sfx.music("")
	await fade(0.0, 1.4)
	_clear_ui()
	return fresh


func _load_menu() -> bool:
	var slot := await ui.slots("WCZYTAJ GRĘ", false)
	return slot > 0 and Game.load_game(slot)


func _options() -> void:
	var shade := ui.black()
	shade.color = Color(0, 0, 0, 0.82)
	var names := func() -> Array:
		return [
			"STEROWANIE: < %s >" % ("NOWOCZESNE" if Game.modern_controls else "KLASYCZNE"),
			"POSTACIE: < %s >" % ("OSTRE" if Game.sharp else "PIKSELOWE"),
			"FILTR CRT: < %s >" % ("TAK" if Game.crt else "NIE"),
			"PEŁNY EKRAN: < %s >" % ("TAK" if Game.fullscreen else "NIE"),
			"GŁOŚNOŚĆ: < %d >" % Game.volume,
			"WRÓĆ",
		]
	var change := func(i: int, side: int) -> void:
		match i:
			0: Game.modern_controls = not Game.modern_controls
			1: Game.sharp = not Game.sharp
			2: Game.crt = not Game.crt
			3: Game.fullscreen = not Game.fullscreen
			4: Game.volume = clampi(Game.volume + side, 0, 10)
		Game.apply_settings()
	var at := 0
	while true:
		at = await ui.menu(names, Vector2(0, 70), maxi(at, 0), true, change)
		if at in [-1, 5]:
			break
		change.call(at, 1)
	Game.save_settings()
	shade.queue_free()


func _controls() -> void:
	var shade := ui.black()
	shade.color = Color(0, 0, 0, 0.82)
	var l := ui.label(ui, Story.CONTROLS_MODERN if Game.modern_controls else Story.CONTROLS_TANK, Rect2(24, 50, 280, 150))
	await ui.frame()
	while not (Input.is_action_just_pressed("action") or Input.is_action_just_pressed("cancel")):
		await ui.frame()
	Sfx.play("ui_back")
	l.queue_free()
	shade.queue_free()
	await ui.frame()


func _intro() -> void:
	ui.black()
	var l := ui.label(ui, "", Rect2(30, 88, 260, 80), Ui.CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	Sfx.ambience("amb_port", -8.0)
	for page: String in Story.INTRO:
		l.text = page
		await fade(1.0, 0.8)
		var t := 0.0
		while t < 1.6 + page.length() * 0.045 and not Input.is_action_just_pressed("action"):
			t += get_process_delta_time()
			await ui.frame()
		if Input.is_action_just_pressed("cancel"):
			break
		await fade(0.0, 0.5)
	_clear_ui()
	await ui.frame()


# --------------------------------------------------------------- rozgrywka ---
func _play() -> void:
	_leave = ""
	var fresh := Game.checkpoint.is_empty()
	world = World.new()
	_view.add_child(world)
	world.build()
	world.interacted.connect(_on_interact)
	world.place_found.connect(_on_place)
	world.player_died.connect(func() -> void: _leave = "dead")
	for spot: Dictionary in Story.SPOTS:
		var s := spot.duplicate()
		s["at"] = World.px(s["px"])
		s["spark"] = s.get("spark", false) and not Game.flags.get(s["id"], false)
		world.add_spot(s)
	for room: String in Story.ROOMS:
		for spot: Dictionary in Story.ROOMS[room]["spots"]:
			var s := spot.duplicate()
			s["at"] = World.in_room(room, s["at"])
			s["room"] = room
			world.add_spot(s)
	world.add_corpse("dockworker", "sit", World.px(Vector2(566, 648.6)), 0.0)
	world.add_corpse("townsman", "lie", World.px(Vector2(757.75, 538)), 180.0)
	for i in Story.ZOMBIES.size():
		if not Game.flags.get("dead_%d" % i, false):
			var feeding: bool = i == 0 and not Game.flags.get("awake", false)
			world.add_zombie(str(i), World.px(Story.ZOMBIES[i]), -89.0 if i == 0 else randf_range(-180, 180), feeding)
	if fresh:
		var at := World.px(Story.START)
		Game.save_checkpoint(Vector3(at.x, 0, at.y), PI / 2.0)
	world.add_player(Game.checkpoint["at"], Game.checkpoint["yaw"])
	await fade(1.0, 0.9)
	if fresh:
		_busy = true
		_freeze()
		await ui.wait(0.6)
		await ui.say(Story.ARRIVAL)
		await _thaw()
		_busy = false
	while _leave == "":
		_atmosphere()
		if not Game.flags.get("awake", false) and _sees_feeding():
			await _meet_zombie()
		await get_tree().process_frame
	if _leave == "dead":
		await ui.wait(2.6)
	Sfx.music("")
	await fade(0.0, 1.0)
	_drop_world()


## Przy brzegu słychać wodę, dalej wiatr. Muzyka wchodzi, gdy coś idzie za graczem.
## W bezpiecznym pokoju trzaska ogień i gra spokojna muzyka.
func _atmosphere() -> void:
	if not World.room_at(world.player.position).is_empty():
		Sfx.ambience("amb_room", -6.0)
		Sfx.music("music_safe", -11.0)
		return
	var x := World.map_px(world.player.position).x
	Sfx.ambience("amb_port" if x < 585.0 else "amb_town", -5.0 if x < 585.0 else -3.0)
	Sfx.music("music_danger" if world.in_danger() else "", -7.0)


func _sees_feeding() -> bool:
	for z in world.zombies:
		if z.state == Zombie.State.FEEDING:
			return z.global_position.distance_to(world.player.global_position) < 5.0
	return false


func _drop_world() -> void:
	if world:
		world.queue_free()
		world = null
	_busy = false


func _freeze() -> void:
	if world:
		world.process_mode = Node.PROCESS_MODE_DISABLED


## Dwa kroki fizyki zwłoki, żeby klawisz zamykający okno nie uruchomił od razu kolejnej akcji.
func _thaw() -> void:
	await get_tree().physics_frame
	await get_tree().physics_frame
	if world:
		world.process_mode = Node.PROCESS_MODE_INHERIT


## Pierwsze spotkanie: cięcie na zbliżenie, zombie powoli odwraca głowę.
func _meet_zombie() -> void:
	_busy = true
	var z: Zombie = world.zombies.filter(func(o: Zombie) -> bool: return o.state == Zombie.State.FEEDING)[0]
	world.player.state = Player.State.SCRIPTED
	world.player.play("idle", 1.0, 0.2)
	world.camera_locked = true
	world.set_camera("altanka_zblizenie")
	for i in 3:
		Sfx.play("bite", -4.0, randf_range(0.8, 1.0))
		await ui.wait(0.45)
	z.play("turn_head", 1.0, 0.2)
	await ui.wait(1.3)
	Sfx.play("sting", -2.0)
	await ui.wait(1.7)
	Sfx.play("zombie_idle1")
	_free_camera()
	z.rise()
	Game.flags["awake"] = true
	await ui.wait(1.0)
	world.player.state = Player.State.FREE
	_busy = false


func _free_camera() -> void:
	world.camera_locked = false
	world.camera_name = ""


func _on_place(number: int) -> void:
	Sfx.play("pickup", -8.0, 0.7)
	ui.toast("%s\n%d z %d miejsc" % [Story.PLACES[number]["name"], Game.places_found(), Story.PLACES.size()])
	if not world.in_danger():
		Game.save_checkpoint(world.player.position, world.player.yaw)


func _map() -> void:
	_busy = true
	_freeze()
	await ui.town_map(World.map_px(world.player.position), world.player.yaw)
	await _thaw()
	_busy = false


func _inventory() -> void:
	_busy = true
	_freeze()
	while await ui.inventory() == "journal":
		await ui.read(Story.JOURNAL_TITLE, Story.JOURNAL)
	await _thaw()
	_busy = false


func _pause() -> void:
	_busy = true
	_freeze()
	var shade := ui.black()
	shade.color = Color(0, 0, 0, 0.7)
	var at := 0
	while true:
		at = await ui.menu(func() -> Array: return ["WRÓĆ DO GRY", "OPCJE", "STEROWANIE", "EKRAN TYTUŁOWY"], Vector2(0, 86), maxi(at, 0))
		if at == 1:
			await _options()
		elif at == 2:
			await _controls()
		else:
			break
	shade.queue_free()
	if at == 3:
		_leave = "title"
	await _thaw()
	_busy = at == 3


func _on_interact(spot: Dictionary) -> void:
	if _busy:
		return
	_busy = true
	world.player.play("idle", 1.0, 0.1)
	_freeze()
	var id: String = spot["id"]
	if spot.has("boat"):
		await ui.say(Story.LOOK[id])
		if await ui.ask("Popłynąć na wyspę?" if id == "boat" else "Wrócić do miasteczka?"):
			await _sail(id == "boat")
	elif spot.has("door"):
		if not Game.flags.get(id, false):
			await ui.say(Story.LOOK[id])
			Game.flags[id] = true
		var inside: Dictionary = World.data()["rooms"][spot["door"]]
		await _through_door(Vector2(inside["start"][0], inside["start"][1]), PI)
	elif spot.has("exit"):
		var home: Dictionary = Story.ROOMS[spot["room"]]
		await _through_door(World.px(home["back"]), home["back_yaw"])
	elif id == "trunk":
		if not Game.flags.get(id, false):
			Game.flags[id] = true
			await ui.say(Story.LOOK[id])
		await ui.trunk()
		world.player.gun.visible = Game.has("revolver")
	elif id == "bed":
		if await ui.ask("Położyć się i zapisać grę?"):
			await _sleep(Story.ROOMS[spot["room"]])
	elif id == "journal":
		if Game.flags.get(id, false):
			await ui.say(Story.LOOK["journal_empty"])
		else:
			await ui.say(Story.LOOK["journal"])
			await ui.read(Story.JOURNAL_TITLE, Story.JOURNAL)
			await _take(id, "journal", 1)
	elif spot.has("item"):
		var taken: bool = Game.flags.get(id, false)
		await ui.say(Story.LOOK["sailor_empty"] if taken and id == "sailor" else Story.LOOK[id])
		if not taken:
			await ui.say(Story.LOOK[id + "_take"])
			if await _take(id, spot["item"], spot.get("amount", 1)) and id == "sailor":
				Game.loaded = 5
				Game.give("ammo", 6)
				await ui.say(["W kieszeni znajduję jeszcze sześć nabojów.", "Celowanie: Ctrl lub prawy przycisk myszy.\nStrzał: E, Spacja lub lewy przycisk myszy."])
	else:
		if spot.get("sound", false):
			Sfx.play("locked", -4.0)
		await ui.say(Story.LOOK[id])
	if not (spot.has("boat") or spot.has("room")) and Game.places_found() == Story.PLACES.size() and not Game.flags.get("all_found", false):
		Game.flags["all_found"] = true
		Sfx.play("bell")
		await ui.say(Story.ALL_FOUND)
	await _thaw()
	_busy = false


func _through_door(to: Vector2, yaw: float) -> void:
	await fade(0.0, 0.35)
	var dark := ui.black()
	_fade = 1.0
	await ui.door()
	world.move_player(to, yaw)
	_fade = 0.0
	dark.queue_free()
	await _thaw()
	Sfx.play("door_shut", -4.0)
	await fade(1.0, 0.5)


## Sen przy świecy i zapis gry.
func _sleep(home: Dictionary) -> void:
	var slot := await ui.slots("ZAPISZ GRĘ", true)
	if slot == 0:
		return
	await fade(0.0, 0.6)
	var p := world.player
	var beside := p.position
	var facing := p.yaw
	var room: Vector3 = p.position  # łóżko leży względem środka pokoju
	for r: Dictionary in World.data()["rooms"].values():
		if World.vec(r["offset"]).distance_to(p.position) < World.ROOM_SIZE:
			room = World.vec(r["offset"])
	var bed: Vector3 = home["pillow"]
	p.process_mode = Node.PROCESS_MODE_DISABLED
	p.position = room + bed
	p.yaw = home["pillow_yaw"]
	p.gun.visible = false
	p.play("sleep", 1.0, 0.0, true)
	p.animate(1.0)
	world.camera_locked = true
	world.set_camera(home["bed_camera"])
	await _thaw()
	Sfx.play("bed", -4.0)
	await fade(1.0, 1.0)
	await ui.wait(1.2)
	var ok := Game.save_game(slot, home["name"], beside, facing)
	if ok:
		Sfx.play("saved", -3.0)
	ui.toast("Gra zapisana." if ok else "Nie udało się zapisać gry.")
	await ui.wait(2.2)
	await fade(0.0, 0.9)
	p.position = beside
	p.yaw = facing
	p.gun.visible = Game.has("revolver")
	p.play("idle", 1.0, 0.0, true)
	p.process_mode = Node.PROCESS_MODE_INHERIT
	_free_camera()
	await _thaw()
	await fade(1.0, 0.7)


## Przeprawa łódką. Za pierwszym razem kamera pokazuje krzyż.
func _sail(to_island: bool) -> void:
	await fade(0.0, 0.7)
	Sfx.play("row", -3.0)
	await ui.wait(3.8)
	var at := World.px(Story.LANDING if to_island else Story.PIER)
	var p := world.player
	p.position = Vector3(at.x, 0, at.y)
	p.yaw = -PI / 2.0 if to_island else PI / 2.0
	var first: bool = to_island and not Game.flags.get("island_seen", false)
	world.camera_name = ""
	if first:
		Game.flags["island_seen"] = true
		world.camera_locked = true
		world.set_camera("wyspa_krzyz")
	await _thaw()
	await fade(1.0, 0.9)
	if first:
		p.state = Player.State.SCRIPTED
		Sfx.play("bell", -6.0, 0.7)
		await ui.wait(3.4)
		_free_camera()
		p.state = Player.State.FREE


func _take(id: String, item: String, amount: int) -> bool:
	if not await ui.offer(item, amount):
		return false
	Game.give(item, amount)
	Game.flags[id] = true
	if world._sparks.has(id):
		world._sparks[id].queue_free()
		world._sparks.erase(id)
	return true


## Zwraca true, gdy gra ma ruszyć dalej: z ostatniego punktu albo z zapisu.
func _game_over() -> bool:
	ui.black()
	ui.label(ui, "NIE ŻYJESZ", Rect2(0, 100, 320, 16), Ui.RED, HORIZONTAL_ALIGNMENT_CENTER)
	Sfx.ambience("")
	await fade(1.0, 1.2)
	var entries := ["OSTATNI PUNKT", "WCZYTAJ GRĘ", "EKRAN TYTUŁOWY"]
	if not Game.any_save():
		entries.erase("WCZYTAJ GRĘ")
	var at := 0
	while true:
		at = await ui.menu(func() -> Array: return entries, Vector2(0, 150), at, false)
		if entries[at] != "WCZYTAJ GRĘ" or await _load_menu():
			break
	if entries[at] == "OSTATNI PUNKT":
		Game.restore_checkpoint()
	await fade(0.0, 0.8)
	_clear_ui()
	return entries[at] != "EKRAN TYTUŁOWY"
