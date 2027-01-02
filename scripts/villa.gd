class_name Villa
extends Scenes
## Wielka willa (17): pilnuje Niemego, który po niej krąży, i rządzi anomaliami.
## Gdy Marek założy serce dzwonka, Niemy schodzi do piwnicy i już stamtąd nie wraca (Cellar).
## Flagi: met_haunt (pierwsze spotkanie), villa_kitchen_open (deski zerwane z drzwi do kuchni), omens (anomalie wylosowane), omen_NAZWA: "drawn" albo "done".

const HOUSE := ["willa", "willa_gabinet", "willa_muzyczny", "willa_balowa", "willa_powozownia", "willa_kuchnia", "willa_galeria", "willa_sluzba", "willa_pietro", "willa_dziadkowie", "willa_szwalnia", "willa_goscinne", "willa_zabaw", Attic.ROOM] + Far.ROOMS + Cellar.ROOMS
const SAFE := "willa_sluzba"
const AWAY := [SAFE, Attic.ROOM]   # tu Niemy nie wchodzi
const ID := "niemy_willa"
const CLOSE := 5.0             # tak blisko drzwi, którymi wchodzi Marek, Niemego nie ma
const MAX_STUCK := 14.0        # tyle czeka za drzwiami, przy których Marek stoi, a potem rezygnuje

## Anomalie, z których nowa gra losuje DRAWN. Nazwa: piętro.
const OMENS := {
	"cien": "parter", "dziewczynka": "parter", "portret": "parter", "hustawka": "parter", "twarz": "parter", "krzesla": "parter", "pianino": "parter", "telefon": "parter", "wozek": "parter", "goscie": "parter",
	"pilka": "pietro", "mis": "pietro", "manekin": "pietro", "stopy": "pietro", "drzwi": "pietro", "pas": "pietro", "lustro": "pietro",
	"przescieradla": "strych", "kroki": "strych", "dzwonek": "piwnica",
}
## Skąd najlepiej ją widać albo gdzie poczekać, aż się zdarzy: pokój, miejsce, kierunek i to, czego potem szukać. Dla polecenia „anomalia”.
const SEEN_FROM := {
	"cien": ["willa", Vector2(15.2, 6.5), -PI / 2.0, "Patrz na róg korytarza."],
	"dziewczynka": ["willa", Vector2(0.4, 4.0), 0.0, "Ktoś przebiegnie za plecami Marka."],
	"hustawka": ["willa_galeria", Vector2(-1.5, 24.8), PI, "Patrz przez szyby na ogród."],
	"twarz": ["willa_galeria", Vector2(4.4, 24.7), PI / 2.0, "Patrz na szybę po lewej."],
	"pianino": ["willa", Vector2(-14.5, 8.9), PI, "Słuchaj."],
	"telefon": ["willa", Vector2(3.4, 9.5), 0.0, "Telefon stoi przy wejściu. Można odebrać."],
	"portret": ["willa", Vector2(10.7, 6.6), PI, "Zajrzyj do pokoju z kominkiem, a potem wyjdź i wróć."],
	"krzesla": ["willa", Vector2(-9.5, 12.9), PI, "Zajrzyj do jadalni, a potem wyjdź i wróć."],
	"goscie": ["willa", Vector2(15.8, 6.6), PI / 2.0, "Zajrzyj do sali balowej, a potem wyjdź i wróć."],
	"wozek": ["willa", Vector2(10.7, 6.6), -PI / 2.0, "Wróć do holu, na prawo od schodów."],
	"pilka": ["willa_pietro", Vector2(-14.6, 16.5), PI / 2.0, "Patrz na drzwi pokoju zabaw, po prawej."],
	"mis": ["willa_goscinne", Vector2(-20.3, 13.6), PI, "Wyjdź na korytarz i spójrz na róg przy schodach."],
	"manekin": ["willa_zabaw", Vector2(-10.4, 13.6), PI, "Wyjdź na korytarz."],
	"stopy": ["willa_pietro", Vector2(-9.4, 16.6), PI / 2.0, "Patrz na podłogę pod drzwiami łazienki."],
	"drzwi": ["willa_pietro", Vector2(-7.7, 16.6), PI * 0.75, "Patrz na szparę pod drzwiami łazienki."],
	"przescieradla": [Attic.ROOM, Vector2(-17.0, 13.3), PI, "Idź prosto wzdłuż prześcieradeł, a potem stań."],
	"pas": [Far.HALL, Vector2(0.9, 16.2), PI / 2.0, "Idź korytarzem i patrz w jego głąb."],
	"lustro": [Far.WARDROBE, Vector2(11.3, 2.2), 0.0, "Stań przed lustrem i się porusz."],
	"dzwonek": [Cellar.HALL, Vector2(7.6, 10.2), -PI / 2.0, "Stań na korytarzu i patrz na dzwonek na ścianie."],
	"kroki": [Attic.ROOM, Vector2(0.4, 13.9), -PI / 2.0, "Słuchaj, a potem spójrz na portrety przy klapie."],
}
const DRAWN := 10
const LEAST := {"parter": 4, "pietro": 3, "strych": 1}
const FIRST := Vector2(45.0, 90.0)     # po tylu sekundach od wejścia może się zdarzyć pierwsza
const BETWEEN := Vector2(90.0, 300.0)  # a tyle mija między dwiema

