extends "res://tests/villa_road.gd"
## Próba parteru i piętra willi: pokoje i drzwi, Niemy, który po nim krąży, i anomalie.
##   godot --headless --path . --fixed-fps 30 res://tests/villa_house.tscn
##   --only=wejscie,drzwi,miejsca,kuchnia,obchod,budzenie,cisza,sledzi,powalony,przez_drzwi,pokoje,drzwi_niemego,mapa,azyl,losowanie,anomalie,obrazy,kamery,zapis,schody,pietro,zjawy,na_pietrze,strych,domek,gablota,poddasze,za_miesem,barykada,lustro,teksty,piwnica,dzwonki,pomylki,koniec,konsola i --shots=KATALOG opisuje StageTest

const LOOP := Haunt.LOOP


func _init() -> void:
	title = "parter willi"
	parts = ["wejscie", "drzwi", "miejsca", "kuchnia", "obchod", "budzenie", "cisza", "sledzi", "powalony", "przez_drzwi", "pokoje", "drzwi_niemego", "mapa", "azyl", "losowanie", "anomalie", "obrazy", "kamery", "zapis", "schody", "pietro", "zjawy", "na_pietrze", "strych", "domek", "gablota", "poddasze", "za_miesem", "barykada", "wielkie_schody", "lustro", "teksty", "piwnica", "dzwonek", "dzwonki", "pomylki", "koniec", "konsola"]


func haunt() -> Haunt:
	for e in main.world.enemies:
		if e is Haunt:
			return e
	return null


## Jak w innych próbach, ale bez usuwania przeciwników, bo Niemy ma zostać.
func use(id: String) -> bool:
	await until(in_hand, 20.0)
	var s := spot(id)
	var p := Vector3(s["at"].x, 0, s["at"].y)
	for i in 128:
		var on: Vector3 = p + Vector3(0, 0, 0.35 + s.get("r", 1.2) * 0.1 * (i / 16)).rotated(Vector3.UP, TAU * (i % 16) / 16.0)
		if main.world.fits(on) and World.room_name(on) == s.get("room", "") and main.world.route(main.world.player.position, on).size() > 0:
			main.world.player.position = on
			await face(s["at"])
			await tap("action")
			return true
	check(false, "nie ma gdzie stanąć przy: " + id)
	return false


func at(p: Vector2, room := "willa") -> Vector3:
	return Scenes.spot(p, room)


## Stawia Marka w pokoju, a Niemego tam, gdzie trzeba próbie. Innych przeciwników wtedy nie ma.
func _scene_in(p: Vector2, yaw: float, his := Vector2.INF, room := "willa") -> void:
	await until(in_hand, 6.0)
	var w: World = main.world
	for e: Enemy in w.enemies.duplicate():
		if e is not Haunt:
			w.enemies.erase(e)
			e.queue_free()
	w.player.position = at(p, room)
	w.player.yaw = yaw
	w.camera_name = ""
	await wait(0.1)
	if haunt() and his != Vector2.INF:
		haunt().return_home(w.player.position)
		haunt()._met = false
		haunt().position = at(his)
		haunt()._stalks = false
	await wait(0.1)


func _in_villa() -> void:
	await stage("willa")
	Game.flags["met_haunt"] = true
	Game.god = true
	main.world.move_player(World.in_room("willa", Vector2(0, 2.0)), PI)
	await wait(0.3)


func _wejscie() -> void:
	await stage("willa")
	Game.take("villa_key")
	await use("villa")
	await finish()
	check(World.room_name(main.world.player.position) == "", "bez klucza willa jest zamknięta")
	Game.give("villa_key")
	_said.clear()
	await use("villa")
	check(await until(func() -> bool: return Game.flags.get("met_haunt", false), 20.0), "klucz otwiera willę i zaczyna się scena")
	await until(func() -> bool: return main.world.camera_name == "willa_luk", 5.0)
	check(main.world.camera_name == "willa_luk", "kamera patrzy na łuk biblioteki")
	check(await finish(30.0) and _said.has(Story.LINES["met_haunt"][0]), "scena kończy się tekstem i oddaje sterowanie")
	check(haunt() != null and not haunt().hunting and haunt().position.distance_to(main.world.player.position) > 8.0, "Niemy jest daleko i nie goni")
	check(main.world.player.visible and main.world.camera_name == "willa_drzwi", "Marek stoi przy drzwiach: " + main.world.camera_name)
	await _enters("villa_door", "")


func _drzwi() -> void:
	await _in_villa()
	main.world.clear_enemies()
	Game.flags[Villa.DOOR_OPEN] = true
	for way: Array in [["villa_music", "willa_muzyczny"], ["mus_door", "willa"], ["villa_ball", "willa_balowa"], ["ball_coach", "willa_powozownia"], ["coach_door", "willa_balowa"], ["ball_door", "willa"],
			["villa_maids", "willa_sluzba"], ["maids_gallery", "willa_galeria"], ["gal_kitchen", "willa_kuchnia"], ["kit_boards", "willa"], ["villa_kitchen", "willa_kuchnia"], ["kit_gallery", "willa_galeria"], ["gal_maids", "willa_sluzba"], ["maids_door", "willa"]]:
		await _enters(way[0], way[1])
		main.world.clear_enemies()
		check(main.world.fits(main.world.player.position), "za drzwiami %s jest gdzie stać" % way[0])
		check(main.world.camera_name != "" and World.data()["cameras"][main.world.camera_name]["room"] == way[1], "i widać ten pokój: " + main.world.camera_name)


## Do każdego miejsca da się dojść od drzwi i każde ma swój tekst.
func _miejsca() -> void:
	await _in_villa()
	for room: String in Villa.HOUSE:
		var start: Array = World.data()["rooms"][room]["start"]
		for s: Dictionary in Story.ROOMS[room]["spots"]:
			var to := World.in_room(room, s["at"])
			var path: PackedVector2Array = main.world.route(Vector3(start[0], 0, start[1]), Vector3(to.x, 0, to.y))
			var near := path[-1].distance_to(to) if path.size() > 0 else 99.0
			check(near < s["r"] - 0.1, "%s: %s jest w zasięgu (%.2f z %.2f)" % [room, s["id"], near, s["r"]])
			check(s.has("exit") or s.has("door") or Story.LOOK.has(s["id"]), "%s ma opis" % s["id"])
			if s.has("item"):
				check(Story.LOOK.has(s["id"] + "_take") and (Story.LOOK.has(s["id"] + "_empty") or s["id"] in ["villa_table", "medal_willa"]), "%s ma opis rzeczy" % s["id"])
		for z: Dictionary in Story.ROOMS[room].get("zombies", []):
			var on := World.in_room(room, z["at"])
			check(main.world.fits(Vector3(on.x, 0, on.y)) or z["mode"] in ["corpse", "lurk"], "%s: zombie ma gdzie stać %s" % [room, z["at"]])
	for p: Vector2 in LOOP:
		check(main.world.fits(at(p)), "obchód: %s jest wolne" % p)
	main.world.clear_enemies()
	Game.flags["open_villa_maids"] = true
	for ids: Array in [["willa", ["villa_reading", "villa_table", "villa_sideboard", "villa_portrait", "villa_cellar"]], ["willa_muzyczny", ["mus_cabinet", "mus_piano"]], ["willa_balowa", ["ball_crate", "ball_piano"]],
			["willa_powozownia", ["coach_car", "coach_bench"]], ["willa_kuchnia", ["kit_cupboard", "kit_barrel", "kit_meat"]], ["willa_galeria", ["ora_table", "gal_window"]], ["willa_sluzba", ["maids_pen", "maids_cupboard", "maids_bells", "maids_coal"]]]:
		await _scene_in(Vector2(World.data()["rooms"][ids[0]]["start"][0], 0) - Vector2(World.in_room(ids[0], Vector2.ZERO).x, 0) + Vector2(0, World.in_room(ids[0], Vector2.ZERO).y - World.data()["rooms"][ids[0]]["start"][1]), 0.0, Vector2.INF, ids[0])
		Game.items.assign(["revolver", "crowbar"])
		Game.counts = {"revolver": 1, "crowbar": 1}
		await _look(ids[1])


func _kuchnia() -> void:
	await _in_villa()
	await _scene_in(Vector2(6.4, 17.0), 0.0, Vector2(-14.4, 10.2))
	Game.take("crowbar")
	await use("villa_kitchen")
	await finish()
	check(_said.has(Story.LOOK["villa_kitchen"][0]) and not Game.flags.get(Villa.DOOR_OPEN, false), "bez łomu deski zostają")
	Game.give("crowbar")
	await use("villa_kitchen")
	check(await until(func() -> bool: return Game.flags.get(Villa.DOOR_OPEN, false), 25.0) and await finish(), "łom je zrywa")
	check(main.world.changed.get("willa_jadalnia_e", "") == "willa_jadalnia_e_otw", "deski znikają z drzwi")
	check(await until(func() -> bool: return haunt().hunting, 3.0), "hałas budzi Niemego po drugiej stronie domu")
	haunt().calm_down()
	await _enters("villa_kitchen", "willa_kuchnia")


## Sam obchodzi parter, a gdy Marek patrzy, zastyga.
func _obchod() -> void:
	await _in_villa()
	await _scene_in(Vector2(-3.5, 13.0), 0.0, LOOP[1])
	var h := haunt()
	h._at = 1
	h._forget()
	h._turn = 1
	var met := {}
	await until(func() -> bool:
		met[h._at] = true
		h._pause = 0.0
		h._visits = 9
		return met.size() == LOOP.size() and h._at == 1, 240.0)
	check(met.size() == LOOP.size() and not h.hunting, "obszedł cały parter: %d z %d" % [met.size(), LOOP.size()])
	await _scene_in(Vector2(-12.0, 21.6), PI / 2.0, Vector2(-6.0, 21.7))
	h._pause = 0.0
	await wait(0.4)
	var was := h.position
	await wait(2.0)
	check(h.watched(main.world.player) and h.position.distance_to(was) < 0.05, "gdy Marek patrzy, stoi bez ruchu")
	main.world.player.yaw = -PI / 2.0
	await wait(3.0)
	check(h.position.distance_to(was) > 0.8 and not h.hunting, "a gdy się odwróci, znów idzie")


func _budzenie() -> void:
	await _in_villa()
	await _scene_in(Vector2(-10.0, 21.7), -PI / 2.0, Vector2(-3.0, 21.7))
	var h := haunt()
	press("run", true)
	press("forward", true)
	check(await until(func() -> bool: return h.hunting, 2.5), "bieg w pobliżu go budzi")
	release()
	h.calm_down()
	await _scene_in(Vector2(0.0, 2.0), PI, Vector2(-3.0, 21.7))
	h._pause = 0.0
	press("run", true)
	press("forward", true)
	await wait(0.6)
	release()
	check(not h.hunting, "z drugiego końca domu biegu nie słychać")
	main.world.player.shot.emit(main.world.player.muzzle(), main.world.player.facing(), null) if main.world.player.has_signal("shot") else main.world._on_fired(main.world.player.muzzle(), main.world.player.facing(), null)
	check(await until(func() -> bool: return h.hunting, 2.0), "a strzał słychać na całym piętrze")
	check(await until(func() -> bool: return h.position.distance_to(main.world.player.position) < 2.5, 40.0), "i Niemy przychodzi")
	# ucieczka: Marek znika mu z oczu i stoi cicho
	main.world.player.position = at(Vector2(15.6, 6.6))
	h.position = at(Vector2(-14.4, 10.2))
	h._last = at(Vector2(-12.6, 13.0))
	check(await until(func() -> bool: return not h.hunting, 45.0) and h.state == Pig.State.WAIT, "po pół minuty bez śladu zasłania twarz")


