extends StageTest
## Próba drogi do medalionu z ratusza: klucz z zegara, tablica ze znaczkami, dom sztygara, piece i zegar na wieży.
##   godot --headless --path . --fixed-fps 30 res://tests/town_hall.tscn
##   --only=groby,rura,kasa,mieso,zagadki,klucz,tablica,sztygar,piece,mechanizm,wylom,pomijanie,kolejnosc i --shots=KATALOG opisuje StageTest


func _init() -> void:
	title = "droga do ratusza"
	parts = ["groby", "rura", "kasa", "mieso", "zagadki", "klucz", "tablica", "sztygar", "piece", "mechanizm", "wylom", "pomijanie", "kolejnosc"]


func spot(id: String) -> Dictionary:
	return main.world.spots.filter(func(s: Dictionary) -> bool: return s["id"] == id).front()


## Staje przy miejscu, bez spacerowania, i naciska akcję. Obchodzi się bez zombie, bo o nie chodzi w innych próbach.
func use(id: String) -> bool:
	main.world.clear_enemies()
	await until(in_hand, 20.0)
	var s := spot(id)
	var p := Vector3(s["at"].x, 0, s["at"].y)
	var best := Vector3.INF
	for i in 128:
		var at: Vector3 = p + Vector3(0, 0, 0.35 + s.get("r", 1.2) * 0.1 * (i / 16)).rotated(Vector3.UP, TAU * (i % 16) / 16.0)
		if best == Vector3.INF and main.world.fits(at) and World.room_name(at) == s.get("room", "") and main.world.route(main.world.player.position, at).size() > 0:
			best = at
	if best == Vector3.INF:
		check(false, "nie ma gdzie stanąć przy: " + id)
		return false
	main.world.player.position = best
	await face(s["at"])
	await tap("action")
	return true


## Przeklikuje okna, aż gracz znów steruje.
func finish(limit := 30.0) -> bool:
	return await until(in_hand, limit)


func puzzle(limit := 12.0) -> bool:
	var end := _t + limit
	while not main.ui.puzzle and _t < end:
		await wait(0.15)
		if main.ui.modal and not main.ui.puzzle:
			await tap("action")
	await wait(0.1)
	return main.ui.puzzle


## Dojście pod drzwi ratusza i groby przy kościele. Każdy da się obejrzeć.
func _groby() -> void:
	await stage("ratusz")
	var w: World = main.world
	w.clear_enemies()
	var gate := World.px(Vector2(714, 643))
	check(w.fits(Vector3(gate.x, 0, gate.y)) and w.route(w.player.position, Vector3(gate.x, 0, gate.y)).size() > 0, "da się dojść pod same drzwi ratusza")
	for s: Dictionary in Story.SPOTS.filter(func(s: Dictionary) -> bool: return s["id"].begins_with("grave")):
		_said.clear()
		await use(s["id"])
		await finish()
		check(_said.has(Story.LOOK[s["id"]][0]), "da się obejrzeć: " + s["id"])
	var shop: Vector2 = World.px(Story.SPOTS.filter(func(s: Dictionary) -> bool: return s["id"] == "shop")[0]["px"])
	check(Story.ZOMBIES.any(func(z: Vector2) -> bool: return World.px(z).distance_to(shop) < 9.0), "przy sklepie chodzi zombie")


## Rura stoi tam, gdzie Marek spotyka pierwszego zombie.
func _rura() -> void:
	await stage("pies")
	check(await until(func() -> bool: return Game.flags.get("met_zombie", false), 60.0), "scenka z psem")
	check(main.world._props.has("pipe"), "rura stoi pod zadaszeniem już w czasie pierwszej walki")
	main.world.clear_enemies()
	await until(func() -> bool: return Game.flags.get("alone", false) and in_hand(), 20.0)
	await use("pipe")
	check(await until(func() -> bool: return Game.has("pipe"), 20.0), "i da się ją zabrać")
	await finish()