## Obrazy, na których coś się zmieniło, gdy Marek nie patrzył: pokój, w którym nie może go wtedy być, i ujęcia.
const PICTURES := {
	"portret": ["willa_kominek", "willa_kominek_2"],
	"krzesla": ["willa_jadalnia_w", "willa_jadalnia", "willa_jadalnia_2", "willa_jadalnia_e"],
	"goscie": ["wbal_zachod", "wbal_srodek", "wbal_wschod"],
	"manekin": ["wpie_srodek", "wpie_mieso", "wszw_drzwi", "wszw_rzad", "wszw_okno"],
}
const DOOR_OPEN := "villa_kitchen_open"
const BOARDED := ["willa_jadalnia", "willa_jadalnia_e"]  # stąd widać drzwi do kuchni

const PLAN_AT := Vector3(15.805, 11.1, 2.27)   # środek ramy nad kominkiem, PLAN_AT w tools/blender/villa.py, o trzy centymetry bliżej
const PHONE := Vector2(1.64, 0.5)
const PRAM := [Vector2(3.6, 13.2), Vector2(3.3, 9.0)]   # gdzie stoi wózek i gdzie Marek go potem znajduje
const PRAM_YAW := [205.0, 160.0]
const SWING := Vector2(3.5, 32.5)
const BEAM := 2.60             # na tej wysokości wisi huśtawka
const ROPE := 2.0
const FACE := Vector2(2.84, 25.92)   # szyba galerii od strony ogrodu

var _upper: Upper           # pierwsze piętro
var _attic: Attic           # strych
var _far: Far                # i pokoje za ścianą mięsa
var _cellar: Cellar
var _haunt: Haunt
var _gone := false           # konsola usunęła wszystkich, więc nowego nie będzie aż do wczytania gry
var _room := ""
var _entry := Vector3.ZERO   # którymi drzwiami Marek tu wszedł
var _comes := 0.0            # za ile sekund Niemy przyjdzie tymi samymi
var _stuck := 0.0
var _shots := 0
var _next := 60.0            # za ile sekund może się zdarzyć następna anomalia
var _wanted := ""            # tę anomalię zamówiono w konsoli
var _seen := {}              # ujęcia, które Marek już widział w tej sesji
var _altered := ""           # która z PICTURES właśnie wisi
var _noticed := false        # i czy Marek ją już zobaczył
var _pram: Gib
var _pram_body: StaticBody3D
var _pram_cells: Array[Vector2i] = []  # oczka siatki dróg pod wózkiem
var _rock := 0.0             # przez ile sekund wózek się jeszcze kołysze
var _swing: Gib
var _sway := 0.0             # jak mocno kołysze się huśtawka
var _clock := 0.0
var _rider: Actor
var _ring := 0.0             # za ile sekund telefon odezwie się znowu
var _rings := 0


## Woła to gra po zbudowaniu świata.
func setup() -> void:
	_haunt = null
	_gone = false
	_room = ""
	_comes = 0.0
	_shots = 0
	_next = randf_range(FIRST.x, FIRST.y)
	_seen = {}
	_wanted = ""
	_altered = ""
	_rock = 0.0
	_sway = 0.0
	_rider = null
	_rings = 0
	_upper = Upper.new(_main)
	_upper.setup()
	_attic = Attic.new(_main)
	_attic.setup()
	_far = Far.new(_main)
	_far.setup()
	_cellar = Cellar.new(_main)
	_cellar.setup()
	_hang_plan()
	if Game.flags.has("omen_strych"):  # tak ta anomalia nazywała się w starszych zapisach
		Game.flags["omen_kroki"] = Game.flags["omen_strych"]
		Game.flags.erase("omen_strych")
	if not Game.flags.get("omens", false):
		_draw()
	_swing = Gib.new()
	_world.add_child(_swing)
	_swing.place("swing")
	_swing.position = spot(SWING, "willa_galeria") + Vector3(0, BEAM, 0)
	_world.gibs.append(_swing)
	_pram = Gib.new()
	_world.add_child(_pram)
	_pram.place("pram")
	_world.gibs.append(_pram)
	_pram_body = _world._body(1)
	var shape := CollisionShape3D.new()
	var round := CylinderShape3D.new()
	round.radius = 0.36
	round.height = 2.0
	shape.shape = round
	shape.position.y = 1.0
	_pram_body.add_child(shape)
	_park(int(Game.flags.get("omen_wozek", "") == "done"))


