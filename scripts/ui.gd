class_name Ui
extends Control
## Interfejs w 320x240: okno tekstu, dokumenty, ekwipunek, menu i napisy. Metody czeka się przez await.

const SIZE := Vector2(320, 240)
const TEXT_SPEED := 42.0
const CREAM := Color(0.86, 0.84, 0.76)
const DIM := Color(0.52, 0.52, 0.50)
const RED := Color(0.75, 0.12, 0.10)
## about: krótki opis w ekwipunku, look: strony tekstu przy oglądaniu z bliska.
const ITEMS := {
	"revolver": {"name": "Rewolwer", "about": "Sześciostrzałowy. Pachnie solą i prochem.",
		"look": ["Stary rewolwer kalibru .38. Zamek chodzi lekko, ktoś go niedawno oliwił.", "Na kolbie wyryto rząd krótkich kresek. Ostatnia jest świeża."]},
	"ammo": {"name": "Naboje .38", "about": "Pasują do rewolweru.",
		"look": ["Tekturowe pudełko. Wieczko nasiąkło wilgocią, ale naboje w środku są suche."]},
	"knife": {"name": "Nóż", "about": "Do ryb. Słaby, ale nie potrzebuje nabojów.",
		"look": ["Stary nóż rybacki. Brat dostał taki sam od ojca.", "Na stojącego nie wystarczy. Ale jak już któryś leży..."]},
	"pipe": {"name": "Metalowa rura", "about": "Szeroki zamach. Przytrzymaj cios, aby uderzyć znad głowy.",
		"look": ["Kawał stalowej rury ze złączką na końcu. Leży w rękach lepiej, niż powinna.", "Sięga dalej niż nóż i zatrzyma nawet dwóch naraz. Ale po kilku zamachach brakuje tchu."]},
	"axe": {"name": "Siekiera", "about": "Szybsza i mocniejsza od rury, ale krótsza.",
		"look": ["Siekiera na jesionowym trzonku. Ostrze ktoś naostrzył do gołej stali.", "Trzeba podejść bliżej niż z rurą. Za to drugiego ciosu zwykle już nie trzeba."]},
	"rifle": {"name": "Strzelba myśliwska", "about": "Jeden cel, wielka siła. Mieści trzy naboje.",
		"look": ["Długa stalowa lufa, orzechowe łoże i mosiężne okucia. Na blasze zamka wyryto liście dębu.", "Ładuje się ją po jednym naboju. Po każdym strzale trzeba odciągnąć kurek."]},
	"slugs": {"name": "Naboje myśliwskie", "about": "Pasują do strzelby myśliwskiej.",
		"look": ["Ciężkie mosiężne naboje z ołowianą kulą. Na grubego zwierza.", "Na pudełku ktoś dopisał ołówkiem: „celować w łeb”."]},
	"shotgun": {"name": "Dwururka", "about": "Z bliska zmiata z nóg. Strzela z obu luf naraz.",
		"look": ["Strzelba z dwiema lufami i kurkami na wierzchu. Kolba wytarta od lat noszenia.", "Mieści dwa naboje i oba wypala naraz. Kto stoi obok, też dostanie swoją część."]},
	"shells": {"name": "Naboje do dwururki", "about": "Czerwone, śrutowe. Jeden strzał to dwa.",
		"look": ["Tekturowe łuski z mosiężną spłonką. Suche, mimo że wszystko dookoła chłonie wilgoć."]},
	"bandage": {"name": "Bandaż", "about": "Czysty opatrunek. Przywraca siły.",
		"look": ["Zwinięty opatrunek z czerwonym krzyżem. Taki sam widziałem na kocach przy kopalni."]},
	"pen": {"name": "Pióro", "about": "Zapis w zeszycie zużywa jedno pióro.",
		"look": ["Gęsie pióro z zaostrzoną stalówką. Wystarczy na jeden wpis."]},
	"crowbar": {"name": "Łom", "about": "Otworzy to, czego nie otworzy klucz.",
		"look": ["Stary łom z odpryskami czerwonej farby.", "Na zagiętym końcu zaschło coś ciemnego. To nie rdza."]},
	"shop_key": {"name": "Klucz do sklepu", "about": "Na sznurku wisi kartonik z napisem.",
		"look": ["Zwykły żelazny klucz. Na kartoniku ktoś napisał: „SKLEP”.", "Pismo brata. Poznałbym je wszędzie."]},
	"clock_hand": {"name": "Wskazówka zegara", "about": "Duża wskazówka od zegara szafkowego.",
		"look": ["Czarna stalowa wskazówka z mosiężną tulejką.", "Pokazywała minuty. Zegar bez niej nie zna całej prawdy."]},
	"church_key": {"name": "Klucz do kościoła", "about": "Mosiężny, z uchwytem w kształcie krzyża.",
		"look": ["Ciężki mosiężny klucz. Uchwyt tworzą trzy kółka ułożone w krzyż.", "Jest ciepły, chociaż wisiał w zimnej skrytce."]},
}
const AMMO := {"ammo": "revolver", "shells": "shotgun", "slugs": "rifle"}  # naboje: broń
const CLOCK_START := 600  # dziesiąta zero zero
const CLOCK_ANSWER := 187 # trzecia siedem
const MAP_VIEW := Rect2(170, 38, 1380, 1035)  # wycinek mapy z Minecrafta widoczny na assets/ui/mapa.png

var console: Console  # gdy jest otwarta, klawisze należą do niej
var modal := false
var puzzle := false  # zagadka na ekranie czeka na ruch gracza

var _font: Font = preload("res://assets/fonts/rekt_ui.ttf")
var _ecg: Control
var _ecg_box := Rect2()


func _init() -> void:
	size = SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func pressed(action: String) -> bool:
	return Input.is_action_just_pressed(action) and not (console and console.is_open)