## Wskazówkę da się wyjąć z każdej strony kasy, a zeszyt do zapisu nie jest prześwietlony.
func _kasa() -> void:
	await stage("sklep")
	var till: Vector2 = spot("hand")["at"]
	var tried := 0
	var hit := 0
	for i in 400:
		var a := TAU * (i % 20) / 20.0
		var p := Vector3(till.x, 0, till.y) + Vector3(0, 0, 0.3 + 0.06 * (i / 20)).rotated(Vector3.UP, a)
		if not main.world.fits(p):
			continue
		tried += 1
		main.world.player.position = p
		main.world.player.yaw = atan2(till.x - p.x, till.y - p.z)
		hit += int(main.world.spot_in_reach().get("id", "") == "hand")
	check(tried > 10 and hit > 0.97 * tried, "kasa działa niemal z każdego miejsca w zasięgu, gdy patrzy się na nią: %d z %d" % [hit, tried])

	main.console.run("pokoj schronienie")
	await wait(1.0)
	Game.give("pen")
	await use("desk")
	check(await until(func() -> bool: return main.world.camera_name == "schron_zeszyt" and main._fade > 0.99, 20.0), "zapis pokazuje zeszyt")
	check(main.world.torch_power() == 0.0, "i latarka go nie prześwietla")
	await finish()


## Klucz wisi między mięsem od początku, ale błyszczy dopiero po zeszycie sklepowym i w świetle latarki.
func _mieso() -> void:
	await stage("sklep")
	main.world.clear_enemies()
	var meat: Vector2 = spot("shop_meat")["at"]
	var look := func(at: Vector2, to: Vector2) -> bool:  # czy klucz ma już prawo błyszczeć
		main.world.player.position = Vector3(at.x, 0, at.y)
		await face(to)
		await wait(0.6)
		return not main.world._sparks["shop_meat"].has_meta("lit")
	var stand := World.in_room("sklep", Vector2(-0.6, 0.75))
	var away := World.in_room("sklep", Vector2(-0.6, -2.0))
	check(main.world._props.has("shop_meat"), "klucz wisi na haku")
	check(not await look.call(stand, meat), "przed przeczytaniem zeszytu nie błyszczy")
	Game.flags["torch_off"] = true  # przy ladzie snop mógłby przejechać po mięsie
	await wait(0.4)
	await use("ledger")
	await finish()
	check(Game.flags.get("ledger", false), "zeszyt mówi o kluczu")
	check(not await look.call(stand, meat), "po zeszycie, ale bez latarki, też nie")
	await look.call(stand, away)
	Game.flags["torch_off"] = false
	check(not await look.call(stand, away), "latarka musi świecić na mięso")
	check(await look.call(stand, meat), "w świetle latarki błyszczy")
	check(await look.call(stand, away), "i już nie gaśnie")
	await use("shop_meat")
	await finish()
	check(Game.has("barn_key") and not main.world._props.has("shop_meat") and not main.world._sparks.has("shop_meat"), "a po zabraniu znika")


## Obie zagadki mają jedno rozwiązanie, a wierszyk i papiery z archiwum na nie wskazują.
func _zagadki() -> void:
	var text := func(doc: String) -> String: return "\n".join(Story.DOCS[doc]["pages"])
	for n: int in Story.TAGS:
		check(RegEx.create_from_string("(?m)^%d +\\p{Lu}" % n).search(text.call("register")) != null, "znaczek %d jest w księdze zjazdów" % n)
	var names := {}
	for m in RegEx.create_from_string("(?m)^(\\d+) +(\\p{L}+)").search_all(text.call("register")):
		names[m.get_string(2)] = m.get_string(1).to_int()
	var lost: Array = names.keys().filter(func(who: String) -> bool: return "%s: nie przyszedł" % who in text.call("payroll")).map(func(who: String) -> int: return names[who])
	check(lost.size() == 4 and names["Sowa"] not in lost and "Sowa" in text.call("widow"), "z listy wypłat wynika czterech, a piąty z podania wdowy")
	lost.append(names["Sowa"])
	lost.sort()
	check(lost == Story.LOST, "nie wrócili: %s" % [lost])
	var fits := []
	for up in range(1, 7):
		for a in range(7, 13):
			for b in range(a + 1, 13):
				if [1, 6, 7, 12].any(func(corner: int) -> bool: return corner in [up, a, b]):  # skrajne cztery spały
					continue
				if b - a == 3 and up + 6 not in [a, b] and (up + a + b) % 2 == 1:
					fits.append([up, a, b])
	check(fits == [Story.HEADS], "bajka o hydrze ma jedno rozwiązanie: %s" % [fits])


