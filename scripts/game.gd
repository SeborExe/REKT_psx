extends Node
## Stan gry wspólny dla wszystkich ekranów: ekwipunek, zdrowie, postęp, ustawienia i sterowanie.

const SETTINGS_PATH := "user://ustawienia.cfg"
const MAX_HP := 100
## Broń: ile strzałów mieści, czym się ją ładuje, ile sztuk idzie na raz i początek nazw jej animacji.
## Ruch, który ma własną animację, jest podany osobno, na przykład "shoot".
const WEAPONS := {
	"knife": {"holds": 0, "clips": "knife_"},
	"pipe": {"holds": 0, "clips": "pipe_"},
	"axe": {"holds": 0, "clips": "axe_"},
	"revolver": {"holds": 6, "ammo": "ammo", "uses": 1, "clips": ""},
	"shotgun": {"holds": 2, "ammo": "shells", "uses": 2, "clips": "long_"},
	"rifle": {"holds": 3, "ammo": "slugs", "uses": 1, "clips": "long_", "shoot": "rifle_shoot", "reload": "rifle_reload"},
	"molotov": {"holds": 1, "clips": "throw_", "aim_idle": "throw_idle", "shoot": "throw", "thrown": true},
}
## Co z czego powstaje. Kolejność nie ma znaczenia, a z każdej kupki schodzi jedna sztuka.
const RECIPES := [["bandage", "bottle", "molotov"], ["gear", "axle", "clockwork"], ["rope", "hay_hook", "rope_hook"]]
const HEALS := {"bandage": 40, "medicine": 100, "bottle": 15}  # mała apteczka, duża i whisky, która krzepi tylko trochę
const DRUNK := 45.0       # ile sekund szumi w głowie po jednej butelce
const CURES := ["medicine", "antidote"]
const POISON := 150.0     # po tylu sekundach trucizna sama przestaje działać
const POISON_EVERY := 5.0 # co tyle sekund zabiera punkt zdrowia
const POISON_LEAVES := 5  # ale sama nie zabija
const POCKETS := 8        # miejsca w ekwipunku na początku gry
const MOST_POCKETS := 12  # i po wszystkich powiększeniach
const BAGS := {"backpack": 2, "satchel": 2}  # powiększenia ekwipunku: nosi się je na sobie i nie zajmują miejsca
const LOOSE := ["pen", "medal"]  # drobiazgi, które leżą w teczce i nie zajmują miejsca
## Tylko to można wyrzucić z ekwipunku. Broń, klucze i rzeczy potrzebne dalej zostają, bo bez nich nie dałoby się skończyć gry.
const DISPOSABLE := ["ammo", "shells", "slugs", "bandage", "medicine", "antidote", "bottle", "molotov"]
const SLOTS := 4          # miejsca na zapis gry
const SAVE_VERSION := 4

