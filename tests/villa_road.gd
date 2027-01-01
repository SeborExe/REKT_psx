extends "res://tests/church.gd"
## Próba drogi do klucza do willi: dom gospodyni, dom doktora, korba z szopy, basen, jaskinia pod nim i doktor.
##   godot --headless --path . --fixed-fps 30 res://tests/villa_road.tscn
##   --only=poszlaki,gospodyni,doktor,szopa,basen,jaskinia,walka,oczy,lezacy,powrot,kamery,koniec,przystanki,esc i --shots=KATALOG opisuje StageTest


func _init() -> void:
	title = "droga do willi"
	parts = ["poszlaki", "gospodyni", "doktor", "szopa", "basen", "jaskinia", "walka", "oczy", "lezacy", "powrot", "kamery", "koniec", "przystanki", "esc"]


## Teksty prowadzą krok po kroku, ale żaden nie mówi wprost, gdzie leży klucz.
func _poszlaki() -> void:
	var letter := "\n".join(Story.DOCS["maid_letter"]["pages"])
	var card := "\n".join(Story.DOCS["patient"]["pages"])
	for word: String in ["zaniosłam go doktorowi", "mokre rękawy", "klucz od mojego pokoju"]:
		check(word in letter, "w liście gospodyni jest: " + word)
	for word: String in ["Klucz noszę w kieszeni", "od strony ogrodu"]:
		check(word in card, "w karcie pacjentki jest: " + word)
	for word: String in ["basen", "krat", "korb", "jaskini"]:
		check(word not in letter + card, "w papierach nie ma: " + word)
	for id: String in ["maid_letter", "patient"]:
		check(Story.DOCS[id]["pages"].size() <= 4, "nie za długie: " + id)


func _look(ids: Array) -> void:
	for id: String in ids:
		_said.clear()
		await use(id)
		await finish()
		check(_said.has(Story.LOOK[id][0]) or _said.has(Story.LOOK.get(id + "_take", [""])[0]), "da się obejrzeć: " + id)


func _gospodyni() -> void:
	await stage("gospodyni")
	check(not Story.circles().get(4, false), "dom doktora nie jest jeszcze zakreślony")
	check(main.world.enemies.any(func(e: Enemy) -> bool: return World.room_name(e.position) == "gospodyni"), "w domu gospodyni ktoś jest")
	await _enters("house8", "gospodyni")
	await _look(["maid_bar", "maid_sofa", "maid_suitcase", "maid_clock", "maid_kitchen", "maid_shelf", "maid_cabinet", "maid_tub", "maid_apron"])
	check(Game.has("maid_key"), "w fartuchu jest klucz do pokoju służby: %d z %d, %s" % [Game.items.size(), Game.pockets, Game.items])
	await use("maid_letter")
	await finish()
	check(Game.flags.get("maid_letter", false) and Story.circles().get(4, false), "list zakreśla dom doktora")
	await _enters("maid_door", "")


func _doktor() -> void:
	await stage("doktor")
	await _enters("house4", "doktor")
	await _look(["doc_desk", "doc_papers", "doc_case", "doc_couch", "doc_chart", "doc_drawer"])
	await use("patient")
	await finish()
	check(Game.flags.get("patient", false) and Game.has("medicine"), "karta pacjentki i lekarstwo")
	await _enters("doc_stairs", "doktor_gora")
	await _look(["doc_balcony", "doc_night", "doc_bed", "doc_wardrobe", "doc_mirror"])
	check(_seen.has("ogrod4"), "z balkonu widać basen")
	await _enters("doc_down", "doktor")
	await _enters("doc_garden", "")
	check(main.world.camera_name == "ogrod4", "drzwi od gabinetu prowadzą do ogrodu: " + main.world.camera_name)
	await _enters("garden4", "doktor")
	await _enters("doc_door", "")


func _szopa() -> void:
	await stage("szopa")
	await _enters("shed", "szopa")
	await _look(["shed_plan", "shed_sacks", "crank"])
	check(Game.has("crank") and main.world.changed.get("szopa_warsztat", "") == "szopa_warsztat_po", "korba znika z warsztatu")
	await _enters("shed_door", "")