## Klucz do ratusza jest w zegarze burmistrza, a klucz do kościoła nie.
func _klucz() -> void:
	await stage("burmistrz")
	Game.take("pipe")
	Game.give("backpack")
	await use("clock")
	check(await puzzle(), "zegar czeka na godzinę")
	for i in 5:
		await tap("forward")
	for i in 7:
		await tap("right")
	await tap("action")
	check(await until(func() -> bool: return Game.flags.get("town_hall_key", false), 20.0), "w zegarze jest klucz")
	check(Game.has("town_hall_key") and not Game.has("church_key"), "do ratusza, a nie do kościoła")
	await finish()
	check(not Story.circles().get(9, false), "dom burmistrza nie jest już sprawą otwartą: %s" % [Story.circles()])


func _tablica() -> void:
	await stage("ratusz")
	await use("town_hall")
	check(await until(func() -> bool: return World.room_name(main.world.player.position) == "ratusz", 12.0), "klucz otwiera ratusz")
	await finish()
	for id: String in ["register", "payroll", "widow"]:
		await use(id)
		check(await until(func() -> bool: return id in Game.docs, 20.0), "przeczytano: " + id)
		await finish()
	await use("tag_board")
	check(await puzzle(), "tablica ze znaczkami")
	await _pick_tags([4, 9])
	await _slide()
	await wait(1.0)
	check(not Game.flags.get("tag_board", false), "złe znaczki nie przesuwają tablicy")
	check(await puzzle() and _said.has(Story.LINES["tags_wrong"][0]), "i można spróbować od nowa")
	await _pick_tags(Story.LOST)
	await wait(0.6)
	await _slide()
	check(await until(func() -> bool: return Game.flags.get("tag_board", false), 20.0), "pięć właściwych przesuwa")
	await finish()
	check(not Game.has("foreman_key"), "za tablicą nie ma klucza, są schody na wieżę")
	check(main.world.changed.get("rat_sala", "") == "rat_sala_po", "sala wygląda inaczej")
	await use("tag_board")
	check(await until(func() -> bool: return World.room_name(main.world.player.position) == "wieza", 15.0), "za tablicą są schody na wieżę")
	await finish()
	for at: Vector2 in [Vector2(1.5, -1.1), Vector2(2.45, -1.05), Vector2(2.5, -1.9)]:  # zejście ma działać także zza poręczy, a nie tylko z wąskiego przejścia przy ścianie
		var p := World.in_room("wieza", at)
		main.world.player.position = Vector3(p.x, 0, p.y)
		await face(spot("tower_stairs")["at"])
		check(main.world.fits(main.world.player.position) and main.world.spot_in_reach().get("id", "") == "tower_stairs", "schody w dół są w zasięgu z %s" % at)
	await use("mechanism")
	await finish()
	check(_said.has(Story.LINES["machine_blind"][1]) and not Game.flags.get("clock_runs", false), "bez koła zegar nie ruszy")
	check(main.world._props.has("hub_medal") and not main.world.spots.any(func(o: Dictionary) -> bool: return o["id"] == "medal_ratusz"), "medalion wisi na kole i nie da się go zdjąć")
	var had: int = Game.counts.get("ammo", 0)
	check(_reachable("wieza", "foreman_key"), "klucz z biurka da się zabrać zewsząd")
	await use("foreman_key")
	await finish()
	check(Game.has("foreman_key") and not main.world._props.has("foreman_key"), "klucz do domu sztygara leży na biurku pod tarczą")
	check(_reachable("wieza", "tower_ammo"), "a potem naboje")
	await use("tower_ammo")
	await finish()
	check(Game.counts.get("ammo", 0) == had + 6, "a obok sześć naboi do rewolweru, %d" % Game.counts.get("ammo", 0))
	await use("wheel_note")
	await finish()
	check(Story.circles().get(16, false), "kartka na wieży zakreśla dom za mostkiem: %s" % [Story.circles()])
	await use("tower_stairs")
	check(await until(func() -> bool: return World.room_name(main.world.player.position) == "ratusz", 15.0), "i z powrotem na dół")
	await finish()


## Kursor zaczyna przy ostatnio wybranym znaczku, dlatego trzeba pamiętać, gdzie jest.
var _cursor := Vector2i.ZERO


func _pick_tags(numbers: Array) -> void:
	for n: int in numbers:
		var i := Story.TAGS.find(n)
		await _aim(Vector2i(i % 7, i / 7), 7, 3)
		await tap("action")


func _slide() -> void:
	await _aim(Vector2i(_cursor.x, 2), 7, 3)
	await tap("action")