## Nie budzą go strzały oddane w miasteczku ani zombie, które idzie na stojącego Marka.
func _cisza() -> void:
	await _in_villa()
	await _scene_in(Vector2(-3.5, 21.7), -PI / 2.0, Vector2(-8.5, 21.7))
	var h := haunt()
	var inside: Vector3 = main.world.player.position
	main.world.player.position = Vector3(World.px(Vector2(700, 500)).x, 0, World.px(Vector2(700, 500)).y)
	await wait(0.3)
	main.world.shots += 4
	await wait(0.3)
	main.world.player.position = inside
	await wait(0.3)
	check(main.villa.here() and not h.hunting and main.villa._comes == 0.0, "strzałów z miasteczka nie słychać w willi")
	Game.god = true
	h.position = at(Vector2(-8.5, 21.7))
	var z: Enemy = main.world.add_enemy("zombie", "", World.in_room("willa", Vector2(-6.5, 21.0)), 90.0, "wander")
	var woke := false
	var close := 99.0
	for i in 120:
		await wait(0.1)
		woke = woke or h.hunting or main.villa._comes > 0.0
		close = minf(close, z.position.distance_to(main.world.player.position))
		if h.where() != "willa" or h.position.distance_to(main.world.player.position) > 9.0:
			h.position = at(Vector2(-8.5, 21.7))
	check(close < 1.3 and not woke, "zombie dopada stojącego Marka (%.1f m), a Niemy nadal ma zasłoniętą twarz" % close)
	Game.god = false


## Otwiera drzwi, wychodzi zza nich i drzwi się za nim zamykają. Nigdy nie widać, jak przechodzi przez zamknięte.
func _drzwi_niemego() -> void:
	await _in_villa()
	Game.flags[Villa.DOOR_OPEN] = true
	Game.flags["open_villa_study"] = true
	for room: String in ["willa", "willa_balowa", "willa_kuchnia", "willa_powozownia", "willa_pietro", Far.HALL, Cellar.HALL]:
		for d: Array in Haunt.DOORS:
			if room in [d[0], d[2]]:
				for k in [0, 2]:
					var p := Haunt._spot_in(d[k], d[k + 1])
					check(main.world.open_door(d[k], p), "w obrazku są drzwi: %s, %s" % [d[k], d[k + 1]])
					var real := World.vec(main.world._door["is"]["at"])
					check(Vector2(real.x - p.x, real.z - p.z).length() < 0.6, "i to w tym miejscu, %.2f m dalej" % Vector2(real.x - p.x, real.z - p.z).length())
	main.world.shut_door(0.01)
	await wait(0.2)
	for way: Array in [["willa", Vector2(11.8, 6.6), "willa_balowa", ["willa_powozownia", Vector2(30.0, 24.0)]], ["willa_kuchnia", Vector2(14.2, 22.6), "willa", ["willa_balowa", Vector2(30.0, 9.0)]], ["willa_pietro", Vector2(-13.2, 16.3), "willa_szwalnia", ["willa_goscinne", Vector2(-20.3, 8.0)]]]:
		await _through_door(way[0], way[1], way[2], way[3])


	# Marek staje pod drzwiami, gdy Niemy jest już w murze
	await _scene_in(Vector2(11.8, 6.6), PI / 2.0, LOOP[3])
	var h := haunt()
	var out: Dictionary = Haunt.gates("willa_balowa").filter(func(g: Dictionary) -> bool: return g["to"] == "willa")[0]
	main.villa._comes = 0.0
	h.return_home(main.world.player.position)
	h.position = out["here"]
	h.trail("willa")
	h._pause = 0.0
	await until(func() -> bool: return h._passing == 1, 8.0)
	main.world.player.position = out["there"]
	await wait(5.0)
	check(h._passing == 1 and main.world.door_open() == 0.0, "nie otwiera drzwi komuś, kto stoi tuż za nimi")
	main.world.player.position = at(Vector2(9.0, 6.6))
	check(await until(func() -> bool: return h._passing == 0 and h.where() == "willa", 12.0), "a gdy Marek się odsunie, wychodzi")


func _through_door(room: String, marek: Vector2, from: String, far: Array) -> void:
	await _scene_in(marek, PI / 2.0, LOOP[3], room)
	var h := haunt()
	var out: Dictionary = Haunt.gates(from).filter(func(g: Dictionary) -> bool: return g["to"] == room)[0]
	main.world.open_door(room, out["there"])
	var door: Dictionary = main.world._door["is"]
	main.world.shut_door(0.01)
	await wait(0.2)
	for chase in [false, true]:
		h.return_home(main.world.player.position)
		main.villa._comes = 0.0  # po poprzednim pościgu Villa chciałaby przysłać go jeszcze raz
		if chase:  # z pokoju, który nie leży za tą ścianą
			h.position = at(far[1], far[0])
			h.hunting = true
			h.arrive(out["there"])
		else:
			h.position = out["here"]
			h.trail(room)
			h._pause = 0.0
		var through := 1.0
		var seen := false
		var t := _t
		var n := 0
		while _t - t < 16.0 and not (seen and h._passing == 0 and h._rush.is_empty() and main.world.door_open() == 0.0):
			await get_tree().process_frame
			if (h._passing == 2 or chase and h._rush) and absf((h.position - World.vec(door["at"])).dot(World.vec(door["out"]))) < 0.3:
				seen = true
				through = minf(through, main.world.door_open())
			if shots and (h._passing == 2 or chase):
				n += 1
				if n % (6 if chase else 14) == 1:
					await snap()
		check(seen and through > 0.8, "w progu stoi dopiero wtedy, gdy drzwi są otwarte: %.2f, %s, %s" % [through, room, "pościg" if chase else "obchód"])
		check(World.room_name(h.position) == room and h._passing == 0 and main.world.door_open() == 0.0, "a potem się za nim zamykają")
		check(h.hunting == chase, "drzwi nie zmieniają tego, czy jest spokojny")


## Kogo spotkał, za tym idzie: z tyłu, nie za blisko, przez drzwi i do kolejnych pokojów.
func _sledzi() -> void:
	await _in_villa()
	Game.flags[Villa.DOOR_OPEN] = true
	main._repaint()
	var p: Player = main.world.player
	await _scene_in(Vector2(-3.0, 21.7), PI / 2.0, Vector2(-9.0, 21.7))
	var h := haunt()
	h._at = 7
	await wait(1.0)
	check(not h._stalks, "nie wie o kimś, kto na niego nie spojrzał")
	p.yaw = -PI / 2.0
	await wait(0.5)
	check(h._stalks and not h.hunting, "spotkanie: od tej chwili idzie za Markiem")
	p.yaw = PI / 2.0
	press("forward", true)
	var far := 0.0
	var close := 99.0
	for i in 30:
		await wait(0.2)
		if i > 24:
			far = maxf(far, h.position.distance_to(p.position))
		close = minf(close, h.position.distance_to(p.position))
	release()
	await wait(4.0)
	await snap()
	check(h._stalks and not h.hunting and close > 1.9 and h.position.distance_to(p.position) < 4.0, "trzyma się z tyłu (najbliżej %.1f m, na koniec %.1f m)" % [close, h.position.distance_to(p.position)])
	var was := h.position
	p.yaw = atan2(h.position.x - p.position.x, h.position.z - p.position.z)
	await wait(1.5)
	check(h.position.distance_to(was) < 0.1, "pod wzrokiem Marka staje")
	for way: Array in [["willa_balowa", Vector2(28.0, 8.0), 60.0], ["willa_galeria", Vector2(-10.0, 24.6), 150.0], ["willa_zabaw", Vector2(-8.5, 9.0), 120.0]]:
		p.position = at(way[1], way[0])
		p.yaw = 0.0
		check(await until(func() -> bool:
			if h.watched(p) and h.where() == way[0]:
				p.yaw += PI
			return h.where() == way[0] and h._passing == 0 and h.position.distance_to(p.position) < 4.5, way[2]) and not h.hunting, "przychodzi za nim: %s" % way[0])
		await wait(2.0)
		check(h.position.distance_to(p.position) > 1.9, "i nie podchodzi za blisko: %.1f m" % h.position.distance_to(p.position))
	p.position = at(Vector2(0.0, 13.0), Attic.ROOM)
	await wait(Haunt.LOSES + 3.0)
	check(not h._stalks and h.where() not in Villa.AWAY, "gubi go, gdy Marek przesiedzi chwilę tam, dokąd Niemy nie wchodzi")


## Każdy opis mieści się w swoim polu, w ekwipunku i w skrzyni.
func _teksty() -> void:
	await stage("willa")
	var small := 99
	for id: String in Ui.ITEMS:
		var l: Label = main.ui.label(main.ui, Ui.ITEMS[id]["about"], Rect2(16, 206, 290, 25))
		main.ui.fit(l, Vector2(290, 25))
		var size := l.get_theme_font_size("font_size")
		small = mini(small, size)
		check(l.get_line_count() * (l.get_line_height() - 2) <= 25 and size >= 9, "opis się mieści: %s (%d)" % [id, size])
		l.queue_free()
	# zeszyt gospodyni błyska tylko w tej kamerze, w której widać stolik
	for way: Array in [[Vector2(0.0, 2.2), true], [Vector2(0.0, 4.9), false]]:
		main.world.move_player(World.in_room("willa", way[0]), 0.0)
		var shone := false
		await wait(0.1)
		var end := Time.get_ticks_msec() + (1900 if shots == "" else 8000)  # błyska według zegara, a nie czasu gry
		while Time.get_ticks_msec() < end:
			await get_tree().process_frame
			shone = shone or main.world._sparks["servant"].visible
		await snap()
		check(shone == way[1], "błysk zeszytu w ujęciu %s: %s" % [main.world.camera_name, shone])
	Game.items.assign(["father_doll", "axe"])
	await tap("inventory")
	await wait(0.6)
	await snap()
	await tap("inventory")


func _powalony() -> void:
	await _in_villa()
	await _scene_in(Vector2(-3.5, 21.7), PI / 2.0, Vector2(-1.0, 21.7))
	var h := haunt()
	var shots_needed := 0
	while not h.knocked_out() and shots_needed < 40:
		h.shot(1, Vector3.RIGHT)
		shots_needed += 1
		await wait(0.1)
	check(h.knocked_out() and shots_needed >= 16 and shots_needed <= 20, "pada po %d strzałach" % shots_needed)
	await wait(2.5)
	check(h.lying() and not h.dead(), "leży, ale żyje")
	for i in 12:
		h.stab(Vector3.RIGHT, true)
		h.hew(Vector3.RIGHT, h.position)
	check(not h.dead() and h._torn.is_empty(), "na ziemi można go okładać, ale nic mu nie ubywa")
	var t := _t
	check(await until(func() -> bool: return not h.lying(), 40.0), "wstaje")
	check(_t - t > 20.0 and _t - t < 36.0, "po %.0f sekundach" % (_t - t))
	check(await until(func() -> bool: return h.hunting and h.state == Pig.State.CHASE, 6.0), "i rusza na tego, kto stoi obok")
	h.perish()
	await wait(2.0)
	main.world.player.position = at(Vector2(0.0, 2.0))
	check(h.lying() and await until(func() -> bool: return h.state == Pig.State.WAIT, 45.0), "a gdy nikogo nie ma, wraca na obchód")
	check(not Game.flags.get("dead_" + Villa.ID, false), "nigdy nie jest zapisany jako zabity")


