class_name Scenes
extends RefCounted
## Wspólne narzędzia scenek: czarne pasy, zmiana ujęć i chodzenie bohatera, gdy gracz nie steruje.
## Drugi etap (Hole) i pierwsza noc (Night) dokładają do tego swoje sceny.

## Siła latarki w zbliżeniach: z bliska świeciłaby za mocno.
const DIM := {
	"wizb_dzwonki": 0.2,
	"dom_gardziel": 0.07, "dom_palenisko": 0.12, "dom_skok": 0.2, "dom_podloga": 0.25, "jaskinia_dziura": 0.6, "jaskinia_sciana": 0.25, "jaskinia_krzyk": 0.4, "jaskinia_butelka": 0.5, "jaskinia_rozdarta": 0.5,
	"wkat_lalki": 0.0, "wkat_lalki_po": 0.0, "wpie_mieso": 0.3,
	"noc_drzwi": 0.5, "pies": 0.25, "pies_zblizenie": 0.25, "pies_marek": 0.4,
}

var _main: Node
var _world: World:
	get: return _main.world
var _ui: Ui:
	get: return _main.ui
var _hero: Player:
	get: return _main.world.player


func _init(main: Node) -> void:
	_main = main


## Miejsce w pokoju, w metrach od jego środka, albo na mapie miasteczka, gdy pokoju nie ma.
static func spot(p: Vector2, room := "") -> Vector3:
	var q := World.px(p) if room == "" else World.in_room(room, p)
	return Vector3(q.x, 0, q.y)


func _place(p: Vector2, yaw: float, room := "") -> void:
	_hero.position = spot(p, room)
	_hero.yaw = yaw
	_hero.lift = 0.0


## Idzie tam między meblami, tak jak poszedłby gracz.
func _walk(to: Vector2, room: String, pace := 0.95, clip := "walk") -> void:
	var goal := spot(to, room)
	var path := _world.route(_hero.position, goal)
	path.append(Vector2(goal.x, goal.z))
	_hero.walk_to(path.slice(1) if path.size() > 2 else path, pace, clip)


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