const KEYS := {
	"forward": [KEY_W, KEY_UP], "back": [KEY_S, KEY_DOWN], "left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT],
	"run": [KEY_SHIFT], "aim": [KEY_CTRL, KEY_K], "action": [KEY_E, KEY_SPACE, KEY_ENTER], "reload": [KEY_R],
	"turn_around": [KEY_Q], "inventory": [KEY_TAB, KEY_I], "map": [KEY_M], "cancel": [KEY_ESCAPE, KEY_BACKSPACE], "pause": [KEY_ESCAPE, KEY_BACKSPACE],
	"torch": [KEY_T],
	"next_weapon": [KEY_F], "knife": [KEY_1], "revolver": [KEY_2], "shotgun": [KEY_3], "pipe": [KEY_4], "rifle": [KEY_5], "axe": [KEY_6], "molotov": [KEY_7],
}
## Pad opisany jak ten z PlayStation: A to krzyżyk, B kółko, X kwadrat, Y trójkąt, BACK to Create, a START to Options.
const PAD := {
	"forward": [JOY_BUTTON_DPAD_UP], "back": [JOY_BUTTON_DPAD_DOWN], "left": [JOY_BUTTON_DPAD_LEFT], "right": [JOY_BUTTON_DPAD_RIGHT],
	"run": [JOY_BUTTON_X], "action": [JOY_BUTTON_A], "cancel": [JOY_BUTTON_B], "map": [JOY_BUTTON_Y],
	"inventory": [JOY_BUTTON_START, JOY_BUTTON_TOUCHPAD], "pause": [JOY_BUTTON_BACK], "reload": [JOY_BUTTON_RIGHT_SHOULDER], "next_weapon": [JOY_BUTTON_LEFT_SHOULDER], "torch": [JOY_BUTTON_RIGHT_STICK],
}
const PAD_AXES := {
	"forward": [JOY_AXIS_LEFT_Y, -1.0], "back": [JOY_AXIS_LEFT_Y, 1.0], "left": [JOY_AXIS_LEFT_X, -1.0], "right": [JOY_AXIS_LEFT_X, 1.0],
	"aim": [JOY_AXIS_TRIGGER_RIGHT, 1.0], "turn_around": [JOY_AXIS_TRIGGER_LEFT, 1.0],
}
## Nazwy klawiszy i przycisków w tekstach: {nazwa}: [klawiatura, pad].
const HINTS := {
	"ok": ["Enter", "✕"], "act": ["Akcja", "✕"], "aim": ["Ctrl lub prawy przycisk myszy", "przytrzymaj R2"], "fire": ["E, Spacja lub lewy przycisk myszy", "✕"],
	"look": ["Mysz: rozglądanie się\nLewy przycisk: strzał i cios", "Prawa gałka: rozglądanie się\nR2 i ✕: strzał i cios"],
	"torch": ["T", "R3"], "bag": ["Tab", "Options"], "map": ["M", "△"], "skip": ["Esc", "○"],
	"swap": ["klawiszem F albo 1, 2, 3, 4", "przyciskiem L1"], "swap_pipe": ["klawiszem F, a rura ma też klawisz 4", "przyciskiem L1"],
	"swap_rifle": ["klawiszem F, a strzelba ma też klawisz 5", "przyciskiem L1"], "swap_axe": ["klawiszem F, a siekiera ma też klawisz 6", "przyciskiem L1"],
}

signal device_changed  # gracz przesiadł się z klawiatury na pad albo z powrotem

var pad := false   # ostatnio użyty był pad
var look := Vector2.ZERO  # o ile piksel przesunęła się mysz, zbiera to i zeruje Eyes
var dpad := false  # i to jego strzałki, które zawsze sterują po staremu

# ustawienia
var modern_controls := false
var crt := true
var sharp := true  # postacie w 640x480
var volume := 8
var fullscreen := false

# postęp
var hp := MAX_HP
var weapon := ""          # co bohater trzyma w ręku
var loaded := {}          # broń: ile w niej nabojów
var items: Array[String] = []
var pockets := POCKETS    # ile miejsc ma teraz ekwipunek
var counts := {}
var docs: Array[String] = []  # przeczytane dokumenty, nie zajmują kieszeni
var flags := {}
var checkpoint := {}
var box := {}             # skrzynia, wspólna dla wszystkich bezpiecznych pokojów: przedmiot: ile
var played := 0.0         # czas gry w sekundach
var drunk := 0.0          # ile sekund bohater będzie jeszcze pijany
var poison := 0.0         # ile sekund trucizna będzie jeszcze działać
var grime := []           # krew na ubraniu, opisuje ją Grime
var god := false          # konsola: nic nie rani gracza
var eyes := true          # jaskinia pod basenem z oczu Marka; false przywraca w niej zwykłe kamery (konsola: "oczy")
var endless := false      # konsola: naboje się nie kończą
var save_path := "user://zapis_%d.sav"


func _ready() -> void:
	for action: String in KEYS:
		InputMap.add_action(action, 0.35)
		for key: Key in KEYS[action]:
			var e := InputEventKey.new()
			e.physical_keycode = key
			InputMap.action_add_event(action, e)
		for button: JoyButton in PAD.get(action, []):
			var b := InputEventJoypadButton.new()
			b.button_index = button
			b.device = -1  # dowolny podłączony pad
			InputMap.action_add_event(action, b)
		if PAD_AXES.has(action):
			var m := InputEventJoypadMotion.new()
			m.device = -1
			m.axis = PAD_AXES[action][0]
			m.axis_value = PAD_AXES[action][1]
			InputMap.action_add_event(action, m)
	var aim := InputEventMouseButton.new()
	aim.button_index = MOUSE_BUTTON_RIGHT
	InputMap.action_add_event("aim", aim)
	var fire := InputEventMouseButton.new()
	fire.button_index = MOUSE_BUTTON_LEFT
	InputMap.action_add_event("action", fire)
	load_settings()