func _aim(to: Vector2i, wide: int, tall: int) -> void:
	while _cursor.y != to.y:
		await tap("back")
		_cursor.y = (_cursor.y + 1) % tall
	while _cursor.x != to.x:
		await tap("right")
		_cursor.x = (_cursor.x + 1) % wide
	await wait(0.3)
	var button := to.y == (2 if wide == 7 else 0)
	if not button:
		var cell: Vector2 = Ui.TAG_CELLS[to.y * 7 + to.x] if wide == 7 else Ui.FURNACE_CELLS[(to.y - 1) * 6 + to.x]
		if _frame().distance_to(cell) > 3.0:
			check(false, "ramka stoi na %s, a wybrane pole jest na %s" % [_frame(), cell])


## Środek czerwonej ramki na ekranie zagadki.
func _frame() -> Vector2:
	for n: NinePatchRect in main.ui.find_children("*", "NinePatchRect", true, false):
		if n.texture.resource_path.ends_with("wybor.png"):
			var m := n.get_parent() as Control
			return m.position + m.size / 2.0
	return Vector2.INF


func _sztygar() -> void:
	await stage("sztygar")
	for id: String in ["cutters", "axle"]:
		await use(id)
		check(await until(func() -> bool: return Game.flags.get(id, false), 20.0), "zabrano: " + id)
		await finish()
	await use("foreman_stairs")
	check(await until(func() -> bool: return World.room_name(main.world.player.position) == "sztygar_gora", 15.0), "schody prowadzą na piętro")
	await finish()
	for id: String in ["foreman_diary", "foreman_bed", "girl_drawing", "girl_bed"]:
		await use(id)
		await wait(0.3)
		await finish()
	check(Game.flags.get("foreman_diary", false), "przeczytano zeszyt sztygara")
	await use("foreman_down")
	check(await until(func() -> bool: return World.room_name(main.world.player.position) == "sztygar", 15.0), "i z powrotem na dół")
	await finish()
	check(main.world.changed.get("szt_warsztat", "") == "szt_warsztat_po", "nożyc nie ma już na ścianie")
	await use("foreman_door")
	check(await until(func() -> bool: return World.room_name(main.world.player.position) == "", 15.0), "wyjście na mostek")
	await finish()
	main.world.move_player(World.px(Vector2(716, 416)), PI / 2.0)
	await use("chained")
	check(await until(func() -> bool: return World.room_name(main.world.player.position) == "kopalnia14", 25.0), "nożyce przecinają łańcuch na dolnych drzwiach")
	await finish()
	check(not Game.has("cutters"), "i zostają przy drzwiach")


func _piece() -> void:
	await stage("piece")
	await use("gear")
	await finish()
	check(not Game.has("gear") and _said.has(Story.LOOK["gear_shut"][0]), "koło jest za kratą")
	for round in 3:
		await use("furnaces")
		check(await puzzle(), "piece, próba %d" % (round + 1))
		await _feed([1, 2, 3])
		await wait(2.5)
		check(await until(func() -> bool: return not main.ui.puzzle and _said.has(Story.LINES["furnace_wrong"][0]), 20.0), "zła odpowiedź: ogień gaśnie")
		await finish()
		var out: Array = main.world.enemies.filter(func(e: Enemy) -> bool: return e.id.begins_with("piec_"))
		check(out.size() == int(round < Story.CRAWLERS), "z pieca wypełzło: %d" % out.size())
		if out:
			check(out[0].crawling(), "i czołga się")
			await wait(2.0)
	check(not Game.flags.get("furnaces", false), "krata stoi")
	await use("furnace_lever")
	check(await puzzle(), "do pieców można też podejść od strony dźwigni")
	await _feed(Story.HEADS)
	check(await until(func() -> bool: return Game.flags.get("furnaces", false), 20.0), "4, 8 i 11 podnoszą kratę")
	await finish()
	check(main.world.changed.get("k14_krata", "") == "k14_krata_po", "widać podniesioną kratę")
	await use("gear")
	check(await until(func() -> bool: return Game.has("gear"), 20.0), "jest koło zegara")
	await finish()
	check(main.world.changed.get("k14_krata", "") == "k14_krata_pusta", "i pusty szyb")