## Losuje anomalie dla nowej gry. Zestaw zapisuje się razem z nią, więc wczytanie niczego nie zmienia.
func _draw() -> void:
	Game.flags["omens"] = true
	var names: Array = OMENS.keys()
	names.shuffle()
	var drawn := []
	for floor_name: String in LEAST:
		drawn.append_array(names.filter(func(n: String) -> bool: return OMENS[n] == floor_name).slice(0, LEAST[floor_name]))
	for n: String in names:
		if drawn.size() < DRAWN and n not in drawn:
			drawn.append(n)
	for n: String in drawn:
		Game.flags["omen_" + n] = "drawn"


func _park(at: int) -> void:
	_pram.position = spot(PRAM[at], "willa")
	_pram.rotation = Vector3(0, deg_to_rad(PRAM_YAW[at]), 0)
	_pram_body.position = _pram.position
	_world.unbar("willa", _pram_cells)
	_pram_cells = _world.bar(_pram.position, 0.36)
	for s in _world.spots:
		if s["id"] == "villa_pram":
			s["at"] = Vector2(_pram.position.x, _pram.position.z)


## Ujęcia, które teraz wyglądają inaczej. Woła to gra za każdym razem, gdy od nowa ustala tła.
func repaint() -> void:
	var open: bool = Game.flags.get(DOOR_OPEN, false)
	for list: Array in PICTURES.values():
		for c: String in list:
			_world.changed.erase(c)
	for c: String in BOARDED:
		if open:
			_world.changed[c] = c + "_otw"
	for c: String in PICTURES.get(_altered, []):
		_world.changed[c] = c + ("_otw" if open and c in BOARDED else "") + "_po"
	_upper.stand(_altered == "manekin")
	_upper.repaint()
	_attic.repaint()
	_cellar.repaint()


## Woła to główna pętla w każdej klatce.
func watch(delta: float) -> void:
	if _haunt != null and not (is_instance_valid(_haunt) and not _haunt.is_queued_for_deletion()):
		_haunt = null
		_gone = true
	var room := World.room_name(_hero.position)
	if room != _room:
		_upper.crossed(room)
		_attic.crossed(room)
		_far.crossed(room)
		_cellar.crossed(room)
		_crossed(room)
	_still_moving(delta)
	_upper.watch(delta)
	_attic.watch(delta)
	_far.watch(delta)
	_cellar.watch(delta)
	if room not in HOUSE or Game.day():
		_shots = _world.shots  # to, co padło w miasteczku, w willi już nikogo nie obudzi
		return
	if _haunt == null and not _gone and Night.begun() and not Game.flags.get("dead_" + ID, false):
		_shots = _world.shots
		_haunt = _world.add_enemy("haunt", ID, World.in_room("willa", Haunt.LOOP[8]), 0.0) as Haunt
		_settle()
		_haunt.return_home(_hero.position)
	_look_around()
	_remember()
	if _main._busy:
		return
	if _haunt and not _haunt.dead():
		_pursue(room, delta)
	_omens(delta)


## Od założenia serca dzwonka czeka w izbie służby, a gdy zagadka jest już rozwiązana, można go zabić.
func _settle() -> void:
	if Game.flags.get("bell_heart_put", false):
		_haunt.post = Cellar.stand()
		if Game.flags.get("bells_done", false) and not _haunt.mortal:
			_haunt.free_at_last()


func summon_to_cellar() -> Haunt:
	if _haunt == null or not is_instance_valid(_haunt):
		_haunt = _world.add_enemy("haunt", ID, World.in_room(Cellar.SERVANTS, Cellar.STANDS[0]), 0.0) as Haunt
		_gone = false
	_haunt.calm_down()
	_haunt.post = Cellar.stand()
	return _haunt