func _basen() -> void:
	await stage("korba")
	check(Game.has("crank") and not Game.flags.get("pool_dry", false), "etap korba: korba w kieszeni, a w basenie stoi woda")
	Game.take("crank")
	Game.take("rope_hook")
	Game.take("crowbar")
	await use("valve")
	await finish()
	check(_said.has(Story.LOOK["valve"][1]) and Game.flags.get("mark_pool", "") == "puzzle" and not Game.flags.get("pool_dry", false), "bez korby zawór ani drgnie")
	await use("pool")
	await finish()
	check(_said.has(Story.LOOK["pool"][0]), "a w basenie stoi woda")
	Game.give("crank")
	await use("valve")
	check(await until(func() -> bool: return Game.flags.get("pool_dry", false), 25.0) and await finish(), "korba spuszcza wodę")
	check(not Game.has("crank") and main.world.changed.get("ogrod4", "") == "ogrod4_sucho", "basen jest suchy, a korba zostaje na zaworze")
	await use("pool")
	await finish()
	check(_said.has(Story.LINES["pool_no_crowbar"][0]) and not Game.flags.get("grate_open", false), "kraty nie rusza gołymi rękami")
	Game.give("crowbar")
	await use("pool")
	check(await until(func() -> bool: return Game.flags.get("grate_open", false), 20.0) and await finish(), "łom ją podważa")
	check(main.world.changed.get("ogrod4", "") == "ogrod4_krata" and _said.has(Story.LINES["pool_deep"][0]), "pod spodem jest studnia, za głęboka bez liny")
	check(Story.PUZZLES["pool"][2] == "grate_open", "krata na mapie jest odhaczona")
	Game.give("rope_hook")
	Game.flags.erase("open_priest_stairs")
	await _enters("pool", "jaskinia_basen")
	check(Game.has("rope_hook"), "kto nie był jeszcze u księdza, ten zabiera linę ze sobą, bo inaczej nie wszedłby na balkon")
	await _enters("cave_rope", "")
	Game.flags["open_priest_stairs"] = true
	await _enters("pool", "jaskinia_basen")
	check(Game.flags.get("pool_rope", false) and not Game.has("rope_hook"), "lina zostaje na brzegu studni")
	await _enters("cave_rope", "")
	await _enters("pool", "jaskinia_basen")
	await stage("basen")
	check(Game.flags.get("pool_dry", false) and main.world.changed.get("ogrod4", "") == "ogrod4_sucho", "etap basen: woda jest już spuszczona")
	await use("pool")
	check(await until(func() -> bool: return Game.flags.get("grate_open", false), 20.0) and await finish(), "i od razu można podważyć kratę")


## Z ostatniej komory da się wrócić do liny na własnych nogach i wyjść do ogrodu.
func _powrot() -> void:
	Game.eyes = false
	main.console.run("spotkanie doktor")
	await until(func() -> bool: return main.world.camera_name == "jb_komora" and in_hand(), 15.0)
	await _walks_in_frame("jaskinia_basen", [Vector2(5.3, 0.6), Vector2(3.0, 0.5), Vector2(0.0, 0.1), Vector2(-3.4, -0.1), Vector2(-7.2, -1.4)])
	check(World.room_name(main.world.player.position) == "jaskinia_basen" and main.world.camera_name == "jb_studnia", "dochodzi do liny")
	await _enters("cave_rope", "")
	Game.eyes = true


## W obu domach kamera pokazuje Marka w każdym miejscu, do którego dochodzi.
func _kamery() -> void:
	await stage("gospodyni")
	await _enters("house8", "gospodyni")
	await _walks_in_frame("gospodyni", [Vector2(-3.6, -1.4), Vector2(-0.3, 2.3), Vector2(1.5, 1.5), Vector2(3.0, 1.6), Vector2(1.6, 1.4), Vector2(1.7, -0.4), Vector2(3.6, -1.2), Vector2(1.9, -0.7), Vector2(-0.1, -2.6)])
	await stage("doktor")
	await _enters("house4", "doktor")
	await _walks_in_frame("doktor", [Vector2(2.2, 3.4), Vector2(3.9, 5.0), Vector2(2.2, 3.2), Vector2(-2.2, 1.5), Vector2(-2.2, -0.5), Vector2(1.5, -4.0), Vector2(3.7, -3.4), Vector2(1.5, -4.0), Vector2(-3.9, -4.6)])
	await _enters("doc_stairs", "doktor_gora")
	await _walks_in_frame("doktor_gora", [Vector2(2.6, 2.8), Vector2(2.6, -1.2), Vector2(1.0, -1.2), Vector2(-1.0, 0.4), Vector2(-3.9, 0.6), Vector2(-2.2, 2.9), Vector2(-1.2, -0.6), Vector2(1.0, -1.2), Vector2(3.6, -0.9)])


