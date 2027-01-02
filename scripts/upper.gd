class_name Upper
extends Scenes
## Pierwsze piętro willi (17): klapa na strych, ściana z mięsa i to, co zdarza się na korytarzu.
## Villa losuje anomalie i pilnuje odstępów między nimi, a tutaj jest to, co widać i słychać.

const HALL := "willa_pietro"
const ROOMS := ["willa_pietro", "willa_dziadkowie", "willa_szwalnia", "willa_goscinne", "willa_zabaw"]
const OMENS := ["pilka", "mis", "stopy", "drzwi"]

const PLAYROOM := Vector2(-10.4, 15.0)   # próg pokoju zabaw
const BATH := Vector2(-6.6, 17.44)       # i łazienki
const BALL := 0.115                      # promień piłki
const CORNER := Vector2(-21.72, 17.78)   # róg, zza którego wysuwa się ręka: tam ma łokieć
const BEAR := Vector2(-21.68, 16.70)
const REACH := -1.22                     # w poprzek korytarza, żeby było ją widać z boku
const EYE := Vector2(-13.4, 15.25)       # stąd patrzy kamera wpie_zachod
const MANNEQUIN := Vector2(-10.75, 15.75)
const LADDER := Vector2(-9.1, 16.25)
const FOOT := LADDER + Vector2(0.5, 0.0)   # tu drabina stoi na podłodze
const ONLY_PLAYER := 32                  # warstwa, na której manekin zatrzymuje Marka, a Niemego nie

var _room := ""
var _ball: Gib
var _bear: Gib
var _arm: Gib
var _grabs := -1.0          # za ile sekund ręka sięgnie po misia, a -1, gdy na nic nie czeka
var _ajar := false          # drzwi do pokoju zabaw stoją otworem
var _dark := false          # pod drzwiami łazienki zgasło światło
var _quiet := false         # i nikt już za nimi nie płacze
var _shoes: Array[Sprite3D] = []
var _dummy: StaticBody3D


func setup() -> void:
	_room = ""
	_grabs = -1.0
	_ajar = false
	_dark = false
	_quiet = false
	_shoes = []
	_ball = _thing("ball")
	_bear = _thing("teddy")
	_arm = _thing("arm")
	if Game.flags.has("ball_at"):  # piłka zostaje tam, gdzie się zatrzymała
		_ball.visible = true
		_ball.position = spot(Vector2(Game.flags["ball_at"][0], Game.flags["ball_at"][1]), HALL) + Vector3(0, BALL, 0)
	if not Game.flags.get("hatch_pole", false):
		var at := World.in_room("willa_szwalnia", Vector2(-7.98, 33.42))
		_world.add_prop("hatch_pole", "hatch_pole", Transform3D(Basis.from_euler(Vector3(-0.09, deg_to_rad(-60.0), -0.10)), Vector3(at.x, 0, at.y)))
	_dummy = _world._body(ONLY_PLAYER)
	var shape := CollisionShape3D.new()
	var round := CylinderShape3D.new()
	round.radius = 0.24
	round.height = 2.0
	shape.shape = round
	shape.position.y = 1.0
	_dummy.add_child(shape)
	_dummy.position = spot(MANNEQUIN, HALL)
	stand(false)
	_lower_ladder()


func _thing(model: String) -> Gib:
	var g := Gib.new()
	_world.add_child(g)
	g.place(model)
	g.visible = false
	_world.gibs.append(g)
	return g


## Manekin na korytarzu zagradza drogę tylko wtedy, gdy tam stoi.
func stand(there: bool) -> void:
	if there:
		_hero.collision_mask |= ONLY_PLAYER
	_dummy.collision_layer = ONLY_PLAYER if there else 0


## Ujęcia korytarza, na których teraz coś się zmieniło.
func repaint() -> void:
	if Game.flags.get("dolls_done", false):  # po zagadce z domkiem mięso zeschło
		_world.changed["wpie_srodek"] = "wpie_srodek_suche"
		_world.changed["wpie_mieso"] = "wpie_mieso_suche"
	if _ajar:
		_world.changed["wpie_srodek"] = "wpie_srodek_uch"
	if _dark:
		_world.changed["wpie_mieso"] = "wpie_mieso_ciemno" + ("_po" if _world.changed.get("wpie_mieso", "").ends_with("_po") else "")


