extends "res://tests/town_hall.gd"
## Próba drogi do medalionu z kościoła: dom księdza, lina z hakiem, balkon z pierwszym pająkiem, groby ze znakami i kasetka.
##   godot --headless --path . --fixed-fps 30 res://tests/church.tscn
##   --only=wskazowki,parter,lina,balkon,znaki,kasetka,kosciol,drzwi,etapy,przewijanie i --shots=KATALOG opisuje StageTest


func _init() -> void:
	title = "droga do kościoła"
	parts = ["wskazowki", "parter", "lina", "balkon", "znaki", "kasetka", "kosciol", "drzwi", "etapy", "przewijanie"]


## Każdy krok wynika z czegoś, co gracz przeczytał albo zobaczył.
func _wskazowki() -> void:
	var died := {}
	for id: String in Story.EMBLEMS:
		var text := "\n".join(Story.LOOK["grave_" + id])
		var day := RegEx.create_from_string("(\\d+) października 1987").search(text)
		if day:
			died[day.get_string(1).to_int()] = id
	var days := died.keys()
	days.sort()
	check(days.map(func(d: int) -> String: return died[d]) == Story.DEPARTED, "kolejność z grobów otwiera kasetkę: %s %s" % [days, Story.DEPARTED])
	check("W kolejności, w jakiej odeszli" in Story.LOOK["casket"][1], "kartka przy kasetce mówi, o jaką kolejność chodzi")
	var notes := "\n".join(Story.DOCS["priest_notes"]["pages"])
	for word: String in ["pochowałem sam", "znak zamiast słów", "kasetce", "suficie"]:
		check(word in notes, "w zapiskach jest: " + word)
	for word: String in ["lin", "hak", "stod", "balkon"]:  # czym się tam dostać, gracz dochodzi sam
		check(word not in notes, "w zapiskach nie ma: " + word)
	check(Game.recipe("rope", "hay_hook") == "rope_hook", "lina i hak dają się połączyć")
	check(Story.ROOMS["ratusz"]["spots"].all(func(s: Dictionary) -> bool: return s.get("item", "") != "church_key"), "klucza do kościoła nie ma już w ratuszu")


func _enters(id: String, room: String) -> bool:
	await use(id)
	var inside := await until(func() -> bool: return World.room_name(main.world.player.position) == room, 20.0)
	check(inside, "%s prowadzi do: %s" % [id, room])
	await finish()
	return inside


## Kościół odsyła do księdza, a jego parter jest otwarty. Schody trzyma rygiel.
func _parter() -> void:
	await stage("ksiadz")
	main.world.clear_enemies()
	Game.flags.erase("mark_church")
	main.world.player.position = Vector3(World.px(Vector2(800, 524)).x, 0, World.px(Vector2(800, 524)).y)
	await use("church")
	await finish()
	check(_said.has(Story.LOOK["church"][1]) and Game.flags.get("mark_church", "") == "locked", "zamknięty kościół odsyła do księdza")
	check(Story.circles().get(15, false), "i od tej pory dom księdza można zakreślić na mapie")
	main.world.player.position = Vector3(World.px(Vector2(745, 376)).x, 0, World.px(Vector2(745, 376)).y)
	await _enters("priest", "ksiadz")
	for id: String in ["priest_table", "priest_coat", "priest_paint", "priest_files", "priest_cross"]:
		_said.clear()
		await use(id)
		await finish()
		check(_said.has(Story.LOOK[id][0]), "da się obejrzeć: " + id)
	await use("priest_stairs")
	await finish()
	check(World.room_name(main.world.player.position) == "ksiadz" and not Game.flags.has("mark_priest_stairs"), "drzwi na schody nie puszczają")
	check(_said.has(Story.LOOK["priest_stairs"][2]), "przy zaryglowanych drzwiach Marek przypomina sobie balkon")
	await use("priest_notes")
	await finish()
	check(Game.flags.get("priest_notes", false) and Game.counts.get("pen", 0) >= 1, "zapiski leżą na biurku, a obok pióro")
	Game.flags["place_13"] = true
	Game.flags["place_11"] = true
	var rings: Dictionary = Story.circles()
	check(not rings.has(13) and not rings.has(11), "zapiski nie zakreślają stodół: %s" % [rings])
	for id: String in ["priest_cupboard", "priest_sink"]:
		await use(id)
		await finish()
		check(Game.flags.get(id, false), "da się zabrać: " + id)
	await _enters("priest_door", "")