## Pokoje, do których Niemy nie wchodzi. Te za ścianą mięsa są wśród nich do zawalenia się barykady (garderoba zawsze, bo w lustrze widać tylko Marka), a piwnica do założenia serca dzwonka.
func away(room: String) -> bool:
	return room in AWAY or room in Far.ROOMS and (room == Far.WARDROBE or not Game.flags.get("barricade_fell", false)) or room in Cellar.ROOMS and not Game.flags.get("bell_heart_put", false)


func here() -> bool:
	return _room in HOUSE


# ------------------------------------------------------------------ Niemy ---
## Marek przeszedł przez drzwi.
func _crossed(room: String) -> void:
	var before := _room
	_room = room
	_entry = _hero.position
	_comes = 0.0
	_stuck = 0.0
	if _haunt == null or _haunt.dead():
		return
	var his := _haunt.where()
	if _haunt.mortal and room == Cellar.SERVANTS and his == room:  # nie ma już po co zasłaniać twarzy
		_haunt.hear()
		return
	if room not in HOUSE or away(room):
		if _haunt.hunting and not _haunt.knocked_out():
			_haunt.return_home(_hero.position)
		return
	if before not in HOUSE and room == "willa":
		_haunt.return_home(_hero.position)
	elif _haunt.lying():
		pass
	elif his != room and _haunt.hunting:
		if Haunt.reaches(before, room):
			_comes = randf_range(4.0, 7.0)
		else:
			_haunt.return_home(_hero.position)
	elif his == room and not _haunt.hunting and _haunt.position.distance_to(_hero.position) < CLOSE:
		_haunt.stand_aside(_hero.position)  # nigdy nie czeka tuż za drzwiami
	elif his == before and not _haunt.hunting and _haunt.tempted():
		_haunt.trail(room)


## Niemy przychodzi kilka sekund po Marku, tymi samymi drzwiami. Budzi go też strzał oddany za ścianą.
func _pursue(room: String, delta: float) -> void:
	var his := _haunt.where()
	if _world.shots != _shots:
		_shots = _world.shots
		if _haunt.lying() or away(room) or Haunt.floor_of(his) != Haunt.floor_of(room) or not Haunt.reaches(his, room):
			pass
		elif his == room:
			_haunt.hear()
		elif _comes <= 0.0:
			_comes = randf_range(6.0, 9.0)
	if _comes <= 0.0:
		if his != room and his != "willa" and _haunt.hunting and not _haunt.lying():
			_haunt.return_home(_hero.position)
		return
	if _hero.state in [Player.State.SCRIPTED, Player.State.DEAD] or _world.unseen:
		return
	_comes -= delta
	if _comes > 0.0:
		return
	if _hero.position.distance_to(_entry) < 2.4:  # nie wejdzie komuś prosto w plecy
		_stuck += 0.5
		_comes = 0.5 if _stuck < MAX_STUCK else 0.0
		if _comes == 0.0:
			_haunt.return_home(_hero.position)
		return
	_stuck = 0.0
	if not Haunt.by_stairs(_entry):
		Sfx.play("door_open", -2.0, 0.85)
	_haunt.arrive(_entry)


## Pierwsze spotkanie: za łukiem biblioteki przechodzi ktoś, kto zasłania sobie twarz cudzymi rękami.
func first_sight() -> void:
	Game.flags["met_haunt"] = true
	var bars := _begin()
	_shot("willa_luk")
	if _haunt == null:
		_haunt = _world.add_enemy("haunt", ID, World.in_room("willa", Haunt.LOOP[1]), 0.0) as Haunt
	_haunt.visible = false
	_haunt.process_mode = Node.PROCESS_MODE_DISABLED
	_hero.visible = false
	var ghost := _world.add_figure("mute", "hush_walk", World.in_room("willa", Vector2(-6.6, 8.1)), 0.0)
	await _ui.wait(0.9)
	for i in 3:
		Sfx.play_any("mute_step", 2, -12.0 + 3.0 * i)
		await _ui.wait(0.55)
	var t := ghost.create_tween()
	var to := World.in_room("willa", Vector2(-6.6, 4.3))
	t.tween_property(ghost, "position", Vector3(to.x, 0, to.y), 4.8)
	for i in 9:
		Sfx.play_any("mute_step", 2, -4.0)
		if i == 4:
			Sfx.play("mute_breath", 0.0, 0.9)
		await _ui.wait(0.56)
	await _main.fade(0.0, 0.4)
	ghost.queue_free()
	_hero.visible = true
	_haunt.visible = true
	_haunt.process_mode = Node.PROCESS_MODE_INHERIT
	_haunt.return_home(_hero.position)
	_hero.hold(Game.weapon)
	_finish(bars)
	_world._choose_camera()
	await _main.fade(1.0, 0.4)
	_main._freeze()
	await _ui.say(Story.LINES["met_haunt"])
	await _main._thaw()
	_main._busy = false