func _walks_in_frame(room: String, stops: Array) -> void:
	main.world.clear_enemies()
	Game.god = true
	var out := {}  # miejsca, w których kadr go zgubił
	var watch := func() -> void:
		var w: World = main.world
		if w != null and w.player != null and World.room_name(w.player.position) == room and not w.camera.is_position_in_frustum(w.player.position + Vector3.UP * 1.45):
			var at := Vector2(w.player.position.x, w.player.position.z) - World.in_room(room, Vector2.ZERO)
			out["%s %s" % [w.camera_name, at.snapped(Vector2(0.5, 0.5))]] = true
	get_tree().physics_frame.connect(watch)
	for to: Vector2 in stops:
		var at := World.in_room(room, to)
		out.clear()
		await run_to(at, 12.0)
		await wait(0.2)
		var left := Vector2(main.world.player.position.x, main.world.player.position.z).distance_to(at)
		check(left < 0.8 and out.is_empty(), "%s: cały czas go widać po drodze do %s, ujęcie %s, zostało %.1f m %s" % [room, to, main.world.camera_name, left, out.keys()])
	get_tree().physics_frame.disconnect(watch)
	Game.god = false


func _cave_doctor() -> Doctor:
	return main.world.enemies.filter(func(e: Enemy) -> bool: return e is Doctor).front()


func _jaskinia() -> void:
	await stage("studnia")
	var w: World = main.world
	check(w.ground(w.player.position) == "water", "w jaskini chodzi się po wodzie")
	var doctor := _cave_doctor()
	check(doctor != null and doctor.asleep() and not doctor.dangerous(), "doktor unosi się na wodzie")
	for at: Vector2 in [Vector2(-3.4, 5.1), Vector2(2.8, -5.1), Vector2(7.2, 0.6)]:
		var to := World.in_room("jaskinia_basen", at)
		check(w.route(w.player.position, Vector3(to.x, 0, to.y)).size() > 0, "da się dojść do %s" % at)
	await run_to(World.in_room("jaskinia_basen", Vector2(7.2, 0.6)), 25.0)
	check(w.player.position.distance_to(Vector3(World.in_room("jaskinia_basen", Vector2(7.2, 0.6)).x, 0, World.in_room("jaskinia_basen", Vector2(7.2, 0.6)).y)) < 0.8, "Marek dobiega do ostatniej komory")
	check(doctor.asleep(), "samo podejście go nie budzi")
	await stage("studnia")
	await _look(["cave_crate", "cave_bag"])


## Doktor wstaje, dopiero gdy Marek sięgnie mu do kieszeni, i nie da się go zabić szczęśliwym strzałem.
func _walka() -> void:
	await stage("studnia")
	Game.god = true
	var w: World = main.world
	var doctor := _cave_doctor()
	var at := World.in_room("jaskinia_basen", Vector2(8.3, 0.35))
	w.player.position = Vector3(at.x, 0, at.y)
	await face(World.in_room("jaskinia_basen", Road.BODY))
	await tap("action")
	check(await until(func() -> bool: return w.player.state == Player.State.SCRIPTED, 10.0), "scenka przy ciele")
	check(await finish() and Game.flags.get("met_doctor", false) and not doctor.asleep(), "doktor łapie go za rękę")
	check(await until(func() -> bool: return doctor.dangerous(), 8.0), "i wstaje: " + doctor.state_name())
	var falls := 0
	for i in 60:
		if doctor.dead():
			break
		doctor.shot(1.0, (doctor.position - w.player.position).normalized())
		falls += int(doctor.lying())
		await wait(0.4)
		check(not doctor.dead() or doctor._life <= 0.0, "nie ginie przed czasem") if doctor.dead() else null
	check(doctor.dead() and falls > 0, "ginie dopiero, gdy straci całe życie")
	await wait(2.5)
	var keys: Array = w.spots.filter(func(s: Dictionary) -> bool: return s["id"] == "doctor_key")
	check(keys.size() == 1 and Vector2(doctor.aim_point().x, doctor.aim_point().z).distance_to(keys[0]["at"]) < 1.2, "klucz jest przy nim")
	Game.god = false
	Game.save_checkpoint(w.player.position, w.player.yaw)
	var before := w.get_instance_id()
	main.console.run("restart")
	await until(func() -> bool: return main.world != null and main.world.get_instance_id() != before and main.world.player != null and main._fade > 0.99 and not main._busy, 12.0)
	check(not main.world.enemies.any(func(e: Enemy) -> bool: return e is Doctor) and main.world.spots.any(func(s: Dictionary) -> bool: return s["id"] == "doctor_key"), "po wczytaniu ciało i klucz dalej tam są")
	check(not main.world.spots.any(func(s: Dictionary) -> bool: return s["id"] == "doctor"), "ale drugi raz już nie wstanie")
	await use("doctor_key")
	await finish()
	check(Game.has("villa_key") and not Story.circles().get(4, false), "klucz do willi, a dom doktora nie jest już zakreślony")


