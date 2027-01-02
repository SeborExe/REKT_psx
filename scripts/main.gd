extends Control
## Przebieg gry: tytuł, wstęp i swobodne chodzenie po Salt Town.
## Tła i napisy mają 320x240, postacie 640x480 (jak w pecetowym Resident Evil 2) albo też 320x240.
## Na końcu wszystko przechodzi przez shaders/screen.gdshader.

const BACKROOM := Vector2(3.15, -2.35)  # tu staje rzeźnik, gdy wyjdzie z zaplecza sklepu
const HUB := Vector3(-0.07, 1.00, 0.245)  # piasta wielkiego koła na wieży: x, wysokość i y w pokoju. Tu wisi medalion, dopóki zegar stoi
const FURNACE_MOUTHS := [Vector2(3.9, 2.75), Vector2(7.9, 2.75)]  # tu wypełzają z pieców
const GRATE := 11       # tyle klatek ma podnoszenie kraty, a tyle spadanie windy
const LIFT := 14
const SLIDE := 12       # tyle klatek przesuwa się tablica w ratuszu (tools/blender/town.py)
const SHARDS := 10      # tyle klatek leci szkło z okna wieży
const TURN := 8         # po tylu klatkach koła zegara i dzwon są znów na swoich miejscach
const LAST_MEDAL := 3  # ten kończy demo
## Zdarzenie: ujęcia, które po nim wyglądają inaczej.
const CHANGES := {
	"tower_window": {"wieza_tarcza": "wieza_tarcza_szklo", "wieza_warsztat": "wieza_warsztat_szklo", "wieza_okno": "wieza_okno_szklo"},  # przed mechanizmem, bo wygrywa wersja, która stoi wyżej
	"clock_runs": {  # stoi przed resztą, bo z kilku wersji ujęcia wygrywa ta, która jest tu wcześniej, a te mają już i krzyże, i odsuniętą tablicę
		"wieza_tarcza": "wieza_tarcza_po", "wieza_warsztat": "wieza_warsztat_po", "wieza_mechanizm": "wieza_mechanizm_po",
		"rat_drzwi": "rat_drzwi_wylom", "ratusz": "ratusz_wylom", "plac_wschod": "plac_wschod_wylom", "molo": "molo_wylom", "pomost": "pomost_wylom",
	},
	"dolls_done": {"wkat_domek": "wkat_domek_po", "wkat_lalki": "wkat_lalki_po"},
	"rifle": {"wgab_szyba": "wgab_szyba_po"},
	"barricade_fell": {"wsch_podest": "wsch_podest_zej", "wsch_podest_e": "wsch_podest_e_zej", "wsch_schody": "wsch_schody_zej", "willa_hol": "willa_hol_zej", "willa_schody_w": "willa_schody_w_zej", "willa_schody_e": "willa_schody_e_zej"},
	"backroom": {"sklep_srodek": "sklep_srodek_po", "sklep_zaplecze": "sklep_zaplecze_po"},
	"refuge_pens": {"schron_lozko": "schron_lozko_po", "schron_piec": "schron_piec_po"},
	"suitcases": {"molo": "molo_krzyz", "molo_dom": "molo_dom_krzyz", "pomost": "pomost_krzyz", "plac_fontanna": "plac_fontanna_krzyz", "plac_poludnie_2": "plac_poludnie_2_krzyz", "plac_zachod": "plac_zachod_krzyz"},
	"hand": {"dziewiatka": "dziewiatka_krzyz", "zachodnia_2": "zachodnia_2_krzyz", "dom_wejscie": "dom_wejscie_po", "dom_schody": "dom_schody_po", "dom_kominek": "dom_kominek_po"},
	"chase": {"jaskinia_komora": "jaskinia_komora_po"},
	"tag_board": {"rat_drzwi": "rat_drzwi_po", "rat_sala": "rat_sala_po", "rat_tablica": "rat_tablica_po", "rat_przejscie": "rat_przejscie_po"},
	"open_chained": {"czternastka": "czternastka_otwarte"},
	"rope": {"stod_srodek": "stod_srodek_po"},
	"hay_hook": {"mala_siano": "mala_siano_po"},
	"casket_open": {"ksg_sypialnia": "ksg_sypialnia_po"},
	"cutters": {"szt_warsztat": "szt_warsztat_po"},
	"crank": {"szopa_warsztat": "szopa_warsztat_po"},
	"grate_open": {"ogrod4": "ogrod4_krata", "basen": "basen_krata"},  # przed pustym basenem, bo wygrywa wersja, która stoi wyżej
	"pool_dry": {"ogrod4": "ogrod4_sucho", "basen": "basen_sucho"},
	"gear": {"k14_krata": "k14_krata_pusta", "k14_koniec": "k14_koniec_pusta"},  # stoi przed piecami, bo z dwóch wersji ujęcia wygrywa ta, która jest tu wcześniej
	"furnaces": {"k14_koniec": "k14_koniec_po", "k14_komora": "k14_komora_po", "k14_piece": "k14_piece_po", "k14_krata": "k14_krata_po", "k14_za_krata": "k14_za_krata_po"},
	"crypt_dark": {"pod_znaki": "pod_ciemno", "pod_kamien": "pod_kamien_ciemno", "pod_korytarz": "pod_korytarz_ciemno"},
	"town_hall_key": {"kosciol": "kosciol_krzyz", "kosciol_droga": "kosciol_droga_krzyz", "altanka_wejscie": "altanka_wejscie_krzyz"},
}

var world: World
var ui: Ui
var console: Console
var hole: Hole  # drugi etap
var night: Night  # i trzeci
var parish: Parish    # dom księdza i to, co prowadzi do kościoła
var road: Road        # i to, co prowadzi do willi
var villa: Villa      # a to, co w niej mieszka
var gateway: Gateway  # próg ratusza, gdy nie ma już drzwi

var _view: SubViewport
var _screen: TextureRect
var _shader: ShaderMaterial
var _fade := 0.0
var _woozy := 0.0    # jak bardzo obraz pływa po alkoholu
var _sick := 0.0     # i jak bardzo fioletowieje na brzegach po zatruciu
var _muffled := 0.0
var _swim := 0.0
var _busy := false
var _paused := false
var _next_voice := 0     # kiedy znów odezwie się ktoś zza drzwi, w milisekundach od startu gry
var _unplugged := false  # pad się rozłączył, więc gra sama robi pauzę
var _leave := ""  # "dead", "title", "end" albo "jump", gdy konsola zaczyna od innego miejsca


func _ready() -> void:
	RenderingServer.set_default_clear_color(Color.BLACK)
	_view = SubViewport.new()
	_view.size = Vector2i(640, 480)
	_view.scaling_3d_mode = Viewport.SCALING_3D_MODE_NEAREST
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
	_shader.set_shader_parameter("resolution", Vector2(_view.size))
	_screen.material = _shader
	add_child(_screen)
	var layer := CanvasLayer.new()
	_view.add_child(layer)
	layer.add_child(Sight.new(self))
	ui = Ui.new()
	layer.add_child(ui)
	hole = Hole.new(self)
	night = Night.new(self)
	gateway = Gateway.new(self)
	parish = Parish.new(self)
	road = Road.new(self)
	villa = Villa.new(self)
	console = Console.new(self)
	add_child(console)
	ui.console = console
	Input.joy_connection_changed.connect(func(_device: int, connected: bool) -> void: _unplugged = _unplugged or Game.pad and not connected)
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
	_reel(delta)
	_grip()
	_view.scaling_3d_scale = 1.0 if Game.sharp else 0.5  # napisy i ekwipunek zawsze są w 640x480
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
		elif Input.is_action_just_pressed("pause") or _unplugged:
			_unplugged = false
			_pause()


## Z oczu Marka mysz obraca wzrokiem, więc gra trzyma kursor, dopóki nie ma pauzy. Ruch myszy przy napisach się nie liczy.
func _grip() -> void:
	var held := world != null and world.eyes.active and not _paused and get_window().has_focus()
	var mode := Input.MOUSE_MODE_CAPTURED if held else Input.MOUSE_MODE_VISIBLE
	if Input.mouse_mode != mode and DisplayServer.get_name() != "headless":
		Input.mouse_mode = mode
	if world and world.process_mode == Node.PROCESS_MODE_DISABLED:
		Game.look = Vector2.ZERO


## Pijany widzi podwójnie, obraz faluje, a dźwięki są stłumione. Przy napisach i w ekwipunku wzrok się wyostrza.
func _reel(delta: float) -> void:
	var want := Game.tipsy() if world and world.player and _leave == "" else 0.0
	_woozy = move_toward(_woozy, 0.0 if ui.modal else want, delta * (2.5 if ui.modal else 0.5))
	_muffled = move_toward(_muffled, want, delta * 0.5)
	_swim += delta
	_shader.set_shader_parameter("drunk", smoothstep(0.0, 1.0, _woozy))
	_sick = move_toward(_sick, 1.0 if Game.poison > 0.0 and world and world.player and _leave == "" and not ui.modal else 0.0, delta * 1.5)
	_shader.set_shader_parameter("poison", _sick)
	_shader.set_shader_parameter("clock", _swim)
	Sfx.muffle(_muffled)


func fade(to: float, seconds: float) -> void:
	var t := create_tween()
	t.tween_property(self, "_fade", to, seconds)
	await t.finished


## Rozjaśnia obraz bez czekania. Kto w tym czasie pominie scenę, ten przerywa rozjaśnianie przez kill().
func _light_up(seconds: float) -> Tween:
	var t := create_tween()
	t.tween_property(self, "_fade", 1.0, seconds)
	return t