func _input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		look += (event as InputEventMouseMotion).screen_relative
	var button := event as InputEventJoypadButton
	var stick := event as InputEventJoypadMotion
	if button and button.pressed:
		_device(true)
		dpad = button.button_index in [JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_RIGHT] or dpad
	elif stick and absf(stick.axis_value) > 0.5:
		_device(true)
		dpad = dpad and not stick.axis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y]
	elif (event is InputEventKey or event is InputEventMouseButton) and event.is_pressed():
		_device(false)
		dpad = false


func _device(is_pad: bool) -> void:
	if pad != is_pad:
		pad = is_pad
		device_changed.emit()


## Wstawia w tekst nazwy klawiszy albo przycisków, zależnie od tego, czym gra gracz.
func keys(text: String) -> String:
	for name: String in HINTS if "{" in text else {}:
		text = text.replace("{%s}" % name, HINTS[name][int(pad)])
	return text


## Sterowanie jak w starych Resident Evil: lewo i prawo obracają postać.
func tank() -> bool:
	return not modern_controls or dpad


func reset() -> void:
	hp = MAX_HP
	loaded = {}
	items = ["knife"]
	counts = {"knife": 1}
	pockets = POCKETS
	weapon = "knife"
	docs.assign(Story.BROUGHT)
	flags = {}
	checkpoint = {}
	box = {}
	played = 0.0
	drunk = 0.0
	poison = 0.0
	grime = []


## Nowa gra: późne popołudnie, puste miasto i puste ręce. Bez flagi "day" jest noc: domy są otwarte, a po pierwszym spotkaniu (met_zombie) wszędzie chodzą zombie.
func begin() -> void:
	reset()
	flags["day"] = true
	take("knife")


func day() -> bool:
	return flags.get("day", false)


## Punkt, do którego wraca się po śmierci. Bez zapisu na dysku.
func save_checkpoint(at: Vector3, yaw: float, least_hp := 60) -> void:
	checkpoint = {"at": at, "yaw": yaw, "hp": maxi(hp, least_hp), "weapon": weapon, "loaded": loaded.duplicate(), "items": items.duplicate(), "pockets": pockets, "counts": counts.duplicate(), "docs": docs.duplicate(), "flags": flags.duplicate(), "box": box.duplicate(), "played": played, "poison": poison, "grime": grime.duplicate(true)}


func restore_checkpoint() -> void:
	hp = checkpoint["hp"]
	weapon = checkpoint["weapon"]
	loaded = checkpoint["loaded"].duplicate()
	items.assign(checkpoint["items"])
	pockets = maxi(checkpoint.get("pockets", POCKETS), mini(items.size(), MOST_POCKETS))  # starsze zapisy miały 12 miejsc i nic z nich nie przepada
	counts = checkpoint["counts"].duplicate()
	docs.assign(checkpoint["docs"])
	for i in Story.BROUGHT.size():  # w starszych zapisach nie było wszystkich
		if Story.BROUGHT[i] not in docs:
			docs.insert(i, Story.BROUGHT[i])
	flags = checkpoint["flags"].duplicate()
	box = checkpoint["box"].duplicate()
	played = checkpoint["played"]
	grime = checkpoint.get("grime", []).duplicate(true)
	poison = checkpoint.get("poison", 0.0)
	drunk = 0.0


## Zapisuje bieżący stan w podanym miejscu. Zwraca, czy się udało.
func save_game(slot: int, place: String, at: Vector3, yaw: float, camera := "schron_zeszyt") -> bool:
	save_checkpoint(at, yaw, 1)
	var path := save_path % slot
	var f := FileAccess.open(path + ".tmp", FileAccess.WRITE)
	if f == null:
		return false
	f.store_var({"version": SAVE_VERSION, "place": place, "camera": camera, "date": Time.get_datetime_string_from_system(false, true).left(16), "found": places_found(), "state": checkpoint})
	var ok := f.get_error() == OK
	f.close()  # dopiero cały plik zastępuje poprzedni zapis
	return ok and DirAccess.rename_absolute(path + ".tmp", path) == OK