## Widok z oczu Marka: wchodzi w nim do jaskini, chodzi w bok, celuje wzrokiem i od razu strzela lewym przyciskiem, a po wyjściu wracają zwykłe kamery.
func _oczy() -> void:
	await stage("basen")
	Game.flags["grate_open"] = true
	check(not main.world.eyes.active, "w ogrodzie jest zwykła kamera")
	await _enters("pool", "jaskinia_basen")
	await finish()
	var w: World = main.world
	var p: Player = w.player
	check(w.eyes.active and not w._quad.visible and p.visible, "w jaskini patrzy się oczami Marka")
	check(w.camera.global_position.distance_to(p.position + Vector3.UP * Eyes.TALL) < 0.2, "kamera jest na wysokości oczu: %s" % (w.camera.global_position - p.position))
	await stage("studnia")
	w = main.world
	p = w.player
	p.position = Scenes.spot(Vector2(7.0, 2.6), "jaskinia_basen")
	p.yaw = PI / 2.0
	Eyes.arrows = false
	var from := p.position
	press("right", true)
	await wait(0.6)
	release()
	check(p.position.z - from.z > 0.3 and absf(p.yaw - PI / 2.0) < 0.05, "D idzie w prawo i nie obraca: %s" % (p.position - from))
	Eyes.arrows = true
	Game.look = Vector2(-200, 100)
	await wait(0.1)
	check(p.yaw > PI / 2.0 + 0.2 and w.eyes.pitch < -0.1, "mysz w lewo i w dół obraca wzrok: %.2f %.2f" % [p.yaw, w.eyes.pitch])
	var doctor := _cave_doctor()
	doctor.wake()
	Game.god = true
	await until(func() -> bool: return doctor.dangerous() and doctor.upright(), 10.0)
	for id: String in ["revolver", "axe"]:
		if not Game.has(id):
			Game.give(id)
		Game.loaded[id] = 6
		Game.weapon = id
		await wait(0.3)
		var life: float = doctor._life
		for i in 12:
			if doctor._life < life:
				break
			await until(func() -> bool: return p.state == Player.State.FREE and doctor.upright(), 6.0)
			await face(Vector2(doctor.position.x, doctor.position.z))
			w.eyes.pitch = atan2(1.2 - Eyes.TALL, maxf(p.position.distance_to(doctor.position), 0.5))
			await wait(0.05)
			await tap("action")
			await wait(0.5)
		check(doctor._life < life, "trafia go to, co jest pod celownikiem: %s, zostało %.1f" % [id, doctor._life])
	p.yaw += PI
	await wait(0.1)
	check(w.eyes.sighted(13.0) == null, "a za plecami nie trafia się nikogo")
	Game.god = false
	await use("cave_rope")
	check(await until(func() -> bool: return p.lift > 0.5 and w.eyes.pitch > 0.5 and not (p.get_child(0) as Node3D).visible, 4.0), "na linie widać szyb, a nie własne ręce")
	check(await until(func() -> bool: return World.room_name(p.position) == "", 20.0), "lina prowadzi do ogrodu")
	check((p.get_child(0) as Node3D).visible, "a na górze znów widać Marka")
	await finish()
	check(not w.eyes.active and w._quad.visible and w.camera_name != "" and (p.get_child(0) as Node3D).transform.is_equal_approx(Transform3D.IDENTITY), "w ogrodzie wraca zwykła kamera: " + w.camera_name)
	await stage("studnia")
	main.console.run("oczy")
	await wait(0.3)
	check(not main.world.eyes.active and main.world.camera_name.begins_with("jb_"), "polecenie oczy przywraca poprzednią wersję: " + main.world.camera_name)
	main.console.run("oczy")
	await wait(0.3)
	check(main.world.eyes.active, "i włącza nową")