## Płacz zza drzwi łazienki milknie, gdy ktoś pod nimi stanie, i wraca, kiedy Marek zejdzie z korytarza.
func hushed() -> bool:
	return _quiet and _room == HALL


func crossed(room: String) -> void:
	var left := _room
	_room = room
	if room == HALL:
		_hero.collision_mask |= ONLY_PLAYER
	if left != HALL:
		return
	for s in _shoes:
		s.queue_free()
	_shoes = []
	_quiet = false
	if _ajar or _dark:
		_ajar = false
		_dark = false
		_main._repaint()


func fits(omen: String, cam: String, p: Vector2) -> bool:
	match omen:
		"pilka":
			return not _ball.visible and (cam == "wpie_srodek" and p.x > -16.5 or cam == "wpie_mieso" and p.x < -11.3)
		"mis":
			return _room in ROOMS and _room != HALL and not _bear.visible
		"stopy":
			return cam in ["wpie_srodek", "wpie_mieso"] and p.x < -8.6 and p.x > -16.0
		"drzwi":
			return cam == "wpie_mieso" and p.distance_to(BATH) < 3.2 and not _dark and not Game.flags.get("dolls_done", false)
	return false


## Zwraca true, gdy anomalia już się wydarzyła, a false, gdy dopiero czeka na Marka.
func show(omen: String) -> bool:
	match omen:
		"pilka":
			_rolls()
		"mis":
			_bear.visible = true
			_bear.position = spot(BEAR, HALL)
			_bear.rotation = Vector3(0, deg_to_rad(-62.0), 0)
			_grabs = 0.5
			return false
		"stopy":
			_wet_feet()
		"drzwi":
			_someone()
	return true


func watch(delta: float) -> void:
	if _grabs < 0.0 or _room != HALL or _main._busy or _hero.state == Player.State.DEAD:
		return
	if _world.camera_name != "wpie_zachod" or _hero.position.distance_to(_bear.position) > 4.4:
		return
	# ręka czeka, aż Marek przestanie zasłaniać misia
	var here := Vector2(_hero.position.x, _hero.position.z) - World.in_room(HALL, Vector2.ZERO)
	var aside := absf(rad_to_deg((Vector2(here.x, -here.y) - EYE).angle_to(BEAR - EYE)))
	if aside < 4.2 and _hero.position.distance_to(_bear.position) > 1.9:
		return
	_grabs -= delta
	if _grabs < 0.0:
		_snatch()


# --------------------------------------------------------------- anomalie ---
## Z ciemnego pokoju zabaw wytacza się piłka, odbija się od ściany i staje przy nogach Marka.
func _rolls() -> void:
	_ajar = true
	_main._repaint()
	Sfx.play("door_open", -9.0, 0.8)
	var p := Vector2(_hero.position.x, _hero.position.z) - World.in_room(HALL, Vector2.ZERO)
	p.y = -p.y
	var wall := Vector2(lerpf(PLAYROOM.x, p.x, 0.35), 17.5 - BALL)
	var stop := wall + (p - wall).limit_length(maxf(0.3, wall.distance_to(p) - 0.8))
	stop.y = clampf(stop.y, 15.0 + BALL, 17.5 - BALL)
	var way: Array[Vector2] = [PLAYROOM + Vector2(0.05, -0.9), wall, stop]
	var long := way[0].distance_to(way[1])
	var whole := long + way[1].distance_to(way[2])
	_ball.visible = true
	_ball.position = spot(way[0], HALL) + Vector3(0, BALL, 0)
	_ball.reset_physics_interpolation()
	var was := [0.0]
	var roll := func(d: float) -> void:
		var at := way[0].move_toward(way[1], d) if d < long else way[1].move_toward(way[2], d - long)
		var to := (way[1] - way[0] if d < long else way[2] - way[1]).normalized()
		if was[0] < long and d >= long:
			Sfx.play("thud", -12.0, 1.7)
		_ball.position = spot(at, HALL) + Vector3(0, BALL, 0)
		_ball.rotate(Vector3(-to.y, 0, -to.x).normalized(), (d - was[0]) / BALL)
		was[0] = d
	Game.flags["ball_at"] = [snappedf(way[2].x, 0.01), snappedf(way[2].y, 0.01)]
	var t := _ball.create_tween()
	t.tween_interval(0.7)
	t.tween_method(roll, 0.0, whole, whole / 1.25).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


