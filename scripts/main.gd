extends Control
## Przebieg gry: tytuł, wstęp, port, brama, miasteczko, zakończenie.
## Wszystko rysuje się w 320x240, a na końcu przechodzi przez shaders/screen.gdshader.

const DOOR_FRAMES := 40

var world: World
var ui: Ui

var _view: SubViewport
var _screen: TextureRect
var _shader: ShaderMaterial
var _fade := 0.0
var _busy := false
var _leave := ""  # "dead", "end" albo "title"


func _ready() -> void:
	RenderingServer.set_default_clear_color(Color.BLACK)
	_view = SubViewport.new()
	_view.size = Vector2i(320, 240)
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


func _process(_delta: float) -> void:
	_shader.set_shader_parameter("fade", _fade)
	_shader.set_shader_parameter("crt", Game.crt)
	if world == null or world.player == null or _busy:
		return
	if world.player.state == Player.State.DEAD:
		return
	if world.player.state == Player.State.FREE:
		if Input.is_action_just_pressed("inventory"):
			_inventory()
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
		await _title()
		await _intro()
		Game.reset()
		await _play("port")
		while _leave == "dead":
			await _game_over()
			Game.restore_checkpoint()
			await _play(Game.checkpoint["room"])
		if _leave == "end":
			await _ending()