## Lina w większej stodole, pod ścianą, po której chodzi pająk, i hak w małej. Obie rzeczy znikają z obrazu.
func _lina() -> void:
	await stage("lina")
	check(not Game.flags.get("barn_spider", false), "w progu stodoły jest jeszcze spokój")
	run_to(World.in_room("stodola", Vector2(0.4, 0.2)), 8.0)
	check(await until(func() -> bool: return Game.flags.get("barn_spider", false), 12.0), "pająk na ścianie stodoły ma swoją scenkę")
	release()
	var spider: Spider = main.world.enemies.filter(func(e: Enemy) -> bool: return e.id == "stodola_0")[0]
	var from: Vector2 = spider._at
	await wait(2.4)
	check(spider.perched() and spider._at.distance_to(from) > 0.6 and _seen.has("stod_pajak"), "w scence chodzi po ścianie: %.1f m" % spider._at.distance_to(from))
	check(await finish(20.0) and not spider.calm(), "a potem atakuje")
	await use("rope")
	await finish()
	check(Game.has("rope") and main.world.changed.get("stod_srodek", "") == "stod_srodek_po", "lina z większej stodoły")
	await stage("balkon")
	check(not main.world.enemies.any(func(e: Enemy) -> bool: return e.id == "stodola_0"), "zabity pająk nie wraca")
	await stage("hak")
	for id: String in ["barn11_rope", "barn11_ladder", "barn11_wheel"]:
		await use(id)
		await finish()
		check(_said.has(Story.LOOK[id][0]), "da się obejrzeć: " + id)
	await use("barn11_bandage")
	await finish()
	await use("hay_hook")
	await finish()
	check(Game.has("hay_hook") and main.world.changed.get("mala_siano", "") == "mala_siano_po", "hak z małej stodoły")
	check(Game.combine("rope", "hay_hook") and Game.has("rope_hook") and not Game.has("rope"), "lina z hakiem")
	await _enters("barn11_door", "")


## Bez liny balkon jest za wysoko. Z liną Marek wchodzi do środka, a tam pierwszy raz widać pająka.
func _balkon() -> void:
	await stage("balkon")
	Game.take("rope_hook")
	await use("balcony")
	await finish()
	check(_said.has(Story.LINES["balcony_blind"][0]) and World.room_name(main.world.player.position) == "", "bez liny nic z tego")
	Game.give("rope")
	await use("balcony")
	await finish()
	check(_said.has(Story.LINES["balcony_half"][0]), "z samą liną Marek wie, że trzeba ją czymś zahaczyć")
	Game.give("hay_hook")
	await use("balcony")
	await finish()
	check(_said.has(Story.LINES["balcony_parts"][0]), "a linę i hak trzeba połączyć")
	Game.combine("rope", "hay_hook")
	await use("balcony")
	check(await until(func() -> bool: return World.room_name(main.world.player.position) == "ksiadz_gora", 30.0), "lina na balkon")
	await finish()
	check(Game.flags.get("climbed", false) and Game.has("rope_hook") and _seen.has("pietnastka_balkon"), "Marek jest w sypialni, a lina wraca do kieszeni")
	check(not main.world.enemies.any(func(e: Enemy) -> bool: return World.room_name(e.position) == "ksiadz_gora"), "na razie nikogo tu nie widać")
	await run_to(World.in_room("ksiadz_gora", Vector2(1.6, -0.2)), 8.0)
	check(await until(func() -> bool: return Game.flags.get("met_spider", false), 20.0) and await finish(30.0), "pierwszy pająk schodzi na nici")
	check(_seen.has("ksg_cialo") and _seen.has("ksg_za_plecami") and main.world.player.visible, "widać ciało księdza, a potem pająka za plecami Marka")
	var spiders: Array = main.world.enemies.filter(func(e: Enemy) -> bool: return e.id == "priest_spider_0")
	check(spiders.size() == 1 and not spiders[0].calm() and World.room_name(spiders[0].position) == "ksiadz_gora", "i od razu atakuje")
	if spiders:
		await wait(2.0)
		check(spiders[0].is_physics_processing() and spiders[0].position.y > -0.1, "pająk stoi na nogach: %s" % spiders[0].state_name())
		await _corpse(spiders[0])
	main.world.clear_enemies()
	await use("priest_body")
	await finish()
	await use("priest_night")
	await finish()
	check(Game.has("antidote"), "na stoliku nocnym jest antidotum")
	await use("guest_door")
	await finish()
	check(World.room_name(main.world.player.position) == "ksiadz_gora", "druga sypialnia jest zamknięta")
	await _enters("priest_down", "ksiadz")
	check(Game.flags.get("open_priest_stairs", false), "rygiel jest odsunięty")
	await _enters("priest_stairs", "ksiadz_gora")