## Chuda, za długa ręka wychyla się zza rogu, chwyta misia i znika razem z nim.
func _snatch() -> void:
	var out := spot(CORNER, HALL)
	var hidden := out + Vector3(-0.15, 0.10, -1.25)
	_arm.visible = true
	_arm.position = hidden
	_arm.rotation = Vector3(0, REACH - 0.5, 0)
	_arm.scale = Vector3.ONE * 1.3
	_arm.reset_physics_interpolation()
	Sfx.play("mute_breath", -12.0, 1.35)
	var t := _arm.create_tween()
	t.tween_property(_arm, "position", out, 1.0).set_trans(Tween.TRANS_SINE)
	t.parallel().tween_property(_arm, "rotation:y", REACH, 1.15).set_trans(Tween.TRANS_SINE)
	t.tween_property(_arm, "position:y", out.y - 0.02, 0.25)
	t.tween_callback(func() -> void:
		Sfx.play("squelch", -14.0, 1.4)
		_bear.reparent(_arm))
	t.tween_interval(0.18)
	t.tween_property(_arm, "position", hidden + Vector3(0, 0.15, 0), 0.34).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	t.parallel().tween_property(_arm, "rotation:y", REACH - 0.5, 0.34).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	t.tween_callback(func() -> void:
		_arm.visible = false
		_bear.reparent(_world)
		_bear.visible = false
		Sfx.play_any("mute_step", 2, -10.0)
		_main.villa._over("mis"))


## Spod drzwi łazienki wychodzą mokre ślady małych stóp. Idą korytarzem, skręcają w ścianę i wysychają.
func _wet_feet() -> void:
	var way := [Vector2(-6.62, 17.25), Vector2(-7.4, 16.7), Vector2(-10.6, 16.35), Vector2(-11.9, 15.9), Vector2(-12.15, 15.02)]
	var k := 0
	for i in way.size() - 1:
		var to: Vector2 = way[i + 1] - way[i]
		var n := maxi(1, roundi(to.length() / 0.31))
		for j in n:
			var left := k % 2 == 0
			var side := Vector2(-to.y, to.x).normalized() * (0.07 if left else -0.07)
			_print(way[i] + to * (float(j) / n) + side, atan2(-to.x, to.y), left, k * 0.36)
			k += 1


func _print(at: Vector2, yaw: float, left: bool, after: float) -> void:
	var s := Sprite3D.new()
	s.texture = load("res://assets/ui/stopka.png")
	s.axis = Vector3.AXIS_Y
	s.shaded = false
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	s.pixel_size = 0.25 / s.texture.get_height()
	s.flip_h = not left
	s.position = spot(at, HALL) + Vector3(0, 0.012, 0)
	s.rotation.y = yaw
	s.render_priority = -10
	s.modulate.a = 0.0
	_world.add_child(s)
	var t := s.create_tween()
	t.tween_interval(after)
	t.tween_callback(func() -> void:
		var far := _hero.position.distance_to(s.position)
		if far < 12.0:
			Sfx.play("step_water%d" % randi_range(1, 3), -13.0 - far, randf_range(1.6, 1.8)))
	t.tween_property(s, "modulate:a", 1.0, 0.08)
	t.tween_interval(5.0)
	t.tween_property(s, "modulate:a", 0.0, 4.0)
	t.tween_callback(s.queue_free)


