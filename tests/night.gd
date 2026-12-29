extends StageTest
## Próba trzeciego etapu: wyjście z domu nr 5, scenka z psem, pierwsza walka, powrót po śmierci i miasteczko pełne zombie.
##   godot --headless --path . --fixed-fps 30 res://tests/night.tscn
##   --only=dom,pies,smierc,miasto i --shots=KATALOG opisuje StageTest


func _init() -> void:
	title = "trzeci etap"
	parts = ["dom", "pies", "smierc", "miasto"]


func dog_eater() -> Zombie:
	return main.world.enemies.filter(func(e: Enemy) -> bool: return e.id == Night.ID).front()


func spot_ids() -> Array:
	return main.world.spots.map(func(s: Dictionary) -> String: return s["id"])


## Po przebudzeniu: kominek zimny, na biurku nie ma jeszcze koperty, nikogo w całym domu.
func _dom() -> void:
	await stage("noc")
	check(not Game.day() and main.world.enemies.is_empty(), "jest noc, a przeciwników jeszcze nie ma")
	check(main.world.hearth == World.OUT, "kominek jest zimny")
	check("letter" not in spot_ids() and "letter_wait" in spot_ids(), "na biurku brata nie ma jeszcze koperty")
	check("cold" in Game.flags and Story.look("house_fire")[0].begins_with("Kominek jest zimny"), "opis kominka pasuje do nocy")
	var door: Vector2 = World.in_room("dom", Vector2(-1.6, 2.9))
	await run_to(World.in_room("dom", Vector2(-1.6, 2.2)))
	await face(door)
	await tap("action")
	check(await until(func() -> bool: return _seen.has("noc_sylwetka"), 12.0), "za drzwiami od razu zaczyna się scenka")


func _pies() -> void:
	await stage("pies")
	check(await until(func() -> bool: return Game.flags.get("met_zombie", false) and in_hand(), 60.0), "scenka kończy się i steruje gracz")
	for shot: String in ["noc_drzwi", "noc_sylwetka", "zadaszenie", "pies", "pies_marek", "pies_zblizenie"]:
		check(_seen.has(shot), "ujęcie: " + shot)
	for line: String in ["hello", "dog"]:
		check(_said.has(Story.SCENES[line]), "mówi: %s" % Story.SCENES[line])
	var z := dog_eater()
	var gap := z.position.distance_to(main.world.player.position)
	check(z.position.distance_to(Night.spot(Night.KNEELS)) < 0.6 and gap > 1.6 and gap < 3.6, "zombie wstaje przy psie, %.1f m od Marka" % gap)
	check(await until(func() -> bool: return z.state == Zombie.State.CHASE, 6.0), "i rusza na niego")
	var hp := Game.hp
	Game.god = true
	await wait(0.5)
	for i in 30:
		if z.dead():
			break
		z.shot(1, Vector3(0, 0, -1))
		await wait(0.4)
	check(await until(func() -> bool: return Game.flags.get("dead_pies", false), 12.0), "daje się pokonać")
	Game.god = false
	Game.hp = hp
	main.world.player.position = Night.spot(Vector2(690, 640))
	check(await until(func() -> bool: return Game.flags.get("alone", false) and in_hand(), 30.0), "Marek ma chwilę oddechu")
	check(_said.has(Story.LINES["alone"][0]), "mówi tylko, co zobaczył")
	check(Story.circles() == {5: false, 8: false, 14: true, 3: true}, "po walce wiadomo, dokąd iść, bez wracania do pokoju brata: %s" % [Story.circles()])


## Kto zginie w pierwszej walce, ten wraca przed zadaszenie, bez oglądania scenki od nowa.
func _smierc() -> void:
	await stage("pies")
	await until(func() -> bool: return Game.flags.get("met_zombie", false) and in_hand(), 60.0)
	main.world.player.damage(200)
	var before: int = main.world.get_instance_id()
	await until(func() -> bool: return main.world == null, 10.0)
	await wait(2.5)
	await tap("action")
	check(await until(func() -> bool: return main.world != null and main.world.get_instance_id() != before and main.world.player != null and in_hand(), 15.0), "ostatni punkt")
	var z := dog_eater()
	var gap := z.position.distance_to(main.world.player.position)
	check(z.state == Zombie.State.FEEDING and gap > 3.2, "zombie znów klęczy przy psie, %.1f m od Marka" % gap)
	check(Game.hp >= 60, "zdrowie po powrocie: %d" % Game.hp)


## Po pierwszym spotkaniu zombie są w różnych częściach miasteczka, a inne potwory czekają na list brata.
func _miasto() -> void:
	await stage("pies")
	await until(func() -> bool: return Game.flags.get("met_zombie", false) and in_hand(), 60.0)
	Game.god = true
	var outside: Array = main.world.enemies.filter(func(e: Enemy) -> bool: return World.room_name(e.position) == "" and e.id != Night.ID)
	var districts := {}
	for e: Enemy in outside:
		var p := World.map_px(e.position)
		districts["%s%s" % ["zachód" if p.x < 600 else "środek" if p.x < 800 else "wschód", " północ" if p.y < 400 else " południe" if p.y > 700 else ""]] = true
	check(outside.size() == Story.ZOMBIES.size() and districts.size() >= 4, "na ulicach chodzi %d zombie, w %d częściach miasteczka: %s" % [outside.size(), districts.size(), ", ".join(districts.keys())])
	check(outside.all(func(e: Enemy) -> bool: return e is Zombie), "na ulicach są tylko zombie")
	check(outside.all(func(e: Enemy) -> bool: return e.position.distance_to(main.world.player.position) > 14.0), "nikt więcej nie wtrąca się do pierwszej walki")
	var stuck := outside.filter(func(e: Enemy) -> bool: return not main.world.fits(e.start)).map(func(e: Enemy) -> Array: return [World.map_px(e.start), World.map_px(main.world.free_spot(e.start))])
	check(stuck.is_empty(), "każdy stoi tam, gdzie da się chodzić, poza: %s" % [stuck])
	var refuge := World.px(Story.ROOMS["schronienie"]["back"])
	check(outside.all(func(e: Enemy) -> bool: return Vector2(e.start.x, e.start.z).distance_to(refuge) > 7.0), "pod drzwiami bezpiecznego pokoju nikt nie czeka")
	check("letter" in spot_ids() and "dog" in spot_ids(), "na biurku brata leży koperta, a przy ósemce pies")
	for id: String in ["mayor", "stairs", "villa", "hatch"]:
		var s: Dictionary = main.world.spots.filter(func(o: Dictionary) -> bool: return o["id"] == id)[0]
		check(s.has("door"), "otwarte: " + Story.PLACES[s["place"]]["name"])
	Game.god = false