# ------------------------------------------------------------------- tytuł ---
func _title() -> void:
	_fade = 0.0
	Sfx.ambience("amb_port", -12.0)
	Sfx.music("music_title", -3.0)
	ui.picture(ui, "res://assets/backgrounds/tytul.png", Vector2.ZERO).modulate = Color(0.58, 0.58, 0.62)
	ui.picture(ui, "res://assets/ui/logo.png", Vector2(32, 24))
	ui.label(ui, "SALT TOWN", Rect2(0, 112, 320, 16), Ui.CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	ui.label(ui, "demo 0.1", Rect2(200, 222, 114, 16), Ui.DIM, HORIZONTAL_ALIGNMENT_RIGHT)
	fade(1.0, 1.5)
	var at := 0
	while true:
		at = await ui.menu(func() -> Array: return ["NOWA GRA", "OPCJE", "STEROWANIE", "WYJŚCIE"], Vector2(0, 150), at, false)
		match at:
			0: break
			1: await _options()
			2: await _controls()
			3:
				await fade(0.0, 0.5)
				get_tree().quit()
	Sfx.play("gunshot", -8.0, 0.7)
	Sfx.music("")
	await fade(0.0, 1.4)
	_clear_ui()


func _options() -> void:
	var shade := ui.black()
	shade.color = Color(0, 0, 0, 0.82)
	var names := func() -> Array:
		return [
			"STEROWANIE: < %s >" % ("NOWOCZESNE" if Game.modern_controls else "KLASYCZNE"),
			"FILTR CRT: < %s >" % ("TAK" if Game.crt else "NIE"),
			"PEŁNY EKRAN: < %s >" % ("TAK" if Game.fullscreen else "NIE"),
			"GŁOŚNOŚĆ: < %d >" % Game.volume,
			"WRÓĆ",
		]
	var change := func(i: int, side: int) -> void:
		match i:
			0: Game.modern_controls = not Game.modern_controls
			1: Game.crt = not Game.crt
			2: Game.fullscreen = not Game.fullscreen
			3: Game.volume = clampi(Game.volume + side, 0, 10)
		Game.apply_settings()
	var at := 0
	while true:
		at = await ui.menu(names, Vector2(0, 76), maxi(at, 0), true, change)
		if at in [-1, 4]:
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
func _play(room: String) -> void:
	_leave = ""
	Game.save_checkpoint(room)
	world = World.new()
	_view.add_child(world)
	world.build(room)
	world.interacted.connect(_on_interact)
	world.player_died.connect(func() -> void: _leave = "dead")
	for spot: Dictionary in Story.SPOTS[room]:
		var s := spot.duplicate()
		s["spark"] = s.get("spark", false) and not Game.flags.get(s["id"], false)
		world.add_spot(s)
	if room == "port":
		world.add_corpse("dockworker", "sit", Vector2(8.45, -3.98), 0.0)
		world.add_player(Vector2(0.3, 21.8), 180.0)
		Sfx.ambience("amb_port", -5.0)
	else:
		world.add_corpse("townsman", "lie", Vector2(9.75, -14.35), 0.0)
		world.add_zombie(Vector2(9.05, -15.35), 95.0)
		world.add_player(Vector2(0.0, -5.6), 180.0)
		world.zombie_awake.connect(func() -> void: Game.flags["awake"] = true)
		world.zombie_dead.connect(func() -> void: Sfx.music(""))
		Sfx.ambience("amb_town", -3.0)
	await fade(1.0, 0.9)
	if room == "port":
		_busy = true
		_freeze()
		await ui.wait(0.6)
		await ui.say(["Salt Town. Nareszcie.", "Port pełen latarni, a na nabrzeżu ani żywej duszy."])
		await _thaw()
		_busy = false
	while _leave == "":
		if room == "town" and world.zombie.state == Zombie.State.FEEDING and world.player.position.x > 3.9 and world.player.position.z > -17.0:
			await _meet_zombie()
		elif room == "town" and Game.flags.get("awake", false):
			Sfx.music("music_danger" if world.zombie.alive() else "", -7.0)
		await get_tree().process_frame
	if _leave == "dead":
		await ui.wait(2.6)
	Sfx.music("")
	if _leave == "town":
		_drop_world()
		await _play("town")
		return
	await fade(0.0, 1.0 if _leave != "end" else 2.5)
	_drop_world()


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
	var z := world.zombie
	world.player.state = Player.State.SCRIPTED
	world.player.play("idle", 1.0, 0.2)
	world.camera_locked = true
	world.set_camera("zaulek_zblizenie")
	for i in 3:
		Sfx.play("bite", -4.0, randf_range(0.8, 1.0))
		await ui.wait(0.45)
	z.play("turn_head", 1.0, 0.2)
	await ui.wait(1.3)
	Sfx.play("sting", -2.0)
	await ui.wait(1.7)
	Sfx.play("zombie_idle1")
	world.camera_locked = false
	world.camera_name = ""
	z.rise()
	Game.flags["awake"] = true
	await ui.wait(1.0)
	world.player.state = Player.State.FREE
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
	match id:
		"journal":
			if Game.flags.get("journal", false):
				await ui.say(Story.LOOK["journal_empty"])
			else:
				await ui.say(Story.LOOK["journal_first"])
				await ui.read(Story.JOURNAL_TITLE, Story.JOURNAL)
				if await _take(id, "gate_key", 1):
					Game.give("journal")
		"sailor":
			await ui.say(Story.LOOK["sailor"] if not Game.flags.get(id, false) else Story.LOOK["sailor_empty"])
			if not Game.flags.get(id, false):
				await ui.say(Story.LOOK["sailor_gun"])
				if await _take(id, "revolver", 1):
					Game.loaded = 5
					Game.give("ammo", 6)
					await ui.say(["W kieszeni znajduję jeszcze sześć nabojów.", "Celowanie: Ctrl lub prawy przycisk myszy.\nStrzał: E, Spacja lub lewy przycisk myszy."])
		"bandage":
			if Game.flags.get(id, false):
				await ui.say(Story.LOOK["bandage_empty"])
			else:
				await ui.say(Story.LOOK["bandage"])
				await _take(id, "bandage", 1)
		"townsman":
			if world.zombie.alive():
				await _thaw()
				_busy = false
				return
			await ui.say(Story.LOOK["townsman"])
			if not Game.flags.get(id, false):
				await ui.say(Story.LOOK["townsman_ammo"])
				await _take(id, "ammo", 8)
		"port_gate":
			if not Game.has("gate_key"):
				Sfx.play("locked")
				await ui.say(Story.LOOK["gate_locked"])
			elif not Game.has("revolver"):
				await ui.say(Story.LOOK["gate_unarmed"])
			elif await ui.ask("Użyć klucza do bramy?"):
				Game.take("gate_key")
				await _through_gate()
				return
		"church":
			if world.zombie.alive() and world.zombie.dangerous() and world.zombie.global_position.distance_to(world.player.global_position) < 9.0:
				await ui.say(Story.LOOK["church_zombie"])
			else:
				await ui.say(Story.LOOK["church"])
				if await ui.ask("Wejść do środka?"):
					Sfx.play("bell")
					await ui.wait(2.4)
					await ui.say(["Dzwon...?\nPrzecież nikogo tu nie ma."])
					Sfx.play("bell", 0.0, 0.94)
					_leave = "end"
		_:
			if id in ["office", "warehouse", "town_gate", "town_hall", "tavern"]:
				Sfx.play("locked", -4.0)
			await ui.say(Story.LOOK[id])
	await _thaw()
	_busy = _leave != ""


func _take(id: String, item: String, amount: int) -> bool:
	if not await ui.offer(item, amount):
		return false
	Game.give(item, amount)
	Game.flags[id] = true
	if world._sparks.has(id):
		world._sparks[id].queue_free()
		world._sparks.erase(id)
	return true


## Animacja bramy na czarnym tle, jak drzwi w Resident Evil.
func _through_gate() -> void:
	await fade(0.0, 0.5)
	Sfx.ambience("")
	var frames: Array[Texture2D] = []
	for i in DOOR_FRAMES:
		frames.append(load("res://assets/door/gate_%02d.png" % i))
	ui.black()
	var t := ui.picture(ui, "res://assets/door/gate_00.png", Vector2.ZERO)
	Sfx.play("gate")
	await fade(1.0, 0.4)
	for f in frames:
		t.texture = f
		await ui.wait(1.0 / 13.0)
	await fade(0.0, 0.4)
	_clear_ui()
	_leave = "town"


func _game_over() -> void:
	ui.black()
	ui.label(ui, "NIE ŻYJESZ", Rect2(0, 100, 320, 16), Ui.RED, HORIZONTAL_ALIGNMENT_CENTER)
	Sfx.ambience("")
	await fade(1.0, 1.2)
	await _any_key(4.0)
	await fade(0.0, 0.8)
	_clear_ui()


func _ending() -> void:
	Sfx.ambience("amb_town", -10.0)
	ui.black()
	var l := ui.label(ui, "", Rect2(20, 92, 280, 80), Ui.CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	for page in ["W środku nie było nikogo.\nTylko sól, usypana w równy krąg...", "...i schody prowadzące w dół.", "KONIEC DEMA\n\nDziękuję za grę w REKT."]:
		l.text = page
		if page.begins_with("KONIEC"):
			l.add_theme_color_override("font_color", Ui.RED)
			Sfx.play("bell", -4.0, 0.84)
		await fade(1.0, 1.2)
		await _any_key(5.0 if not page.begins_with("KONIEC") else 12.0)
		await fade(0.0, 0.9)
	_clear_ui()


func _any_key(seconds: float) -> void:
	var t := 0.0
	await ui.frame()
	while t < seconds and not Input.is_action_just_pressed("action") and not Input.is_action_just_pressed("cancel"):
		t += get_process_delta_time()
		await ui.frame()