## Płacz milknie. Ktoś staje tuż za drzwiami, a po chwili gaśnie tam światło.
func _someone() -> void:
	_quiet = true
	var ink := Image.create(4, 4, false, Image.FORMAT_RGBA8)
	ink.fill(Color(0.01, 0.008, 0.006))
	var black := ImageTexture.create_from_image(ink)
	_shoes = []
	for dx: float in [-0.11, 0.06]:
		var s := Sprite3D.new()
		s.texture = black
		s.shaded = false
		s.pixel_size = 0.025
		s.scale = Vector3(1.15, 0.34, 1.0)
		s.position = spot(BATH + Vector2(dx - 0.5, -0.03), HALL) + Vector3(0, 0.014, 0)
		s.modulate.a = 0.0
		_world.add_child(s)
		_shoes.append(s)
		var t := s.create_tween()
		t.tween_interval(1.2 if dx < 0.0 else 1.5)
		t.tween_property(s, "modulate:a", 1.0, 0.1)
		t.parallel().tween_property(s, "position:x", s.position.x + 0.5, 0.7).set_trans(Tween.TRANS_SINE)
	var u := _shoes[0].create_tween()
	u.tween_interval(1.4)
	u.tween_callback(func() -> void: Sfx.play("step_wood%d" % randi_range(1, 3), -16.0, 1.3))
	u.tween_interval(4.2)
	u.tween_callback(func() -> void:
		_dark = true
		Sfx.play("tick", -8.0, 0.7)
		_main._repaint()
		for s in _shoes:
			s.visible = false)


# ----------------------------------------------------------------- miejsca ---
## Gdy klapa jest otwarta, na korytarzu stoi spuszczona z niej drabina.
func _lower_ladder() -> void:
	if not Game.flags.get("open_up_hatch", false):
		return
	_main._done("up_hatch")  # błysk ma tylko zwrócić uwagę na klapę
	_world.add_prop("ladder", "ladder", Transform3D(Basis.IDENTITY, spot(LADDER, HALL)))
	var body := _world._body(ONLY_PLAYER)
	var shape := CollisionShape3D.new()
	var round := CylinderShape3D.new()
	round.radius = 0.16
	round.height = 2.0
	shape.shape = round
	shape.position.y = 1.0
	body.add_child(shape)
	body.position = spot(FOOT, HALL)
	_world.bar(body.position, 0.16)


## Mięso w połowie korytarza. Kule i siekiera nic tu nie dadzą.
func meat() -> void:
	if Game.flags.get("dolls_done", false):
		await _ui.say(Story.LOOK["up_meat_dry"])
		if await _ui.ask(Story.LINES["meat_ask"]):
			Sfx.play("rip", -2.0, 0.8)
			await _ui.wait(0.9)
			await _main._enter({"id": "up_meat", "room": HALL, "door": Far.HALL, "stairs": true})
		return
	Game.flags["tried_up_meat"] = true
	Sfx.play("squelch", -10.0, 0.7)
	await _ui.say(Story.look("up_meat"))


## Klapa na strych jest za wysoko, żeby jej dosięgnąć bez drążka.
func hatch() -> void:
	if not Game.flags.get("open_up_hatch", false):
		await _main._close_look({"id": "up_hatch", "camera": "wpie_klapa"})
		_main._freeze()
		if not Game.has("hatch_pole"):
			Game.flags["tried_up_hatch"] = true
			await _ui.say(Story.LINES["hatch_high"])
			return
		Sfx.play("clink", -2.0, 0.7)
		await _ui.wait(0.8)
		Sfx.play("door_open", 0.0, 0.6)
		await _ui.wait(0.6)
		Sfx.play("slab", -6.0, 1.5)
		await _ui.wait(0.5)
		Game.take("hatch_pole")
		Game.flags["open_up_hatch"] = true
		_lower_ladder()
		await _ui.say(Story.LINES["hatch_open"])
	await _main._enter({"id": "up_hatch", "room": HALL, "door": Attic.ROOM, "stairs": true})