## Kto stoi najbliżej, jak się da, i patrzy na rzecz, ten ma sięgnąć właśnie po nią, a nie po coś obok.
func _reachable(room: String, id: String) -> bool:
	var s := spot(id)
	var good := 0
	var all := 0
	for x in range(-15, 16):
		for z in range(-15, 16):
			var at := Vector3(s["at"].x + x * 0.1, 0, s["at"].y + z * 0.1)
			if Vector2(x, z).length() * 0.1 > s["r"] * 0.9 or World.room_name(at) != room or not main.world.fits(at):
				continue
			main.world.player.position = at
			main.world.player.yaw = atan2(s["at"].x - at.x, s["at"].y - at.z)
			main.world.player.animate(0.0)
			all += 1
			good += int(main.world.spot_in_reach().get("id", "") == id)
			if main.world.spot_in_reach().get("id", "") != id and all % 7 == 0:
				print(at - Vector3(120, 0, 290), main.world.spot_in_reach().get("id", "-"))
	print("w zasięgu %s: %d z %d" % [id, good, all])
	return all > 0 and good >= all * 0.95


## Kursor w piecach zaczyna przy jedynce, a dźwignia jest nad górnym rzędem.
func _feed(numbers: Array) -> void:
	_cursor = Vector2i(0, 1)
	for n: int in numbers:
		await _aim(Vector2i((n - 1) % 6, 1 + (n - 1) / 6), 6, 3)
		await tap("action")
	await wait(0.6)
	await _aim(Vector2i(_cursor.x, 0), 6, 3)
	await tap("action")


func _mechanizm() -> void:
	await stage("mechanizm")
	Game.take("clockwork")
	Game.give("gear")
	Game.give("axle")
	await use("mechanism")
	await finish()
	check(_said.has(Story.LINES["machine_parts"][1]) and not Game.flags.get("clock_runs", false), "koło i oś trzeba najpierw połączyć")
	check(Game.combine("gear", "axle") and Game.has("clockwork") and not Game.has("gear"), "„Połącz” składa je w jedną część")
	await use("mechanism")
	check(await until(func() -> bool: return Game.flags.get("clock_runs", false), 10.0) and await finish(60.0), "zegar rusza, a po scence gracz znów steruje")
	check(not Game.flags.get("medal_ratusz", false) and main.world._props.has("medal_ratusz") and not main.world._props.has("hub_medal"), "medalion leży na podłodze")
	check(_seen.has("wieza_dzwon") and _seen.has("wieza_medal") and main.world.player.visible, "widać dzwon i spadający medalion")
	var kinds := func() -> Array: return main.world.enemies.map(func(e: Enemy) -> String: return e.kind)
	check(kinds.call().count("zombie") == 4, "dzwon ściągnął zombie pod ratusz: %s" % [kinds.call()])
	check(_seen.has("ratusz") and _seen.has("rat_drzwi"), "widać, jak wyłamują drzwi i wchodzą do środka")
	check(main.world.enemies.filter(func(e: Enemy) -> bool: return World.room_name(e.position) == "ratusz").size() == 2, "dwóch jest w ratuszu")
	check(not main.world.spots.any(func(s: Dictionary) -> bool: return s["id"] in ["town_hall", "hall_door"]), "drzwi ratusza już nie ma")
	var beast: Array = main.world.enemies.filter(func(e: Enemy) -> bool: return e.id == "tower_window_0")
	check(_seen.has("wieza_okno") and beast.size() == 1 and not beast[0].calm() and World.room_name(beast[0].position) == "wieza", "przez okno wlatuje pierwsze ścierwo i od razu atakuje")
	check(main.world.changed.get("wieza_tarcza", "") == "wieza_tarcza_szklo", "okno jest wybite")
	beast[0].perish()
	check(_reachable("wieza", "medal_ratusz"), "medalion z podłogi da się zabrać zewsząd")
	await use("medal_ratusz")
	check(await until(func() -> bool: return Game.flags.get("medal_1", false), 20.0), "da się go podnieść")
	check(await finish(40.0) and not main.world._props.has("medal_ratusz"), "i znika z podłogi")
	check(Game.counts.get("medal", 0) == 1 and Game.flags.get("medal_1", false) and not Game.flags.get("medal_2", false), "to pierwszy medalion")
	check(main._leave == "", "i gra toczy się dalej")
	check(kinds.call().count("meat") >= Story.LATE["medal_ratusz"].size(), "a do miasta wychodzą ścierwa: %s" % [kinds.call()])