func _clear_ui() -> void:
	for n in ui.get_children():
		n.queue_free()


func _run() -> void:
	await get_tree().process_frame
	while true:
		if await _title():
			await _intro()
			Game.begin()
		await _play()
		while _leave == "jump" or _leave == "dead" and await _game_over():
			await _play()
		if _leave == "end":
			await _ending()


# ------------------------------------------------------------------- tytuł ---
## Zwraca true, gdy zaczyna się nowa gra, a false po wczytaniu zapisu.
func _title() -> bool:
	_fade = 0.0
	Sfx.ambience("amb_storm", -9.0)
	Sfx.music("music_title", -3.0)
	var harbour := Harbour.new()
	ui.add_child(harbour)
	ui.art(ui, "res://assets/ui/logo.png", Rect2(6, 5, 200, 90))
	ui.label(ui, "etap 5 (3.13.2)", Rect2(200, 224, 112, 14), Ui.DIM, HORIZONTAL_ALIGNMENT_RIGHT, 10)
	ui.label(ui, "Strzałki: wybór     {ok}: zatwierdź", Rect2(16, 224, 200, 14), Ui.DIM, HORIZONTAL_ALIGNMENT_LEFT, 10)
	fade(1.0, 1.5)
	var fresh := true
	var entries := ["Nowa gra", "Wczytaj grę", "Opcje", "Sterowanie", "Wyjście"]
	if not Game.any_save():
		entries.erase("Wczytaj grę")
	var at := entries.size() - 4  # gdy jest zapis, od razu wskazuje wczytanie
	while true:
		at = await ui.menu(func() -> Array: return entries, Rect2(14, 219 - entries.size() * 20, 128, 100), at, false, Callable(), false, 16)
		match entries[at]:
			"Nowa gra": break
			"Wczytaj grę":
				if await _load_menu():
					fresh = false
					break
			"Opcje": await _options()
			"Sterowanie": await _controls()
			"Wyjście":
				await fade(0.0, 0.5)
				get_tree().quit()
	Sfx.play("gunshot", -8.0, 0.7)
	Sfx.music("")
	harbour.strike("c", -1.0)
	await ui.wait(0.6)
	await fade(0.0, 1.5)
	_clear_ui()
	return fresh


func _load_menu() -> bool:
	var slot := await ui.slots("WCZYTAJ GRĘ", false)
	return slot > 0 and Game.load_game(slot)