# ------------------------------------------------------------------- plan ---
static var _plan := {}


## Piętra, pokoje i drzwi z data/plan.json, w metrach od progu willi.
static func plan() -> Dictionary:
	if _plan.is_empty():
		_plan = JSON.parse_string(FileAccess.get_file_as_string("res://data/plan.json"))
	return _plan


## Flaga, która pamięta, że Marek był w tym pokoju.
static func been(floor_id: String, room: Dictionary) -> String:
	return "been_%s_%d_%d" % [floor_id, roundi(room["rect"][0]), roundi(room["rect"][1])]


## Piętro, miejsce na planie i pokój, w którym stoi Marek, albo pusty słownik, gdy jest poza willą.
func on_plan(p: Vector3) -> Dictionary:
	var room := World.room_name(p)
	if room not in HOUSE:
		return {}
	var o: Array = World.data()["rooms"][room]["offset"]
	var at := Vector2(p.x - o[0], o[2] - p.z)
	var best := {}
	var nearest := INF
	for f: Dictionary in plan()["floors"]:
		for r: Dictionary in f["rooms"]:
			if r.get("in", "") != room:
				continue
			var box := Rect2(r["rect"][0], r["rect"][1], r["rect"][2] - r["rect"][0], r["rect"][3] - r["rect"][1])
			var gap := at.distance_to(at.clamp(box.position, box.end))  # schody i wnęki nie mają na planie swojego prostokąta, więc liczy się najbliższy
			if gap < nearest:
				nearest = gap
				best = {"floor": f["id"], "at": at, "room": r}
	return best


## Zapamiętuje, gdzie Marek już był. Działa także wtedy, gdy nie ma jeszcze planu.
func _remember() -> void:
	var here := on_plan(_hero.position)
	if here:
		Game.flags[been(here["floor"], here["room"])] = true


## Plan wisi w ramie nad kominkiem. Gdy Marek go weźmie, zostaje pusta rama, a w tym miejscu można już tylko obejrzeć ogień.
func _hang_plan() -> void:
	if Game.flags.get("villa_plan", false):
		_world.remove_spot("villa_plan")
		return
	var at := spot(Vector2(PLAN_AT.x, PLAN_AT.y), "willa")
	_world.add_prop("villa_plan", "villa_plan", Transform3D(Basis.from_euler(Vector3(-0.07, -PI / 2.0, 0.0), EULER_ORDER_YXZ), at + Vector3(0, PLAN_AT.z, 0)))


func find_plan() -> void:
	await _ui.say(Story.LOOK["villa_plan"])
	Sfx.play("pickup")
	_main._done("villa_plan")
	_world.remove_spot("villa_plan")
	_remember()
	var here := on_plan(_hero.position)
	await _ui.villa_plan(here["floor"], here["at"], _hero.yaw)
	await _ui.say(Story.LOOK["villa_plan_kept"])


# ------------------------------------------------------------------ drzwi ---
## Drzwi do kuchni zabito deskami od strony jadalni. Łom je zdejmie, ale hałas niesie się po całym parterze.
func kitchen() -> void:
	if not Game.flags.get(DOOR_OPEN, false):
		Game.flags["tried_villa_kitchen"] = true
		await _ui.say(Story.LOOK["villa_kitchen"])
		if not Game.has("crowbar"):
			return
		if _world.in_danger(8.0):
			await _ui.say(Story.LINES["too_close"])
			return
		if not await _ui.ask(Story.LINES["kitchen_ask"]):
			return
		for i in 3:
			Sfx.play("pry", 0.0, 0.94 + 0.06 * i)
			await _ui.wait(1.3)
			Sfx.play("clang" if i < 2 else "boards", -4.0, 0.8 + 0.1 * i)
		Game.flags[DOOR_OPEN] = true
		_main._repaint()
		await _ui.say(Story.LINES["kitchen_open"])
		await _main._thaw()
		if _haunt and not _haunt.lying():
			_haunt.hear()
		return
	await _main._enter({"id": "villa_kitchen", "room": "willa", "door": "willa_kuchnia"})


## Te same drzwi od strony kuchni.
func boarded() -> void:
	if not Game.flags.get(DOOR_OPEN, false):
		Sfx.play("locked", -4.0)
		await _ui.say(Story.LOOK["kit_boards"])
		return
	await _main._enter({"id": "kit_boards", "room": "willa_kuchnia", "door": "willa", "enter": Vector2(7.2, 18.5), "enter_yaw": -PI / 2.0})


