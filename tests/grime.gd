extends "res://tests/molotov.gd"
## Próba krwi na ubraniu, obu apteczek i drogi po klucz do sklepu.
##   godot --headless --path . --fixed-fps 30 res://tests/grime.tscn

func _join() -> void:
	check(Game.grime.is_empty(), "na początku ubranie jest czyste")
	await _dirt()
	await _cures()
	await _errand()
	print("OK, ubranie" if failed == 0 else "BŁĄD: ubranie, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))


func _dirt() -> void:
	var z := await _face("zombie", 7.0, "still")
	world.wound(z.position + Vector3.UP, 14, p.facing())
	check(Game.grime.is_empty(), "krew z siedmiu metrów nie dolatuje")
	z = await _face("zombie", 1.1, "still")
	z.cut(p.facing())
	var first := Game.grime.size()
	check(first > 0 and Game.grime.all(func(s: Dictionary) -> bool: return s["wet"] > 0.9), "cios nożem brudzi świeżą krwią: %d" % first)
	check(p.material.get_shader_parameter("grime_count") == first, "plamy widać na postaci")
	z = await _face("spider", 1.1, "wander")
	z.chop(p.facing(), true)
	check(Game.grime.any(func(s: Dictionary) -> bool: return s["green"]), "krew pająka jest zielona")
	main.console.run("czysto")
	p.grime.dry(Grime.DRYING * 0.5)
	check(Game.grime.all(func(s: Dictionary) -> bool: return s["wet"] > 0.3 and s["wet"] < 0.6), "po połowie czasu plamy są wilgotne")
	p.grime.dry(Grime.DRYING)
	var dried := Game.grime.size()
	check(dried >= first and Game.grime.all(func(s: Dictionary) -> bool: return s["wet"] == 0.0), "sucha krew zostaje na ubraniu")
	for i in 80:
		p.grime.splash(p.position + p.facing().rotated(Vector3.UP, i * 0.7) + Vector3.UP, 20, -p.facing())
	check(Game.grime.size() <= Grime.MOST and Game.grime.all(func(s: Dictionary) -> bool: return s["size"] <= Grime.BIGGEST), "po wielu walkach plam jest najwyżej %d: %d" % [Grime.MOST, Game.grime.size()])
	Game.save_game(1, "próba", p.position, p.yaw)
	var kept := Game.grime.duplicate(true)
	p.grime.wash()
	Game.load_game(1)
	check(Game.grime == kept, "zapis gry pamięta plamy")
	(Game.checkpoint as Dictionary).erase("grime")
	Game.restore_checkpoint()
	check(Game.grime.is_empty(), "stary zapis bez plam też się wczytuje")


func _cures() -> void:
	Game.items.assign(["knife"])
	Game.counts = {"knife": 1}
	Game.weapon = "knife"
	Game.give("bandage", 2)
	Game.give("medicine", 1)
	Game.hp = 20
	main.ui._use("bandage")
	check(Game.hp == 60, "bandaż to mała apteczka: %d" % Game.hp)
	Game.hp = 5
	p.drink("medicine")
	await wait(1.0)
	check(p._parts["medicine"].visible and not p._parts["bottle"].visible, "w ręku ma lekarstwo, nie whisky")
	await wait(2.5)
	check(Game.hp == 100 and not Game.has("medicine") and Game.drunk == 0.0, "lekarstwo leczy do końca i nie upija: %d" % Game.hp)
	Game.give("medicine", 1)
	check(main.ui._use("medicine") != "" and Game.has("medicine"), "zdrowy nie zużywa lekarstwa")


## Klucz do sklepu jest dopiero w walizce w bezpiecznym pokoju, a klucz do stodoły w sklepie.
func _errand() -> void:
	main.console.run("czysto")
	var spots: Array = world.spots
	var by := func(id: String) -> Dictionary: return spots.filter(func(s: Dictionary) -> bool: return s["id"] == id)[0]
	var pinned: Dictionary = Game.flags.duplicate()
	Game.flags = {}
	check(Story.circles() == {5: true, 8: true}, "na początku na mapie są zakreślone oba domy przy ratuszu")
	check(Story.sign_of(5) != "Dom\nbrata", "Marek nie wie jeszcze, w którym mieszkał brat")
	Game.flags = {"notes": true}
	check(Story.circles() == {5: true, 8: false, 14: true, 3: true} and Story.sign_of(5) == "Dom\nbrata", "notatki brata mówią, który to dom, i zakreślają dom przy kościele i wieżę rybacką")
	Game.flags = {"notes": true, "hole": true, "suitcases": true}
	check(Story.circles() == {5: false, 8: false, 14: false, 3: true}, "po walizce sklep się nie zakreśla")
	Game.flags["notebook"] = true
	check(Story.circles() == {5: false, 8: false, 14: false, 3: false, 9: true, 7: true, 10: true, 17: true}, "notatnik zakreśla dom burmistrza, ratusz, kościół i willę, a wieża blednie")
	Game.flags["mayor_letter"] = true
	check(not Story.circles().has(6), "papiery burmistrza nie zakreślają sklepu, dopóki Marek nie wie, gdzie on stoi")
	Game.flags["place_6"] = true
	check(Story.circles().get(6, false), "a gdy go podpisze, sklep jest zakreślony")
	check(Story.signed(10) and Story.signed(7) and not Story.signed(9), "kościół i ratusz są podpisane od początku")
	Game.flags.merge({"hand": true, "moot_6": true})
	check(not Story.circles().has(6), "kto wskazówkę ma już wcześniej, temu sklep się nie zakreśla")
	Game.flags = pinned
	check(not by.call("letter").has("gives") and by.call("suitcases")["gives"] == "shop_key", "klucz do sklepu leży w walizce")
	check(by.call("shop_meat")["item"] == by.call("barn13")["needs"], "klucz ze sklepu otwiera stodołę")
	check(by.call("pipe")["at"].distance_to(World.px(Night.KNEELS)) < 5.0, "rura stoi pod zadaszeniem, przy pierwszym zombie")
	for id: String in ["axe", "barn_medicine"]:
		check(World.room_name(Vector3(by.call(id)["at"].x, 0, by.call(id)["at"].y)) == "stodola", "w stodole: " + id)
	check(Story.ROOMS["stodola"]["zombies"][0]["kind"] == "spider", "w stodole czeka pająk")