func _przez_drzwi() -> void:
	await _in_villa()
	await _scene_in(Vector2(15.8, 6.6), PI / 2.0, Vector2(10.7, 6.6))
	var h := haunt()
	h.hear()
	await _enters("villa_ball", "willa_balowa")
	for e: Enemy in main.world.enemies:
		if e is not Haunt:
			e.position.y = -50.0
	check(World.room_name(h.position) == "willa", "nie wchodzi razem z Markiem")
	await wait(9.0)
	check(World.room_name(h.position) == "willa", "ani wtedy, gdy Marek stoi w progu")
	main.world.player.position = at(Vector2(28.0, 8.0), "willa_balowa")
	check(await until(func() -> bool: return World.room_name(h.position) == "willa_balowa", 12.0) and h.hunting, "przychodzi kilka sekund później i goni dalej")
	main.world._on_fired(main.world.player.muzzle(), main.world.player.facing(), null)
	h.return_home(main.world.player.position)
	main.world._on_fired(main.world.player.muzzle(), main.world.player.facing(), null)
	check(await until(func() -> bool: return World.room_name(h.position) == "willa_balowa", 14.0), "strzał za ścianą też go sprowadza")
	await _enters("ball_door", "willa")
	check(h.position.distance_to(main.world.player.position) > Villa.CLOSE, "po powrocie do holu nie stoi tuż za drzwiami")


## Na obchodzie sam zagląda do innych pokojów, przez każde drzwi i w obie strony.
func _pokoje() -> void:
	await _in_villa()
	await _scene_in(Vector2(0.0, 2.0), 0.0, LOOP[3])
	var h := haunt()
	check(Haunt.gates("willa").size() == 2, "dopóki kuchnia jest zabita deskami, nie ma tam wstępu")
	Game.flags[Villa.DOOR_OPEN] = true
	main._repaint()
	for room: String in ["willa", "willa_balowa", "willa_kuchnia", "willa_powozownia", "willa_galeria", "willa_muzyczny"]:
		for g in Haunt.gates(room):
			check(main.world.fits(g["here"]) and World.room_name(g["here"]) == room, "jest gdzie stanąć przed drzwiami: %s, %s" % [room, g["to"]])
			h.return_home(main.world.player.position)
			h.position = g["here"]
			check(h.trail(g["to"]), "zna drogę")
			h._pause = 0.0
			check(await until(func() -> bool: return World.room_name(h.position) == g["to"] and not h._passing, 30.0 if g.get("stairs", false) else 12.0) and h.collision_mask == 1, "przechodzi: %s, %s" % [room, g["to"]])
	main.world.player.position = at(Vector2(0.0, 13.0), Attic.ROOM)  # obchód widać wtedy, gdy Niemy nie ma za kim iść
	await wait(0.2)
	h.return_home(main.world.player.position)
	var met := {}
	await until(func() -> bool:
		met[h.where()] = true
		h._pause = 0.0
		h._visits = mini(h._visits, 1)
		return met.size() >= 5, 600.0)
	check(met.size() >= 5 and not met.has(Villa.SAFE) and not met.has("") and not h.hunting, "sam odwiedza kolejne pokoje: %s" % [met.keys()])
	# Marek stoi tuż za drzwiami: klamka drgnie, a Niemy odejdzie
	var way: Dictionary = Haunt.gates("willa_balowa").filter(func(g: Dictionary) -> bool: return g["to"] == "willa")[0]
	h.return_home(main.world.player.position)
	main.world.player.position = way["here"]
	await wait(0.2)
	h.position = way["there"]
	h._met = false
	h.trail("willa_balowa")
	h._pause = 0.0
	await wait(3.0)
	check(World.room_name(h.position) == "willa" and h._gate.is_empty(), "nie wchodzi komuś prosto w twarz")
	# idzie za Markiem, kiedy go widział
	h.return_home(main.world.player.position)
	h.position = way["there"]
	h.trail("willa_balowa")
	h._pause = 0.0
	main.world.player.position = at(Vector2(28.0, 8.0), "willa_balowa")
	check(await until(func() -> bool: return World.room_name(h.position) == "willa_balowa" and not h._passing, 12.0) and not h.hunting, "a gdy Marek odejdzie od drzwi, wchodzi za nim i nadal jest spokojny")
	h.trail("willa")
	h._pause = 0.0
	main.world.player.yaw = PI / 2.0
	await until(func() -> bool: return h._passing == 1, 8.0)
	h.hear()
	check(h.hunting and h._passing == 0 and World.room_name(h.position) == "willa_balowa" and main.world.fits(h.position), "spłoszony w progu rusza od razu i nie utyka w ścianie")


## Plan willi leży w pokoju z kominkiem. Dopiero z nim mapa pokazuje willę, a strzałki zmieniają piętra. Kufer służby to ta sama skrzynia, co w domu przy kościele.
func _mapa() -> void:
	await _in_villa()
	await _scene_in(Vector2(0.0, 2.0), PI, Vector2(-11.9, 21.6))
	var sheets := func() -> Array: return main.ui.get_children().filter(func(n: Node) -> bool: return n is TextureRect and not n.is_queued_for_deletion()).map(func(n: TextureRect) -> String: return n.texture.resource_path.get_file())
	await tap("map")
	await wait(0.3)
	check("mapa.png" in sheets.call(), "bez planu mapa pokazuje miasteczko")
	await tap("map")
	await finish(3.0)
	await use("villa_study")
	await finish(8.0)
	main.world.player.position = at(Vector2(0.0, 2.0))
	check(main.world._props.has("villa_plan"), "plan wisi w ramie nad kominkiem")
	if shots:
		main.world.player.position = at(Vector2(13.6, 11.2))
		main.world.player.yaw = PI / 2.0
		await wait(0.5)
		await snap()
	await use("villa_plan")
	check(main.world.camera_name.begins_with("willa_kominek"), "i widać go stamtąd, skąd się go zdejmuje")
	await until(func() -> bool: return "plan_parter.png" in sheets.call(), 8.0)
	for i in 8:
		if "plan_parter.png" in sheets.call():
			break
		await tap("action")
		await wait(0.3)
	check("plan_parter.png" in sheets.call(), "zabrany plan od razu się otwiera")
	await wait(0.3)
	if shots:
		await snap()
	await tap("action")
	await finish(8.0)
	check(Game.flags.get("villa_plan", false), "i zostaje na stałe")
	check(not main.world._props.has("villa_plan"), "rama jest pusta")
	_said.clear()
	await use("villa_hearth")
	await finish()
	check(_said.has(Story.LOOK["villa_hearth"][0]), "a przy kominku można już obejrzeć ogień")
	await tap("map")
	await wait(0.3)
	check("plan_parter.png" in sheets.call(), "w willi mapa otwiera się na parterze")
	for room: String in Villa.HOUSE:
		var misses := 0
		for c: Array in World.data()["rooms"][room]["doors"].map(func(d: Dictionary) -> Array: return d["at"]):
			misses += int(World.room_name(World.vec(c)) == room and main.villa.on_plan(World.vec(c)).is_empty())
		for x in 60:
			for y in 60:
				var p := at(Vector2(-25.0 + x * 1.2, -4.0 + y * 0.7), room)
				if World.room_name(p) == room and main.world.fits(p):
					misses += int(main.villa.on_plan(p).is_empty())
		check(misses == 0, "plan zna każde miejsce w pokoju " + room)
	await tap("back")
	await wait(0.2)
	check("plan_piwnica.png" in sheets.call(), "strzałka w dół pokazuje piwnicę")
	await tap("back")
	for f: String in ["parter", "pietro", "strych"]:
		await tap("forward")
		await wait(0.2)
		check("plan_%s.png" % f in sheets.call(), "strzałka w górę: " + f)
		if shots:
			await snap()
	await tap("map")
	await finish(3.0)
	for room: String in Villa.HOUSE:
		var start: Array = World.data()["rooms"][room]["start"]
		check(not main.villa.on_plan(Vector3(start[0], 0, start[1])).is_empty(), "plan zna pokój: " + room)
	Game.flags["open_villa_maids"] = true
	main.world.player.position = at(Vector2(-12.6, 18.5))
	await _enters("villa_maids", "willa_sluzba")
	check(main.villa.on_plan(main.world.player.position)["room"]["in"] == "willa_sluzba", "strzałka na planie stoi w dobrym pokoju")
	Game.box["pen"] = 2
	await use("maids_trunk")
	for i in 8:
		if "skrzynia.png" in sheets.call():
			break
		await tap("action")
		await wait(0.3)
	check("skrzynia.png" in sheets.call(), "kufer w pokoju służby otwiera skrzynię")
	if shots:
		await snap()
	await tap("cancel")
	await finish(5.0)
	main._busy = true
	main._map.call_deferred()
	main._busy = false
	await wait(0.4)
	if shots:
		await snap()
	await tap("map")


func _azyl() -> void:
	await _in_villa()
	await _scene_in(Vector2(-12.6, 18.5), -PI / 2.0, Vector2(-11.8, 16.2))
	var h := haunt()
	h.hear()
	await _enters("villa_maids", "willa_sluzba")
	check(not h.hunting, "za drzwiami pokoju służby odpuszcza")
	main.world._on_fired(main.world.player.muzzle(), main.world.player.facing(), null)
	main.world.player.position = at(Vector2(-22.0, 16.9), "willa_sluzba")
	await wait(14.0)
	check(World.room_name(h.position) == "willa" and not h.hunting, "nie wchodzi tam nawet po strzale")
	check(not main.villa._quiet(), "i nie ma tam anomalii")


func _losowanie() -> void:
	await _in_villa()
	var sets := {}
	for i in 80:
		for n: String in Villa.OMENS:
			Game.flags.erase("omen_" + n)
		main.villa._draw()
		var drawn := Villa.OMENS.keys().filter(func(n: String) -> bool: return Game.flags.get("omen_" + n, "") == "drawn")
		var ground := drawn.filter(func(n: String) -> bool: return Villa.OMENS[n] == "parter").size()
		var upper := drawn.filter(func(n: String) -> bool: return Villa.OMENS[n] == "pietro").size()
		var top := drawn.filter(func(n: String) -> bool: return Villa.OMENS[n] == "strych").size()
		if drawn.size() != 10 or ground < 4 or upper < 3 or top < 1:
			check(false, "zły zestaw: %s" % [drawn])
		drawn.sort()
		sets[str(drawn)] = true
	check(sets.size() > 30, "nowe gry losują różne zestawy: %d z 40" % sets.size())
	check(Villa.OMENS.size() == 20, "w puli jest dwadzieścia")