func meat() -> void:
	await _upper.meat()


func hatch() -> void:
	await _upper.hatch()


func great_stairs() -> void:
	await _far.stairs(_room == "willa")


func cellar() -> void:
	await _far.cellar()


func bells() -> void:
	await _cellar.board()


func medal_taken() -> void:
	_cellar.medal_taken()


func dolls() -> void:
	await _attic.dolls()


func portraits() -> void:
	await _ui.say(Story.LOOK["att_portraits_down" if Game.flags.get("omen_kroki", "") == "done" else "att_portraits"])


## Gablota w gabinecie. Mały kluczyk leży na strychu, w kącie córki.
func case() -> void:
	if Game.flags.get("rifle", false):
		if Game.flags.get("rest_rifle", false):
			await _main._spare("rifle")
		else:
			await _ui.say(Story.LOOK["rifle_empty"])
		return
	await _main._close_look({"id": "gab_case", "camera": "wgab_szyba", "dim": 0.05})
	_main._freeze()
	if not Game.flags.get("open_gab_case", false):
		if not Game.has("case_key"):
			Sfx.play("locked", -4.0)
			Game.flags["tried_gab_case"] = true
			await _ui.say(Story.LINES["case_locked"])
			return
		Sfx.play("unlock", 0.0, 1.3)
		Game.take("case_key")
		Game.flags["open_gab_case"] = true
		await _ui.wait(0.5)
		Sfx.play("door_open", -8.0, 1.5)
	await _main._item({"id": "rifle", "item": "rifle"})


## Płacz zza drzwi łazienki właśnie umilkł.
func hushed() -> bool:
	return _upper != null and _upper.hushed()


func telephone() -> void:
	if _rings == 0:
		await _ui.say(Story.LOOK["villa_phone"])
		return
	_rings = 0
	_over("telefon")
	Sfx.play("torch", -6.0, 0.7)
	await _ui.wait(0.7)
	Sfx.play("wheeze2", -10.0, 1.5)
	await _ui.wait(1.2)
	for i in 5:
		Sfx.play_any("step_wood", 3, -9.0)
		await _ui.wait(0.45)
	await _ui.say(Story.LINES["phone_answer"])


# --------------------------------------------------------------- anomalie ---
func _look_around() -> void:
	var cam := _world.camera_name
	_seen[cam] = true
	if _altered == "":
		return
	var among: bool = cam in PICTURES[_altered]
	if among:
		_noticed = true
	elif _noticed:  # Marek odwrócił wzrok, więc wszystko jest znowu tak, jak było
		_over(_altered)
		_altered = ""
		repaint()


## Polecenie z konsoli: stawia Marka tam, skąd widać tę anomalię, i pokazuje ją po chwili.
func conjure(omen: String) -> String:
	var from: Array = SEEN_FROM[omen]
	Game.flags["met_haunt"] = true
	Game.flags["omen_" + omen] = "drawn"
	if _altered != "":
		_altered = ""
		repaint()
	if omen == "wozek":
		_park(0)
	_world.move_player(World.in_room(from[0], from[1]), from[2])
	if _haunt:
		_haunt.return_home(_hero.position)
	_wanted = omen
	_next = 1.2
	return from[3]


func _over(omen: String) -> void:
	if Game.flags.get("omen_" + omen, "") != "":
		Game.flags["omen_" + omen] = "done"


## Ani w walce, ani w pościgu, ani w bezpiecznym pokoju, ani gdy Niemy stoi obok.
func _quiet() -> bool:
	return _room != SAFE and _hero.state == Player.State.FREE and not _world.camera_locked and not _world.in_danger(16.0) \
		and not (_haunt and (_haunt.hunting or _haunt.where() == _room and _haunt.position.distance_to(_hero.position) < 6.0))


func _omens(delta: float) -> void:
	_next -= delta
	if _next > 0.0 or not _quiet():
		return
	_next = 0.5
	if _wanted != "":
		if _wanted in PICTURES or _wanted == "wozek" or _fits(_wanted):
			show(_wanted)
			_wanted = ""
		return
	var ready := OMENS.keys().filter(func(n: String) -> bool: return Game.flags.get("omen_" + n, "") == "drawn" and n != _altered and _fits(n))
	if ready.is_empty():
		return
	show(ready.pick_random())


