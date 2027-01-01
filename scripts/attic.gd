class_name Attic
extends Scenes
## Strych willi (17): domek dla lalek, w którym trzeba posadzić domowników, oraz to, co chodzi po deskach.
## Flagi: dolls (która lalka gdzie stoi), dolls_fell (leżą przewrócone), dolls_done (układ się zgadza), father_doll_put.

const ROOM := "willa_strych"
const OMENS := ["przescieradla", "kroki"]

## Lalki w kolejności, w jakiej czekają na ławeczce.
const WHO := ["gospodyni", "dziadek", "corka", "ojciec", "babcia", "matka"]
## Pokoje domku od lewej, najpierw piętro: lewa i prawa ściana w metrach od środka domku.
const CELLS := [
	["dziadkowie", -0.66, -0.41], ["szwalnia", -0.41, -0.15], ["lazienka", -0.15, 0.12], ["corka", 0.12, 0.49], ["rodzice", 0.49, 0.86],
	["sluzba", -0.66, -0.41], ["jadalnia", -0.41, 0.51], ["kuchnia", 0.51, 0.86],
]
const UP := 5                  # tyle pokoi jest na piętrze
const ANSWER := {"ojciec": 4, "corka": 2, "matka": 1, "dziadek": 0, "babcia": 0, "gospodyni": 7}
const WAITS := -1              # lalka stoi na ławeczce
const HOUSE := Vector3(15.28, 12.95, 0.42)   # środek frontu i wysokość blatu
const LEVEL := 0.30            # wysokość piętra
const BENCH := 0.275
const BIG := 1.25             # tyle razy lalki są większe od modeli, żeby było widać ich znaki

## Prześcieradła w środkowym rzędzie suszarni: od, do.
const ROW := -18.6
const SHEETS := [[5.6, 8.0], [8.5, 10.9], [13.2, 15.4], [15.9, 18.3]]
const LOW := 0.64              # tak wysoko nad podłogą się kończą
const MARGIN := 0.42           # tak daleko od brzegu płótna trzyma się cień
const SMALL := 1.27            # wzrost tego, co stoi po drugiej stronie

var _room := ""
var _dolls := {}               # lalka: model
var _shade: Sprite3D           # cień na płótnie
var _legs: Actor               # i bose nogi pod nim
var _side := 1.0               # po której stronie rzędu idzie Marek
var _sheet := -1
var _y := 0.0
var _seen := 0.0               # jak długo było go widać
var _still := 0.0              # i od jak dawna Marek stoi
var _last := 0.0               # ostatni krok już zrobiony: ile sekund temu
var _strides := 0.0
var _way := 1.0


func setup() -> void:
	_room = ""
	_shade = null
	_legs = null
	_dolls = {}
	for who: String in WHO:
		var g := Gib.new()
		_world.add_child(g)
		g.place("lalka_" + who)
		g.scale = Vector3.ONE * BIG
		_world.gibs.append(g)
		_dolls[who] = g
	_arrange()


func crossed(room: String) -> void:
	_room = room
	if room != ROOM:
		_vanish()


# ------------------------------------------------------- domek dla lalek ---
## Gdzie stoi ta lalka: numer pokoju albo WAITS.
func _where(who: String) -> int:
	return int(Game.flags.get("dolls", {}).get(who, WAITS))


func _inside(cell: int) -> Array:
	return WHO.filter(func(who: String) -> bool: return _where(who) == cell and _here(who))


## Lalka ojca leży na biurku w gabinecie, dopóki Marek jej tu nie przyniesie.
func _here(who: String) -> bool:
	return who != "ojciec" or Game.flags.get("father_doll_put", false)


func _room_for(cell: int) -> int:
	return 6 if CELLS[cell][0] == "jadalnia" else 2


## Punkt w domku: x w prawo od środka, y w głąb, z nad blatem.
static func _in_house(x: float, y: float, z: float) -> Vector3:
	return spot(Vector2(HOUSE.x + y, HOUSE.y - x), ROOM) + Vector3(0, HOUSE.z + z, 0)


func _floor_of(cell: int) -> float:
	return 0.054 + (LEVEL if cell < UP else 0.0)


func _stand_at(who: String) -> Vector3:
	var cell := _where(who)
	if cell == WAITS:
		return _in_house(-0.65 + 0.26 * WHO.find(who), -0.35, BENCH - HOUSE.z)
	var all := _inside(cell)
	var gap := 0.14 if _room_for(cell) > 2 else 0.115
	var k := all.find(who) - (all.size() - 1) / 2.0
	return _in_house((CELLS[cell][1] + CELLS[cell][2]) / 2.0 + gap * k, 0.10 + 0.02 * absf(k), _floor_of(cell))