func frame() -> void:
	await get_tree().process_frame


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func label(parent: Node, text: String, rect: Rect2, color := CREAM, align := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	l.add_theme_font_override("font", _font)
	l.add_theme_font_size_override("font_size", 16)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	l.add_theme_constant_override("line_spacing", -2)
	l.text = text
	l.horizontal_alignment = align
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.position = rect.position
	l.size = rect.size
	parent.add_child(l)
	return l


func panel(rect: Rect2, color := Color(0.015, 0.02, 0.03, 0.86), border := Color(0.36, 0.38, 0.38)) -> Panel:
	var p := Panel.new()
	var s := StyleBoxFlat.new()
	s.bg_color = color
	s.border_color = border
	s.set_border_width_all(1)
	s.anti_aliasing = false
	p.add_theme_stylebox_override("panel", s)
	p.position = rect.position
	p.size = rect.size
	add_child(p)
	return p


func picture(parent: Node, path: String, at: Vector2) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load(path)
	t.position = at
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	parent.add_child(t)
	return t


func black() -> ColorRect:
	var r := ColorRect.new()
	r.color = Color.BLACK
	r.size = SIZE
	add_child(r)
	return r


func _type(l: Label) -> void:
	var total := l.text.length()
	var shown := 0.0
	var last := 0
	l.visible_characters = 0
	while l.visible_characters < total:
		await frame()
		shown += get_process_delta_time() * TEXT_SPEED
		if pressed("action") or pressed("cancel"):
			shown = total
		l.visible_characters = mini(int(shown), total)
		if l.visible_characters >= last + 3:
			last = l.visible_characters
			Sfx.play("text")


## Okno tekstu na dole ekranu, strona po stronie.
func say(pages: Array) -> void:
	modal = true
	await frame()
	var p := panel(Rect2(10, 176, 300, 56))
	var l := label(p, "", Rect2(8, 3, 284, 50))
	var arrow := label(p, "▼", Rect2(284, 38, 12, 14), RED)
	for page: String in pages:
		l.text = page
		arrow.visible = false
		await _type(l)
		var t := 0.0
		await frame()
		while not (pressed("action") or pressed("cancel")):
			t += get_process_delta_time()
			arrow.visible = fmod(t, 0.7) < 0.4
			await frame()
	p.queue_free()
	await frame()
	modal = false


## Pytanie Tak / Nie w oknie tekstu.
func ask(question: String) -> bool:
	modal = true
	await frame()
	var p := panel(Rect2(10, 176, 300, 56))
	var l := label(p, question, Rect2(8, 3, 284, 34))
	await _type(l)
	var yes := true
	var a := label(p, "", Rect2(70, 35, 70, 16))
	var b := label(p, "", Rect2(170, 35, 70, 16))
	while true:
		a.text = ("> " if yes else "  ") + "TAK"
		b.text = ("  " if yes else "> ") + "NIE"
		a.modulate = Color.WHITE if yes else Color(0.5, 0.5, 0.5)
		b.modulate = Color(0.5, 0.5, 0.5) if yes else Color.WHITE
		await frame()
		if pressed("left") or pressed("right"):
			yes = not yes
			Sfx.play("ui_move")
		elif pressed("cancel"):
			yes = false
			break
		elif pressed("action"):
			break
	Sfx.play("ui_ok" if yes else "ui_back")
	p.queue_free()
	await frame()
	modal = false
	return yes


## Dokument na papierze, strzałki przewracają strony.
func read(title: String, pages: Array) -> void:
	modal = true
	await frame()
	var shade := black()
	shade.color = Color(0, 0, 0, 0.8)
	var p := panel(Rect2(48, 14, 224, 212), Color(0.60, 0.55, 0.42), Color(0.30, 0.25, 0.16))
	var ink := Color(0.13, 0.09, 0.06)
	var t := label(p, title, Rect2(8, 6, 208, 16), Color(0.36, 0.06, 0.05), HORIZONTAL_ALIGNMENT_CENTER)
	var l := label(p, "", Rect2(14, 28, 198, 164), ink)
	var n := label(p, "", Rect2(8, 192, 208, 16), Color(0.32, 0.26, 0.17), HORIZONTAL_ALIGNMENT_CENTER)
	for q: Label in [t, l, n]:
		q.add_theme_color_override("font_shadow_color", Color.TRANSPARENT)
	var i := 0
	while true:
		l.text = pages[i]
		n.text = "< %d / %d >" % [i + 1, pages.size()]
		await frame()
		if pressed("cancel") or pressed("inventory"):
			break
		if pressed("left") and i > 0:
			i -= 1
			Sfx.play("ui_move")
		elif pressed("right") or pressed("action"):
			if i + 1 < pages.size():
				i += 1
				Sfx.play("ui_move")
			elif pressed("action"):
				break
	Sfx.play("ui_back")
	shade.queue_free()
	p.queue_free()
	await frame()
	modal = false


## Podniesienie przedmiotu: ikona i pytanie jak w Resident Evil.
func offer(item: String, amount: int) -> bool:
	if not Game.fits(item):
		await say(["%s. Nie mam gdzie tego schować." % ITEMS[item]["name"]])
		return false
	var frame_box := panel(Rect2(112, 74, 96, 72), Color(0.02, 0.03, 0.04, 0.92))
	picture(frame_box, "res://assets/items/%s.png" % item, Vector2(16, 12))
	var what: String = ITEMS[item]["name"] + (" x%d" % amount if amount > 1 else "")
	var yes := await ask("%s.\nWziąć?" % what)
	frame_box.queue_free()
	if yes:
		Sfx.play("pickup")
	return yes


## Pionowe menu. Zwraca indeks albo -1 po anulowaniu. entries może być funkcją zwracającą aktualne napisy.
func menu(entries: Callable, at: Vector2, start := 0, cancellable := true, on_side := Callable()) -> int:
	modal = true
	var box := Control.new()
	add_child(box)
	var labels: Array[Label] = []
	var i := start
	await frame()
	while true:
		var names: Array = entries.call()
		while labels.size() < names.size():
			labels.append(label(box, "", Rect2(at.x, at.y + labels.size() * 15, 320 - at.x * 2, 16), CREAM, HORIZONTAL_ALIGNMENT_CENTER))
		for k in names.size():
			labels[k].text = names[k]
			labels[k].modulate = Color.WHITE if k == i else Color(0.60, 0.61, 0.63)
		await frame()
		var step := int(pressed("back")) - int(pressed("forward"))
		var side := int(pressed("right")) - int(pressed("left"))
		if step != 0:
			i = posmod(i + step, names.size())
			Sfx.play("ui_move")
		elif side != 0 and on_side.is_valid():
			on_side.call(i, side)
			Sfx.play("ui_move")
		elif cancellable and pressed("cancel"):
			Sfx.play("ui_back")
			i = -1
			break
		elif pressed("action"):
			Sfx.play("ui_ok")
			break
	box.queue_free()
	await frame()
	modal = false
	return i


## Krótki napis u góry ekranu, nie zatrzymuje gry.
func toast(text: String) -> void:
	for old in get_tree().get_nodes_in_group("toast"):
		old.queue_free()
	var l := label(self, text, Rect2(10, 10, 300, 32), CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	l.add_to_group("toast")
	l.modulate.a = 0.0
	var t := l.create_tween()
	t.tween_property(l, "modulate:a", 1.0, 0.4)
	t.tween_interval(2.8)
	t.tween_property(l, "modulate:a", 0.0, 0.8)
	t.tween_callback(l.queue_free)


## Mapa miasteczka. Nazwy pojawiają się dopiero po odkryciu miejsca.
func town_map(player_at: Vector2, player_yaw: float) -> void:
	modal = true
	Sfx.play("ui_ok")
	var sheet := picture(self, "res://assets/ui/mapa.png", Vector2.ZERO)
	var k := SIZE.x / MAP_VIEW.size.x
	var known: Array = Story.PLACES.keys().filter(func(n: int) -> bool: return Game.flags.get("place_%d" % n, false))
	var ink := Color(0.16, 0.09, 0.05)
	var tags := {}
	for n: int in Story.PLACES:
		var at: Vector2 = (Story.PLACES[n]["map"] - MAP_VIEW.position) * k
		var l := label(sheet, str(n) if n in known else "?", Rect2(at.x - 12, at.y - 9, 24, 16), Color(0.55, 0.05, 0.03) if n in known else Color(ink, 0.55), HORIZONTAL_ALIGNMENT_CENTER)
		l.add_theme_color_override("font_shadow_color", Color(0.86, 0.78, 0.60, 0.9))
		tags[n] = l
	_draw_marks(sheet, k)
	var me := Control.new()
	me.position = (player_at - MAP_VIEW.position) * k
	me.draw.connect(func() -> void:
		var f := Vector2(sin(player_yaw), cos(player_yaw))
		var side := f.orthogonal()
		me.draw_colored_polygon(PackedVector2Array([f * 6.0, -f * 4.0 + side * 4.0, -f * 4.0 - side * 4.0]), Color(0.08, 0.05, 0.03))
		me.draw_colored_polygon(PackedVector2Array([f * 4.0, -f * 2.8 + side * 2.6, -f * 2.8 - side * 2.6]), Color(0.95, 0.75, 0.2)))
	sheet.add_child(me)
	var goal := Story.goal()
	if not goal.is_empty():
		var top := panel(Rect2(0, 0, 320, 18), Color(0.05, 0.035, 0.025, 0.92), Color(0.05, 0.035, 0.025))
		label(top, goal[2], Rect2(6, 0, 308, 16), CREAM, HORIZONTAL_ALIGNMENT_CENTER)
		tags[goal[1]].text = str(goal[1])
		tags[goal[1]].add_theme_color_override("font_color", Color(0.75, 0.02, 0.01))
		top.reparent(sheet)
	var bar := panel(Rect2(0, 220, 320, 20), Color(0.05, 0.035, 0.025, 0.92), Color(0.05, 0.035, 0.025))
	var text := label(bar, "", Rect2(6, 1, 230, 16))
	label(bar, "%d/%d" % [known.size(), Story.PLACES.size()], Rect2(240, 1, 74, 16), DIM, HORIZONTAL_ALIGNMENT_RIGHT)
	var at := -1
	var t := 0.0
	await frame()
	while not (pressed("cancel") or pressed("map") or pressed("action") or pressed("inventory")):
		var step := int(pressed("right") or pressed("back")) - int(pressed("left") or pressed("forward"))
		if step != 0 and not known.is_empty():
			at = posmod(at + step, known.size()) if at >= 0 else (0 if step > 0 else known.size() - 1)
			Sfx.play("ui_move")
		text.text = "SALT TOWN" if at < 0 else "%d. %s: %s" % [known[at], Story.PLACES[known[at]]["name"], Story.place_state(known[at])]
		text.size.x = 250
		t += get_process_delta_time()
		me.visible = fmod(t, 0.8) < 0.55
		for n: int in tags:
			var blinks: bool = known[at] == n if at >= 0 else (not goal.is_empty() and goal[1] == n)
			tags[n].visible = not blinks or fmod(t, 0.4 if at >= 0 else 0.9) < (0.25 if at >= 0 else 0.6)
		await frame()
	Sfx.play("ui_back")
	sheet.queue_free()
	bar.queue_free()
	await frame()
	modal = false


## Znaki, które bohater postawił ołówkiem. Te, których jeszcze nie widać było na mapie, rysują się na oczach gracza.
func _draw_marks(sheet: Control, k: float) -> void:
	var page := Control.new()
	sheet.add_child(page)
	var strokes: Array = []  # [punkty, kolor, kiedy zacząć rysować]
	var clock := 0.35
	for id: String in Story.marks:
		var sign: String = Game.flags.get("mark_" + id, "")
		if sign == "":
			continue
		var fresh: bool = Game.flags.get("drawn_" + id, "") != sign
		Game.flags["drawn_" + id] = sign
		var lines: Array
		var ink := Color(0.10, 0.12, 0.30)
		if sign == "puzzle":
			var p: Array = Story.PUZZLES[id]
			lines = _pictogram(p[1], (Story.PLACES[p[0]]["map"] - MAP_VIEW.position) * k + p[3])
			if Game.flags.get(p[2], false):  # po sprawie, więc przekreślone
				ink.a = 0.5
				lines.append([lines[0][0] + Vector2(-2, 9), lines[0][0] + Vector2(12, -3)])
		else:
			var spot: Dictionary = Story.SPOTS.filter(func(s: Dictionary) -> bool: return s["id"] == id)[0]
			var middle: Vector2 = (Story.PLACES[spot["place"]]["map"] - MAP_VIEW.position) * k
			var door: Vector2 = (spot["px"] - MAP_VIEW.position) * k
			var inward := (middle - door).normalized()
			door = middle - inward * maxf(13.0, middle.distance_to(door))  # numer miejsca zostaje czytelny
			var across := inward.orthogonal()
			if sign == "locked":
				ink = Color(0.78, 0.05, 0.03)
				lines = [[door - across * 6.0 + inward * 0.7, door + across * 1.0 - inward * 0.4, door + across * 6.0 + inward * 0.4], [door + across * 5.0 + inward * 1.3, door - across * 5.0 + inward * 1.0]]
			else:
				var tip := door + inward * 5.0
				lines = [[door - inward * 7.0 + across * 0.6, door - across * 0.5, tip], [tip - inward * 4.5 + across * 3.6, tip, tip - inward * 4.2 - across * 3.8]]
		if fresh:
			var pen := func() -> void: Sfx.play("pencil", -5.0, randf_range(0.95, 1.1))
			get_tree().create_timer(clock).timeout.connect(pen)
		for line: Array in lines:
			strokes.append([PackedVector2Array(line), ink, clock if fresh else -9.0])
			clock += 0.16 if fresh else 0.0
	var born := Time.get_ticks_msec()
	page.draw.connect(func() -> void:
		var now := (Time.get_ticks_msec() - born) / 1000.0
		for s: Array in strokes:
			var part := clampf((now - s[2]) / 0.16, 0.0, 1.0)
			var line: PackedVector2Array = _part_of(s[0], part)
			if line.size() > 1:
				page.draw_polyline(line, Color(0.92, 0.84, 0.66, 0.55), 3.0)
				page.draw_polyline(line, s[1], 1.4))
	get_tree().process_frame.connect(page.queue_redraw)


## Początek łamanej, tak długi jak podana część całości.
func _part_of(line: PackedVector2Array, part: float) -> PackedVector2Array:
	var total := 0.0
	for i in range(1, line.size()):
		total += line[i].distance_to(line[i - 1])
	var left := total * part
	var out := PackedVector2Array()
	if left <= 0.0:
		return out
	out.append(line[0])
	for i in range(1, line.size()):
		var d := line[i].distance_to(line[i - 1])
		out.append(line[i - 1].lerp(line[i], minf(1.0, left / maxf(d, 0.001))))
		left -= d
		if left <= 0.0:
			break
	return out


## Mały rysunek zagadki, o środku w podanym punkcie. Pierwszy punkt pierwszej linii to jego lewy górny róg.
func _pictogram(what: String, at: Vector2) -> Array:
	var ring := func(c: Vector2, r: float, from := 0.0) -> Array:
		return range(9).map(func(i: int) -> Vector2: return at + c + Vector2.from_angle(from + i * TAU / 8.0) * r)
	var path := func(points: Array) -> Array: return points.map(func(p: Array) -> Vector2: return at + Vector2(p[0], p[1]))
	match what:
		"clock":
			return [ring.call(Vector2.ZERO, 5.5, PI * 1.25), path.call([[0, -3.6], [0, 0], [2.8, 1.2]])]
		"ring":  # płyta z kółkiem
			return [path.call([[-6, -3], [6, -3], [6, 4], [-6, 4], [-6, -3]]), ring.call(Vector2(0, 0.5), 2.0)]
		"crate":
			return [path.call([[-5, -4.5], [5, -4.5], [5, 4.5], [-5, 4.5], [-5, -4.5]]), path.call([[-5, -4.5], [5, 4.5]]), path.call([[5, -4.5], [-5, 4.5]])]
		"padlock":
			return [path.call([[-4.5, -0.5], [4.5, -0.5], [4.5, 5.5], [-4.5, 5.5], [-4.5, -0.5]]), path.call([[-2.8, -0.5], [-2.8, -4], [-1, -5.8], [1, -5.8], [2.8, -4], [2.8, -0.5]]), path.call([[0, 1.5], [0, 3.6]])]
		"circles":
			return [ring.call(Vector2(-3.2, -2.4), 2.6), ring.call(Vector2(3.2, -2.4), 2.6), ring.call(Vector2(0, 3.0), 2.6)]
	return [path.call([[-5, -4.5], [5, -4.5], [5, 4.5], [-5, 4.5], [-5, -4.5]]), path.call([[-1.7, -4.5], [-1.7, 4.5]]), path.call([[1.7, -4.5], [1.7, 4.5]]), path.call([[-5, 0], [5, 0]])]


# --------------------------------------------------------------- ekwipunek ---
## Zwraca "docs", gdy gracz otworzył teczkę z dokumentami, albo "".
func inventory() -> String:
	modal = true
	Sfx.play("ui_ok")
	await frame()
	var bg := black()
	bg.color = Color(0.022, 0.028, 0.036)
	var left := panel(Rect2(10, 26, 112, 150), Color(0.03, 0.04, 0.05), Color(0.25, 0.28, 0.30))
	label(self, "EKWIPUNEK", Rect2(10, 6, 110, 16), RED)
	var folder := panel(Rect2(130, 5, 180, 18), Color(0.03, 0.04, 0.05), Color(0.2, 0.22, 0.24))
	label(folder, "DOKUMENTY: %d" % Game.docs.size(), Rect2(8, 0, 100, 16), CREAM if Game.docs else DIM)
	var pens: int = Game.counts.get("pen", 0)
	label(folder, "PIÓRA: %d" % pens, Rect2(100, 0, 72, 16), CREAM if pens else DIM, HORIZONTAL_ALIGNMENT_RIGHT)
	label(left, "STAN", Rect2(8, 4, 60, 16), DIM)
	var names := ["DOBRY", "UWAGA", "ZAGROŻENIE"]
	var colors := [Color(0.35, 0.75, 0.40), Color(0.85, 0.65, 0.20), Color(0.85, 0.18, 0.14)]
	var state := label(left, "", Rect2(8, 62, 98, 16))
	_ecg = Control.new()
	_ecg_box = Rect2(8, 24, 96, 34)
	_ecg.draw.connect(_draw_ecg)
	left.add_child(_ecg)
	label(left, "BROŃ", Rect2(8, 86, 60, 16), DIM)
	var held := picture(left, "res://assets/items/knife.png", Vector2(8, 98))
	var ammo := label(left, "", Rect2(70, 118, 40, 16))
	var info := panel(Rect2(10, 182, 300, 50), Color(0.03, 0.04, 0.05), Color(0.25, 0.28, 0.30))
	var text := label(info, "", Rect2(8, 2, 284, 46))
	var grid := Control.new()
	add_child(grid)
	var selected := 0
	var result := ""
	var rebuild := true
	var nodes: Array[Panel] = []
	while true:
		if rebuild:
			rebuild = false
			for n in nodes:
				n.queue_free()
			nodes = []
			for k in Game.POCKETS:
				var item: String = Game.items[k] if k < Game.items.size() else ""
				nodes.append(_cell(Rect2(130 + (k % 2) * 92, 26 + floorf(k / 2.0) * 26, 88, 25), item, Game.counts.get(item, 0)))
		for k in nodes.size():
			(nodes[k].get_theme_stylebox("panel") as StyleBoxFlat).border_color = RED if k == selected else Color(0.2, 0.22, 0.24)
		(folder.get_theme_stylebox("panel") as StyleBoxFlat).border_color = RED if selected < 0 else Color(0.2, 0.22, 0.24)
		var c := Game.condition()
		state.text = names[c]
		state.add_theme_color_override("font_color", colors[c])
		held.visible = Game.weapon != ""
		if held.visible:
			held.texture = load("res://assets/items/%s.png" % Game.weapon)
		ammo.text = _load_text(Game.weapon)
		var current: String = Game.items[selected] if selected >= 0 and selected < Game.items.size() else ""
		text.text = ("Listy i notatki z miasteczka." if Game.docs else "Teczka jest pusta.") if selected < 0 else "%s\n%s" % [ITEMS[current]["name"], ITEMS[current]["about"]] if current != "" else ""
		_ecg.queue_redraw()
		await frame()
		if pressed("cancel") or pressed("inventory"):
			break
		var move := Vector2i(int(pressed("right")) - int(pressed("left")), int(pressed("back")) - int(pressed("forward")))
		if move != Vector2i.ZERO:
			if selected < 0:  # z teczki w dół do pierwszego rzędu, w górę do ostatniego
				selected = 0 if move.y > 0 else (Game.POCKETS - 2 if move.y < 0 else -1)
			elif move.y != 0 and (selected + move.y * 2 < 0 or selected + move.y * 2 >= Game.POCKETS):
				selected = -1
			else:
				selected = posmod(selected + move.x + move.y * 2, Game.POCKETS)
			Sfx.play("ui_move")
		elif pressed("action") and selected < 0:
			if Game.docs:
				Sfx.play("ui_ok")
				result = "docs"
				break
			Sfx.play("ui_back")
		elif pressed("action") and current != "":
			Sfx.play("ui_ok")
			var choice := await _item_menu(nodes[selected])
			if choice == 0:
				var answer := _use(current)
				rebuild = true
				if answer != "":
					text.text = answer
					Sfx.play("ui_back")
					await frame()
					while not (pressed("action") or pressed("cancel")):
						_ecg.queue_redraw()
						await frame()
			elif choice == 1:
				await examine(current)
	if result == "":
		Sfx.play("ui_back")
	for n: Node in get_children():
		n.queue_free()
	await frame()
	modal = false
	return result


## Teczka: lista znalezionych dokumentów, każdy można przeczytać jeszcze raz.
func documents() -> void:
	var bg := black()
	bg.color = Color(0.022, 0.028, 0.036)
	label(bg, "DOKUMENTY", Rect2(0, 14, 320, 16), RED, HORIZONTAL_ALIGNMENT_CENTER)
	picture(bg, "res://assets/items/book.png", Vector2(128, 34))
	var at := 0
	while true:
		at = await menu(func() -> Array: return Game.docs.map(func(id: String) -> String: return Story.DOCS[id]["title"]), Vector2(0, 94), at)
		if at < 0:
			break
		await read(Story.DOCS[Game.docs[at]]["title"], Story.DOCS[Game.docs[at]]["pages"])
	bg.queue_free()


## Kratka z ikoną przedmiotu i liczbą sztuk.
func _cell(rect: Rect2, item: String, count: int) -> Panel:
	var cell := panel(rect, Color(0.03, 0.04, 0.05), Color(0.2, 0.22, 0.24))
	if item == "":
		return cell
	var icon := picture(cell, "res://assets/items/%s.png" % item, Vector2((rect.size.x - 32.0) / 2.0 - 2.0, 0))
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.size = Vector2(32, 24)
	if item == Game.weapon:
		(cell.get_theme_stylebox("panel") as StyleBoxFlat).bg_color = Color(0.13, 0.03, 0.03)
	if _load_text(item) != "":
		count = Game.rounds(item)
	if _load_text(item) != "" or AMMO.has(item) or count > 1:
		label(cell, str(count), Rect2(rect.size.x - 28, 9, 24, 14), CREAM, HORIZONTAL_ALIGNMENT_RIGHT)
	return cell


## "3/6" dla broni palnej, a dla noża i zwykłych rzeczy nic.
func _load_text(item: String) -> String:
	var w: Dictionary = Game.WEAPONS.get(item, {})
	return "%d/%d" % [Game.rounds(item), w["holds"]] if w.has("ammo") else ""


## Skrzynia jak w Resident Evil: po lewej kieszenie, po prawej skrzynia, akcja przekłada całą kupkę.
func trunk() -> void:
	const ROWS := 6
	modal = true
	Sfx.play("trunk_open", -4.0)
	await frame()
	var bg := black()
	bg.color = Color(0.030, 0.024, 0.020)
	var heads: Array[Label] = [label(self, "EKWIPUNEK", Rect2(10, 5, 142, 16)), label(self, "SKRZYNIA", Rect2(168, 5, 142, 16))]
	var info := panel(Rect2(10, 182, 300, 50), Color(0.03, 0.04, 0.05), Color(0.25, 0.28, 0.30))
	var text := label(info, "", Rect2(8, 2, 284, 46))
	var up := label(self, "▲", Rect2(228, 14, 16, 12), RED)
	var down := label(self, "▼", Rect2(228, 170, 16, 12), RED)
	var at := Vector2i.ZERO  # kolumny 0 i 1 to kieszenie, 2 i 3 to skrzynia
	var top := 0
	var note := ""
	var cells := {}
	var rebuild := true
	while true:
		var stored: Array = Game.box.keys()
		var rows := maxi(ROWS, ceili((stored.size() + 1) / 2.0))
		if rebuild:
			rebuild = false
			for c: Panel in cells.values():
				c.queue_free()
			cells = {}
			for y in ROWS:
				for x in 4:
					var k := y * 2 + x if x < 2 else (y + top) * 2 + x - 2
					var list: Array = Game.items if x < 2 else stored
					var item: String = list[k] if k < list.size() else ""
					var count: int = Game.counts.get(item, 0) if x < 2 else Game.box.get(item, 0)
					cells[Vector2i(x, y)] = _cell(Rect2((10 if x < 2 else 24) + x * 72, 26 + y * 26, 70, 25), item, count)
		var inside := at.x >= 2
		for c: Vector2i in cells:
			(cells[c].get_theme_stylebox("panel") as StyleBoxFlat).border_color = RED if c == at else Color(0.2, 0.22, 0.24)
		for i in 2:
			heads[i].modulate = Color(0.95, 0.25, 0.2) if inside == (i == 1) else Color(0.55, 0.55, 0.55)
		up.visible = top > 0
		down.visible = top + ROWS < rows
		var index := (at.y + top) * 2 + at.x - 2 if inside else at.y * 2 + at.x
		var from: Array = stored if inside else Game.items
		var current: String = from[index] if index < from.size() else ""
		text.text = note if note != "" else ("%s\n%s" % [ITEMS[current]["name"], "Akcja: zabierz ze skrzyni" if inside else "Akcja: schowaj do skrzyni"] if current != "" else "")
		await frame()
		var move := Vector2i(int(pressed("right")) - int(pressed("left")), int(pressed("back")) - int(pressed("forward")))
		if pressed("cancel") or pressed("inventory"):
			break
		elif move != Vector2i.ZERO:
			note = ""
			Sfx.play("ui_move")
			at.x = posmod(at.x + move.x, 4)
			at.y += move.y
			if at.x >= 2 and at.y in [-1, ROWS]:  # skrzynia nie ma dna, więc jej lista się przewija
				top = clampi(top + move.y, 0, rows - ROWS)
				at.y = clampi(at.y, 0, ROWS - 1)
				rebuild = true
			at.y = posmod(at.y, ROWS)
		elif pressed("action") and current != "":
			if not inside:
				Game.store(current)
			elif not Game.retrieve(current):
				note = "Mam pełne kieszenie."
			Sfx.play("ui_ok" if note == "" else "ui_back")
			top = clampi(top, 0, maxi(0, ceili((Game.box.size() + 1) / 2.0) - ROWS))
			rebuild = true
	Sfx.play("trunk_shut", -4.0)
	for n: Node in get_children():
		n.queue_free()
	await frame()
	modal = false


## Lista zapisów. Przy zapisie można wybrać każde miejsce, przy wczytywaniu tylko zajęte. Zwraca numer albo 0.
func slots(title: String, saving: bool) -> int:
	modal = true
	await frame()
	var bg := black()
	bg.color = Color(0.022, 0.028, 0.036)
	label(bg, title, Rect2(10, 8, 300, 16), RED, HORIZONTAL_ALIGNMENT_CENTER)
	var saves: Array[Dictionary] = []
	var boxes: Array[Panel] = []
	for i in Game.SLOTS:
		var d := Game.read_save(i + 1)
		saves.append(d)
		var p := panel(Rect2(20, 32 + i * 46, 280, 42), Color(0.03, 0.04, 0.05))
		p.reparent(bg)
		boxes.append(p)
		label(p, str(i + 1), Rect2(8, 11, 16, 16), DIM)
		if d.is_empty():
			label(p, "Pusty", Rect2(30, 11, 200, 16), DIM)
			continue
		var t := int(d["state"]["played"])
		label(p, d["place"], Rect2(30, 3, 180, 16))
		label(p, d["date"], Rect2(30, 20, 180, 16), DIM)
		label(p, "%d:%02d:%02d" % [t / 3600, t / 60 % 60, t % 60], Rect2(200, 3, 72, 16), CREAM, HORIZONTAL_ALIGNMENT_RIGHT)
		label(p, "%d/%d miejsc" % [d["found"], Story.PLACES.size()], Rect2(180, 20, 92, 16), DIM, HORIZONTAL_ALIGNMENT_RIGHT)
	var at := 0
	if not saving:  # od razu najnowszy zapis
		for i in saves.size():
			if not saves[i].is_empty() and (saves[at].is_empty() or saves[i]["date"] > saves[at]["date"]):
				at = i
	var result := 0
	while true:
		for i in boxes.size():
			(boxes[i].get_theme_stylebox("panel") as StyleBoxFlat).border_color = RED if i == at else Color(0.2, 0.22, 0.24)
		await frame()
		var step := int(pressed("back")) - int(pressed("forward"))
		if step != 0:
			at = posmod(at + step, saves.size())
			Sfx.play("ui_move")
		elif pressed("cancel") or pressed("inventory"):
			Sfx.play("ui_back")
			break
		elif pressed("action"):
			if saves[at].is_empty() and not saving:
				Sfx.play("ui_back")
			elif saves[at].is_empty() or not saving or await ask("Zastąpić zapis %d?" % (at + 1)):
				Sfx.play("ui_ok")
				result = at + 1
				break
	bg.queue_free()
	await frame()
	modal = false
	return result


## Drzwi otwierają się w ciemności, a gra w tym czasie przestawia świat. Akcja skraca scenę.
func door() -> void:
	const FRAMES := 24
	var sheet := AtlasTexture.new()
	sheet.atlas = load("res://assets/ui/drzwi.png")
	var view := TextureRect.new()
	view.texture = sheet
	view.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(view)
	Sfx.play("door_open", -3.0)
	var t := 0.0
	await frame()
	while t < 1.9 and not pressed("action"):
		var k := clampi(3 + int(t / 2.0 * (FRAMES - 3)), 0, FRAMES - 1)
		sheet.region = Rect2(k % 6 * 320, floorf(k / 6.0) * 240, 320, 240)
		view.modulate = Color.WHITE * minf(1.0, t / 0.25)
		await frame()
		t += get_process_delta_time()
	view.queue_free()


# ----------------------------------------------------------------- zagadka ---
## Zegar w salonie burmistrza. Lewo i prawo przesuwa minuty, góra i dół godziny, akcja puszcza wahadło.
## Zwraca true, gdy skrytka się otworzyła.
func clock() -> bool:
	const CENTER := Vector2(160, 85.7)
	modal = true
	var view := picture(self, "res://assets/ui/zegar.png", Vector2.ZERO)
	var time := CLOCK_START
	var shown := [float(time)]
	var hands := Control.new()
	hands.draw.connect(func() -> void:
		var t: float = shown[0]
		_hand(hands, CENTER, t / 720.0 * TAU, 29.0, 3.4)
		_hand(hands, CENTER, t / 60.0 * TAU, 46.0, 2.4)
		hands.draw_circle(CENTER, 3.0, Color(0.30, 0.21, 0.07)))
	view.add_child(hands)
	var hint := panel(Rect2(4, 218, 312, 19))
	label(hint, "Strzałki: minuty i godziny     Akcja: puść wahadło", Rect2(0, 1, 312, 16), CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	var held := 0.0
	var solved := false
	await frame()
	puzzle = true
	while true:
		await frame()
		var side := int(Input.is_action_pressed("right")) - int(Input.is_action_pressed("left"))
		var step := int(pressed("forward")) - int(pressed("back"))
		held = held + get_process_delta_time() if side != 0 else 0.0
		if side != 0 and (pressed("left") or pressed("right") or held > 0.35):
			if held > 0.35:
				held -= 0.045  # przytrzymany klawisz kręci dalej
			time = posmod(time + side, 720)
			Sfx.play("tick", -12.0, 1.25)
		elif step != 0:
			time = posmod(time + step * 60, 720)
			Sfx.play("tick", -5.0, 0.8)
		shown[0] += wrapf(time - shown[0], -360.0, 360.0) * minf(1.0, get_process_delta_time() * 18.0)
		hands.queue_redraw()
		if pressed("cancel"):
			Sfx.play("ui_back")
			break
		if pressed("action"):
			shown[0] = float(time)
			hands.queue_redraw()
			for i in 4:
				Sfx.play("tick", 0.0, 1.0 if i % 2 else 0.88)
				await wait(0.55)
			if time == CLOCK_ANSWER:
				hint.visible = false
				Sfx.play("chime")
				await wait(3.6)
				Sfx.play("unlock")
				view.texture = load("res://assets/ui/zegar_otwarty.png")
				await wait(1.2)
				await say(Story.LINES["clock_right"])
				solved = true
				break
			Sfx.play("empty", -4.0, 0.6)
			await say(Story.LINES["clock_wrong"])
			modal = true
	puzzle = false
	view.queue_free()
	hint.queue_free()
	await frame()
	modal = false
	return solved


func _hand(on: Control, from: Vector2, angle: float, length: float, width: float) -> void:
	var d := Vector2(sin(angle), -cos(angle))
	var n := d.orthogonal()
	for shade: Array in [[Vector2(1.5, 2.0), Color(0.12, 0.07, 0.03, 0.45)], [Vector2.ZERO, Color(0.035, 0.03, 0.04)]]:
		var o: Vector2 = from + shade[0]
		on.draw_colored_polygon(PackedVector2Array([o - d * 9.0 + n * width * 0.5, o + d * length * 0.55 + n * width * 0.9, o + d * length * 0.68 + n * width * 0.4, o + d * length,
			o + d * length * 0.68 - n * width * 0.4, o + d * length * 0.55 - n * width * 0.9, o - d * 9.0 - n * width * 0.5]), shade[1])


# ----------------------------------------------------------------- scenki ---
## Czarne pasy u góry i u dołu na czas scenki.
func bars() -> Control:
	var box := Control.new()
	add_child(box)
	for y: float in [-26.0, 240.0]:
		var r := ColorRect.new()
		r.color = Color.BLACK
		r.size = Vector2(320, 26 if y < 0.0 else 34)
		r.position.y = y
		box.add_child(r)
		r.create_tween().tween_property(r, "position:y", 0.0 if y < 0.0 else 206.0, 0.35)
	return box


## Podpis w scenkach. Znika sam albo po wciśnięciu akcji. Zwraca true, gdy gracz przerwał całą scenkę.
func caption(text: String, seconds: float) -> bool:
	var l := label(self, text, Rect2(10, 208, 300, 30), CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var t := 0.0
	var skipped := false
	await frame()
	while t < seconds:
		t += get_process_delta_time()
		if pressed("cancel"):
			skipped = true
			break
		if pressed("action") and t > 0.3:
			break
		await frame()
	l.queue_free()
	return skipped


## Podsumowanie po zakończeniu dema.
func ending() -> void:
	modal = true
	black()
	picture(self, "res://assets/ui/logo.png", Vector2(32, 22))
	label(self, "KONIEC DEMA", Rect2(0, 104, 320, 16), RED, HORIZONTAL_ALIGNMENT_CENTER)
	label(self, Story.THE_END, Rect2(0, 120, 320, 16), CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	var t := int(Game.played)
	for row: Array in [[0, "Czas", "%d:%02d:%02d" % [t / 3600, t / 60 % 60, t % 60]], [1, "Odkryte miejsca", "%d z %d" % [Game.places_found(), Story.PLACES.size()]],
			[2, "Pokonane zombie", str(Game.kills())], [3, "Dokumenty", "%d z %d" % [Game.docs.size(), Story.DOCS.size()]]]:
		label(self, row[1], Rect2(70, 148 + row[0] * 15, 140, 16), DIM)
		label(self, row[2], Rect2(190, 148 + row[0] * 15, 60, 16), CREAM, HORIZONTAL_ALIGNMENT_RIGHT)
	await wait(1.5)
	while not (pressed("action") or pressed("cancel")):
		await frame()
	modal = false


## Małe menu przy wybranym przedmiocie. Zwraca 0 (użyj), 1 (obejrzyj) albo -1.
func _item_menu(cell: Panel) -> int:
	var x := cell.position.x - 80 if cell.position.x > 200 else cell.position.x + cell.size.x + 2
	var box := panel(Rect2(x, clampf(cell.position.y, 26, 140), 78, 36), Color(0.06, 0.02, 0.02, 0.97), RED)
	var arrow := label(box, ">", Rect2(6, 2, 10, 16))  # osobno, żeby napisy stały w miejscu
	var rows: Array[Label] = [label(box, "Użyj", Rect2(16, 2, 60, 16)), label(box, "Obejrzyj", Rect2(16, 17, 60, 16))]
	for row in rows:
		row.autowrap_mode = TextServer.AUTOWRAP_OFF
	var at := 0
	while true:
		arrow.position.y = 2 + at * 15
		for k in 2:
			rows[k].modulate = Color.WHITE if k == at else Color(0.6, 0.6, 0.6)
		_ecg.queue_redraw()
		await frame()
		if pressed("forward") or pressed("back"):
			at = 1 - at
			Sfx.play("ui_move")
		elif pressed("cancel") or pressed("inventory"):
			at = -1
			Sfx.play("ui_back")
			break
		elif pressed("action"):
			break
	box.queue_free()
	return at


## Używa przedmiotu. Zwraca "" albo powód, dla którego się nie da.
func _use(item: String) -> String:
	match item:
		"bandage":
			if Game.hp >= Game.MAX_HP:
				return "Nic mi nie jest. Szkoda bandaża."
			Game.hp = mini(Game.MAX_HP, Game.hp + 60)
			Game.take("bandage")
			Sfx.play("pickup")
		"knife", "pipe", "axe", "revolver", "shotgun", "rifle":
			if Game.weapon != item:
				Game.weapon = item
				Sfx.play("draw", -4.0)
				return ""
			if not Game.melee():
				return _load(item)
			return "Już trzymam go w ręku." if item == "knife" else "Już trzymam ją w ręku."
		"ammo", "shells", "slugs":
			return _load(AMMO[item])
		_:
			return "Nie wiem, do czego miałbym tego tutaj użyć."
	return ""


func _load(gun: String) -> String:
	if not Game.has(gun):
		return "Nie mam broni, do której pasują."
	if Game.rounds(gun) == Game.WEAPONS[gun]["holds"]:
		return {"revolver": "Bęben jest pełny.", "shotgun": "Obie lufy są załadowane.", "rifle": "Mieści tylko trzy naboje i wszystkie już w niej są."}[gun]
	if Game.reload(gun) == 0:
		return "Nie mam więcej nabojów."
	Sfx.play("reload" if gun == "revolver" else "shells_in")
	return ""


## Oglądanie z bliska: przedmiot obraca się na czarnym tle, strzałki obracają go ręcznie.
func examine(item: String) -> void:
	const TURNS := 24
	var shade := black()
	var sheet := AtlasTexture.new()
	sheet.atlas = load("res://assets/items/%s_obrot.png" % item)
	var view := TextureRect.new()
	view.texture = sheet
	view.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	view.position = Vector2(80, 32)
	shade.add_child(view)
	label(shade, ITEMS[item]["name"], Rect2(0, 8, 320, 16), RED, HORIZONTAL_ALIGNMENT_CENTER)
	var box := panel(Rect2(10, 176, 300, 56))
	var l := label(box, "", Rect2(8, 3, 284, 50))
	var pages: Array = ITEMS[item]["look"].duplicate()
	if _load_text(item) != "":
		pages.append("Załadowane naboje: %s." % _load_text(item).replace("/", " z "))
	var page := 0
	var shown := 0.0
	var turn := 0.0
	l.text = pages[0]
	l.visible_characters = 0
	await frame()
	while true:
		var dt := get_process_delta_time()
		var side := Input.get_axis("left", "right")
		turn += dt * (14.0 * side if side != 0.0 else 4.0)
		var k := posmod(int(turn), TURNS)
		sheet.region = Rect2(k % 6 * 160, floorf(k / 6.0) * 120, 160, 120)
		shown += dt * TEXT_SPEED
		l.visible_characters = mini(int(shown), l.text.length())
		await frame()
		if pressed("cancel") or pressed("inventory"):
			break
		if pressed("action"):
			if shown < l.text.length():
				shown = l.text.length()
			elif page + 1 < pages.size():
				page += 1
				l.text = pages[page]
				shown = 0.0
				Sfx.play("ui_move")
			else:
				break
	Sfx.play("ui_back")
	shade.queue_free()
	box.queue_free()
	await frame()


func _draw_ecg() -> void:
	var c := Game.condition()
	var color: Color = [Color(0.35, 0.85, 0.42), Color(0.9, 0.7, 0.2), Color(0.95, 0.2, 0.15)][c]
	var amp: float = [13.0, 9.0, 5.0][c]
	var rate: float = [1.0, 1.35, 1.9][c]
	_ecg.draw_rect(_ecg_box, Color(0.0, 0.015, 0.01))
	var t := Time.get_ticks_msec() / 1000.0
	var w := int(_ecg_box.size.x)
	var head := fposmod(t * 60.0, w)
	var last := Vector2.ZERO
	for x in w:
		var age := fposmod(head - x, w)
		var beat := fposmod((t * 60.0 - age) / 60.0 * rate, 1.0)
		var y := 0.0
		if beat < 0.06: y = -beat / 0.06 * 0.2
		elif beat < 0.11: y = lerpf(-0.2, 1.0, (beat - 0.06) / 0.05)
		elif beat < 0.17: y = lerpf(1.0, -0.6, (beat - 0.11) / 0.06)
		elif beat < 0.21: y = lerpf(-0.6, 0.0, (beat - 0.17) / 0.04)
		elif beat < 0.42 and beat > 0.30: y = 0.25 * sin((beat - 0.30) / 0.12 * PI)
		var p := _ecg_box.position + Vector2(x, _ecg_box.size.y * 0.55 - y * amp)
		if x > 0 and age < w - 6:
			_ecg.draw_line(last, p, Color(color, clampf(1.0 - age / w, 0.0, 1.0)), 1.0)
		last = p
