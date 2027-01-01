class_name Far
extends Scenes
## Pierwsze piętro willi (17) za ścianą mięsa: pokój córki, sypialnia rodziców, garderoba i szczyt wielkich schodów.
## Flagi: par_night (klucz zabrany), barricade_fell (barykada na schodach puściła), open_villa_cellar (kłódka zdjęta).

const HALL := "willa_wschod"
const WARDROBE := "willa_garderoba"
const ROOMS := [HALL, "willa_corki", "willa_rodzice", WARDROBE]
const OMENS := ["pas", "lustro"]

const MAN := Vector2(12.9, 16.3)       # tu stoi człowiek z pasem
const GLASS := [10.35, 12.25]          # lustro: od, do
const LATE := 0.5                      # o tyle spóźnia się odbicie
const GIRL := [Vector2(10.9, -4.6), Vector2(8.6, -7.1)]   # po drugiej stronie lustra: gdzie stoi i dokąd się cofa

var _room := ""
var _falls := -1.0          # za ile sekund puści barykada
var _mirror: Mirror
var _man: Actor
var _girl: Actor
var _watched := 0.0         # jak długo Marek patrzy w spóźnione lustro


func setup() -> void:
	_room = ""
	_falls = -1.0
	_mirror = null
	_man = null
	_girl = null


func crossed(room: String) -> void:
	_room = room
	_falls = 1.1 if room == HALL and Game.flags.get("par_night", false) and not Game.flags.get("barricade_fell", false) else -1.0
	if _mirror:
		_mirror.queue_free()
		_mirror = null
	if _girl:
		_girl.queue_free()
		_girl = null
		_main.villa._over("lustro")
	if room == WARDROBE:
		_mirror = Mirror.new()
		_world.add_child(_mirror)
		_mirror.reflect(_hero, spot(Vector2.ZERO, WARDROBE).z)
		_mirror.animate(0.0)


func watch(delta: float) -> void:
	if _falls > 0.0 and _room == HALL and not _main._busy and _hero.state == Player.State.FREE:
		_falls -= delta
		if _falls <= 0.0:
			_collapse()
	if _girl and not _main._busy:
		_watched += delta
		if _watched > 0.9 and _girl.visible and _girl.get_meta("steps", false) == false:
			_withdraws()


func fits(omen: String, cam: String, p: Vector2) -> bool:
	match omen:
		"pas":
			return _room == HALL and cam == "wsch_srodek" and p.x < 4.6 and _man == null
		"lustro":
			return _room == WARDROBE and cam == "wgar_lustro" and _mirror != null and p.x > GLASS[0] - 0.4 and p.x < GLASS[1] + 0.4 and p.y < 3.4 and _hero.facing().z > 0.5
	return false


## Zwraca true, gdy anomalia już się wydarzyła, a false, gdy jeszcze trwa.
func show(omen: String) -> bool:
	if omen == "pas":
		_stands()
		return true
	_mirror.late = LATE
	_watched = 0.0
	_girl = _world.add_figure("girl", "idle", Vector2.ZERO, 0.0)
	_girl.position = spot(GIRL[0], WARDROBE)
	_girl.turn_towards(_mirror.position, PI)
	Sfx.play("mute_breath", -16.0, 1.5)
	return false


# --------------------------------------------------------------- anomalie ---
## W głębi korytarza stoi wysoki mężczyzna z pasem w dłoni. Lampa mruga i już go nie ma.
func _stands() -> void:
	_man = _world.add_figure("brother", "idle", Vector2.ZERO, -90.0)
	_man.position = spot(MAN, HALL)
	_man.scale = Vector3.ONE * 1.12
	var black := StandardMaterial3D.new()
	black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	black.albedo_color = Color(0.012, 0.010, 0.010)
	for m: MeshInstance3D in _man.find_children("*", "MeshInstance3D", true, false):
		m.material_override = black
	var belt := MeshInstance3D.new()
	var strip := BoxMesh.new()
	strip.size = Vector3(0.035, 0.78, 0.012)
	belt.mesh = strip
	belt.material_override = black
	_man.add_child(belt)
	belt.position = Vector3(-0.34, 0.42, 0.10)
	Sfx.play("rope_creak", -10.0, 0.7)
	var t := _main.create_tween()
	t.tween_interval(1.9)
	for i in 2:
		t.tween_callback(func() -> void: Sfx.play("tick", -6.0, 0.6))
		t.tween_property(_main, "_fade", 0.25, 0.05)
		t.tween_property(_main, "_fade", 1.0, 0.12)
		t.tween_interval(0.22)
	t.tween_property(_main, "_fade", 0.0, 0.05)
	t.tween_callback(func() -> void:
		if is_instance_valid(_man):
			_man.visible = false)
	t.tween_interval(0.28)
	t.tween_property(_main, "_fade", 1.0, 0.25)
	for i in 5:                # klamra ciągnie się po podłodze i cichnie
		t.tween_callback(func() -> void: Sfx.play("clink", -7.0 - 3.0 * i, randf_range(0.52, 0.66)))
		t.tween_interval(0.42)
	t.tween_callback(func() -> void:
		if is_instance_valid(_man):
			_man.queue_free())