## Ustawia modele tak, jak zapamiętała je gra.
func _arrange() -> void:
	var fell: bool = Game.flags.get("dolls_fell", false)
	for who: String in WHO:
		var g: Gib = _dolls[who]
		g.visible = _here(who)
		g.position = _stand_at(who)
		g.rotation = Vector3(0, -PI / 2.0 + 0.12 * sin(WHO.find(who) * 2.3), 0)
		if fell:  # leżą na plecach, każda trochę inaczej
			g.rotation = Vector3(-PI / 2.0, -PI / 2.0 + 0.5 * sin(WHO.find(who) * 3.1 + 1.0), 0)
			g.position += Vector3(-0.08, 0.02, 0)
		if Game.flags.get("dolls_done", false) and who == "ojciec":
			g.rotation.y = _towards("corka")


func _towards(who: String) -> float:
	return lerp_angle(-PI / 2.0, 0.0 if _dolls[who].position.z > _dolls["ojciec"].position.z else PI, 0.72)


## Domek jest otwarty od frontu. Na ławeczce przed nim czeka pięć lalek, a szósta jest w gabinecie.
func dolls() -> void:
	if Game.flags.get("dolls_done", false):
		await _ui.say(Story.LOOK["att_house_empty"])
		return
	if _world.in_danger(8.0):
		await _ui.say(Story.LINES["too_close"])
		return
	await _show("wkat_lalki")
	if not Game.flags.get("att_house", false):
		_main._freeze()
		await _ui.say(Story.LOOK["att_house"])
		Game.flags["att_house"] = true
	if Game.flags.get("dolls_fell", false):
		_main._freeze()
		await _ui.say(Story.LINES["dolls_lie"])
		Game.flags["dolls_fell"] = false
		_arrange()
		Sfx.play("tick", -4.0, 0.8)
	if not _here("ojciec") and Game.has("father_doll"):
		_main._freeze()
		await _ui.say(Story.LINES["doll_sixth"])
		Game.take("father_doll")
		Game.flags["father_doll_put"] = true
		_arrange()
		Sfx.play("tick", -3.0, 0.7)
	var solved := await _play()
	if solved:
		await _wither()
		return
	var full := WHO.all(func(who: String) -> bool: return _here(who) and _where(who) != WAITS)
	await _hide()
	if not full:
		return
	# układ się nie zgadza: lalki przewracają się dopiero wtedy, gdy Marek na nie nie patrzy
	await _ui.wait(0.9)
	Game.flags["dolls"] = {}
	Game.flags["dolls_fell"] = true
	_arrange()
	for i in WHO.size():
		Sfx.play("tick", -2.0 - i * 0.6, randf_range(0.55, 0.8))
		await _ui.wait(randf_range(0.07, 0.2))
	await _ui.say(Story.LINES["dolls_fall"])


func _show(camera: String) -> void:
	await _main.fade(0.0, 0.3)
	_hero.visible = false
	_shot(camera)
	_world._torchlight(0.0)
	await _main.fade(1.0, 0.45)


func _hide() -> void:
	await _main.fade(0.0, 0.3)
	_hero.visible = true
	_main._free_camera()
	await _main._thaw()
	await _main.fade(1.0, 0.4)


## Prostokąt na ekranie, który zajmuje pokój albo miejsce na ławeczce.
func _frame(row: int, k: int) -> Rect2:
	var a: Vector3
	var b: Vector3
	if row == 2:
		var x := -0.65 + 0.26 * k
		a = _in_house(x - 0.075, -0.35, BENCH - HOUSE.z + 0.265)
		b = _in_house(x + 0.075, -0.35, BENCH - HOUSE.z + 0.005)
	else:
		var cell := k + UP * row
		a = _in_house(CELLS[cell][1] + 0.012, 0.0, _floor_of(cell) + LEVEL - 0.03)
		b = _in_house(CELLS[cell][2] - 0.012, 0.0, _floor_of(cell))
	var from := _world.camera.unproject_position(a)
	return Rect2(from, _world.camera.unproject_position(b) - from)