func click(down: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = down
	Input.parse_input_event(e)


## Leżącego trafia się w to miejsce, na które patrzy Marek, z każdej strony ciała.
func _lezacy() -> void:
	await stage("studnia")
	var w: World = main.world
	var p: Player = w.player
	var d := _cave_doctor()
	Game.god = true
	d.wake()
	await until(func() -> bool: return d.dangerous() and d.upright(), 10.0)
	d._fall(Vector3.LEFT)
	await until(func() -> bool: return d.state == Zombie.State.DOWN, 6.0)
	await wait(0.5)
	d.process_mode = Node.PROCESS_MODE_DISABLED
	w.eyes.guided = false
	for id: String in ["axe", "pipe", "knife"]:
		if not Game.has(id):
			Game.give(id)
		Game.weapon = id
		await wait(0.3)
		for place: String in ["chest", "head", "thigh.L"]:
			var line: Array = d.limbs()[place]
			var aim: Vector3 = (line[0] + line[1]) / 2.0
			for way: Vector3 in [Vector3.BACK, Vector3.FORWARD, Vector3.LEFT, Vector3.RIGHT]:
				var at := Vector3(aim.x, 0, aim.z) + way * 0.95
				if not w.fits(at):
					continue
				await until(func() -> bool: return p.state == Player.State.FREE, 4.0)
				d._life = 99.0
				d._hacks = 99
				d.state = Zombie.State.DOWN
				p.position = at
				p.yaw = atan2(aim.x - at.x, aim.z - at.z)
				w.eyes.pitch = atan2(aim.y - Eyes.TALL, 0.95)
				await wait(0.1)
				var part: String = w.eyes.touched(d)[0]
				check(part == place or part.begins_with("arm"), "celownik wskazuje: %s, a cios trafi w: %s" % [place, part])
				click(true)
				await tap("action")
				click(false)
				await wait(1.1)
				check(d._life < 99.0, "%s trafia leżącego: %s, od strony %s" % [id, place, way])
	Game.weapon = "axe"
	await until(func() -> bool: return p.state == Player.State.FREE, 4.0)
	d.state = Zombie.State.DEAD
	d._hacks = 5
	await tap("action")
	await wait(1.1)
	check(d._hacks == 4, "martwego też można rąbać")
	Game.god = false


func _koniec() -> void:
	await stage("willa")
	Game.take("villa_key")
	await use("villa")
	await finish()
	check(World.room_name(main.world.player.position) == "", "bez klucza willa jest zamknięta")
	Game.give("villa_key")
	await _enters("villa", "willa")
	await finish()
	check(not Game.has("villa_key") or Game.flags.get("open_villa", false), "klucz otwiera willę")
	await use("villa_maids")
	await finish()
	check(_said.has(Story.LINES["maids_bolt"][0]), "klucz gospodyni pasuje, ale drzwi trzyma zasuwa")
	await use("villa_cellar")
	check(await until(func() -> bool: return main._leave == "end", 60.0), "drzwi do piwnicy kończą demo")


func _przystanki() -> void:
	for id: String in ["gospodyni", "doktor", "szopa", "korba", "basen", "studnia", "willa"]:
		await stage(id)
		check(main.world.fits(main.world.player.position), "etap %s: jest gdzie stać" % id)
		check(main.world.enemies.all(func(e: Enemy) -> bool: return e.position.distance_to(main.world.player.position) > 2.5), "etap %s: nikt nie stoi tuż obok" % id)
	main.console.run("spotkanie doktor")
	check(await until(func() -> bool: return main.world.eyes.active and in_hand(), 15.0) and _cave_doctor().asleep(), "spotkanie doktor zaczyna w ostatniej komorze")


func _esc() -> void:
	await stage("korba")
	await use("valve")
	await until(func() -> bool: return main.world.camera_name == "basen", 15.0)
	await tap("pause")
	check(main.ui.skipping() and await finish(60.0) and Game.flags.get("pool_dry", false), "Esc przewija spuszczanie wody")
	check(is_equal_approx(Engine.time_scale, 1.0) and main.world.player.visible, "i gracz znów steruje")