## Martwego pająka nie da się przesunąć ani o niego potknąć.
func _corpse(spider: Spider) -> void:
	var hero: Player = main.world.player
	Game.god = true
	spider.shot(99, Vector3.RIGHT)
	check(await until(func() -> bool: return spider.dead(), 5.0), "pająk ginie")
	await wait(3.0)
	var lies := spider.position
	for side: Vector3 in [Vector3(0.9, 0, 0), Vector3(0, 0, 0.9)]:
		hero.position = lies + side
		for k in 40:  # Marek wchodzi prosto w ciało i przechodzi na drugą stronę
			hero.position = lies + side * (1.0 - k / 20.0)
			await get_tree().physics_frame
	check(spider.position.distance_to(lies) < 0.01, "martwy pająk nie przesuwa się pod nogami: %.3f m" % spider.position.distance_to(lies))
	Game.god = false


## Każdy budynek ma w przejściu własne drzwi.
func _drzwi() -> void:
	await stage("ksiadz")
	for name: String in Story.DOORS + ["pokoj"]:
		var path := "res://assets/ui/drzwi_%s.png" % name
		check(ResourceLoader.exists(path) and (load(path) as Texture2D).get_size() == Vector2(1920, 960), "są klatki drzwi: " + name)
	Game.flags.erase("clock_runs")
	for room: String in Story.ROOMS:
		for s: Dictionary in Story.ROOMS[room]["spots"]:
			if s.get("exit", false) and not s.get("stairs", false):
				check(main._door_of(room) == room, "wyjście ma drzwi swojego domu: " + room)
	Game.flags["clock_runs"] = true
	check(main._door_of("ratusz") == "", "wyłamane drzwi ratusza już się nie otwierają")


## Znaki na grobach widać z bliska.
func _znaki() -> void:
	await stage("groby")
	main.world.clear_enemies()
	for id: String in Story.EMBLEMS:
		_said.clear()
		await use("grave_" + id)
		await finish()
		check(_said.has(Story.LOOK["grave_" + id][0]) and _seen.has("grob_" + id), "grób ze znakiem: " + id)


func _turn(places: Array) -> void:
	for i in 3:
		for k in places[i]:
			await tap("back")
		if i < 2:
			await tap("right")