## Każda anomalia pokazuje się tam, gdzie powinna, i nie powtarza się.
func _anomalie() -> void:
	await _in_villa()
	var v: Villa = main.villa
	var chosen := Array(OS.get_environment("ANOMALIE").split(",", false))  # przy zdjęciach wystarczą niektóre
	for where: Array in [["cien", Vector2(15.2, 6.5), "willa"], ["cien", Vector2(-5.0, 21.6), "willa"], ["dziewczynka", Vector2(0.4, 4.0), "willa"], ["hustawka", Vector2(-1.5, 24.8), "willa_galeria"], ["twarz", Vector2(4.4, 24.7), "willa_galeria"],
			["pianino", Vector2(-14.5, 8.9), "willa"], ["telefon", Vector2(3.4, 9.5), "willa"]]:
		if chosen and where[0] not in chosen:
			continue
		await _scene_in(where[1], 0.0, Vector2(-3.0, 21.7) if where[1].y < 21.0 else Vector2(0.0, 4.9), where[2])
		for n: String in Villa.OMENS:
			Game.flags["omen_" + n] = "drawn" if n == where[0] else "done"
		await wait(0.2)
		check(v._fits(where[0]), "%s: to miejsce się nadaje, kamera %s" % [where[0], main.world.camera_name])
		v._next = 0.0
		check(await until(func() -> bool: return v._next > 5.0, 2.0), "%s: zdarza się" % where[0])
		check(v._next >= 90.0 and v._next <= 300.0, "następna najwcześniej za półtorej minuty")
		if where[0] == "telefon":
			await wait(1.0)
			check(v._rings > 0, "telefon dzwoni")
			await use("villa_phone")
			await finish()
			check(_said.has(Story.LINES["phone_answer"][0]), "można odebrać")
		if shots != "":
			for i in 18 if where[0] == "hustawka" else 8:
				await snap()
				await wait(0.35)
		await until(func() -> bool: return v._sway == 0.0 and not main.world.actors().any(func(a: Actor) -> bool: return a.get_meta("figure", "") == "girl"), 20.0)
		check(Game.flags["omen_" + where[0]] == "done" and main.world.figure("girl") == null, "%s: raz i bez śladu" % where[0])
	await _scene_in(Vector2(0.4, 4.0), 0.0, Vector2(0.4, 9.0))
	haunt().hunting = true
	check(not v._quiet(), "w pościgu nic się nie dzieje")


## To, co zmienia się, gdy Marek nie patrzy.
func _obrazy() -> void:
	await _in_villa()
	var v: Villa = main.villa
	for what: Array in [["portret", Vector2(7.0, 12.5), Vector2(10.7, 6.6), "willa", "willa_kominek_2"], ["krzesla", Vector2(-4.0, 21.7), Vector2(-9.5, 12.9), "willa", "willa_jadalnia"], ["goscie", Vector2(31.0, 8.0), Vector2(15.8, 6.6), "willa_balowa", "wbal_srodek"]]:
		for n: String in Villa.OMENS:
			Game.flags["omen_" + n] = "drawn" if n == what[0] else "done"
		await _scene_in(what[1], 0.0, Vector2(-14.4, 10.2), what[3])
		check(main.world.camera_name == what[4] and not main.world.changed.has(what[4]), "%s: najpierw wszystko jest zwyczajne" % what[0])
		await _scene_in(what[2], 0.0, Vector2(-14.4, 10.2) if what[0] != "krzesla" else Vector2(0.0, 4.9))
		v._next = 0.0
		check(await until(func() -> bool: return v._altered == what[0], 2.0), "%s: zmienia się, gdy Marka tam nie ma" % what[0])
		await _scene_in(what[1], 0.0, Vector2(-14.4, 10.2), what[3])
		check(str(main.world.changed.get(what[4], "")).ends_with("_po"), "%s: po powrocie jest inaczej" % what[0])
		await _scene_in(what[2], 0.0, Vector2(-14.4, 10.2) if what[0] != "krzesla" else Vector2(0.0, 4.9))
		check(not main.world.changed.has(what[4]) and Game.flags["omen_" + what[0]] == "done", "%s: a potem jak dawniej" % what[0])
	for n: String in Villa.OMENS:
		Game.flags["omen_" + n] = "drawn" if n == "wozek" else "done"
	await _scene_in(Vector2(3.0, 11.8), 0.0, Vector2(-3.0, 21.7))
	await _scene_in(Vector2(10.7, 6.6), 0.0, Vector2(-3.0, 21.7))
	v._next = 0.0
	check(await until(func() -> bool: return Game.flags["omen_wozek"] == "done", 2.0), "wózek zmienia miejsce")
	await _scene_in(Vector2(3.9, 7.6), PI, Vector2(-3.0, 21.7))
	check(v._rock > 0.0 and v._pram.position.distance_to(at(Villa.PRAM[1])) < 0.1, "i jeszcze się kołysze")
	await use("villa_pram")
	await finish()
	check(_said.has(Story.LOOK["villa_pram"][0]), "da się go obejrzeć w nowym miejscu")


func _kamery() -> void:
	await _in_villa()
	for walk: Array in [
			["willa", [Vector2(0, 4.5), Vector2(-3.6, 8.0), Vector2(-3.6, 13.0), Vector2(-3.6, 6.0), Vector2(3.6, 6.0), Vector2(3.6, 12.0), Vector2(3.6, 6.0), Vector2(15.8, 6.6), Vector2(10.7, 9.0), Vector2(8.0, 13.4), Vector2(6.6, 15.5), Vector2(6.0, 21.6), Vector2(-12.0, 21.6), Vector2(-9.5, 15.6), Vector2(-9.5, 13.0), Vector2(-12.6, 13.0), Vector2(-14.4, 10.2), Vector2(-12.0, 10.4), Vector2(-7.2, 10.4), Vector2(-12.8, 6.5), Vector2(-8.0, 2.4)]],
			["willa_muzyczny", [Vector2(-17.0, 10.5), Vector2(-22.4, 11.5), Vector2(-21.0, 13.2)]],
			["willa_balowa", [Vector2(20.0, 13.5), Vector2(28.0, 7.0), Vector2(36.0, 12.0), Vector2(42.0, 15.5), Vector2(30.0, 15.5)]],
			["willa_powozownia", [Vector2(29.0, 24.5), Vector2(19.0, 21.0), Vector2(32.6, 18.4), Vector2(39.6, 18.8), Vector2(41.0, 23.5)]],
			["willa_kuchnia", [Vector2(10.0, 23.8), Vector2(14.3, 22.5), Vector2(14.0, 17.0), Vector2(9.5, 17.0)]],
			["willa_sluzba", [Vector2(-17.0, 19.0), Vector2(-16.5, 16.4), Vector2(-21.3, 16.0), Vector2(-17.5, 22.5)]],
			["willa_galeria", [Vector2(-21.5, 24.6), Vector2(-22.3, 20.8), Vector2(-21.5, 24.6), Vector2(-7.5, 24.8), Vector2(-7.5, 27.5), Vector2(-3.8, 31.5), Vector2(-11.9, 29.5), Vector2(-7.5, 27.5), Vector2(-7.5, 24.8), Vector2(6.8, 24.6)]],
			["willa_strych", [Vector2(-10.6, 13.0), Vector2(-7.0, 8.4), Vector2(-1.0, 9.4), Vector2(3.0, 11.6), Vector2(1.6, 18.6), Vector2(3.0, 12.2), Vector2(7.0, 12.2), Vector2(7.2, 8.0), Vector2(13.4, 9.4), Vector2(13.0, 13.0), Vector2(11.9, 18.8), Vector2(7.0, 15.0), Vector2(7.0, 12.2), Vector2(-4.0, 15.2), Vector2(-12.0, 12.2), Vector2(-17.0, 12.0), Vector2(-17.0, 19.0), Vector2(-20.2, 19.4), Vector2(-23.0, 12.0), Vector2(-20.2, 5.2), Vector2(-17.0, 5.0)]],
			["willa_wschod", [Vector2(1.0, 16.3), Vector2(8.6, 16.2), Vector2(15.4, 16.3), Vector2(-2.5, 16.2), Vector2(-2.5, 13.4), Vector2(-4.0, 10.2), Vector2(0.0, 12.4), Vector2(3.8, 11.4)]],
			["willa_corki", [Vector2(3.0, 20.0), Vector2(0.0, 19.0), Vector2(0.6, 22.6), Vector2(3.6, 24.6), Vector2(5.6, 20.6)]],
			["willa_rodzice", [Vector2(12.0, 20.4), Vector2(9.2, 22.0), Vector2(9.2, 24.8), Vector2(13.9, 22.4), Vector2(14.6, 24.4), Vector2(12.6, 19.6)]],
			["willa_garderoba", [Vector2(10.8, 12.6), Vector2(7.0, 10.0), Vector2(11.3, 7.2), Vector2(15.0, 8.8), Vector2(12.6, 5.6), Vector2(11.3, 1.4), Vector2(15.6, 1.8), Vector2(8.6, 2.6), Vector2(7.4, 4.3)]],
			["willa_podziemie", [Vector2(-3.0, 10.2), Vector2(-12.0, 10.2), Vector2(-3.0, 10.2), Vector2(6.0, 10.2), Vector2(14.0, 10.2)]],
			["willa_winiarnia", [Vector2(-9.0, 13.5), Vector2(-5.5, 16.5), Vector2(-9.0, 19.0), Vector2(-13.5, 18.8), Vector2(-13.5, 14.0)]],
			["willa_kotlownia", [Vector2(9.4, 13.5), Vector2(14.5, 13.5), Vector2(9.6, 16.4), Vector2(4.0, 13.5), Vector2(12.0, 17.0)]],
			["willa_pralnia", [Vector2(-10.4, 6.8), Vector2(-13.2, 5.5), Vector2(-13.0, 2.6), Vector2(-10.4, 1.6), Vector2(-7.4, 2.6), Vector2(-7.4, 6.0)]],
			["willa_spizarnia", [Vector2(0.0, 7.0), Vector2(3.6, 5.5), Vector2(0.0, 2.6), Vector2(-3.4, 3.0)]],
			["willa_izba", [Vector2(10.7, 7.0), Vector2(14.0, 6.0), Vector2(14.0, 1.6), Vector2(10.7, 2.0), Vector2(8.6, 2.4)]]]:
		var start: Array = World.data()["rooms"][walk[0]]["start"]
		main.world.move_player(Vector2(start[0], start[1]), 0.0)
		await wait(0.3)
		await _walks_in_frame(walk[0], walk[1])


func _zapis() -> void:
	await _in_villa()
	await _scene_in(Vector2(-15.8, 19.4), PI / 2.0, Vector2(0.0, 4.9), "willa_sluzba")
	Game.give("pen")
	var before := Game.flags.duplicate()
	await use("maids_table")
	check(await until(func() -> bool: return main.world.camera_name == "wslu_zeszyt", 30.0) and await finish(20.0), "zeszyt na stole zapisuje grę")
	var d := Game.read_save(1)
	check(d.get("place", "") == "Pokój służby" and d.get("camera", "") == "wslu_zeszyt", "zapis pamięta miejsce: %s" % [d.get("place", "")])
	check(d.get("state", {}).get("flags", {}).get("omen_cien", "") == before.get("omen_cien", ""), "i wylosowane anomalie")