## Czy tę anomalię da się teraz pokazać: Marek musi stać tak, żeby gracz ją zobaczył.
func _fits(omen: String) -> bool:
	var cam := _world.camera_name
	var p := Vector2(_hero.position.x, _hero.position.z) - World.in_room(_room, Vector2.ZERO)
	p.y = -p.y
	match omen:
		"cien":
			return cam == "willa_korytarz" and p.x > 13.2 or cam == "willa_jadalnia" and p.x < -3.5
		"dziewczynka":
			return cam == "willa_hol" and p.y < 4.6
		"portret":
			return _altered == "" and _room == "willa" and _seen.has("willa_kominek_2") and cam not in PICTURES[omen]
		"krzesla":
			return _altered == "" and _room == "willa" and p.x < -5.3 and p.y < 13.0 and _seen.has("willa_jadalnia")
		"goscie":
			return _altered == "" and _room in ["willa", "willa_powozownia"] and _seen.has("wbal_srodek")
		"hustawka":
			return cam in ["wgal_ogrod", "wora_ogrod"] and _sway == 0.0
		"twarz":
			return cam == "wgal_wschod" and p.x > FACE.x + 0.4 and p.x < FACE.x + 3.4
		"pianino":
			return _room == "willa" and p.x < -9.5 and p.y > 4.0 and p.y < 14.0
		"telefon":
			return _room == "willa" and absf(p.x) < 5.0 and p.y < 13.0 and p.distance_to(PHONE) > 4.5 and _rings == 0
		"wozek":
			return _room == "willa" and absf(p.x) > 6.5 and _seen.has("willa_wozek")
		"manekin":
			return _altered == "" and not Game.flags.get("dolls_done", false) and _room in ["willa_dziadkowie", "willa_goscinne", "willa_zabaw"] and _seen.has("wszw_rzad")
	return _floor(omen).fits(omen, cam, p)


## Kto pokazuje tę anomalię, jeśli nie jest z parteru.
func _floor(omen: String) -> Scenes:
	return _attic if omen in Attic.OMENS else _far if omen in Far.OMENS else _cellar if omen in Cellar.OMENS else _upper


## Pokazuje anomalię. Ta, którą Marek dopiero zauważy, liczy się od chwili, gdy na nią spojrzy.
func show(omen: String) -> void:
	_next = randf_range(BETWEEN.x, BETWEEN.y)
	match omen:
		"portret", "krzesla", "goscie", "manekin":
			_altered = omen
			_noticed = false
			repaint()
			return
		"cien":
			_shadow()
		"dziewczynka":
			_runs_by()
		"hustawka":
			_sway = 1.0
			_clock = 0.0
		"twarz":
			_face()
		"pianino":
			Sfx.play("piano", -7.0)
		"telefon":
			_rings = 6
			_ring = 0.0
			return
		"wozek":
			_park(1)
			_rock = -1.0
			_over(omen)
			return
		_:
			if not _floor(omen).show(omen):
				return
	_over(omen)


## Zza rogu wysuwa się długi cień człowieka, staje i powoli się cofa. Za rogiem nikogo nie ma.
func _shadow() -> void:
	var east := _world.camera_name == "willa_korytarz"
	var edge := spot(Vector2(11.62, 7.64) if east else Vector2(-8.58, 14.56), "willa")
	var s := Sprite3D.new()
	s.texture = load("res://assets/ui/cien.png")
	s.shaded = false
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	s.pixel_size = 2.5 / s.texture.get_height()
	s.region_enabled = true
	s.centered = true
	s.rotation.y = 0.0 if east else PI   # ściana patrzy na południe albo na północ
	s.render_priority = -5
	_world.add_child(s)
	var wide := float(s.texture.get_width())
	var slide := func(k: float) -> void:
		var w := maxf(1.0, wide * k)
		s.region_rect = Rect2(wide - w if east else 0.0, 0, w, s.texture.get_height())
		s.flip_h = false
		s.position = edge + Vector3(w * s.pixel_size / 2.0, 1.27, 0)
		s.modulate.a = minf(1.0, 2.0 * k) * 0.8
	slide.call(0.0)
	var t := s.create_tween()
	t.tween_method(slide, 0.0, 1.0, 1.1).set_trans(Tween.TRANS_SINE)
	t.tween_interval(0.9)
	t.tween_method(slide, 1.0, 0.0, 1.9).set_trans(Tween.TRANS_SINE)
	t.tween_callback(s.queue_free)