## Zła kolejność niczego nie otwiera, dobra daje klucz do kościoła.
func _kasetka() -> void:
	await stage("kasetka")
	await use("casket")
	check(await puzzle(), "kasetka czeka na ustawienie")
	await tap("action")
	await until(func() -> bool: return not main.ui.puzzle, 3.0, false)
	await until(func() -> bool: return main.ui.puzzle, 10.0)
	check(_said.has(Story.LINES["casket_wrong"][0]) and not Game.flags.get("casket_open", false), "zła kolejność nic nie daje")
	await _turn(Story.DEPARTED.map(func(id: String) -> int: return Story.EMBLEMS.find(id)))
	await tap("action")
	await finish()
	check(Game.has("church_key") and Game.flags.get("casket", false), "kłos, ryba, kielich: klucz do kościoła")
	check(main.world.changed.get("ksg_sypialnia", "") == "ksg_sypialnia_po", "i kasetka zostaje otwarta")
	check(not Story.circles().get(15, false), "dom księdza nie jest już zakreślony")
	_said.clear()
	await use("casket")
	await finish()
	check(_said.has(Story.LOOK["casket_empty"][0]), "potem jest pusta")


## Klucz otwiera kościół, a na ołtarzu leży klucz do drugiej sypialni.
func _kosciol() -> void:
	await stage("kosciol")
	main.world.clear_enemies()
	await _enters("church", "kosciol")
	main.world.clear_enemies()
	await use("altar")
	await finish()
	check(Game.has("guest_key"), "na ołtarzu leży klucz z krzyżykiem")
	await stage("kasetka")
	Game.give("guest_key")
	Game.flags["casket"] = true
	await _enters("guest_door", "ksiadz_gosc")
	for id: String in ["guest_drawer", "guest_trunk", "guest_chair"]:
		await use(id)
		await finish()
		check(_said.has(Story.LOOK[id][0]), "da się zabrać albo obejrzeć: " + id)
	check(Game.has("medicine") and Game.counts.get("shells", 0) == 10, "lekarstwo i sześć nabojów do dwururki")
	await _enters("guest_out", "ksiadz_gora")


## Każdy etap z konsoli stawia gracza tam, gdzie da się stać i ruszyć dalej.
func _etapy() -> void:
	for id: String in ["ksiadz", "lina", "hak", "balkon", "groby", "kasetka", "kosciol", "podziemia"]:
		await stage(id)
		check(main.world.fits(main.world.player.position), "etap %s: jest gdzie stać" % id)
		check(main.world.enemies.all(func(e: Enemy) -> bool: return e.position.distance_to(main.world.player.position) > 2.5), "etap %s: nikt nie stoi tuż obok" % id)
	main.console.run("spotkanie pajak")
	check(await until(func() -> bool: return Game.flags.get("climbed", false) and World.room_name(main.world.player.position) == "ksiadz_gora", 15.0), "spotkanie pajak zaczyna w sypialni księdza: %s %s" % [World.room_name(main.world.player.position), main.world.player.position])


## Esc przewija obie scenki, a po nich wszystko jest na swoim miejscu.
func _przewijanie() -> void:
	await stage("balkon")
	await use("balcony")
	await until(func() -> bool: return main.world.camera_name == "pietnastka_balkon" and main.world.player.state == Player.State.SCRIPTED, 15.0)
	await tap("pause")
	check(main.ui.skipping(), "Esc przewija wejście na balkon")
	check(await until(func() -> bool: return World.room_name(main.world.player.position) == "ksiadz_gora", 60.0) and await finish(60.0), "Marek i tak jest na górze")
	run_to(World.in_room("ksiadz_gora", Vector2(1.6, -0.2)), 8.0)
	await until(func() -> bool: return main.world.camera_name == "ksg_cialo", 15.0)
	release()
	await tap("pause")
	check(main.ui.skipping(), "Esc przewija pająka")
	check(await finish(90.0) and not main.ui.skipping() and is_equal_approx(Engine.time_scale, 1.0), "i gracz znów steruje")
	var spiders: Array = main.world.enemies.filter(func(e: Enemy) -> bool: return e.id == "priest_spider_0")
	check(spiders.size() == 1 and spiders[0].is_physics_processing() and main.world.player.visible, "a pająk stoi za nim")