func _schody() -> void:
	await _in_villa()
	await _scene_in(Vector2(-21.8, 24.6), -PI / 2.0, Vector2(0.0, 4.9), "willa_galeria")
	check(await _enters("villa_up", "willa_pietro") and main.world.camera_name == "wpie_schody", "schody dla służby prowadzą na piętro, kamera %s" % main.world.camera_name)
	check(main.world.fits(main.world.player.position), "jest gdzie stanąć")
	check(await _enters("up_down", "willa_galeria") and main.world.fits(main.world.player.position), "i z powrotem")
	await _enters("villa_up", "willa_pietro")
	for pair: Array in [["up_grandparents", "willa_dziadkowie", "old_door"], ["up_sewing", "willa_szwalnia", "sew_door"], ["up_guests", "willa_goscinne", "guests_door"], ["up_playroom", "willa_zabaw", "play_door"]]:
		for e: Enemy in main.world.enemies:
			if e is not Haunt:
				e.position.y = -50.0
		check(await _enters(pair[0], pair[1]) and main.world.fits(main.world.player.position), "wejście: %s" % pair[1])
		check(await _enters(pair[2], "willa_pietro") and main.world.fits(main.world.player.position), "wyjście: %s" % pair[1])


## Wszystko, co da się znaleźć na piętrze i w gabinecie, aż po klapę na strych.
func _pietro() -> void:
	await _in_villa()
	for e: Enemy in main.world.enemies:
		if e is not Haunt:
			check(main.world.fits(e.position) or World.room_name(e.position) not in Upper.ROOMS, "%s ma gdzie stać" % e.id)
			e.position.y = -50.0
	check(main.world.enemies.filter(func(e: Enemy) -> bool: return World.room_name(e.position) in Upper.ROOMS).size() == 2, "na piętrze są dwa zombie")
	for room: String in Upper.ROOMS:
		for s: Dictionary in Story.ROOMS[room]["spots"]:
			var near := false
			for k in 200:
				var p: Vector3 = at(s["at"], room) + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * s["r"] * 0.8
				near = near or p.distance_to(at(s["at"], room)) < s["r"] * 0.9 and main.world.fits(p) and World.room_name(p) == room
			check(near, "da się podejść: %s" % s["id"])
	await _scene_in(Vector2(-14.2, 3.4), -PI / 2.0, Vector2(0.0, 4.9))
	await use("villa_study")
	await finish()
	check(Game.flags.get("tried_villa_study", false) and World.room_name(main.world.player.position) == "willa", "gabinet jest zamknięty")
	await _scene_in(Vector2(-9.1, 16.9), 0.0, Vector2(0.0, 4.9), "willa_pietro")
	await use("up_hatch")
	await finish()
	check(_said.has(Story.LINES["hatch_high"][0]) and main._leave == "" and not main.world.camera_locked, "do klapy nie sięga")
	await use("up_bath")
	await finish()
	await use("up_meat")
	await finish()
	check(Game.flags.get("tried_up_bath", false) and Game.flags.get("tried_up_meat", false), "łazienka i mięso zagradzają drogę")
	Game.pockets = 12
	for take: Array in [["sew_machine", "willa_szwalnia", "study_key"], ["hatch_pole", "willa_szwalnia", "hatch_pole"], ["old_dresser", "willa_dziadkowie", "shells"], ["guest_night", "willa_goscinne", "bandage"], ["play_shelf", "willa_zabaw", "ammo"]]:
		var s: Dictionary = spot(take[0])
		main.world.player.position = main.world.open_spot(Vector3(s["at"].x, 0, s["at"].y))
		await wait(0.2)
		await use(take[0])
		check(await finish() and Game.flags.get(take[0], false) and Game.has(take[2]), "%s: jest %s" % [take[0], take[2]])
	check(not main.world._props.has("hatch_pole"), "drążka nie ma już w kącie")
	await _scene_in(Vector2(-14.2, 3.4), -PI / 2.0, Vector2(0.0, 4.9))
	check(await _enters("villa_study", "willa_gabinet") and not Game.has("study_key"), "klucz ze szwalni otwiera gabinet")
	for take: Array in [["gab_drawing", ""], ["gab_desk", "father_doll"], ["gab_drawer", "bell_heart"]]:
		var s: Dictionary = spot(take[0])
		main.world.player.position = main.world.open_spot(Vector3(s["at"].x, 0, s["at"].y))
		if Game.full():  # resztę rzeczy gracz zostawia w skrzyni w pokoju służby
			Game.items.erase("bandage")
		print("   w kieszeniach: ", Game.items)
		await use(take[0])
		await until(func() -> bool: return ui_modal(), 4.0, false)
		await snap()
		check(await finish() and Game.flags.get(take[0], false) and (take[1] == "" or Game.has(take[1])), "gabinet: %s" % take[0])
	check("girl_house" in Game.docs and "father_letter" in Game.docs, "rysunek i list są w teczce")
	await _scene_in(Vector2(-9.1, 16.9), 0.0, Vector2(0.0, 4.9), "willa_pietro")
	await use("up_hatch")
	check(await until(func() -> bool: return World.room_name(main.world.player.position) == Attic.ROOM, 30.0) and await finish(), "drążek otwiera klapę, a z niej schodzi drabina")
	check(not Game.has("hatch_pole") and main.world._props.has("ladder"), "drążek zostaje na dole")


func _in_attic() -> void:
	await stage("strych")
	Game.god = true
	await wait(0.3)


## Marek idzie prosto w to miejsce, a potem staje.
func _strolls(to: Vector2, room := Attic.ROOM) -> void:
	var goal := at(to, room)
	for i in 400:
		var way: Vector3 = goal - main.world.player.position
		if Vector2(way.x, way.z).length() < 0.15:
			break
		main.world.player.yaw = atan2(way.x, way.z)
		Input.action_press("forward")
		await get_tree().process_frame
	Input.action_release("forward")


## Strych: wejście i zejście po drabinie, rzeczy i zombie w suszarni.
func _strych() -> void:
	await _in_attic()
	check(haunt() == null or World.room_name(haunt().position) != Attic.ROOM, "Niemego tu nie ma")
	var here: Array = main.world.enemies.filter(func(e: Enemy) -> bool: return World.room_name(e.position) == Attic.ROOM)
	check(here.size() == 2 and here.all(func(e: Enemy) -> bool: return main.world.fits(e.position)) and here.filter(func(e: Enemy) -> bool: return e is Spider).size() == 1, "w suszarni stoi jeden zombie, a nad posłaniem córki siedzi pająk")
	var spider: Spider = here.filter(func(e: Enemy) -> bool: return e is Spider)[0]
	check(spider.state == Spider.State.WAIT and spider._spot.y > 1.1, "pająk czeka na ścianie, %.1f m nad podłogą" % spider._spot.y)
	main.world.player.position = at(Vector2(12.9, 12.2), Attic.ROOM)
	main.world.player.yaw = PI * 0.8
	await wait(0.4)
	check(spider.state == Spider.State.WAIT, "przy domku dla lalek jeszcze go nie rusza")
	await snap()
	Game.god = true
	main.world.player.position = at(Vector2(14.0, 15.4), Attic.ROOM)
	check(await until(func() -> bool: return spider.state != Spider.State.WAIT, 4.0), "z bliska się budzi")
	for i in 4:
		await wait(0.9)
		await snap()
	Game.god = false
	for e: Enemy in here:
		main.world.enemies.erase(e)
		e.queue_free()
	await until(in_hand, 8.0)
	for s: Dictionary in Story.ROOMS[Attic.ROOM]["spots"]:
		var near := false
		for k in 200:
			var p: Vector3 = at(s["at"], Attic.ROOM) + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * s["r"] * 0.8
			near = near or p.distance_to(at(s["at"], Attic.ROOM)) < s["r"] * 0.9 and main.world.fits(p)
		check(near, "da się podejść: %s" % s["id"])
	Game.pockets = 12
	for take: Array in [["att_box", "case_key"], ["att_trunk", "shells"], ["att_linen", "bandage"]]:
		var s: Dictionary = spot(take[0])
		main.world.player.position = main.world.open_spot(Vector3(s["at"].x, 0, s["at"].y))
		await wait(0.2)
		await snap()
		await use(take[0])
		check(await finish() and Game.flags.get(take[0], false) and Game.has(take[1]), "%s: jest %s" % take)
	for look: String in ["att_portraits", "att_cradle", "att_bed", "att_mangle", "att_cocoon"]:
		_said.clear()
		await use(look)
		await finish()
		check(_said.has(Story.LOOK[look][0]), look)
	Game.flags["villa_plan"] = true
	check(main.villa.on_plan(main.world.player.position).get("floor", "") == "strych", "plan wie, że Marek jest na strychu")
	await _enters("att_down", "willa_pietro")
	check(main.world.fits(main.world.player.position), "Marek staje obok drabiny")
	await snap()
	await _enters("up_hatch", Attic.ROOM)
	await snap()


## Przenosi ramkę w domku dla lalek: dół i góra to rzędy, a potem w bok.
func _aim_at(row: int, k: int) -> void:
	for i in 2:
		await tap("back")
	for i in 2 - row:
		await tap("forward")
	for i in 8:
		await tap("left") if _dolls_at(row, k) < 0 else await tap("right")
		if _dolls_at(row, k) == 0:
			return


## Ile pól jest od ramki do celu. Ramkę widać na ekranie, więc liczy się z jej położenia.
func _dolls_at(row: int, k: int) -> int:
	var marker: Control = null
	for c in main.ui.find_children("*", "Control", true, false):
		if c.has_meta("dolls_marker"):
			marker = c
	var a: Attic = main.villa._attic
	var now: int = marker.get_meta("dolls_marker")[1]
	assert(marker.get_meta("dolls_marker")[0] == row, "zły rząd")
	return signi(k - now) if a else 0


func _carry_doll(who: String, cell: int) -> void:
	await _aim_at(2, Attic.WHO.find(who))
	await tap("action")
	await _aim_at(0 if cell < Attic.UP else 1, cell if cell < Attic.UP else cell - Attic.UP)
	await tap("action")


func _ready_dolls() -> bool:
	return main.ui.puzzle