## Dziewczynka w lustrze cofa się między suknie. W garderobie, za plecami Marka, nikogo nie ma.
func _withdraws() -> void:
	_girl.set_meta("steps", true)
	_girl.play("walk", -0.7, 0.2)
	var t := _girl.create_tween()
	t.tween_property(_girl, "position", spot(GIRL[1], WARDROBE), 2.6).set_trans(Tween.TRANS_SINE)
	t.tween_callback(func() -> void:
		Sfx.play("step_wood1", -14.0, 1.4)
		_girl.visible = false)
	t.tween_interval(3.0)
	t.tween_callback(func() -> void:
		if _mirror:
			_mirror.late = 0.0
		_girl.queue_free()
		_girl = null
		_main.villa._over("lustro"))


# ----------------------------------------------------------------- miejsca ---
## Gdy Marek wychodzi z sypialni z kluczem, barykada na wielkich schodach puszcza i zjeżdża do holu.
func _collapse() -> void:
	_falls = -1.0
	var bars := _begin()
	Sfx.play("rope_creak", 0.0, 0.5)
	await _ui.wait(0.8)
	Sfx.play("boards", -2.0, 0.7)
	await _main.fade(0.0, 0.3)
	_hero.visible = false
	_shot("wsch_schody")
	_world._torchlight(0.0)
	await _main.fade(1.0, 0.4)
	await _ui.wait(0.9)
	Sfx.play("rope_creak", 2.0, 0.45)
	await _ui.wait(0.8)
	Sfx.play("crash", 2.0, 0.6)
	await _main.fade(0.0, 0.1)
	Game.flags["barricade_fell"] = true
	_main._repaint()
	_shot("wsch_schody")
	_world._torchlight(0.0)
	Sfx.play("boards", 0.0, 0.5)
	await _ui.wait(0.5)
	Sfx.play("thud", 0.0, 0.6)
	for i in 16:
		_dust(Vector2(randf_range(-2.4, 2.4), randf_range(4.6, 7.6)), randf_range(-4.0, -2.9))
	await _main.fade(1.0, 0.25)
	await _ui.wait(0.7)
	Sfx.play("thud", -6.0, 0.9)
	await _ui.wait(1.9)
	await _main.fade(0.0, 0.35)
	_hero.visible = true
	_finish(bars)
	_world._choose_camera()
	await _main.fade(1.0, 0.4)
	_main._busy = true
	_main._freeze()
	await _ui.say(Story.LINES["barricade_falls"])
	await _main._thaw()
	_main._busy = false


func _dust(at: Vector2, height: float) -> void:
	var s := Sprite3D.new()
	s.texture = load("res://assets/ui/oddech.png")
	s.shaded = false
	s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	s.pixel_size = 0.035
	s.position = spot(at, HALL) + Vector3(0, height, 0)
	s.modulate = Color(0.62, 0.59, 0.54, 0.95)
	_world.add_child(s)
	var t := s.create_tween()
	t.tween_property(s, "pixel_size", 0.10, 3.4).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	t.parallel().tween_property(s, "position:y", s.position.y + 1.3, 3.4)
	t.parallel().tween_property(s, "modulate:a", 0.0, 3.4)
	t.tween_callback(s.queue_free)


## Wielkie schody, z dołu i z góry.
func stairs(from_below: bool) -> void:
	if not Game.flags.get("barricade_fell", false):
		await _ui.say(Story.LOOK["villa_stairs" if from_below else "wsc_stairs"])
		return
	if from_below:
		await _main._enter({"id": "villa_stairs", "room": "willa", "door": HALL, "stairs": true, "enter": Vector2(0.0, 12.3), "enter_yaw": PI})
	else:
		await _main._enter({"id": "wsc_stairs", "room": HALL, "door": "willa", "stairs": true, "enter": Vector2(0.0, 4.7), "enter_yaw": 0.0})


## Drzwi do piwnicy na łańcuchu. Klucz leży w sypialni rodziców.
func cellar() -> void:
	if not Game.flags.get("open_villa_cellar", false):
		if not Game.has("cellar_key"):
			Sfx.play("locked", -4.0)
			Game.flags["tried_villa_cellar"] = true
			await _ui.say(Story.LOOK["villa_cellar"])
			return
		Sfx.play("unlock", 0.0, 0.8)
		await _ui.wait(0.5)
		Sfx.play("clink", 0.0, 0.6)
		Game.take("cellar_key")
		Game.flags["open_villa_cellar"] = true
		await _ui.say(Story.LINES["cellar_open"])
	if await _ui.ask(Story.LINES["cellar_ask"]):
		Sfx.play("door_open", 0.0, 0.7)
		await _ui.wait(0.8)
		await _main._finale()