## Za plecami Marka przebiega dziewczynka w koszuli nocnej, z korytarza do biblioteki.
func _runs_by() -> void:
	var way := [Vector2(7.4, 6.7), Vector2(4.9, 6.5), Vector2(3.0, 5.75), Vector2(-3.0, 5.75), Vector2(-5.0, 6.0), Vector2(-8.0, 6.2)]
	var girl := _world.add_figure("girl", "run", World.in_room("willa", way[0]), -90.0)
	var t := girl.create_tween()
	for i in range(1, way.size()):
		var to := spot(way[i], "willa")
		var step: Vector2 = way[i] - way[i - 1]
		t.tween_callback(func() -> void: girl.yaw = atan2(step.x, -step.y))
		t.tween_property(girl, "position", to, step.length() / 3.9)
	t.tween_callback(girl.queue_free)
	var feet := girl.create_tween().set_loops(14)
	feet.tween_callback(func() -> void: Sfx.play("step_stone%d" % randi_range(1, 3), -13.0, randf_range(1.5, 1.7)))
	feet.tween_interval(0.24)
	var laugh := girl.create_tween()
	laugh.tween_interval(2.6)
	laugh.tween_callback(func() -> void: Sfx.play("giggle", -14.0))


## Twarz po drugiej stronie szyby, mniejsza niż odbicie Marka. Zostaje po niej ślad oddechu.
func _face() -> void:
	var at := spot(FACE, "willa_galeria")
	var make := func(picture: String, height: float, size: float, out: float, turn: float) -> Sprite3D:
		var s := Sprite3D.new()
		s.texture = load("res://assets/ui/%s.png" % picture)
		s.shaded = false
		s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		s.pixel_size = size / s.texture.get_height()
		s.position = at + Vector3(0, height, -out)
		s.rotation.y = turn
		s.modulate.a = 0.0
		_world.add_child(s)
		return s
	var face: Sprite3D = make.call("twarz", 1.14, 0.42, 0.12, -0.75)  # patrzy za Markiem, w głąb galerii
	var breath: Sprite3D = make.call("oddech", 1.05, 0.40, 0.0, 0.0)
	var t := face.create_tween()
	t.tween_property(face, "modulate:a", 0.9, 0.25)
	t.tween_property(breath, "modulate:a", 0.35, 0.7)
	t.tween_interval(1.1)
	t.tween_property(face, "modulate:a", 0.0, 0.5)
	t.parallel().tween_property(face, "position:z", at.z - 0.8, 0.5)
	t.tween_callback(face.queue_free)
	var u := breath.create_tween()
	u.tween_interval(3.0)
	u.tween_property(breath, "modulate:a", 0.0, 3.0)
	u.tween_callback(breath.queue_free)


## To, co kołysze się albo dzwoni jeszcze przez chwilę.
func _still_moving(delta: float) -> void:
	if _main._busy:
		return
	if _sway > 0.0:
		var before := _clock
		_clock += delta
		_sway = maxf(0.0, 1.0 - _clock / 16.0)
		if _clock > 14.0 or _room != "willa_galeria":
			_sway = 0.0
		var swung := 0.42 * _sway * sin(_clock * 2.2)
		_swing.rotation = Vector3(swung, 0, 0)
		if fposmod(_clock, 2.85) < fposmod(before, 2.85) or before == 0.0:
			Sfx.play("rope_creak", -12.0, randf_range(0.95, 1.05))
		if _clock > 4.3 and before <= 4.3:  # przez chwilę ktoś na niej siedzi
			_rider = _world.add_figure("girl", "sit", Vector2(_swing.position.x, _swing.position.z), 180.0)
		if _rider:
			_rider.position = _swing.position + Vector3(0, -ROPE, 0).rotated(Vector3.RIGHT, swung)
			if _clock > 8.4 or _sway == 0.0:
				_rider.queue_free()
				_rider = null
	if _rock < 0.0 and _world.camera_name in ["willa_hol", "willa_schody_e", "willa_wozek"]:  # zaczyna się, gdy Marek na niego spojrzy
		_rock = 3.2
		Sfx.play("pram_squeak", -7.0)
	elif _rock > 0.0:
		_rock = maxf(0.0, _rock - delta)
		_pram.rotation.x = 0.05 * (_rock / 3.2) * sin(_rock * 6.6)
	if _rings > 0:
		_ring -= delta
		if _room != "willa":
			_rings = 0
			_over("telefon")
		elif _ring <= 0.0:
			_rings -= 1
			_ring = 4.0
			var far := _hero.position.distance_to(spot(PHONE, "willa"))
			if _rings > 0:
				Sfx.play("phone", -4.0 - far * 0.9)
			else:
				_over("telefon")