## Idzie w stronę progu, aż znajdzie się po drugiej stronie.
func _cross(inside: bool) -> void:
	var p: Player = main.world.player
	var from := World.room_name(p.position)
	var end := _t + 8.0
	while World.room_name(p.position) == from and _t < end:
		var d := Gateway.sill(inside) - Vector2(p.position.x, p.position.z)
		var diff := wrapf(atan2(d.x, d.y) - p.yaw, -PI, PI)
		press("forward", absf(diff) < 0.9)
		press("left", diff > 0.08)
		press("right", diff < -0.08)
		await get_tree().physics_frame
	release()
	await get_tree().physics_frame


## Po wyłamaniu drzwi przez próg po prostu się przechodzi, a goniący idą za graczem.
func _wylom() -> void:
	await stage("wylom")
	main.world.clear_enemies()
	await finish()
	await wait(0.5)
	var where := func() -> String: return World.room_name(main.world.player.position)
	await _cross(true)
	check(where.call() == "" and main._fade > 0.99 and in_hand(), "z ratusza wychodzi się prosto na plac, bez ekranu ładowania: %s, %s, %s" % [main.world.player.position - Vector3(Gateway.sill(true).x, 0, Gateway.sill(true).y), main._busy, main._fade])
	check(World.map_px(main.world.player.position).distance_to(Vector2(718, 643)) < 14.0 and main.world.fits(main.world.player.position), "i staje tuż przed drzwiami")
	await wait(0.6)
	await run_to(World.px(Vector2(700, 643)), 6.0)
	check(where.call() == "", "gracz odchodzi od ratusza i nic go nie cofa")
	var z: Enemy = main._add_enemy("zombie", "proba", World.px(Vector2(676, 640)), 90.0, "still", 1)
	z.provoke()
	await _cross(false)
	check(where.call() == "ratusz", "i tak samo się wchodzi: %s" % World.map_px(main.world.player.position))
	await run_to(World.in_room("ratusz", Vector2(-2.6, 0.4)), 6.0)
	check(await until(func() -> bool: return World.room_name(z.position) == "ratusz", 9.0), "kto gonił, wchodzi zaraz po nim")
	main.world.clear_enemies()


## Esc przewija scenkę za czarną zasłoną, ale wszystko, co miało się w niej wydarzyć, się wydarza.
func _pomijanie() -> void:
	await stage("mechanizm")
	await finish()
	await use("mechanism")
	check(await until(func() -> bool: return main.world.camera_name == "wieza_mechanizm" and main.world.player.state == Player.State.SCRIPTED, 12.0), "zaczyna się scenka z zegarem")
	var before := Time.get_ticks_msec()
	await tap("pause")
	check(main.ui.skipping() and Engine.time_scale > 1.0, "Esc ją przewija")
	check(await finish(200.0), "i gracz znów steruje")
	print("scenka przewinięta w %d ms" % (Time.get_ticks_msec() - before))
	check(not main.ui.skipping() and is_equal_approx(Engine.time_scale, 1.0), "a czas płynie jak zwykle")
	check(Gateway.open() and main.world._props.has("medal_ratusz") and main.world.enemies.filter(func(e: Enemy) -> bool: return World.room_name(e.position) == "ratusz").size() == 2, "drzwi są wyłamane, medalion leży, a dwa zombie są na dole")


## Kościół można załatwić wcześniej. Drugi medalion niczego jeszcze nie kończy, wszystko jedno który to.
func _kolejnosc() -> void:
	await stage("podziemia")
	for f: String in ["medal_ratusz", "medal_1"]:
		Game.flags.erase(f)
	Game.counts.erase("medal")
	await use("medal")
	check(await until(func() -> bool: return Game.flags.get("medal_1", false), 40.0), "medalion księdza jako pierwszy")
	check(await finish(40.0) and main.world.player.visible, "po ciemnej scence gracz wraca do gry")
	check(main.world.changed.get("pod_znaki", "") == "pod_ciemno", "a świece w komorze już się nie palą")
	await use("crypt_ladder")
	check(await until(func() -> bool: return World.room_name(main.world.player.position) == "kosciol", 15.0), "i wychodzi na górę")
	await finish()
	await stage("mechanizm")
	Game.flags["medal"] = true
	Game.flags["medal_1"] = true
	Game.give("medal")
	await use("mechanism")
	check(await until(func() -> bool: return Game.flags.get("clock_runs", false), 10.0) and await finish(60.0), "zegar rusza")
	main.world.clear_enemies()
	await use("medal_ratusz")
	check(await until(func() -> bool: return Game.flags.get("medal_2", false), 60.0) and await finish(40.0) and main._leave == "", "drugi medalion niczego nie kończy, zostaje willa")