func _options() -> void:
	var shade := ui.window("OPCJE", Rect2(30, 34, 260, 164))
	var names := func() -> Array:
		return [
			"Sterowanie|%s" % ("nowoczesne" if Game.modern_controls else "klasyczne"),
			"Postacie|%s" % ("ostre" if Game.sharp else "pikselowe"),
			"Filtr CRT|%s" % ("tak" if Game.crt else "nie"),
			"Pełny ekran|%s" % ("tak" if Game.fullscreen else "nie"),
			"Głośność|=%d" % Game.volume,
			"Wróć",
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
		at = await ui.menu(names, Rect2(46, 74, 228, 120), maxi(at, 0), true, change, false)
		if at in [-1, 5]:
			break
		change.call(at, 1)
	Game.save_settings()
	shade.queue_free()


func _controls() -> void:
	var shade := ui.window("STEROWANIE", Rect2(26, 12, 268, 216))
	var rows: Array = Story.CONTROLS_PAD if Game.pad else Story.CONTROLS_MODERN if Game.modern_controls else Story.CONTROLS_TANK
	for i in rows.size():
		var y := 51.0 + i * 170.0 / rows.size()
		ui.title(shade, rows[i][0], Rect2(34, y, 122, 16), 12, Ui.GOLD, HORIZONTAL_ALIGNMENT_RIGHT)
		ui.label(shade, rows[i][1], Rect2(166, y + 1.0, 124, 16))
	await ui.frame()
	while not (ui.pressed("action") or ui.pressed("cancel")):
		await ui.frame()
	Sfx.play("ui_back")
	shade.queue_free()
	await ui.frame()


## Plansze z tłem historii, a po nich film: przewoźnik wiezie Marka do portu. Anuluj pomija osobno plansze i osobno film.
func _intro() -> void:
	ui.black()
	var l := ui.label(ui, "", Rect2(30, 86, 260, 80), Ui.CREAM, HORIZONTAL_ALIGNMENT_CENTER, 14)
	Sfx.ambience("amb_port", -8.0)
	for page: String in Story.INTRO:
		l.text = page
		var rise := _light_up(0.8)
		var t := 0.0
		await ui.frame()
		while t < 2.4 + page.length() * 0.045 and not (ui.pressed("action") or ui.pressed("cancel")):
			t += get_process_delta_time()
			await ui.frame()
		rise.kill()
		if ui.pressed("cancel"):
			break
		await fade(0.0, 0.5)
	await fade(0.0, 0.3)
	_clear_ui()
	await ui.frame()
	Sfx.ambience("")
	Sfx.film("film_przybycie", -2.0)
	var dawn := _light_up(1.4)
	await ui.film("res://assets/video/przybycie.ogv", Story.CROSSING)
	dawn.kill()
	Sfx.film("")
	Sfx.ambience("amb_port", -8.0)
	await fade(0.0, 0.8)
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
	world.player_poisoned.connect(func(now: bool) -> void: ui.toast("Zatrucie\nPotrzebuję antidotum" if now else "Trucizna przestała działać"))
	for spot: Dictionary in Story.SPOTS:
		_add_spot(spot, World.px(spot["px"]))
	for room: String in Story.ROOMS:
		for spot: Dictionary in Story.ROOMS[room]["spots"]:
			_add_spot(spot, World.in_room(room, spot["at"]), room)
	road.setup()
	villa.setup()
	if not Game.flags.get("clock_runs", false):
		world.add_prop("hub_medal", "medal", _on_hub())
	if not Game.flags.get("town_hall_key", false):  # potem wstają i idą do kościoła
		world.add_corpse("dockworker", "sit", World.px(Vector2(566, 648.6)), 0.0)
		if not Game.day():
			world.add_corpse("townsman", "lie", World.px(Vector2(757.75, 538)), 180.0)
	_repaint()
	if Night.begun():
		_add_enemies()
	if fresh:
		var at := World.px(Story.START)
		Game.save_checkpoint(Vector3(at.x, 0, at.y), PI / 2.0)
	world.add_player(Game.checkpoint["at"], Game.checkpoint["yaw"])
	if fresh:
		_busy = true
		await _arrival()
		_freeze()
		await ui.wait(0.4)
		await ui.say(Story.ARRIVAL)
		await _thaw()
		_busy = false
	else:
		if Hole.hunted():
			hole.resume()
		await fade(1.0, 0.9)
	while _leave == "":
		_atmosphere()
		_voices()
		await hole.watch()
		if _leave == "":
			await night.watch()
			gateway.watch(get_process_delta_time())
			await parish.watch()
			road.watch()
			villa.watch(get_process_delta_time())
		if _leave != "":
			break
		if not _busy and not Game.day():
			if _butcher_waits():
				await _butcher_breaks_in()
			elif _new_monster():
				await _meet_monster(_new_monster())
		await get_tree().process_frame
	if _leave == "dead":
		await ui.wait(2.6)
		world.rage = 0.0
	Sfx.music("")
	await fade(0.0, 1.0)
	_drop_world()


## Po pierwszym spotkaniu zombie są już wszędzie: na ulicach i w domach. Woła to scenka z psem.
func populate() -> void:
	_add_enemies()
	world.remove_spot("letter_wait")  # dopiero teraz na biurku brata leży koperta
	for spot: Dictionary in Story.ROOMS["pokoj"]["spots"]:
		if spot["id"] == "letter":
			_add_spot(spot, World.in_room("pokoj", spot["at"]), "pokoj")


## Wszyscy, którzy po zmroku chodzą po miasteczku i po domach. Ten od psa wraca tu tylko po wczytaniu gry.
func _add_enemies() -> void:
	if not world.enemies.any(func(e: Enemy) -> bool: return e.id == Night.ID):
		_add_enemy("zombie", Night.ID, World.px(Night.KNEELS), 180.0, "feed", 1)
	for room: String in Story.ROOMS:
		var n := 0
		for z: Dictionary in Story.ROOMS[room].get("zombies", []):
			var e := _add_enemy(z.get("kind", "zombie"), "%s_%d" % [room, n], World.in_room(room, z["at"]), z["yaw"], "still" if Game.flags.get(z.get("met", ""), false) else z["mode"], z.get("model", 0))
			if e and z.has("scene") and not Game.flags.get(z["scene"], false):
				e.set_meta("camera", z["camera"])
				e.set_meta("scene", z["scene"])
				e.wakes = 0.0
			n += 1
	if Game.flags.get("backroom", false):
		_add_enemy("butcher", "rzeznik", World.in_room("sklep", BACKROOM), 90.0, "still")
	if Game.flags.get("window", false):
		_add_enemy("zombie", "burmistrz_9", World.in_room("burmistrz", Vector2(2.7, -2.75)), 180.0, "wander", 2)
	for i in Story.ZOMBIES.size():
		if i == 0 and Game.flags.get("medal_2", false):  # w altance żeruje już ktoś większy
			continue
		_add_enemy("zombie", str(i), World.px(Story.ZOMBIES[i]), -89.0 if i == 0 else randf_range(-180, 180), "feed" if i == 0 else "wander", i % 3)
	for event: String in Story.LATE:
		if Game.flags.get(event, false):
			_add_late(event)


func _add_spot(spot: Dictionary, at: Vector2, room := "") -> void:
	var s := Story.spot_now(spot, room)
	if s.is_empty() or Gateway.open() and s["id"] in ["town_hall", "hall_door"] or room == Hole.CAVE and Hole.hunted() or s.has("after") and (not Game.flags.get(s["after"], false) or Game.flags.get(s["id"], false)):
		return
	s["at"] = at
	s["spark"] = s.get("spark", false) and not Game.flags.get(s["id"], false)
	if room != "":
		s["room"] = room
	world.add_spot(s)
	if s.has("prop") and not Game.flags.get(s["id"], false):
		var p: Array = s["prop"]  # wysokość, obrót w poziomie i pochylenie
		var on := at if not s.has("on") else World.in_room(room, s["on"])
		world.add_prop(s["id"], s["item"], Transform3D(Basis.from_euler(Vector3(deg_to_rad(p[2]), deg_to_rad(p[1]), deg_to_rad(p[3]))) * s.get("big", 1.0), Vector3(on.x, p[0], on.y)))  # big: w jaskini widać tylko to, na co pada latarka, więc pudełko jest większe


## Tła miejsc, w których coś się już zmieniło.
func _repaint() -> void:
	world.changed = {}
	for f: String in CHANGES:
		if Game.flags.get(f, false):
			world.changed.merge(CHANGES[f])
	var woken: bool = not Game.day() or Game.flags.get("woke", false)  # Marek leżał kilka godzin i za oknami jest już noc
	world.late = woken
	world.hearth = 0
	if woken and not Game.flags.get("hand", false):  # kominek zgasł, a dom zmieni się dopiero, gdy Marek znajdzie wskazówkę
		world.hearth = World.OUT
		_paint(["_noc"])
	elif Game.day():
		var endings := ["_dzien"]
		if Game.flags.get("notes", false):  # ogień gaśnie, gdy bohater jest na piętrze, i wtedy otwiera się dziura
			endings = ["_dziura", "_zgasl", "_dzien"]
			world.hearth = World.HOLE
		_paint(endings)
	villa.repaint()
	world.relight()
	if world.camera_name != "":  # to, co się zmieniło na oczach gracza, widać od razu, a nie dopiero po zmianie ujęcia
		var dimmed := world.dim
		world.set_camera(world.camera_name)
		world.dim = dimmed


## Dla każdego ujęcia bierze pierwszą z wersji, która istnieje.
func _paint(endings: Array) -> void:
	for cam_name: String in World.data()["cameras"]:
		for ending: String in endings:
			if ResourceLoader.exists(World.BG_PATH % (cam_name + ending)):
				world.changed[cam_name] = cam_name + ending
				break


## Pokonani nie wracają, więc zamiast nich wynikiem jest null.
func _add_enemy(kind: String, id: String, at: Vector2, yaw_deg: float, mode: String, model := 0) -> Enemy:
	if Game.flags.get("dead_" + id, false):
		return null
	var e := world.add_enemy(kind, id, at, yaw_deg, mode, model)
	if kind not in ["zombie", "spider"] and mode in ["feed", "wall"] and not Game.flags.get("met_" + kind, false):
		e.wakes = 0.0  # pierwszy taki potwór czeka na swoją scenkę
	return e


func _add_late(event: String) -> void:
	for i in Story.LATE[event].size():
		var m: Dictionary = Story.LATE[event][i]
		var at := World.in_room(m["room"], m["at"]) if m.has("room") else World.px(m["px"])
		var e := _add_enemy(m["kind"], "%s_%d" % [event, i], at, m.get("yaw", randf_range(-180, 180)), m.get("mode", "wander"), 3 + i)
		if e and m.has("camera"):
			e.set_meta("camera", m["camera"])


## Przy brzegu słychać wodę, dalej wiatr. Muzyka wchodzi, gdy coś idzie za graczem.
## Pokoje mają własne tło, a bezpieczny pokój także własną muzykę.
func _atmosphere() -> void:
	var room := World.room_name(world.player.position)
	if room != "":
		var r: Dictionary = Story.ROOMS[room]
		Sfx.ambience("amb_flesh" if world.fleshy() else r.get("ambience", "amb_house"), -3.0 if r.get("flesh", false) else -5.0)
		if Hole.hunted():
			Sfx.music("music_chase", -4.0)
		elif r.has("music"):
			Sfx.music(r["music"], -11.0)
		else:
			Sfx.music("music_danger" if world.in_danger() else "", -7.0)
		return
	var x := World.map_px(world.player.position).x
	Sfx.ambience("amb_port" if x < 585.0 else "amb_town", -5.0 if x < 585.0 else -3.0)
	Sfx.music("music_danger" if world.in_danger() else "", -7.0)


## Płacz zza drzwi willi i skowyt spod wieży. Im bliżej, tym głośniej, a gdy coś goni gracza, milkną.
func _voices() -> void:
	if _busy or Game.day() or Time.get_ticks_msec() < _next_voice or world.in_danger() or villa.hushed():
		return
	var here := World.room_name(world.player.position)
	var p := Vector2(world.player.position.x, world.player.position.z)
	for v: Dictionary in Story.VOICES:
		var far := p.distance_to(World.in_room(here, v["at"]) if v.has("at") else World.px(v["px"])) if here == v["room"] else INF
		if far < v["r"]:
			Sfx.play(v["sounds"].pick_random(), lerpf(-3.0, -20.0, far / v["r"]))
			_next_voice = Time.get_ticks_msec() + int(v["every"] * randf_range(800.0, 1400.0))
			return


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


## Potwór nowego rodzaju, który żeruje w pobliżu i nikt go jeszcze nie widział.
func _new_monster() -> Enemy:
	for e in world.enemies:
		if e.kind == "spider" and not e.has_meta("camera"):  # ten u księdza ma scenkę w parish.gd, a w kościele schodzi po swojemu
			continue
		if e.kind not in ["zombie", "mute", "doctor"] and not Game.flags.get(e.get_meta("scene", "met_" + e.kind), false) and not e.dead():
			var far := e.global_position.distance_to(world.player.global_position)
			if far < (5.0 if e.kind in ["meat", "spider"] else 7.5) and world.player.state == Player.State.FREE and world.sees(e.global_position + Vector3.UP, world.player.global_position + Vector3.UP):
				return e
	return null


## Pierwsze spotkanie z wieprzem, ze ścierwem albo z pająkiem. Gdy ktoś już goni gracza, potwór wstaje bez scenki.
func _meet_monster(e: Enemy) -> void:
	Game.flags["met_" + e.kind] = true
	if e.has_meta("scene"):
		Game.flags[e.get_meta("scene")] = true
	var pig := e as Pig
	var spider := e as Spider
	if e.wakes == 0.0:
		e.wakes = 4.0
	if not e.calm() or world.in_danger():
		e.provoke()
		return
	_busy = true
	var bars := ui.bars()
	_scene(e.get_meta("camera", world.camera_on(e.position)))
	world.player.turn_towards(e.position, PI)
	if pig:
		for i in 2:
			Sfx.play("bite", -2.0, randf_range(0.7, 0.85))
			await ui.wait(0.5)
		pig.play("turn_head", 1.0, 0.2)
		Sfx.play("pig_grunt1")
		await ui.wait(1.25)
		pig.rise()
		if e.has_meta("camera"):  # wstaje i odwraca się przodem do kamery
			var to := world.camera.global_position - e.global_position
			create_tween().tween_property(e, "rotation:y", e.rotation.y + wrapf(atan2(to.x, to.z) - e.rotation.y, -PI, PI), 0.9)
		await ui.wait(1.0)
		Sfx.play("sting", -4.0)
		await ui.wait(1.35)
	elif spider:  # stukot nóg na ścianie, schodzi niżej i dopiero wtedy syczy
		spider.loud = -6.0
		await ui.wait(0.4)
		spider.prowl()
		await ui.wait(2.3)
		spider.creep()
		await ui.wait(1.5)
		spider.loud = 0.0
		spider.provoke()
		Sfx.play("sting", -4.0)
		await ui.wait(1.35)
	else:
		Sfx.play("flutter", -4.0, 0.8)
		await ui.wait(0.9)
		e.provoke()
		Sfx.play("sting", -4.0)
		await ui.wait(1.3)
	_end_scene()
	bars.queue_free()
	_busy = false


## Zaczyna scenkę albo przechodzi w niej do następnego ujęcia: gracz stoi, a kamera jest tam, gdzie każe scenka.
func _scene(camera: String) -> void:
	world.player.state = Player.State.SCRIPTED
	world.player.play("idle", 1.0, 0.2)
	world.camera_locked = true
	world.set_camera(camera)


func _end_scene() -> void:
	_free_camera()
	world.player.state = Player.State.FREE


## Przybycie: trzy ujęcia miasteczka, zanim gracz przejmie sterowanie. Anuluj przerywa całość.
func _arrival() -> void:
	var bars := ui.bars()
	for shot: Array in Story.ARRIVAL_SHOTS:
		_scene(shot[0])
		fade(1.0, 0.6)
		if await ui.caption(shot[1], shot[2]):
			break
		await fade(0.0, 0.4)
	_fade = 0.0
	bars.queue_free()
	_end_scene()
	await get_tree().physics_frame
	await fade(1.0, 0.9)


## Po zabraniu wskazówki bije dzwon, a na ulicy pojawiają się następni.
func _bell_tolls() -> void:
	_add_late("hand")
	if world.in_danger():  # ktoś już idzie po gracza, więc bez scenki
		Sfx.play("bell", -3.0, 0.8)
		return
	_scene(world.camera_name)
	await _thaw()
	var bars := ui.bars()
	await ui.wait(0.5)
	Sfx.play("bell", -3.0, 0.8)
	await ui.wait(1.2)
	_scene("kosciol")
	Sfx.play("bell", -1.0, 0.8)
	await ui.wait(2.6)
	var z: Enemy = world.enemies.filter(func(o: Enemy) -> bool: return o.id == "hand_0")[0]
	_scene(world.camera_for(z.position))
	Sfx.play("bell", -4.0, 0.8)
	Sfx.play("zombie_idle1", -2.0)
	await ui.wait(2.8)
	_end_scene()
	bars.queue_free()
	_freeze()
	await ui.say(Story.LINES["bell"])


## Bohater ma już wskazówkę i wychodzi zza lady w stronę drzwi.
func _butcher_waits() -> bool:
	var p := world.player
	return Game.flags.get("hand", false) and not Game.flags.get("backroom", false) and p.state == Player.State.FREE \
		and World.room_name(p.position) == "sklep" and p.position.x < World.in_room("sklep", Vector2(-0.5, 0)).x


## Deski na zapleczu pękają i wychodzi zza nich rzeźnik. Do drzwi jest bliżej niż do niego, więc można uciec.
func _butcher_breaks_in() -> void:
	_busy = true
	var bars := ui.bars()
	_scene("sklep_zaplecze")
	Sfx.music("")
	await ui.wait(0.4)
	Sfx.play("klotnia", 1.0)  # ktoś kłóci się za deskami, tłucze naczynia i nagle milknie
	await ui.wait(6.6)
	for i in 2:
		await ui.wait(0.55)
		Sfx.play("thud", 1.0, 0.75)
		Sfx.play_any("pig_grunt", 3, -4.0)
	await ui.wait(0.75)
	Game.flags["backroom"] = true
	Game.flags["met_butcher"] = true
	_repaint()
	world.set_camera("sklep_zaplecze")
	Sfx.play("boards", 1.0)
	var door := World.in_room("sklep", Vector2(3.9, -2.4))
	world.splinters(Vector3(door.x, 1.2, door.y), Vector3(-1, 0, 0))
	var from := World.in_room("sklep", Vector2(4.9, -2.4))
	var to := World.in_room("sklep", BACKROOM)
	var e := world.add_enemy("butcher", "rzeznik", from, -90.0, "still") as Butcher
	e.start = Vector3(to.x, 0, to.y)
	e.home = e.start
	e.process_mode = Node.PROCESS_MODE_DISABLED  # przez ścianę przeprowadza go scenka
	var step := func(k: float) -> void:
		e.position = Vector3(lerpf(from.x, to.x, k), 0, to.y)
		e.play("walk", 1.15, 0.2)
		e.animate(get_process_delta_time())
	create_tween().tween_method(step, 0.0, 1.0, 1.5)
	await ui.wait(0.7)
	Sfx.play("sting", -4.0)
	await ui.wait(0.85)
	e.process_mode = Node.PROCESS_MODE_INHERIT
	e.roar()
	await ui.wait(1.3)
	_end_scene()
	bars.queue_free()
	_busy = false


## Ktoś słyszał, jak zegar bije, i wchodzi przez okno.
func _window_breaks() -> void:
	world.remove_figure("dockworker")
	world.remove_figure("townsman")
	_add_late("town_hall_key")
	var at := World.in_room("burmistrz", Vector2(2.7, -2.75))
	var z := world.add_enemy("zombie", "burmistrz_9", at, 180.0, "feed", 2)
	Game.flags["window"] = true
	Sfx.play("glass")
	if world.in_danger():
		z.wakes = 9.0
		return
	_scene(world.camera_name)
	await _thaw()
	var bars := ui.bars()
	await ui.wait(0.5)
	_scene("burm_drzwi")
	await ui.wait(0.5)
	z.rise()
	Sfx.play("sting", -4.0)
	await ui.wait(2.2)
	_end_scene()
	bars.queue_free()


## Wejście do kościoła: wierni klęczą przodem do krzyża, aż nagle przestają.
func _congregation() -> void:
	Game.flags["congregation"] = true
	var here := world.enemies.filter(func(o: Enemy) -> bool: return o is Zombie and o.id.begins_with("kosciol_") and not o.lying())
	if here.is_empty():
		return
	for z: Enemy in here:
		z.wakes = 0.0
	var bars := ui.bars()
	_scene("kosciol_wysoko")
	await ui.wait(2.8)
	_scene("kosciol_wierni")
	await ui.wait(2.4)
	for z: Enemy in here:
		if z.state == Zombie.State.FEEDING:
			z.play("pray_turn", 1.0, 0.2)
	await ui.wait(1.2)
	Sfx.play("sting", -2.0)
	await ui.wait(1.5)
	for z: Enemy in here:
		z.wakes = 9.0
		if z.state == Zombie.State.FEEDING:
			z.provoke()
	await ui.wait(1.3)
	_end_scene()
	bars.queue_free()


## Zabite deskami: opis, a z łomem w kieszeni także próba, która się nie udaje. Puszczą dopiero po zmroku.
func _boards(id: String) -> void:
	await ui.say(Story.look(id))
	if Game.has("crowbar"):
		Sfx.play("pry", -3.0)
		await ui.wait(1.3)
		Sfx.play("thud", -6.0, 1.2)
		await ui.say(Story.LINES["boards"])
	else:
		Sfx.play("locked", -4.0)
	_mark(id, "locked")


## Bohater zdejmuje medalion księdza z kamienia, a świece gasną.
func _crypt_goes_dark() -> void:
	await _thaw()
	for e in world.enemies:
		e.process_mode = Node.PROCESS_MODE_DISABLED
	var bars := ui.bars()
	Sfx.music("")
	_scene("pod_kamien_po")
	await ui.wait(1.1)
	Sfx.play("gasna", -2.0)
	await ui.wait(0.35)
	world.player.visible = false  # w ciemności nic by go już nie oświetlało
	Game.flags["crypt_dark"] = true  # i świece już się nie zapalą
	_repaint()
	_scene("pod_ciemno")
	await ui.wait(1.9)
	Sfx.play("skomlenie1", -12.0, 0.8)
	await ui.wait(1.6)
	bars.queue_free()
	_freeze()
	if await _another_medal("medal"):
		return
	await fade(0.0, 0.5)  # zapala latarkę i idzie dalej
	for e in world.enemies:
		e.process_mode = Node.PROCESS_MODE_INHERIT
	world.player.visible = true
	_end_scene()
	await _thaw()
	await fade(1.0, 0.6)


## Koniec demo, razem z ostatnim medalionem, który da się w nim zdobyć.
func _finale() -> void:
	await _thaw()
	for e in world.enemies:
		e.process_mode = Node.PROCESS_MODE_DISABLED
	Sfx.music("")
	Sfx.play("sting", -2.0)
	await ui.wait(0.5)
	_fade = 0.0
	Sfx.ambience("")
	await ui.wait(0.8)
	Sfx.play("bell", -3.0, 0.7)
	await ui.wait(3.2)
	_leave = "end"


func _ending() -> void:
	Sfx.music("music_title", -3.0)
	fade(1.0, 1.2)
	await ui.ending()
	Sfx.music("")
	await fade(0.0, 0.9)
	_clear_ui()
	await ui.frame()


func _free_camera() -> void:
	world.camera_locked = false
	world.camera_name = ""


func _on_place(number: int) -> void:
	Sfx.play("pickup", -8.0, 0.7)
	var news := "Podpisuję na mapie."
	if number in Story.LANDMARKS:
		news = ""
	elif number in Story.UNKNOWN and Story.circles().get(number, false):  # wiedział już, że ma tu coś do zrobienia, a teraz wie też, gdzie to jest
		news = "Podpisuję i zakreślam na mapie."
	ui.toast("%s\n%s %d z %d miejsc." % [Story.PLACES[number]["name"], news, Game.places_found(), Story.PLACES.size()])
	if not world.in_danger() and _leave == "":  # w trakcie skoku z konsoli punkt powrotu jest już gdzie indziej
		Game.save_checkpoint(world.player.position, world.player.yaw)


func _map() -> void:
	_busy = true
	_freeze()
	await _open_map()
	await _thaw()
	_busy = false


## W willi, po znalezieniu jej planu, pokazuje plan, a wszędzie indziej mapę miasteczka.
func _open_map() -> void:
	var here := villa.on_plan(world.player.position) if Game.flags.get("villa_plan", false) else {}
	if here.is_empty():
		await ui.town_map(World.map_px(world.player.position), world.player.yaw)
	else:
		await ui.villa_plan(here["floor"], here["at"], world.player.yaw)


func _inventory() -> void:
	_busy = true
	var sip := ""
	_freeze()
	while true:
		var tab := await ui.inventory()
		sip = tab if tab in Player.DRINKS else ""
		if tab == "docs":
			await ui.documents()
		elif tab == "map":
			await _open_map()
		else:
			break
	await _thaw()
	if sip != "":
		world.player.drink(sip)
		if sip == "bottle":
			var nth: int = Game.flags.get("bottles", 0)
			Game.flags["bottles"] = nth + 1
			ui.toast(Story.EXCUSES[mini(nth, Story.EXCUSES.size() - 1)])
	_busy = false


func _pause() -> void:
	_busy = true
	_paused = true
	_freeze()
	var shade := ui.window("PAUZA", Rect2(80, 54, 160, 126), 0.55)
	var at := 0
	while true:
		at = await ui.menu(func() -> Array: return ["Wróć do gry", "Opcje", "Sterowanie", "Ekran tytułowy"], Rect2(90, 93, 140, 80), maxi(at, 0))
		if at == 1:
			await _options()
		elif at == 2:
			await _controls()
		else:
			break
	shade.queue_free()
	_paused = false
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
	elif id == "tag_board" and not await _tags():
		pass
	elif spot.get("puzzle", "") == "furnaces":
		await _furnaces()
	elif spot.has("parish"):
		await parish.call(spot["parish"])
	elif spot.has("road"):
		await road.call(spot["road"])
	elif spot.has("villa"):
		await villa.call(spot["villa"])
		if _leave != "":
			return
	elif spot.has("sign"):
		await parish.grave(spot)
	elif spot.has("machine"):
		await _machine()
	elif spot.has("gate") and not Game.flags.get(spot["gate"], false):
		await _close_look(spot)
		_freeze()
		await ui.say(Story.LOOK[id + "_shut"])
	elif spot.has("door"):
		if id == "priest_down":
			await parish.bolt()
		if await _unlocked(spot):
			await _enter(spot)
	elif spot.has("exit"):
		var home: Dictionary = Story.ROOMS[spot["room"]]
		await _through_door(World.px(spot.get("back", home["back"])), spot.get("back_yaw", home["back_yaw"]), spot.get("stairs", false), _door_of(spot["room"]))
	elif spot.has("box"):
		if not Game.flags.get(id, false):
			Game.flags[id] = true
			Game.flags["trunk"] = true
			await ui.say(Story.LOOK[id])
		await ui.trunk()
		world.player.hold(Game.weapon)
	elif spot.has("notebook"):
		await _notebook(spot)
	elif spot.has("wash"):
		await _wash(id)
	elif spot.has("doc"):
		await _document(spot)
	elif spot.has("clock"):
		await _clock()
	elif spot.has("slab"):
		await _slab()
	elif spot.has("empty"):
		await hole.bottle()
	elif spot.has("item"):
		await _item(spot)
	elif spot.has("camera"):
		await _close_look(spot)
	elif spot.has("hearth") and Game.day() and Game.flags.get("cold", false):
		await hole.offer()
	elif Game.day() and id in Story.BOARDED:
		await _boards(id)
	elif id == "shop_back" and Game.flags.get("backroom", false):
		await ui.say(Story.LOOK["shop_back_open"])
	else:
		if spot.get("sound", false):
			Sfx.play("locked", -4.0)
			Game.flags["tried_" + id] = true
		if id == "radio" and Story.look_now(id) != id:
			Sfx.play(Story.look_now(id), -4.0)
		await ui.say(Story.look(id))
		if id == "dog":
			Game.flags["dog"] = true
		if Story.PUZZLES.has(id):
			_mark(id, "puzzle")
		elif spot.get("sound", false) and spot.has("place") and spot.get("mark", true):
			_mark(id, "locked")
	if not (spot.has("boat") or spot.has("room")) and Game.places_found() == Story.PLACES.size() and not Game.flags.get("all_found", false):
		Game.flags["all_found"] = true
		Sfx.play("bell")
		await ui.say(Story.ALL_FOUND)
	await _thaw()
	_busy = false


## Opłukuje twarz i ręce z krwi. Niczego to nie zmienia poza wyglądem.
func _wash(id: String) -> void:
	if not world.player.grime.on_skin():
		await ui.say(Story.LOOK[id])
		return
	if not await ui.ask(Story.LINES["wash"]):
		return
	await fade(0.0, 0.35)
	Sfx.play("water", -3.0)
	world.player.grime.rinse()
	world.player.turn_towards(Vector3(world.player.position.x + 1.0, 0.0, world.player.position.z), PI)
	await get_tree().create_timer(2.7).timeout
	await fade(1.0, 0.6)
	await ui.say(Story.LINES["washed"])


## Zbliżenie na coś na ścianie: zdjęcie w domu przy placu albo tablicę pod wieżą.
func _close_look(spot: Dictionary) -> void:
	await fade(0.0, 0.3)
	world.player.visible = false
	world.camera_locked = true
	world.set_camera(spot["camera"])
	world.dim = spot.get("dim", 1.0)
	world._torchlight(0.0)  # świat stoi, więc trzeba to przeliczyć ręcznie
	world.relight_things()
	await fade(1.0, 0.45)
	await ui.say(Story.look(spot["id"]))
	if spot["id"] == "board":
		_mark("hatch", "puzzle")
	await fade(0.0, 0.3)
	world.player.visible = true
	_free_camera()
	await _thaw()
	await fade(1.0, 0.4)


## Bohater zaznacza coś na mapie: zamknięte drzwi, wejście albo zagadkę, której jeszcze nie rozwiązał.
func _mark(id: String, sign: String) -> void:
	if Game.flags.get("mark_" + id, "") == sign:
		return
	Game.flags["mark_" + id] = sign
	Sfx.play("pencil", -4.0)
	ui.toast("Zaznaczam to na mapie.")


## Drzwi na klucz: za pierwszym razem opis, a z kluczem w kieszeni zamek puszcza na dobre.
func _unlocked(spot: Dictionary) -> bool:
	var id: String = spot["id"]
	if not spot.has("needs"):
		if Story.LOOK.has(id) and not Game.flags.get(id, false):
			await ui.say(Story.look(id))
			Game.flags[id] = true
		return true
	if Game.flags.get("open_" + id, false):
		return true
	if not Game.has(spot["needs"]):
		Sfx.play("locked", -4.0)
		Game.flags["tried_" + id] = true
		await ui.say(Story.LOOK[id])
		if spot.get("mark", true):
			_mark(id, "locked")
		return false
	Sfx.play("unlock" if id != "chained" else "snap")
	Game.take(spot["needs"])
	Game.flags["open_" + id] = true
	if id == "chained":
		await ui.wait(0.5)
		Sfx.play("clang", -5.0, 0.8)
		_repaint()
	await ui.say(Story.LINES["cut" if id == "chained" else "unlocked"])
	return true


func _enter(spot: Dictionary) -> void:
	var room: String = spot["door"]
	var start: Array = World.data()["rooms"][room]["start"]
	var to: Vector2 = World.in_room(room, spot["enter"]) if spot.has("enter") else Vector2(start[0], start[1])
	await _through_door(to, spot.get("enter_yaw", Story.ROOMS[room]["yaw"]), spot.get("stairs", false), _door_of(room) if not spot.has("room") else "pokoj")
	if spot.has("place") and spot.get("mark", true):
		_mark(spot["id"], "open")
	if room == "dom" and Game.day() and Game.flags.get("notes", false) and not Game.flags.get("cold", false):
		await hole.discovery()
	if room == "dom" and Game.flags.get("hand", false) and not Game.flags.get("rot", false):
		Game.flags["rot"] = true
		_freeze()
		await ui.say(Story.LINES["rot"])
	if room == "kosciol" and not Game.flags.get("congregation", false):
		await _congregation()
	if room == "willa" and not Game.flags.get("met_haunt", false) and not Game.day():
		await villa.first_sight()


func _document(spot: Dictionary) -> void:
	var id: String = spot["id"]
	var known := Story.circles()
	var doc: String = id if spot["doc"] is bool else spot["doc"]
	if Game.flags.get(id, false):
		await ui.say(Story.LOOK[id + "_empty"])
		return
	await ui.say(Story.LOOK[id])
	if doc not in Game.docs:
		await ui.read(Story.DOCS[doc]["title"], Story.DOCS[doc]["pages"], Story.DOCS[doc].get("blood", false), Story.DOCS[doc].get("picture", ""))
		Game.docs.append(doc)
		Sfx.play("pickup", -6.0)
		ui.toast("Dokument trafia do teczki.")
	var gift: String = spot.get("gives", "")
	if gift != "" and not Game.fits(gift):  # to, co leży obok, poczeka, aż będzie na nie miejsce
		await ui.say(Story.LOOK[id + "_take"])
		await ui.no_room(gift)
		return
	_done(id)
	if id == "notes":
		_repaint()
	if Story.PENS.has(id):
		await ui.say(Story.LOOK[id + "_take"])
		Game.give("pen")
		Sfx.play("pickup")
		ui.toast(Ui.ITEMS["pen"]["name"])
	if id == "notebook":
		await ui.say(Story.LOOK["notebook_take"])
	if gift != "":
		await ui.say(Story.LOOK[id + "_take"])
		Game.give(gift)
		Sfx.play("pickup")
		ui.toast(Ui.ITEMS[gift]["name"])
	var fresh: Array = Story.circles().keys().filter(func(n: int) -> bool: return not known.has(n))
	for n: int in fresh:
		if not Story.circles()[n]:
			Game.flags["moot_%d" % n] = true
	fresh = fresh.filter(func(n: int) -> bool: return Story.circles().get(n, false))
	if not fresh.is_empty():
		if gift != "" or Story.PENS.has(id):
			await ui.wait(1.2)
		Sfx.play("pencil", -3.0)
		ui.toast("Zakreślam na mapie\n" + ", ".join(fresh.map(func(n: int) -> String: return Story.PLACES[n]["name"])))


func _item(spot: Dictionary) -> void:
	var id: String = spot["id"]
	if id == "medal" and world.in_danger(8.0):
		await ui.say(Story.LINES["too_close"])
		return
	if id == "medal_willa" and not Game.flags.get("dead_" + Villa.ID, false):
		await ui.say(Story.LINES["medal_guarded"])
		return
	var gone: bool = id in ["sailor", "townsman"] and Game.flags.get("town_hall_key", false)
	if Game.flags.get("rest_" + id, false):
		await _spare(id)
		return
	if Game.flags.get(id, false):
		var now := id + ("_gone" if gone else "_empty")
		await ui.say(Story.LOOK[now if Story.LOOK.has(now) else id])
		return
	if spot.has("camera"):
		await _close_look(spot)
		_freeze()
	else:
		await ui.say(Story.LOOK[id + "_gone" if gone else id])
	if spot.has("pry"):
		if not Game.has("crowbar"):
			_mark(id, "puzzle")
			return
		await ui.say(Story.LINES["pry"])
		Sfx.play("pry")
		await ui.wait(1.9)
	await ui.say(Story.LOOK[id + ("_left" if gone else "_take")])
	if not await _take(id, spot["item"], spot.get("amount", 1)):
		return
	if id == "sailor":
		Game.loaded["revolver"] = 5
		await ui.say(["Obok leży jeszcze sześć nabojów." if gone else "W kieszeni znajduję jeszcze sześć nabojów.", "Celowanie: {aim}.\nStrzał: {fire}."])
	elif id == "hut_knife":
		await ui.say(Story.LINES["knife"])
	elif id == "pipe":
		await ui.say(Story.LINES["pipe"])
	elif id == "shotgun":
		Game.loaded["shotgun"] = 2
		await ui.say(Story.LINES["shotgun"])
	elif id == "rifle":
		Game.loaded["rifle"] = 3
		await ui.say(Story.LINES["rifle"])
	elif id == "axe":
		await ui.say(Story.LINES["axe"])
	elif id == "gear":
		await _lift_falls()
	elif id == "medal_ratusz":
		world.remove_spot(id)
		if not await _another_medal("medal_ratusz"):
			await ui.say(Story.LINES["square"])
	elif id == "medal_willa":
		villa.medal_taken()
		await _another_medal("medal_willa")
	elif id == "backpack":
		ui.toast("Plecak\nDwa miejsca więcej w ekwipunku")
	elif id == "maid_suitcase":
		ui.toast("Torba na ramię\nDwa miejsca więcej w ekwipunku")
	elif id == "hand":
		await _bell_tolls()
	elif id == "medal":
		if Game.flags.has("mark_hatch"):
			await ui.say(Story.LINES["medal_known"])
		await _crypt_goes_dark()
	elif id == "refuge_pens":
		world.set_camera(world.camera_name)
	if Story.SPARE.has(id):
		await _spare(id)


## Naboje znalezione razem z bronią. Gdy nie ma na nie miejsca, zostają tam, gdzie leżały.
func _spare(id: String) -> void:
	var item: String = Story.SPARE[id][0]
	var amount: int = Story.SPARE[id][1]
	var late: bool = Game.flags.get("rest_" + id, false)
	if late and not await ui.offer(item, amount):
		return
	if not Game.fits(item):
		Game.flags["rest_" + id] = true
		await ui.no_room(item)
		return
	Game.give(item, amount)
	Game.flags.erase("rest_" + id)


## Zagadka w salonie burmistrza. Pierwsza wizyta bez wskazówki tylko podpowiada, czego brakuje.
func _clock() -> void:
	if Game.flags.get("town_hall_key", false):
		await ui.say(Story.LINES["clock_done"])
		return
	if not Game.flags.get("clock_open", false):
		if not Game.flags.get("clock_hand_in", false):
			await ui.say(Story.LINES["clock_blind"])
			_mark("clock", "puzzle")
			if not Game.has("clock_hand"):
				return
			await ui.say(Story.LINES["clock_fits"])
			Game.take("clock_hand")
			Game.flags["clock_hand_in"] = true
		if not await ui.clock():
			return
		Game.flags["clock_open"] = true
	if await _take("town_hall_key", "town_hall_key", 1):
		await _window_breaks()


## Tablica ze znaczkami w ratuszu. Zwraca true, gdy przejście za nią jest otwarte i można iść na wieżę.
func _tags() -> bool:
	if not Game.flags.get("tag_board", false):
		if not Game.flags.has("mark_tag_board"):
			await ui.say(Story.LOOK["tag_board"] + Story.LINES["tags_blind"])
			_mark("tag_board", "puzzle")
		if not await ui.tags():
			return false
		await _thaw()
		var bars := ui.bars()
		world.player.visible = false
		await fade(0.0, 0.3)
		_done("tag_board")
		_scene("rat_przejscie")
		world.show_frame("rat_przejscie_po", 0)  # znaczniki wiszą już tam, gdzie zawiesił je gracz
		await fade(1.0, 0.4)
		await ui.wait(1.1)
		Sfx.play("slab", -3.0, 1.15)
		for k in range(1, SLIDE):
			world.show_frame("rat_przejscie_po", k)
			await ui.wait(0.16)
		world.set_camera("rat_przejscie")
		await ui.wait(1.2)
		world.player.visible = true
		_end_scene()
		bars.queue_free()
		return false
	return true


## Dwanaście pieców pod domem przy kościele. Zła odpowiedź niczego nie zamyka, ale z pieca potrafi coś wypełznąć.
func _furnaces() -> void:
	if Game.flags.get("furnaces", false):
		await ui.say(Story.LINES["furnace_done"])
		return
	if world.in_danger(5.0):
		await ui.say(Story.LINES["too_close"])
		return
	if not Game.flags.has("mark_furnaces"):
		await ui.say(Story.LINES["furnace_blind"])
		_mark("furnaces", "puzzle")
	match await ui.furnaces():
		"right":
			await _thaw()
			var bars := ui.bars()
			world.player.visible = false
			_scene("k14_za_krata")
			await ui.wait(0.6)
			await fade(0.0, 0.3)
			_done("furnaces")
			world.set_camera("k14_za_krata")
			world.dim = 1.0
			world.show_frame("k14_za_krata_po", 0)
			await fade(1.0, 0.4)
			await ui.wait(0.5)
			Sfx.play("slab", -2.0, 0.9)
			for k in range(1, GRATE):  # rusza ociężale, w połowie się zacina i dopiero wtedy idzie do góry
				if k == 5:
					Sfx.play("clang", -9.0, 0.7)
					await ui.wait(0.45)
					Sfx.play("slab", -3.0, 1.1)
				world.show_frame("k14_za_krata_po", k)
				await ui.wait(0.16)
			Sfx.play("clang", -4.0, 0.6)
			await ui.wait(1.3)
			world.player.visible = true
			_end_scene()
			bars.queue_free()
		"wrong":
			await _crawls_out()


## Najwyżej Story.CRAWLERS razy z któregoś pieca wypełza na wpół spalony zombie. Wybiera ten dalej od gracza.
func _crawls_out() -> void:
	var nth: int = Game.flags.get("crawlers", 0)
	if nth >= Story.CRAWLERS:
		return
	Game.flags["crawlers"] = nth + 1
	await ui.say(Story.LINES["furnace_crawl"])
	await _thaw()  # w zatrzymanym świecie nie miałby się o co oprzeć
	var at := World.in_room("kopalnia14", FURNACE_MOUTHS[0])
	for m: Vector2 in FURNACE_MOUTHS:
		var p := World.in_room("kopalnia14", m)
		var me := Vector2(world.player.position.x, world.player.position.z)
		at = p if p.distance_to(me) > at.distance_to(me) else at
	var z := world.add_enemy("zombie", "piec_%d" % nth, at, 0.0, "still", nth) as Zombie
	z.crawl_out()
	Sfx.play("thud", -2.0, 0.8)
	Sfx.play("sting", -5.0)


## Koło było dla windy przeciwwagą: gdy znika, winda drży, łańcuch pęka i wszystko leci w dół razem z solą.
func _lift_falls() -> void:
	world.player.visible = false
	_scene("k14_szyb")
	world.dim = 1.0
	world.show_frame("k14_szyb", 0)
	await _thaw()
	var bars := ui.bars(true)
	await ui.wait(0.7)
	for k in [1, 2, 1, 3]:
		Sfx.play("boards", -12.0, 0.6 + 0.05 * k)
		world.show_frame("k14_szyb", k)
		await ui.wait(0.24)
	Sfx.play("snap", 0.0, 0.8)
	for k in range(4, LIFT):
		world.show_frame("k14_szyb", k)
		if k == 5:
			Sfx.play("slab", -5.0, 1.5)
		await ui.wait(0.085)
	await ui.wait(0.25)
	Sfx.play("crash", -3.0, 0.6)
	Sfx.play("thud", 0.0, 0.6)
	await ui.wait(1.5)
	world.player.visible = true
	_end_scene()
	bars.queue_free()
	world._choose_camera()
	_freeze()
	await ui.say(Story.LINES["lift_falls"])


## Mechanizm zegara na wieży ratusza: brakuje koła, które trzeba najpierw osadzić na osi.
func _machine() -> void:
	if Game.flags.get("clock_runs", false):
		await ui.say(Story.LINES["machine_runs"])
		return
	if not Game.has("clockwork"):
		var parts := int(Game.has("gear")) + int(Game.has("axle"))
		await ui.say(Story.LINES[["machine_blind", "machine_half", "machine_parts"][parts]])
		_mark("mechanism", "puzzle")
		return
	await ui.say(Story.LINES["machine_fits"])
	Game.take("clockwork")
	await _thaw()
	var bars := ui.bars()
	world.player.visible = false
	_scene("wieza_mechanizm")
	await ui.wait(0.9)
	Sfx.play("clang", -6.0, 0.9)
	await fade(0.0, 0.3)
	_done("clock_runs")
	_add_late("clock_runs")
	world.set_camera("wieza_mechanizm")
	world.dim = 0.5
	await fade(1.0, 0.4)
	await ui.wait(0.4)
	for k in 14:  # koła ruszają powoli i dopiero się rozpędzają
		Sfx.play("tick", 0.0, 0.62 if k % 2 else 0.55)
		world.show_frame("wieza_mechanizm_po", k % TURN)
		await ui.wait(lerpf(0.42, 0.2, minf(1.0, k / 8.0)))
	_scene("wieza_tarcza")
	for k in 4:
		Sfx.play("tick", -3.0, 0.62 if k % 2 else 0.55)
		await ui.wait(0.4)
	_scene("wieza_dzwon")
	world.dim = 0.3
	for k in 2 * TURN + 4:
		if k % TURN == 1:
			Sfx.play("bell", 0.0, 0.8)
		world.show_frame("wieza_dzwon", k % TURN)
		await ui.wait(0.13)
	await _town_hears()
	await _doors_break()
	await _medal_falls()
	var lies := world.spots.filter(func(o: Dictionary) -> bool: return o["id"] == "medal_ratusz")
	if lies and Vector2(world.player.position.x, world.player.position.z).distance_to(lies[0]["at"]) < 0.6:  # nie stoi na nim
		var aside := World.in_room("wieza", Vector2(0.55, -0.75))
		world.player.position = Vector3(aside.x, 0, aside.y)
	await _window_bursts()
	bars.queue_free()
	_end_scene()
	world._choose_camera()


## Pierwsze ścierwo: przyleciało do dzwonu. Najpierw słychać je za szybą, potem okno wieży pęka i coś wpada do środka, prosto na Marka.
func _window_bursts() -> void:
	_scene("wieza_okno")
	world.dim = 0.7
	var pane := World.in_room("wieza", Vector2(-1.35, 2.62))
	var hero := world.player
	await ui.wait(0.5)
	Sfx.play("flutter", -9.0, 0.8)
	await ui.wait(1.0)
	Sfx.play("flutter", -3.0, 0.95)
	Sfx.play("clink", -10.0, 0.7)
	await ui.wait(0.7)
	Sfx.play("meat_screech", -5.0, 0.95)
	await ui.wait(0.55)
	Game.flags["tower_window"] = true
	_add_late("tower_window")
	var beast := world.enemies.filter(func(o: Enemy) -> bool: return o.id == "tower_window_0")[0] as Meat
	beast.set_physics_process(false)
	beast.yaw = 0.0
	Game.flags["met_meat"] = true
	_repaint()
	world.set_camera("wieza_okno")
	world.show_frame("wieza_okno_szklo", 0)
	Sfx.play("smash", 1.0, 1.25)
	Sfx.play("glass", 0.0, 0.9)
	Sfx.play("meat_screech", 0.0, 1.05)
	var goal := World.in_room("wieza", Vector2(-1.15, 0.35))
	var fly := func(k: float) -> void:
		var at := pane.lerp(goal, 1.0 - (1.0 - k) * (1.0 - k))
		beast.position = Vector3(at.x, 0, at.y)
		beast.raise(lerpf(0.85, 0.25, k) - 0.35 * sin(k * PI))
		beast.animate(get_process_delta_time())
	beast.play("dive", 0.9, 0.0, true)
	fly.call(0.0)
	beast.reset_physics_interpolation()
	var flight := create_tween()
	flight.tween_method(fly, 0.0, 1.0, 1.05)
	for k in range(1, SHARDS):
		await ui.wait(0.07)
		world.show_frame("wieza_okno_szklo", k)
		if k in [5, 7, 8]:
			Sfx.play("clink", -8.0, randf_range(1.5, 1.9))
	if flight.is_running():
		await flight.finished
	world.player.visible = true
	hero.turn_towards(beast.position, PI)
	_scene("wieza_tarcza")
	beast.play("fly", 1.2, 0.1)
	var hang := func(t: float) -> void:
		beast.raise(0.3 + 0.12 * sin(t * 6.0))
		beast.turn_towards(hero.global_position, 4.0 * get_process_delta_time())
		beast.animate(get_process_delta_time())
	Sfx.play("sting", -4.0)
	var wait := create_tween()
	wait.tween_method(hang, 0.0, 1.5, 1.5)
	await wait.finished
	beast.home = beast.position
	beast.set_physics_process(true)
	beast.provoke()


static func _on_hub() -> Transform3D:
	var at := World.in_room("wieza", Vector2(HUB.x, HUB.z))
	return Transform3D(Basis(Vector3.RIGHT, PI / 2.0), Vector3(at.x, HUB.y, at.y))


## Bije dzwon. Dwóch z tych, którzy stoją pod ratuszem, podnosi głowy, odwraca się do wieży i rusza w jej stronę.
func _town_hears() -> void:
	for i in 2:
		var who := world.enemies.filter(func(o: Enemy) -> bool: return o.id == "clock_runs_%d" % (i + 2))
		if who.is_empty():
			continue
		var z: Enemy = who[0]
		var tower := World.px(Vector2(712, 645))
		var to := Vector3(tower.x, 0, tower.y) - z.position
		var goal := atan2(to.x, to.z)
		z.yaw = goal + (2.3 if i == 0 else -1.9)
		_scene(world.camera_on(z.position))
		var from := z.position
		var turn := z.yaw
		var act := func(t: float) -> void:
			if not is_instance_valid(z):
				return
			var k := smoothstep(0.7, 1.7, t)
			z.yaw = lerpf(turn, goal, k)
			var step := maxf(0.0, t - 1.5)
			z.play("walk" if t > 0.7 else "idle", 1.0, 0.25)
			z.position = from + to.normalized() * step * 0.55
			z.animate(get_process_delta_time())
		create_tween().tween_method(act, 0.0, 2.9, 2.9)
		await ui.wait(0.25)
		Sfx.play("bell", -3.0, 0.8)
		await ui.wait(0.55)
		Sfx.play("zombie_idle%d" % (i + 1), -2.0)
		await ui.wait(2.15)
		z.position = from  # gracz wychodzi tamtymi drzwiami, więc nie mogą stać tuż za progiem

## Dzwon ściągnął tłum pod ratusz. Dwóch tłucze w drzwi, aż puszczają, i wchodzi do sali. Od tej chwili drzwi nie ma.
func _doors_break() -> void:
	var who: Array = world.enemies.filter(func(o: Enemy) -> bool: return o.id in ["clock_runs_0", "clock_runs_1"] and not o.dead())
	var inside: Array[Vector3] = []
	var sill := Gateway.sill(false)
	for i in who.size():
		var z: Enemy = who[i]
		inside.append(z.position)
		z.set_physics_process(false)
		z.position = Vector3(sill.x - 0.72 - 0.12 * i, 0, sill.y + (0.42 if i else -0.4))
		z.yaw = PI / 2.0 + (0.18 if i else -0.15)
		z.reset_physics_interpolation()
	Game.flags["clock_runs"] = false  # aż do ostatniego uderzenia drzwi są na obrazku całe
	_repaint()
	_scene("ratusz")
	world.dim = 0.6
	var beat := func(delta: float) -> void:
		for z: Enemy in who:
			z.animate(delta)
	var step := func(_t: float) -> void: beat.call(get_process_delta_time())
	await ui.wait(0.2)
	for k in 5:
		var z: Enemy = who[k % who.size()] if who else null
		if z:
			z.play("lunge", 1.35, 0.1, true)
		create_tween().tween_method(step, 0.0, 1.0, 0.62)
		await ui.wait(0.3)
		Sfx.play("impact", -1.0 + k * 0.6, 0.62 + 0.04 * (k % 2))
		Sfx.play("boards", -12.0 + 2.0 * k, 0.8)
		if k == 1 or k == 3:
			Sfx.play("zombie_idle%d" % (1 + k / 2), -3.0)
		await ui.wait(0.32)
	Game.flags["clock_runs"] = true
	_repaint()
	world.set_camera("ratusz")
	Sfx.play("smash", 0.0, 0.7)
	Sfx.play("boards", 0.0, 0.7)
	Sfx.play("zombie_scream", -4.0)
	for z: Enemy in who:
		z.play("walk", 1.2, 0.2)
		create_tween().tween_property(z, "position:x", z.position.x + 0.75, 1.0)
	create_tween().tween_method(step, 0.0, 1.0, 1.0)
	await ui.wait(1.0)
	_scene("rat_drzwi")
	var walk := create_tween().set_parallel()
	for i in who.size():
		var z: Enemy = who[i]
		var from := Vector3(Gateway.sill(true).x + 0.25 - 0.7 * i, 0, Gateway.sill(true).y + (0.35 if i else -0.3))
		var to := inside[i] - from
		z.position = from
		z.reset_physics_interpolation()
		z.yaw = atan2(to.x, to.z)
		z.play("walk", 1.0, 0.0)
		walk.tween_property(z, "position", inside[i], 2.6)
	walk.tween_method(step, 0.0, 1.0, 2.6)
	Sfx.play("zombie_idle2", -2.0)
	await ui.wait(2.7)
	for i in who.size():
		var z: Enemy = who[i]
		if is_instance_valid(z):
			z.position = inside[i]
			z.home = inside[i]
			z.set_physics_process(true)
	for id in ["town_hall", "hall_door"]:  # przez próg po prostu się przechodzi
		world.remove_spot(id)


## Od uderzeń dzwonu medalion puszcza, odbija się od podestu i toczy na środek podłogi. Tam leży, aż gracz go podniesie.
func _medal_falls() -> void:
	_scene("wieza_medal")
	world.dim = 0.4
	var coin: Gib = world._props.get("hub_medal")
	for i in 3:  # najpierw tylko drży
		Sfx.play("tick", -2.0, 0.6)
		if coin:
			var t := create_tween()
			t.tween_property(coin, "rotation:y", 0.16, 0.05)
			t.tween_property(coin, "rotation:y", 0.0, 0.08)
		await ui.wait(0.36)
	Sfx.play("bell", -5.0, 0.8)
	await ui.wait(0.3)
	var spot: Dictionary = Story.ROOMS["wieza"]["spots"].filter(func(o: Dictionary) -> bool: return o["id"] == "medal_ratusz")[0]
	if coin:
		var points: Array[Vector3] = [coin.position]
		for p: Vector3 in [Vector3(-0.12, 0.18, 0.13), Vector3(-0.24, 0.02, -0.28), Vector3(spot["at"].x, 0.012, spot["at"].y)]:
			var q := World.in_room("wieza", Vector2(p.x, p.z))
			points.append(Vector3(q.x, p.y, q.y))
		var start := coin.quaternion
		var flat := Quaternion(Vector3.UP, deg_to_rad(spot["prop"][1]))
		for i in 3:
			var high: float = [0.0, 0.26, 0.05][i]
			var fly := func(k: float) -> void:
				coin.position = points[i].lerp(points[i + 1], k) + Vector3.UP * (high * 4.0 * k * (1.0 - k))
				if i == 0:
					coin.position.y = lerpf(points[0].y, points[1].y, k * k)
				coin.quaternion = Quaternion(Vector3.RIGHT, (i + k) * 4.2 * (1.0 if i < 2 else 1.0 - k)) * (start if i < 2 else flat)
				coin.lit.refresh = 0.0
			var t := create_tween()
			t.tween_method(fly, 0.0, 1.0, [0.42, 0.46, 0.34][i])
			await t.finished
			Sfx.play("clink", [0.0, -3.0, -8.0][i], [0.8, 0.95, 1.1][i])
	world.remove_prop("hub_medal")
	_add_spot(spot, World.in_room("wieza", spot["at"]), "wieza")
	await ui.wait(1.3)


## Każdy medalion coś zmienia w miasteczku, wszystko jedno, który to. Gdy to już ostatni, kończy demo i zwraca true.
func _another_medal(which: String) -> bool:
	var nth := 1
	while Game.flags.get("medal_%d" % nth, false):
		nth += 1
	Game.flags["medal_%d" % nth] = true
	if nth == 2:
		for z in world.enemies.filter(func(o: Enemy) -> bool: return o.id == "0" and not o.dead()):  # kto ominął zombie w altance, ten już go nie spotka, bo znalazł go wieprz
			z.perish()
			z.visible = false
	for event: String in ["medal_%d" % nth, "medal_ratusz"]:
		if Story.LATE.has(event) and (event != "medal_ratusz" or which == event):
			_add_late(event)
	await ui.say(Story.LINES["medal_%d" % nth])
	if nth < LAST_MEDAL:
		return false
	await _finale()
	return true


## Płyta za ołtarzem: potrzebny łom i chwila spokoju.
func _slab() -> void:
	if world.in_danger(4.0):  # wystarczy odciągnąć ich na drugi koniec, nie trzeba zabijać wszystkich
		await ui.say(Story.LINES["too_close"])
		return
	if not Game.flags.get("slab_moved", false):
		if not Game.has("crowbar"):
			await ui.say(Story.LINES["slab_stuck"])
			_mark("slab", "puzzle")
			return
		await ui.say(Story.LINES["slab_open"])
		await _thaw()
		var bars := ui.bars(true)
		_scene("kosciol_zejscie")
		world.player.visible = false
		Sfx.play("pry", -3.0)
		await ui.wait(1.6)
		Sfx.play("slab")
		await fade(0.0, 1.8)
		await ui.wait(1.6)
		_end_scene()
		bars.queue_free()
		world.player.visible = true
		await get_tree().physics_frame
		_freeze()
		await fade(1.0, 0.7)
		Game.flags["slab_moved"] = true
	if not Game.flags.get("slab", false):
		await ui.say(Story.LINES["slab_down"])
		if not await ui.ask("Zejść na dół?"):
			return
	Game.flags["slab"] = true
	var start: Array = World.data()["rooms"]["podziemia"]["start"]
	await _through_door(Vector2(start[0], start[1]), Story.ROOMS["podziemia"]["yaw"], true)


## Drzwi między ulicą a budynkiem. Po scence z dzwonem ratusz stoi otworem i nie ma czego otwierać.
func _door_of(room: String) -> String:
	if room == "ratusz" and Game.flags.get("clock_runs", false):
		return ""
	return room if room in Story.DOORS else "pokoj"


## stairs: zamiast otwierających się drzwi słychać tylko kroki po schodach. door: czyje drzwi widać, a puste, gdy ich już nie ma.
func _through_door(to: Vector2, yaw: float, stairs := false, door := "pokoj") -> void:
	await fade(0.0, 0.35)
	var dark := ui.black()
	_fade = 1.0
	if stairs:
		for i in 5:
			Sfx.play_any("step_wood", 3, -4.0)
			await ui.wait(0.34)
	elif door == "":
		for i in 3:
			Sfx.play_any("step_stone", 3, -4.0)
			await ui.wait(0.34)
	else:
		await ui.door(door)
	var calm := not world.in_danger()
	world.move_player(to, yaw)
	_fade = 0.0
	dark.queue_free()
	await _thaw()
	if not stairs and door != "":
		Sfx.play("door_shut", -4.0)
	await fade(1.0, 0.5)
	if calm:
		Game.save_checkpoint(world.player.position, world.player.yaw)


## Zeszyt na stole: jeden wpis to jeden zapis gry i jedno zużyte pióro.
func _notebook(spot: Dictionary) -> void:
	var id: String = spot["id"]
	if not Game.flags.get(id, false):
		Game.flags[id] = true
		await ui.say(Story.LOOK[id])
	var pens: int = Game.counts.get("pen", 0)
	if pens == 0:
		await ui.say(Story.LINES["no_pen"])
		return
	if not await ui.ask("Zapisać grę?\nZużyję jedno pióro. Mam %d." % pens):
		return
	var slot := await ui.slots("ZAPISZ GRĘ", true)
	if slot == 0:
		return
	var p := world.player
	await fade(0.0, 0.35)
	p.visible = false
	world.camera_locked = true
	world.set_camera(spot["camera"])
	world.dim = 0.0
	world._torchlight(0.0)  # świat stoi, więc trzeba to przeliczyć ręcznie. Kartka leży tuż przed bohaterem i latarka wypaliłaby ją do białości, więc świeci tu tylko lampa na biurku
	await fade(1.0, 0.45)
	Sfx.play("quill", -2.0)
	await ui.wait(2.1)
	Game.take("pen")
	var ok := Game.save_game(slot, Story.ROOMS[spot["room"]]["name"], p.position, p.yaw, spot["camera"])
	if ok:
		Sfx.play("saved", -3.0)
		ui.toast("Gra zapisana. Pióra: %d" % (pens - 1))
	else:
		Game.give("pen")
		ui.toast("Nie udało się zapisać gry.")
	await ui.wait(1.7)
	await fade(0.0, 0.4)
	p.visible = true
	_free_camera()
	await _thaw()
	await fade(1.0, 0.45)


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
	if Game.WEAPONS.has(item):  # nowa broń od razu trafia do ręki
		Game.weapon = item
		world.player.hold(item)
	_done(id)
	return true


## Zapamiętuje, że miejsce jest już opróżnione, i gasi jego błysk.
func _done(id: String) -> void:
	Game.flags[id] = true
	if CHANGES.has(id):
		_repaint()
	world.remove_prop(id)
	if world._sparks.has(id):
		world._sparks[id].queue_free()
		world._sparks.erase(id)


## Zwraca true, gdy gra ma ruszyć dalej: z ostatniego punktu albo z zapisu.
func _game_over() -> bool:
	ui.black()
	var glow := ui.art(ui, "res://assets/ui/poswiata.png", Rect2(-60, -40, 440, 240))
	glow.stretch_mode = TextureRect.STRETCH_SCALE
	glow.modulate = Color(0.30, 0.02, 0.02, 0.8)
	var words := ui.art(ui, "res://assets/ui/smierc.png", Rect2(15, 40, 290, 95))
	words.pivot_offset = Vector2(145, 40)
	words.scale = Vector2(0.92, 0.92)
	words.create_tween().tween_property(words, "scale", Vector2(1.04, 1.04), 14.0)
	Sfx.ambience("")
	await fade(1.0, 1.2)
	var entries := ["Ostatni punkt", "Wczytaj grę", "Ekran tytułowy"]
	if not Game.any_save():
		entries.erase("Wczytaj grę")
	var at := 0
	while true:
		at = await ui.menu(func() -> Array: return entries, Rect2(90, 152, 140, 60), at, false)
		if entries[at] != "Wczytaj grę" or await _load_menu():
			break
	if entries[at] == "Ostatni punkt":
		Game.restore_checkpoint()
	await fade(0.0, 0.8)
	_clear_ui()
	return entries[at] != "Ekran tytułowy"