func _domek() -> void:
	await stage("domek")
	Game.god = true
	main.world.clear_enemies()  # przy pająku z tej samej izby domku się nie rusza
	Game.take("father_doll")
	await use("att_house")
	check(await until(_ready_dolls, 20.0), "domek dla lalek z bliska")
	await wait(0.4)
	await snap()
	check(not main.villa._attic._dolls["ojciec"].visible, "brakuje lalki ojca")
	await tap("cancel")
	check(await finish() and not Game.flags.get("dolls_fell", false), "można odejść i nic się nie dzieje")
	Game.give("father_doll")
	await use("att_house")
	await until(_ready_dolls, 20.0)
	check(not Game.has("father_doll") and main.villa._attic._dolls["ojciec"].visible, "Marek stawia lalkę z gabinetu obok innych")
	# tak, jak na rysunku, bez odwracania stron
	for put: Array in [["ojciec", 0], ["matka", 3], ["corka", 2], ["dziadek", 4], ["babcia", 4], ["gospodyni", 5]]:
		await _carry_doll(put[0], put[1])
		check(Game.flags["dolls"][put[0]] == put[1], "%s stoi tam, gdzie ją postawiono" % put[0])
	await wait(0.5)
	await snap()
	check(main.ui.puzzle and not Game.flags.get("dolls_done", false), "przepisany rysunek to zła odpowiedź")
	await tap("cancel")
	await until(func() -> bool: return Game.flags.get("dolls_fell", false), 10.0)
	check(await finish() and _said.has(Story.LINES["dolls_fall"][0]), "gdy Marek się odwraca, lalki się przewracają")
	await snap()
	await use("att_house")
	await until(_ready_dolls, 20.0)
	check(Attic.WHO.all(func(w: String) -> bool: return main.villa._attic._where(w) == Attic.WAITS), "wszystkie czekają znowu na ławeczce")
	var n := 0
	for who: String in Attic.ANSWER:
		await _carry_doll(who, Attic.ANSWER[who])
		n += 1
		if n == 3:
			await wait(0.3)
			await snap()
	check(await until(func() -> bool: return Game.flags.get("dolls_done", false), 3.0), "właściwy układ od razu działa")
	for i in 14 if shots != "" else 0:
		await wait(0.7)
		await snap()
	check(await finish(40.0) and _said.has(Story.LINES["dolls_right"][0]) and main.world.player.visible, "mięso puszcza i wraca sterowanie")
	check(main.world.changed.get("wpie_mieso", "") == "wpie_mieso_suche" and main.world.changed.get("wkat_domek", "") == "wkat_domek_po", "mięso w domku zniknęło, a na korytarzu zeschło")
	await use("att_house")
	await finish()
	check(_said.has(Story.LOOK["att_house_empty"][0]), "domku nie da się już ruszyć")
	await _scene_in(Vector2(-8.0, 16.9), PI / 2.0, Vector2.INF, "willa_pietro")
	await snap()
	await use("up_meat")
	check(await until(func() -> bool: return World.room_name(main.world.player.position) == Far.HALL and not main._busy, 20.0), "przez szczelinę przechodzi się na drugą stronę")


## Pokoje za ścianą mięsa, aż po klucz do piwnicy.
func _za_miesem() -> void:
	await stage("mieso")
	Game.god = true
	main.world.clear_enemies()
	main.villa._gone = true
	for room: String in Far.ROOMS:
		for s: Dictionary in Story.ROOMS[room]["spots"]:
			var near := false
			for k in 200:
				var p: Vector3 = at(s["at"], room) + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * s["r"] * 0.8
				near = near or p.distance_to(at(s["at"], room)) < s["r"] * 0.9 and main.world.fits(p) and World.room_name(p) == room
			check(near, "da się podejść: %s" % s["id"])
	await _enters("up_meat", Far.HALL)
	check(main.world.fits(main.world.player.position), "za szczeliną jest gdzie stanąć")
	await snap()
	for pair: Array in [["wsc_daughter", "willa_corki", "cor_door"], ["wsc_parents", "willa_rodzice", "par_door"], ["wsc_wardrobe", Far.WARDROBE, "war_door"]]:
		check(await _enters(pair[0], pair[1]) and main.world.fits(main.world.player.position), "wejście: %s" % pair[1])
		await snap()
		check(await _enters(pair[2], Far.HALL) and main.world.fits(main.world.player.position), "wyjście: %s" % pair[1])
	_said.clear()
	await use("wsc_stairs")
	await finish()
	check(_said.has(Story.LOOK["wsc_stairs"][0]) and main._leave == "", "barykada jeszcze stoi")
	check(await _enters("wsc_meat", "willa_pietro") and main.world.fits(main.world.player.position), "szczeliną da się wrócić")
	await _enters("up_meat", Far.HALL)
	await _enters("wsc_daughter", "willa_corki")
	await use("cor_diary")
	await finish(40.0)
	check("illness" in Game.docs, "dziennik choroby trafia do teczki")
	await _enters("cor_door", Far.HALL)
	await _enters("wsc_wardrobe", Far.WARDROBE)
	Game.items.erase("medicine")
	await use("war_drawer")
	await finish()
	check(Game.has("medicine"), "w komodzie jest duża apteczka")
	await _enters("war_door", Far.HALL)
	await _enters("wsc_parents", "willa_rodzice")
	await use("par_night")
	await finish()
	check(Game.has("cellar_key") and not Game.flags.get("barricade_fell", false), "klucz do piwnicy leży w sypialni")


## Barykada puszcza, a wielkie schody łączą oba piętra.
func _barykada() -> void:
	await stage("sypialnia")
	Game.god = true
	main.world.clear_enemies()
	main.villa._gone = true
	Game.give("cellar_key")
	Game.flags["par_night"] = true
	await _enters("par_door", Far.HALL)
	check(await until(func() -> bool: return main.world.camera_name == "wsch_schody", 8.0), "po wyjściu z sypialni widać schody")
	for i in 9:
		await wait(0.6)
		await snap()
	check(await finish(30.0) and Game.flags.get("barricade_fell", false) and _said.has(Story.LINES["barricade_falls"][0]), "barykada się wali")
	check(main.world.player.visible and main.world.player.state == Player.State.FREE, "wraca sterowanie")
	check(main.world.changed.get("willa_hol", "") == "willa_hol_zej" and main.world.changed.get("wsch_podest", "") == "wsch_podest_zej", "zmieniły się widoki schodów")
	check(await _enters("wsc_stairs", "willa") and main.world.fits(main.world.player.position), "schodzi się do holu")
	await snap()
	check(await _enters("villa_stairs", Far.HALL) and main.world.fits(main.world.player.position), "i wchodzi z powrotem")
	await snap()
	await _enters("wsc_stairs", "willa")
	Game.take("cellar_key")
	_said.clear()
	await use("villa_cellar")
	await finish()
	check(_said.has(Story.LOOK["villa_cellar"][0]) and not Game.flags.get("open_villa_cellar", false), "bez klucza piwnica jest zamknięta")
	Game.give("cellar_key")
	await use("villa_cellar")
	check(await until(func() -> bool: return World.room_name(main.world.player.position) == Cellar.HALL, 30.0) and Game.flags.get("open_villa_cellar", false) and not Game.has("cellar_key"), "a kluczem się otwiera i schodzi na dół")


## Odbicie w lustrze i dwie anomalie za mięsem.
func _lustro() -> void:
	await stage("garderoba")
	Game.god = true
	main.world.clear_enemies()
	var v: Villa = main.villa
	v._gone = true
	var f: Far = v._far
	var p: Player = main.world.player
	for n: String in Villa.OMENS:
		Game.flags["omen_" + n] = "drawn" if n == "lustro" else "done"
	v._next = 99.0
	main.world.move_player(World.in_room(Far.WARDROBE, Vector2(11.3, 2.3)), 0.0)
	await wait(0.5)
	await snap()
	var flat := func(a: Actor) -> Vector2: return Vector2(a.position.x, a.position.z) - World.in_room(Far.WARDROBE, Vector2.ZERO)
	check(f._mirror != null and absf(flat.call(f._mirror).y + flat.call(p).y) < 0.05 and absf(flat.call(f._mirror).x - flat.call(p).x) < 0.05, "odbicie stoi naprzeciwko Marka")
	check(f._mirror.facing().distance_to(p.facing() * Vector3(1, 1, -1)) < 0.05, "i patrzy w jego stronę")
	check(not main.world.fits(at(Vector2(11.3, 0.0), Far.WARDROBE)), "przez lustro nie da się przejść")
	v._next = 0.0
	check(await until(func() -> bool: return f._girl != null, 3.0), "w lustrze ktoś stoi")
	p.yaw = 1.2
	await wait(0.2)
	check(absf(angle_difference(f._mirror.yaw, PI - p.yaw)) > 0.5, "odbicie się spóźnia")
	for i in 7:
		await wait(0.5)
		await snap()
	check(absf(angle_difference(f._mirror.yaw, PI - p.yaw)) < 0.05, "ale w końcu też się odwraca")
	check(await until(func() -> bool: return Game.flags["omen_lustro"] == "done", 8.0) and f._mirror.late == 0.0, "i wszystko wraca do normy")
	await _enters("war_door", Far.HALL)
	check(f._mirror == null, "poza garderobą odbicia nie ma")
	Game.flags["omen_pas"] = "drawn"
	main.world.move_player(World.in_room(Far.HALL, Vector2(5.6, 16.2)), PI / 2.0)
	v._next = 0.0
	check(await until(func() -> bool: return f._man != null, 3.0), "w głębi korytarza stoi człowiek z pasem")
	for i in 9:
		await wait(0.4)
		await snap()
	check(not is_instance_valid(f._man) or not f._man.visible, "lampa mruga i już go nie ma")
	check(Game.flags["omen_pas"] == "done", "anomalia się zapisała")


func _gablota() -> void:
	await stage("gablota")
	Game.god = true
	Game.take("case_key")
	Game.items.erase("rifle")
	await use("gab_case")
	await until(func() -> bool: return main.world.camera_name == "wgab_szyba", 5.0)
	await wait(0.5)
	await snap()
	check(await finish() and not Game.has("rifle") and _said.has(Story.LINES["case_locked"][0]), "gablota jest zamknięta")
	Game.give("case_key")
	await use("gab_case")
	check(await finish(30.0) and Game.has("rifle") and Game.loaded["rifle"] == 3 and not Game.has("case_key"), "kluczyk ze strychu otwiera gablotę: jest strzelba myśliwska")
	check(Game.weapon == "rifle" and main.world.changed.get("wgab_szyba", "") == "wgab_szyba_po", "trafia do ręki, a miejsce w gablocie jest puste")
	_said.clear()
	await use("gab_case")
	await finish()
	check(_said.has(Story.LOOK["rifle_empty"][0]) or Game.flags.get("rest_rifle", false), "drugi raz nie ma czego brać")


## Anomalie na strychu: cień za prześcieradłami i kroki.
func _poddasze() -> void:
	await _in_attic()
	var v: Villa = main.villa
	var a: Attic = v._attic
	for e: Enemy in main.world.enemies:
		if e is not Haunt:
			e.position.y = -50.0
	var only := func(name_: String) -> void:
		for n: String in Villa.OMENS:
			Game.flags["omen_" + n] = "drawn" if n == name_ else "done"
	for side: Array in [[-17.0, 13.6, 17.8], [-20.2, 10.5, 6.2]]:
		only.call("przescieradla")
		await _scene_in(Vector2(side[0], side[1]), 0.0, Vector2.INF, Attic.ROOM)
		v._next = 0.0
		await wait(0.8)
		check(a._shade == null, "dopóki Marek stoi, nic się nie dzieje")
		_strolls(Vector2(side[0], side[2]))
		check(await until(func() -> bool: return a._shade != null, 2.0), "za płótnem idzie mały cień")
		for i in 7:
			await wait(0.3)
			await snap()
		check(a._shade != null and absf(a._y - a._hero_at().y) < 0.9, "idzie równo z Markiem")
		await until(func() -> bool: return a._last > 0.0, 5.0)
		var y := a._y
		await wait(0.9)
		await snap()
		check(absf(a._y - y) > 0.15 and absf(a._y - y) < 0.45, "gdy Marek staje, robi jeszcze jeden krok (%.2f m)" % absf(a._y - y))
		check(await until(func() -> bool: return a._shade == null, 4.0) and Game.flags["omen_przescieradla"] == "done", "i znika")
	only.call("kroki")
	await _scene_in(Vector2(-1.0, 14.5), -PI / 2.0, Vector2.INF, Attic.ROOM)
	v._next = 0.0
	check(await until(func() -> bool: return Game.flags["omen_kroki"] == "done", 2.0), "ktoś biegnie przez strych")
	for i in 8:
		await wait(0.3)
		await snap()
	await wait(5.0)
	check(main.world.changed.get("wstr_klapa", "") == "wstr_klapa_po", "portrety leżą")
	await _scene_in(Vector2(-7.0, 18.0), 0.0, Vector2.INF, Attic.ROOM)
	await snap()
	_said.clear()
	await use("att_portraits")
	await finish()
	check(_said.has(Story.LOOK["att_portraits_down"][0]), "i widać, że leżą")