## Zawartość zapisu albo pusty słownik, gdy go nie ma lub jest uszkodzony.
func read_save(slot: int) -> Dictionary:
	var f := FileAccess.open(save_path % slot, FileAccess.READ)
	if f == null or f.get_length() < 8:
		return {}
	var d: Variant = f.get_var()
	if d is not Dictionary or d.get("version") != SAVE_VERSION or d.get("state") is not Dictionary:
		return {}
	return d if d["state"].has_all(["at", "yaw", "hp", "weapon", "loaded", "items", "counts", "docs", "flags", "box", "played"]) else {}


func load_game(slot: int) -> bool:
	var d := read_save(slot)
	if d.is_empty():
		return false
	checkpoint = d["state"]
	if not checkpoint["flags"].get("day", false):  # w starszych zapisach noc zaczynała się bez przebudzenia i bez psa
		checkpoint["flags"].merge({"woke": true, "met_zombie": true, "alone": true})
	restore_checkpoint()
	return true


func any_save() -> bool:
	return range(1, SLOTS + 1).any(func(slot: int) -> bool: return not read_save(slot).is_empty())


func has(item: String) -> bool:
	return item in items or item in LOOSE and counts.get(item, 0) > 0


func disposable(item: String) -> bool:
	return item in DISPOSABLE


func full() -> bool:
	return items.size() >= pockets


## Dokłada miejsca w ekwipunku, na przykład za znalezioną torbę.
func add_pockets(more: int) -> void:
	pockets = clampi(pockets + more, POCKETS, MOST_POCKETS)


## Czy jest gdzie schować: nowa rzecz potrzebuje wolnego miejsca, chyba że trafia do teczki.
func fits(item: String) -> bool:
	return has(item) or item in LOOSE or BAGS.has(item) or not full()


func give(item: String, amount := 1) -> void:
	if BAGS.has(item):
		if not flags.get(item, false):
			flags[item] = true
			add_pockets(BAGS[item])
		return
	if not has(item) and item not in LOOSE:
		items.append(item)
	counts[item] = counts.get(item, 0) + amount


func take(item: String, amount := 1) -> void:
	counts[item] = counts.get(item, 0) - amount
	if counts[item] <= 0:
		counts.erase(item)
		items.erase(item)
		if item == weapon:
			next_weapon()


## Co powstanie z dwóch rzeczy, albo "", gdy do siebie nie pasują.
func recipe(a: String, b: String) -> String:
	for r: Array in RECIPES:
		if a != b and a in r.slice(0, 2) and b in r.slice(0, 2):
			return r[2]
	return ""


## Czy da się je teraz połączyć: muszą do siebie pasować i musi być gdzie schować to, co powstanie.
func can_combine(a: String, b: String) -> bool:
	var made := recipe(a, b)
	return made != "" and (fits(made) or counts.get(a, 0) == 1 or counts.get(b, 0) == 1)


## Łączy dwie rzeczy w trzecią. Zwraca false, gdy się nie da; wtedy niczego nie zużywa.
func combine(a: String, b: String) -> bool:
	var made := recipe(a, b)
	if not can_combine(a, b):
		return false
	take(a)
	take(b)
	give(made)
	return true


## Przekłada całą kupkę z ekwipunku do skrzyni i z powrotem. Naboje, które są w broni, w niej zostają.
func store(item: String) -> void:
	box[item] = box.get(item, 0) + counts.get(item, 0)
	take(item, counts.get(item, 0))


func retrieve(item: String) -> bool:
	if not fits(item):
		return false
	give(item, box[item])
	box.erase(item)
	if weapon == "" and WEAPONS.has(item):
		weapon = item
	return true


func places_found() -> int:
	return Story.PLACES.keys().filter(func(n: int) -> bool: return flags.get("place_%d" % n, false)).size()


func kills() -> int:
	return flags.keys().filter(func(f: String) -> bool: return f.begins_with("dead_")).size()


## Bierze do ręki następną broń z ekwipunku, a gdy żadnej nie ma, zostaje z pustymi rękami.
func next_weapon() -> void:
	var owned := WEAPONS.keys().filter(has)
	weapon = owned[(owned.find(weapon) + 1) % owned.size()] if owned else ""