## Lewo, prawo, góra i dół przenoszą ramkę, a akcja podnosi lalkę albo ją stawia. Zwraca true, gdy wszystkie są u siebie.
func _play() -> bool:
	var ui := _ui
	ui.modal = true
	var layer := Control.new()
	ui.add_child(layer)
	var hint := ui.panel(Rect2(4, 218, 312, 19), layer)
	var text := ui.label(hint, "", Rect2(0, 1, 312, 16), Ui.CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	var row := 2
	var at := 0
	var held := ""
	var solved := false
	var marker := ui._marker(layer, _frame(row, at))
	await ui.frame()
	ui.puzzle = true
	while true:
		await ui.frame()
		var delta := ui.get_process_delta_time()
		marker.set_meta("dolls_marker", [row, at])
		ui._aim(marker, _frame(row, at), Color(1.0, 0.75, 0.3) if held else Color(1.0, 0.16, 0.11))
		var side := int(ui.pressed("right")) - int(ui.pressed("left"))
		var down := int(ui.pressed("back")) - int(ui.pressed("forward"))
		var sizes := [UP, CELLS.size() - UP, WHO.size()]
		if down != 0 and row + down in [0, 1, 2]:
			var x := _frame(row, at).get_center().x
			row += down
			at = 0
			for k: int in sizes[row]:
				if absf(_frame(row, k).get_center().x - x) < absf(_frame(row, at).get_center().x - x):
					at = k
			Sfx.play("ui_move")
		elif side != 0:
			at = posmod(at + side, sizes[row])
			Sfx.play("ui_move")
		var cell := at + UP * row if row < 2 else WAITS
		var there: Array = _inside(cell) if row < 2 else [WHO[at]].filter(func(w: String) -> bool: return _here(w) and _where(w) == WAITS)
		there.erase(held)
		if held != "":
			var mid: float = (CELLS[cell][1] + CELLS[cell][2]) / 2.0 if row < 2 else -0.65 + 0.26 * at
			var over := _in_house(mid, -0.06, _floor_of(cell) + 0.05) if row < 2 else _in_house(mid, -0.35, BENCH - HOUSE.z + 0.05)
			_dolls[held].position = _dolls[held].position.lerp(over, 1.0 - exp(-delta * 16.0))
			_dolls[held].rotation.z = 0.07 * sin(Time.get_ticks_msec() / 260.0)
		text.text = Story.DOLL_ROOMS[CELLS[cell][0]] if row < 2 else Story.DOLLS[there[0]] if there else ""
		if held != "" and row < 2:
			text.text = Story.DOLLS[held] + ": " + text.text.to_lower()
		if ui.pressed("cancel"):
			if held == "":
				Sfx.play("ui_back")
				break
			_put(held, WAITS)
			held = ""
		elif ui.pressed("action"):
			if held == "" and there:
				held = there.back()
				_remember(held, WAITS)
				_arrange()
				_dolls[held].position = _in_house((CELLS[cell][1] + CELLS[cell][2]) / 2.0, 0.0, _floor_of(cell)) if row < 2 else _dolls[held].position
				Sfx.play("ui_move", 0.0, 0.8)
			elif held != "" and (row == 2 or there.size() < _room_for(cell)):
				_put(held, cell)
				held = ""
				if WHO.all(func(who: String) -> bool: return _here(who) and _where(who) == ANSWER[who]):
					solved = true
					break
			else:
				Sfx.play("empty", -6.0, 0.7)
	ui.puzzle = false
	layer.queue_free()
	await ui.frame()
	ui.modal = false
	return solved


func _remember(who: String, cell: int) -> void:
	var all: Dictionary = Game.flags.get("dolls", {}).duplicate()
	all[who] = cell
	Game.flags["dolls"] = all


func _put(who: String, cell: int) -> void:
	_remember(who, cell)
	_arrange()
	Sfx.play("tick", 0.0, randf_range(0.66, 0.74))


## Wszyscy są tam, gdzie byli tamtej nocy. Świece przygasają, mięso z domku znika, a ojciec odwraca się w stronę łazienki.
func _wither() -> void:
	await _main._thaw()
	var bars := _begin()
	_shot("wkat_lalki")
	Game.flags["dolls_done"] = true
	await _ui.wait(0.9)
	Sfx.play("squelch", -6.0, 0.6)
	await _main.fade(0.12, 0.25)
	await _main.fade(0.7, 0.12)
	await _main.fade(0.0, 0.15)
	Sfx.play("rip", -4.0, 0.7)
	_shot("wkat_lalki_po")
	_world._torchlight(0.0)
	await _ui.wait(0.7)
	await _main.fade(1.0, 0.5)
	await _ui.wait(1.2)
	Sfx.play("rope_creak", -6.0, 1.6)
	var father: Gib = _dolls["ojciec"]
	var turn := father.create_tween()
	turn.tween_property(father, "rotation:y", _towards("corka"), 2.2).set_trans(Tween.TRANS_SINE)
	await _ui.wait(3.1)
	await _main.fade(0.0, 0.25)
	# piętro niżej
	_main._repaint()
	_world.changed.erase("wpie_mieso")
	_shot("wpie_mieso")
	_world._torchlight(0.0)
	Sfx.play("meat_hurt", -3.0, 0.6)
	await _main.fade(1.0, 0.3)
	await _ui.wait(1.1)
	Sfx.play("meat_screech", -2.0, 0.55)
	for i in 3:
		Sfx.play("squelch", -2.0, 0.7 - 0.1 * i)
		await _main.fade(0.55, 0.09)
		await _main.fade(1.0, 0.16)
	Sfx.play("rip", 0.0, 0.55)
	await _main.fade(0.0, 0.3)
	_main._repaint()
	_shot("wpie_mieso")
	_world._torchlight(0.0)
	Sfx.play("crash", -6.0, 0.6)
	await _ui.wait(0.7)
	await _main.fade(1.0, 0.9)
	await _ui.wait(2.6)
	await _main.fade(0.0, 0.4)
	_hero.visible = true
	_finish(bars)
	_world._choose_camera()
	await _main.fade(1.0, 0.5)
	_main._busy = true
	_main._freeze()
	await _ui.say(Story.LINES["dolls_right"])


# --------------------------------------------------------------- anomalie ---
func repaint() -> void:
	if Game.flags.get("omen_kroki", "") == "done":
		_world.changed["wstr_klapa"] = "wstr_klapa_po"


func fits(omen: String, cam: String, p: Vector2) -> bool:
	match omen:
		"przescieradla":
			return _room == ROOM and cam.begins_with("wsus") and absf(p.x - ROW) > 0.5 and absf(p.x - ROW) < 2.7 and _behind(p.y) >= 0 and _moves()
		"kroki":
			return _room == ROOM and cam in ["wstr_sofy", "wstr_kufry", "wstr_komin"]
	return false


## Zwraca true, gdy anomalia już się wydarzyła, a false, gdy jeszcze trwa.
func show(omen: String) -> bool:
	if omen == "kroki":
		_runs_across()
		return true
	_vanish()
	var p := _hero_at()
	_side = signf(p.x - ROW)
	_sheet = _behind(p.y)
	_y = _within(_sheet, p.y)
	_seen = 0.0
	_still = 0.0
	_last = 0.0
	_strides = 0.0
	_shade = Sprite3D.new()
	_shade.texture = load("res://assets/ui/cien_maly.png")
	_shade.shaded = false
	_shade.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	_shade.pixel_size = SMALL / _shade.texture.get_height()
	_shade.region_enabled = true
	_shade.render_priority = -5
	_shade.rotation.y = PI / 2.0 * _side
	_shade.modulate.a = 0.0
	_world.add_child(_shade)
	_legs = _world.add_figure("girl", "walk", Vector2.ZERO, 0.0)
	_legs.visible = false
	_follow()
	return false


func _hero_at() -> Vector2:
	var p := Vector2(_hero.position.x, _hero.position.z) - World.in_room(ROOM, Vector2.ZERO)
	return Vector2(p.x, -p.y)


func _moves() -> bool:
	return _hero.velocity.length() > 0.25


## Za którym prześcieradłem jest teraz Marek.
func _behind(y: float) -> int:
	for i in SHEETS.size():
		if y > SHEETS[i][0] + 0.1 and y < SHEETS[i][1] - 0.1:
			return i
	return -1


func _within(sheet: int, y: float) -> float:
	return clampf(y, SHEETS[sheet][0] + MARGIN, SHEETS[sheet][1] - MARGIN)


## Ustawia cień na płótnie i nogi za nim.
func _follow() -> void:
	var px := _shade.pixel_size
	var tall := (SMALL - LOW) / px
	_shade.region_rect = Rect2(0, 0, _shade.texture.get_width(), tall)
	_shade.position = spot(Vector2(ROW + 0.18 * _side, _y), ROOM) + Vector3(0, SMALL - tall * px / 2.0, 0)
	_legs.position = spot(Vector2(ROW - 0.34 * _side, _y), ROOM)
	_legs.yaw = PI if _way > 0.0 else 0.0


func watch(delta: float) -> void:
	if _shade == null or _main._busy or _hero.state == Player.State.DEAD:
		return
	var p := _hero_at()
	if _last > 0.0:  # Marek stanął, a ona zrobiła jeszcze jeden krok
		_last += delta
		if _last > 1.9:
			_shade.modulate.a = maxf(0.0, _shade.modulate.a - delta * 1.4)
			if _shade.modulate.a <= 0.0:
				_vanish()
				_main.villa._over("przescieradla")
		return
	var off := absf(p.x - ROW)
	var sheet := _behind(p.y)
	if off > 3.2 or signf(p.x - ROW) != _side or _room != ROOM or _seen > 14.0:
		_vanish()
		if _seen > 1.2:
			_main.villa._over("przescieradla")
		return
	if sheet != _sheet:  # między prześcieradłami nikogo nie ma
		_shade.modulate.a = maxf(0.0, _shade.modulate.a - delta * 5.0)
		_legs.visible = _shade.modulate.a > 0.25
		if _shade.modulate.a <= 0.0 and sheet >= 0:
			_sheet = sheet
			_y = _within(sheet, p.y)
			_follow()
		return
	_shade.modulate.a = minf(0.8, _shade.modulate.a + delta * 1.5)
	_legs.visible = _shade.modulate.a > 0.25
	_seen += delta
	var y := _within(sheet, p.y)
	if absf(y - _y) > 0.001:
		_way = signf(y - _y)
		_strides += absf(y - _y)
		if _strides > 0.42:
			_strides = 0.0
			Sfx.play("step_wood%d" % randi_range(1, 3), -16.0, randf_range(1.45, 1.6))
	_y = y
	_follow()
	_still = 0.0 if _moves() else _still + delta
	_legs.play("walk" if _still == 0.0 else "idle", 1.1, 0.1)
	if _still > 0.45 and _seen > 1.0:
		_last = 0.001
		var to := _within(_sheet, _y + 0.40 * _way)
		if absf(to - _y) < 0.2:
			_way = -_way
			to = _within(_sheet, _y + 0.40 * _way)
		_legs.play("walk", 1.0, 0.1)
		var t := _shade.create_tween()
		t.tween_method(func(v: float) -> void:
			_y = v
			_follow(), _y, to, 0.5)
		t.tween_callback(func() -> void:
			Sfx.play("step_wood2", -8.0, 1.35)
			_legs.play("idle", 1.0, 0.1))
		t.tween_interval(1.1)
		t.tween_callback(func() -> void: _legs.visible = false)


func _vanish() -> void:
	if _shade:
		_shade.queue_free()
		_legs.queue_free()
	_shade = null
	_legs = null


## Ktoś biegnie po deskach przez cały strych, a portrety pod ścianą przewracają się jeden po drugim. Widać tylko kurz spod stóp.
func _runs_across() -> void:
	var way := [Vector2(4.6, 12.1), Vector2(-3.6, 14.6), Vector2(-4.2, 19.4), Vector2(-10.9, 19.6), Vector2(-12.6, 12.2), Vector2(-16.0, 12.1)]
	var t := _main.create_tween()
	var k := 0
	for i in way.size() - 1:
		var to: Vector2 = way[i + 1] - way[i]
		var n := roundi(to.length() / 0.72)
		for j in n:
			var at: Vector2 = way[i] + to * (float(j) / n)
			t.tween_callback(_puff.bind(at, k))
			t.tween_interval(0.17)
			k += 1
			if i == 3 or i == 2 and j == n - 1:
				t.parallel().tween_callback(func() -> void: Sfx.play("boards" if randf() < 0.5 else "thud", -6.0 - _far(at), randf_range(0.8, 1.1)))
	t.tween_callback(_main._repaint)


func _far(at: Vector2) -> float:
	return 0.55 * _hero.position.distance_to(spot(at, ROOM))


func _puff(at: Vector2, k: int) -> void:
	if _world == null or _room != ROOM:
		return
	Sfx.play("step_wood%d" % (k % 3 + 1), -1.0 - _far(at), randf_range(1.2, 1.35))
	var s := Sprite3D.new()
	s.texture = load("res://assets/ui/oddech.png")
	s.shaded = false
	s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	s.pixel_size = 0.011
	s.position = spot(at, ROOM) + Vector3(0, 0.16, 0)
	s.modulate = Color(0.62, 0.58, 0.52, 0.85)
	_world.add_child(s)
	var t := s.create_tween()
	t.tween_property(s, "pixel_size", 0.028, 0.9)
	t.parallel().tween_property(s, "position:y", 0.34, 0.9)
	t.parallel().tween_property(s, "modulate:a", 0.0, 0.9)
	t.tween_callback(s.queue_free)