func ui_modal() -> bool:
	return main.ui.modal


## Anomalie na piętrze.
func _zjawy() -> void:
	await _in_villa()
	var v: Villa = main.villa
	var up: Upper = v._upper
	var only := func(name_: String) -> void:
		for n: String in Villa.OMENS:
			Game.flags["omen_" + n] = "drawn" if n == name_ else "done"
	var film := func(frames: int) -> void:
		if shots != "":
			for i in frames:
				await snap()
				await wait(0.3)
	for e: Enemy in main.world.enemies:
		if e is not Haunt:
			e.position.y = -50.0
	only.call("pilka")
	await _scene_in(Vector2(-14.4, 16.4), PI / 2.0, Vector2(0.0, 4.9), "willa_pietro")
	v._next = 0.0
	check(await until(func() -> bool: return up._ball.visible and main.world.changed.get("wpie_srodek", "") == "wpie_srodek_uch", 2.0), "drzwi się uchylają i wytacza się piłka")
	await film.call(16)
	await wait(6.0)
	check(up._ball.position.distance_to(main.world.player.position) < 2.5 and Game.flags.has("ball_at") and Game.flags["omen_pilka"] == "done", "piłka staje przy nogach Marka (%.1f m)" % up._ball.position.distance_to(main.world.player.position))
	await _enters("up_playroom", "willa_zabaw")
	check(not main.world.changed.has("wpie_srodek") and up._ball.visible, "potem drzwi są zamknięte, a piłka zostaje")
	only.call("mis")
	v._next = 0.0
	check(await until(func() -> bool: return up._bear.visible, 2.0) and Game.flags["omen_mis"] == "drawn", "miś czeka na korytarzu")
	await _enters("play_door", "willa_pietro")
	main.world.player.position = at(Vector2(-14.0, 16.4), "willa_pietro")
	main.world.player.yaw = -PI / 2.0
	await wait(2.0)
	check(not up._arm.visible, "z daleka nic się nie dzieje")
	main.world.player.position = at(Vector2(-17.9, 16.03), "willa_pietro")
	await wait(1.5)
	check(not up._arm.visible, "dopóki Marek zasłania misia, też nie")
	main.world.player.position = at(Vector2(-18.9, 15.6), "willa_pietro")
	check(await until(func() -> bool: return up._arm.visible, 2.0), "gdy Marek podejdzie, zza rogu wychyla się ręka, kamera %s" % main.world.camera_name)
	await film.call(9)
	check(await until(func() -> bool: return not up._arm.visible and not up._bear.visible, 4.0) and Game.flags["omen_mis"] == "done", "i zabiera misia")
	only.call("manekin")
	await _scene_in(Vector2(-10.7, 23.0), 0.0, Vector2(0.0, 4.9), "willa_szwalnia")
	check(main.world.camera_name == "wszw_rzad", "najpierw Marek widzi manekiny w szwalni, %s" % main.world.camera_name)
	await _scene_in(Vector2(-10.4, 13.0), PI, Vector2(0.0, 4.9), "willa_zabaw")
	v._next = 0.0
	check(await until(func() -> bool: return v._altered == "manekin", 2.0), "manekin zmienia miejsce")
	await _enters("play_door", "willa_pietro")
	check(main.world.changed.get("wpie_mieso", "") == "wpie_mieso_po" and main.world.fits(main.world.player.position) and up._dummy.collision_layer != 0, "stoi na korytarzu")
	await film.call(2)
	main.world.player.position = at(Vector2(-20.0, 16.4), "willa_pietro")
	await wait(0.4)
	check(not main.world.changed.has("wpie_mieso") and up._dummy.collision_layer == 0 and Game.flags["omen_manekin"] == "done", "a potem już nie")
	only.call("stopy")
	await _scene_in(Vector2(-9.6, 16.4), PI / 2.0, Vector2(0.0, 4.9), "willa_pietro")
	var before: int = main.world.get_child_count()
	v._next = 0.0
	check(await until(func() -> bool: return main.world.get_child_count() > before + 15, 2.0), "spod drzwi łazienki wychodzą ślady stóp")
	await film.call(22)
	check(await until(func() -> bool: return main.world.get_child_count() <= before + 1, 25.0) and Game.flags["omen_stopy"] == "done", "i wysychają")
	only.call("drzwi")
	await _scene_in(Vector2(-7.9, 16.5), PI * 0.75, Vector2(0.0, 4.9), "willa_pietro")
	v._next = 0.0
	check(await until(func() -> bool: return up.hushed(), 2.0), "płacz milknie")
	await film.call(8)
	check(await until(func() -> bool: return main.world.changed.get("wpie_mieso", "") == "wpie_mieso_ciemno", 9.0), "i gaśnie światło pod drzwiami")
	await film.call(2)
	await _enters("up_playroom", "willa_zabaw")
	check(not up.hushed() and not main.world.changed.has("wpie_mieso"), "a gdy Marek wraca, jest jak dawniej")


## Niemy na schodach dla służby: na obchodzie, w pościgu i spłoszony w połowie drogi.
func _na_pietrze() -> void:
	await _in_villa()
	Game.flags["open_villa_study"] = true
	for e: Enemy in main.world.enemies:
		if e is not Haunt:
			e.position.y = -50.0
	await _scene_in(Vector2(-8.0, 24.6), -PI / 2.0, Vector2(0.0, 4.9), "willa_galeria")
	var h := haunt()
	check(not Haunt.reaches("willa", "willa_pietro"), "dopóki kuchnia jest zabita deskami, piętro ma Marek dla siebie")
	main.world._on_fired(main.world.player.muzzle(), main.world.player.facing(), null)
	await wait(11.0)
	check(World.room_name(h.position) == "willa", "nawet strzał w galerii go tam nie sprowadzi")
	Game.flags[Villa.DOOR_OPEN] = true
	main._repaint()
	check(Haunt.reaches("willa", "willa_zabaw") and Haunt.reaches("willa_zabaw", "willa_powozownia"), "a potem dojdzie wszędzie")
	for room: String in Upper.ROOMS + ["willa_galeria", "willa_gabinet"]:
		for g in Haunt.gates(room):
			check(main.world.fits(g["here"]) and World.room_name(g["here"]) == room, "jest gdzie stanąć: %s, %s" % [room, g["to"]])
	# Marek patrzy z galerii, jak Niemy wchodzi na górę, a potem z piętra, jak schodzi
	for up in [true, false]:
		var g: Dictionary = Haunt._stairs(up)
		await _scene_in(Vector2(-16.5, 24.6) if up else Vector2(-16.0, 16.4), -PI / 2.0, Vector2(0.0, 4.9), g["from"])
		main.world.player.yaw = PI / 2.0
		h.position = g["here"]
		h._met = false
		check(h.trail(g["to"]), "zna drogę po schodach")
		h._pause = 0.0
		var high := 0.0
		for i in 80:
			await wait(0.3)
			if i % 4 == 0 and shots != "":
				main.world.set_camera("wgal_schody" if up else "wpie_schody")
				await snap()
			high = maxf(high, absf(h.position.y))
			if h.where() == g["to"] and not h._passing:
				break
		check(high > 1.2 and World.room_name(h.position) == g["to"] and h.position.y == 0.0 and h.collision_mask == 1, "przechodzi po schodach: %s (%.1f m), %s %s %d" % [g["to"], high, h.where(), h.position, h.collision_mask])
	# w pościgu wbiega za Markiem
	await _scene_in(Vector2(-20.5, 24.6), -PI / 2.0, Vector2(0.0, 4.9), "willa_galeria")
	h.position = at(Vector2(-9.0, 24.6), "willa_galeria")
	h.hear()
	await _enters("villa_up", "willa_pietro")
	main.world.player.position = at(Vector2(-16.0, 16.4), "willa_pietro")
	check(await until(func() -> bool: return World.room_name(h.position) == "willa_pietro", 12.0) and h.hunting and h._rush.size() > 0 and h.position.y < -0.5, "wbiega schodami za Markiem")
	check(await until(func() -> bool: return h._rush.is_empty(), 5.0) and h.position.y == 0.0 and main.world.fits(h.position), "i goni dalej po korytarzu")
	h.return_home(main.world.player.position)
	check(World.room_name(h.position) == "willa" and h._rush.is_empty(), "zgubiony wraca na parter")
	# spłoszony w połowie schodów
	var g := Haunt._stairs(true)
	await _scene_in(Vector2(-16.5, 24.6), PI / 2.0, Vector2(0.0, 4.9), "willa_galeria")
	h.position = g["here"]
	h._met = false
	h.trail("willa_pietro")
	h._pause = 0.0
	await until(func() -> bool: return h.position.y > 1.0, 12.0)
	h.hear()
	check(h.hunting and h.position.y > 0.9, "spłoszony na schodach nie znika")
	check(await until(func() -> bool: return h._rush.is_empty(), 8.0) and absf(h.position.y) < 0.01 and World.room_name(h.position) == "willa_galeria", "i zbiega na dół")


## Gdy barykada puści, Niemy chodzi wielkimi schodami i szczeliną w mięsie, zagląda do pokojów za nią, ale nie do garderoby.
func _wielkie_schody() -> void:
	await stage("sypialnia")
	Game.god = true
	await until(func() -> bool: return haunt() != null, 6.0)
	var h := haunt()
	check(h != null and not Haunt.reaches("willa", Far.HALL) and main.villa.away(Far.HALL), "dopóki barykada stoi, nie ma go za mięsem")
	Game.flags["par_night"] = true
	Game.flags["barricade_fell"] = true
	main._repaint()
	check(Haunt.reaches("willa", "willa_rodzice") and Haunt.reaches("willa_rodzice", "willa_pietro") and not Haunt.reaches("willa", Far.WARDROBE) and main.villa.away(Far.WARDROBE) and not main.villa.away(Far.HALL), "a potem chodzi tam i z powrotem")
	for room: String in ["willa", "willa_pietro", Far.HALL, "willa_corki", "willa_rodzice"]:
		for g in Haunt.gates(room):
			check(main.world.fits(g["here"]) and World.room_name(g["here"]) == room, "jest gdzie stanąć: %s, %s" % [room, g["to"]])
	# Marek patrzy, jak Niemy wchodzi i schodzi, a potem, jak przeciska się przez mięso
	for v: Array in [[Haunt.STAIRS[1], true, Vector2(2.6, 2.2), "willa_hol"], [Haunt.STAIRS[1], true, Vector2(-3.0, 13.0), "wsch_podest", Far.HALL], [Haunt.STAIRS[1], false, Vector2(-3.0, 13.0), "wsch_podest"], [Haunt.STAIRS[1], false, Vector2(2.6, 2.2), "willa_hol", "willa"], [Haunt.STAIRS[2], true, Vector2(-14.0, 16.4), "wpie_mieso"], [Haunt.STAIRS[2], false, Vector2(1.5, 16.3), "wsch_mieso"]]:
		var g := Haunt._stairs(v[1], v[0])
		await _scene_in(v[2], 0.0, Vector2(0.0, 4.9), v[4] if v.size() > 4 else g["from"])
		h.position = g["here"]
		h._met = false
		check(h.trail(g["to"]), "zna drogę: %s" % g["to"])
		h._pause = 0.0
		var high := 0.0
		for i in 90:
			await wait(0.3)
			if i % 4 == 0 and shots != "":
				main.world.set_camera(v[3])
				await snap()
			high = maxf(high, absf(h.position.y))
			if h.where() == g["to"] and not h._passing:
				break
		check(World.room_name(h.position) == g["to"] and h.position.y == 0.0 and h.collision_mask == 1 and high >= v[0]["high"] * 0.3, "przechodzi: %s (%.1f m)" % [g["to"], high])
	# w pościgu wbiega za Markiem na górę
	await _scene_in(Vector2(0.0, 5.0), 0.0, Vector2(0.0, 4.9))
	h.position = at(Vector2(8.0, 6.5), "willa")
	h.hear()
	await _enters("villa_stairs", Far.HALL)
	main.world.player.position = at(Vector2(-2.4, 16.3), Far.HALL)
	check(await until(func() -> bool: return World.room_name(h.position) == Far.HALL, 14.0) and h.hunting and h.position.y < -0.5, "wbiega po wielkich schodach za Markiem")
	check(await until(func() -> bool: return h._rush.is_empty(), 6.0) and h.position.y == 0.0 and main.world.fits(h.position), "i goni dalej")


