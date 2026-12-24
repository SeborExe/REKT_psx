extends Node
## Stan gry wspólny dla wszystkich ekranów: ekwipunek, zdrowie, postęp, ustawienia i sterowanie.

const SETTINGS_PATH := "user://ustawienia.cfg"
const MAX_HP := 100
const CYLINDER := 6

const KEYS := {
	"forward": [KEY_W, KEY_UP], "back": [KEY_S, KEY_DOWN], "left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT],
	"run": [KEY_SHIFT], "aim": [KEY_CTRL, KEY_K], "action": [KEY_E, KEY_SPACE, KEY_ENTER], "reload": [KEY_R],
	"turn_around": [KEY_Q], "inventory": [KEY_TAB, KEY_I], "map": [KEY_M], "cancel": [KEY_ESCAPE, KEY_BACKSPACE],
}
const PAD := {
	"forward": [JOY_BUTTON_DPAD_UP], "back": [JOY_BUTTON_DPAD_DOWN], "left": [JOY_BUTTON_DPAD_LEFT], "right": [JOY_BUTTON_DPAD_RIGHT],
	"run": [JOY_BUTTON_X], "action": [JOY_BUTTON_A], "reload": [JOY_BUTTON_Y], "aim": [JOY_BUTTON_RIGHT_SHOULDER],
	"turn_around": [JOY_BUTTON_LEFT_SHOULDER], "inventory": [JOY_BUTTON_BACK], "map": [JOY_BUTTON_RIGHT_STICK], "cancel": [JOY_BUTTON_B, JOY_BUTTON_START],
}
const PAD_AXES := {
	"forward": [JOY_AXIS_LEFT_Y, -1.0], "back": [JOY_AXIS_LEFT_Y, 1.0], "left": [JOY_AXIS_LEFT_X, -1.0], "right": [JOY_AXIS_LEFT_X, 1.0],
	"aim": [JOY_AXIS_TRIGGER_RIGHT, 1.0],
}

# ustawienia
var modern_controls := false
var crt := true
var sharp := true  # postacie w 640x480
var volume := 8
var fullscreen := false

# postęp
var hp := MAX_HP
var loaded := 0
var items: Array[String] = []
var counts := {}
var flags := {}
var checkpoint := {}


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
			InputMap.action_add_event(action, b)
		if PAD_AXES.has(action):
			var m := InputEventJoypadMotion.new()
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


func reset() -> void:
	hp = MAX_HP
	loaded = 0
	items = []
	counts = {}
	flags = {}
	checkpoint = {}


func save_checkpoint(at: Vector3, yaw: float) -> void:
	checkpoint = {"at": at, "yaw": yaw, "hp": maxi(hp, 60), "loaded": loaded, "items": items.duplicate(), "counts": counts.duplicate(), "flags": flags.duplicate()}


func restore_checkpoint() -> void:
	hp = checkpoint["hp"]
	loaded = checkpoint["loaded"]
	items = checkpoint["items"].duplicate()
	counts = checkpoint["counts"].duplicate()
	flags = checkpoint["flags"].duplicate()


func has(item: String) -> bool:
	return item in items


func give(item: String, amount := 1) -> void:
	if not has(item):
		items.append(item)
	counts[item] = counts.get(item, 0) + amount


func take(item: String, amount := 1) -> void:
	counts[item] = counts.get(item, 0) - amount
	if counts[item] <= 0:
		counts.erase(item)
		items.erase(item)


func places_found() -> int:
	return Story.PLACES.keys().filter(func(n: int) -> bool: return flags.get("place_%d" % n, false)).size()


## Przenosi naboje z pudełka do bębna. Zwraca, ile się zmieściło.
func reload() -> int:
	var n := mini(CYLINDER - loaded, counts.get("ammo", 0))
	if n > 0:
		loaded += n
		take("ammo", n)
	return n


func condition() -> int:
	return 0 if hp > 65 else (1 if hp > 30 else 2)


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