## Długa broń zajmuje obie ręce także w marszu.
func two_handed() -> bool:
	return weapon != "" and WEAPONS[weapon]["clips"] == "long_"


## Koktajl: rzuca się nim i znika z ręki.
func thrown() -> bool:
	return weapon != "" and WEAPONS[weapon].get("thrown", false)


## Nóż, rura i siekiera: bez nabojów, za to trzeba podejść.
func melee() -> bool:
	return weapon != "" and WEAPONS[weapon]["holds"] == 0


func rounds(of := weapon) -> int:
	return loaded.get(of, 0)


## Ile jeszcze można załadować: tyle, ile brakuje i ile jest w kieszeni, ale zawsze na pełny strzał.
func loadable(of := weapon) -> int:
	var w: Dictionary = WEAPONS.get(of, {})
	if not w.has("ammo"):
		return 0
	var n := mini(w["holds"] - rounds(of), counts.get(w["ammo"], 0))
	return n - n % int(w["uses"])


## Przenosi naboje z kieszeni do broni. Zwraca, ile ich weszło.
func reload(of := weapon) -> int:
	var n := loadable(of)
	if n > 0:
		loaded[of] = rounds(of) + n
		take(WEAPONS[of]["ammo"], n)
	return n


## Zużywa naboje na jeden strzał. Zwraca false, gdy w broni jest pusto.
func spend() -> bool:
	var uses: int = WEAPONS[weapon]["uses"]
	if rounds() < uses and not endless:
		return false
	if not endless:
		loaded[weapon] = rounds() - uses
	return true


## Czy wypicie tego coś teraz da. Nie dotyczy bandaża, bo jego się nie pije.
func wants(what: String) -> bool:
	if what == "bottle":
		return drunk <= DRUNK
	return poison > 0.0 or what == "medicine" and hp < MAX_HP


## Wypija lekarstwo, antidotum albo whisky. Po whisky szumi w głowie, a druga butelka to wydłuża, ale nie bez końca.
func drink(what := "bottle") -> void:
	take(what)
	hp = mini(MAX_HP, hp + HEALS.get(what, 0))
	if what in CURES:
		poison = 0.0
	if what == "bottle":
		drunk = minf(DRUNK * 2.0, drunk + DRUNK)


## Jak bardzo jest pijany: 0 wcale, 1 najmocniej, po dwóch butelkach. Przez ostatnie sekundy trzeźwieje.
func tipsy() -> float:
	return clampf(drunk / 12.0, 0.0, 1.0) * lerpf(0.75, 1.0, clampf(drunk / DRUNK - 1.0, 0.0, 1.0))


func condition() -> int:
	return 0 if hp > 65 else (1 if hp > 30 else 2)


## Ciężko ranny albo zatruty: idzie wolniej i trzyma się za brzuch.
func ailing() -> bool:
	return condition() == 2 or poison > 0.0


func load_settings() -> void:
	var c := ConfigFile.new()
	if c.load(SETTINGS_PATH) == OK:
		modern_controls = c.get_value("gra", "nowoczesne_sterowanie", modern_controls)
		crt = c.get_value("obraz", "crt", crt)
		sharp = c.get_value("obraz", "ostre_postacie", sharp)
		fullscreen = c.get_value("obraz", "pelny_ekran", fullscreen)
		volume = clampi(c.get_value("dzwiek", "glosnosc", volume), 0, 10)
	apply_settings()


func apply_settings() -> void:
	AudioServer.set_bus_volume_db(0, linear_to_db(volume / 10.0))
	AudioServer.set_bus_mute(0, volume == 0)
	if DisplayServer.get_name() != "headless":
		var mode := DisplayServer.window_get_mode()
		if fullscreen and mode != DisplayServer.WINDOW_MODE_FULLSCREEN:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
		elif not fullscreen and mode == DisplayServer.WINDOW_MODE_FULLSCREEN:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)


func save_settings() -> void:
	var c := ConfigFile.new()
	c.set_value("gra", "nowoczesne_sterowanie", modern_controls)
	c.set_value("obraz", "crt", crt)
	c.set_value("obraz", "ostre_postacie", sharp)
	c.set_value("obraz", "pelny_ekran", fullscreen)
	c.set_value("dzwiek", "glosnosc", volume)
	c.save(SETTINGS_PATH)