# ---------------------------------------------------------------- piwnica ---
## Klucz otwiera drzwi pod schodami, a z korytarza wchodzi się do wszystkich pomieszczeń i wraca.
func _piwnica() -> void:
	await stage("piwnica")
	Game.god = true
	main.world.clear_enemies()
	main.villa._gone = true
	for room: String in Cellar.ROOMS:
		for s: Dictionary in Story.ROOMS[room]["spots"]:
			var near := false
			for k in 200:
				var p: Vector3 = at(s["at"], room) + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * s["r"] * 0.8
				near = near or p.distance_to(at(s["at"], room)) < s["r"] * 0.9 and main.world.fits(p) and World.room_name(p) == room
			check(near, "da się podejść: %s" % s["id"])
	check(await _enters("villa_cellar", Cellar.HALL) and main.world.fits(main.world.player.position) and not Game.has("cellar_key"), "klucz otwiera piwnicę")
	check(await _enters("pod_stairs", "willa") and main.world.fits(main.world.player.position), "schodami wraca się do holu")
	await _enters("villa_cellar", Cellar.HALL)
	await snap()
	for pair: Array in [["pod_wine", "willa_winiarnia", "wine_door"], ["pod_boiler", "willa_kotlownia", "boil_door"], ["pod_laundry", "willa_pralnia", "wash_door"], ["pod_larder", "willa_spizarnia", "lard_door"], ["pod_servants", Cellar.SERVANTS, "izb_door"]]:
		check(await _enters(pair[0], pair[1]) and main.world.fits(main.world.player.position), "wejście: %s" % pair[1])
		await snap()
		check(await _enters(pair[2], Cellar.HALL) and main.world.fits(main.world.player.position), "wyjście: %s" % pair[1])
	await _enters("pod_boiler", "willa_kotlownia")
	await use("boil_ash")
	await finish(40.0)
	check("burnt_letters" in Game.docs, "listy do doktora trafiają do teczki")
	await _enters("boil_door", Cellar.HALL)


func _ready_bells() -> bool:
	return main.ui.puzzle and main._fade > 0.99


## Przenosi ramkę na ten dzwonek tak jak gracz i pociąga za drut.
func _bell(i: int) -> void:
	for n in 12:
		var on := -1
		for m: Control in main.ui.find_children("*", "Control", true, false):
			if m.has_meta("bells_marker"):
				on = m.get_meta("bells_marker")
		if on == i:
			break
		await tap("right" if on % 4 != i % 4 else "back")
		await wait(0.1)
	await tap("action")
	await wait(0.35)


## Bez serca nic się nie dzieje, z sercem schodzi Niemy, a właściwa kolejność otwiera schowek i zaczyna walkę.
func _dzwonki() -> void:
	await stage("dzwonki")
	Game.take("bell_heart")
	await use("izb_board")
	check(await until(_ready_bells, 20.0), "tablica z bliska")
	await snap()
	for i in Cellar.NIGHT:
		await _bell(i)
	check(main.ui.puzzle and not Game.flags.get("bells_done", false) and int(Game.flags.get("bells_missed", 0)) == 0, "bez serca kolejność nic nie znaczy")
	await tap("cancel")
	check(await finish() and main.world.player.visible, "można odejść od tablicy")
	Game.give("bell_heart")
	await use("izb_board")
	for i in 6 if shots != "" else 0:
		await wait(1.0)
		await snap()
	check(await until(_ready_bells, 40.0) and not Game.has("bell_heart"), "Marek zakłada serce")
	check(haunt() != null and World.room_name(haunt().position) == Cellar.SERVANTS and not haunt().hunting, "Niemy zszedł do izby i stoi")
	await _bell(0)
	await _bell(1)
	for i in 5 if shots != "" else 0:
		await wait(0.9)
		await snap()
	await until(func() -> bool: return main._fade < 0.3, 5.0 if shots == "" else 0.1, false)
	await until(_ready_bells, 20.0, false)
	check(int(Game.flags.get("bells_missed", 0)) == 1 and haunt().global_position.distance_to(Scenes.spot(Cellar.STANDS[1], Cellar.SERVANTS)) < 0.4, "po pomyłce podszedł bliżej")
	await tap("cancel")
	await finish()
	await wait(1.0)
	await snap()
	check(not haunt().hunting and not main.world.in_danger(20.0), "gdy Marek odchodzi od tablicy, Niemy czeka")
	check(await _enters("izb_door", Cellar.HALL), "można wyjść na korytarz")
	check(await _enters("pod_servants", Cellar.SERVANTS) and haunt().global_position.distance_to(Scenes.spot(Cellar.STANDS[1], Cellar.SERVANTS)) < 0.4, "po powrocie stoi tam, gdzie stał")
	await use("izb_board")
	await until(_ready_bells, 20.0)
	for i in Cellar.NIGHT:
		await _bell(i)
	check(await until(func() -> bool: return Game.flags.get("bells_done", false), 8.0), "właściwa kolejność działa")
	Game.god = shots != ""
	for i in 16 if shots != "" else 0:
		await wait(0.6)
		await snap()
	check(await finish(40.0) and haunt().mortal and haunt().hunting, "Niemy odrywa ręce od twarzy i rusza")
	check(main.world.changed.get("wizb_wschod", "") == "wizb_wschod_otw" and main.world._props.has("nook_medal"), "schowek jest otwarty, a w nim medalion")
	Game.hp = 100
	Game.god = true
	_said.clear()
	haunt().calm_down()
	await use("medal_willa")
	await finish()
	check(_said.has(Story.LINES["medal_guarded"][0]) and not Game.flags.get("medal_willa", false), "dopóki Niemy żyje, medalionu nie da się zabrać")
	var hits := 0
	while not haunt().dead() and hits < 60:
		hits += 1
		haunt()._suffer(2.0, Vector3.FORWARD, 0.2, 0.5)
		await wait(0.3)
	check(haunt().dead() and hits < 40, "teraz można go zabić, ciosów: %d" % hits)
	await wait(1.5)
	check(Game.flags.get("dead_niemy_willa", false), "i gra to pamięta")


## Dzwonek na korytarzu odzywa się, gdy Marek stoi blisko i nikogo przy nim nie ma.
func _dzwonek() -> void:
	await stage("dzwonki")
	Game.god = true
	main.villa._gone = true
	main.world.clear_enemies()
	main.console.run("anomalia dzwonek")
	await until(func() -> bool: return Game.flags["omen_dzwonek"] == "done", 1.0)
	for i in 6 if shots != "" else 0:
		await wait(0.9)
		await snap()
	check(await until(func() -> bool: return Game.flags["omen_dzwonek"] == "done", 14.0) and main.world.player.state == Player.State.FREE, "dzwonek dzwoni i milknie")


## Cztery pomyłki i koniec. Wraca się do chwili, w której zszedł na dół.
func _pomylki() -> void:
	await stage("dzwonki")
	await use("izb_board")
	await until(_ready_bells, 40.0)
	for k in 3:
		await _bell(3)
		await until(func() -> bool: return main._fade < 0.3, 5.0)
		await until(_ready_bells, 20.0)
		check(int(Game.flags.get("bells_missed", 0)) == k + 1, "pomyłka %d" % (k + 1))
	await _bell(3)
	for i in 8 if shots != "" else 0:
		await wait(0.7)
		await snap()
	check(await until(func() -> bool: return main._leave == "dead" or main.world == null, 20.0), "czwarta pomyłka zabija Marka")


## Ostatni medalion kończy demo.
func _koniec() -> void:
	await stage("medalion")
	check(haunt() == null, "Niemego już nie ma")
	await wait(0.4)
	await snap()
	await use("medal_willa")
	for i in 3 if shots != "" else 0:
		await wait(0.8)
		await snap()
	check(await until(func() -> bool: return main._leave == "end" or main.world == null, 40.0), "trzeci medalion kończy demo")
	check(Game.flags.get("medal_willa", false) and Game.flags.get("medal_3", false), "to jest trzeci medalion")


## Polecenie „anomalia” pokazuje każdą z nich na życzenie, a „etap” i „spotkanie niemy” zaczynają tam, gdzie trzeba.
func _konsola() -> void:
	await _in_villa()
	var v: Villa = main.villa
	var up: Upper = v._upper
	for n: String in Villa.SEEN_FROM:
		await until(in_hand, 10.0)
		main.console.run("anomalia " + n)
		if n == "mis":  # na misia trzeba jeszcze spojrzeć z korytarza
			await until(func() -> bool: return up._bear.visible, 4.0)
			main.world.player.position = at(Vector2(-18.9, 15.6), "willa_pietro")
		if n == "przescieradla":  # cień idzie tylko wtedy, gdy Marek idzie
			await _strolls(Vector2(-17.0, 17.4))
		check(await until(func() -> bool: return v._altered == n or Game.flags["omen_" + n] == "done" or v._rings > 0 and n == "telefon", 9.0), "anomalia %s zdarza się na życzenie" % n)
		await wait(0.5)
	for where: Array in [["parter", "willa"], ["kuchnia", "willa"], ["sluzba", "willa_sluzba"], ["schody", "willa_galeria"], ["pietro", "willa_pietro"], ["gabinet", "willa"], ["klapa", "willa_pietro"], ["strych", "willa_strych"], ["domek", "willa_strych"], ["gablota", "willa_gabinet"], ["mieso", "willa_pietro"], ["corka", "willa_corki"], ["sypialnia", "willa_rodzice"], ["garderoba", "willa_garderoba"], ["barykada", "willa_wschod"], ["piwnica", "willa"], ["dzwonki", "willa_izba"], ["medalion", "willa_izba"]]:
		await stage(where[0])
		check(World.room_name(main.world.player.position) == where[1] and main.world.fits(main.world.player.position), "etap %s" % where[0])
