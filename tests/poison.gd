extends "res://tests/molotov.gd"
## Próba trucizny, antidotum i plecaka.
##   godot --headless --path . --fixed-fps 30 res://tests/poison.tscn

func _join() -> void:
	await _venom()
	await _walk()
	await _cures()
	await _bag()
	print("OK, trucizna" if failed == 0 else "BŁĄD: trucizna, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))


func _venom() -> void:
	var caught := [0, 0, 0]
	for i in 300:
		for k in 3:
			Game.poison = 0.0
			p.envenom([Acid.VENOM, Spider.VENOM, Acid.VENOM_LEFT][k])
			caught[k] += int(Game.poison > 0.0)
	check(caught[0] > 180 and caught[1] > 140 and caught[2] > 50 and caught[2] < 140, "zatruwa plucie, ugryzienie i kałuża: %s z 300" % [caught])
	Game.poison = 0.0
	Game.god = true
	p.envenom(1.0)
	check(Game.poison == 0.0, "nieśmiertelnego nie zatruje")
	Game.god = false
	for i in 12:  # prawdziwe ugryzienie i prawdziwy kwas
		Game.hp = 100
		p.grace = 0.0
		Acid.spit(world, p.position + Vector3(0.9, 1.3, 0), p.position + Vector3(0, 1.2, 0))
		await wait(0.5)
		if Game.poison > 0.0:
			break
	check(Game.poison > 0.0 and _shows("Zatrucie"), "kwas zatruwa i gra o tym mówi")
	await wait(1.0)
	Game.hp = 40
	Game.poison = Game.POISON
	await wait(Game.POISON_EVERY * 4.0 + 0.5)
	check(Game.hp == 36, "przez 20 sekund zabiera 4 punkty: %d" % (40 - Game.hp))
	Game.hp = Game.POISON_LEAVES + 1
	await wait(Game.POISON_EVERY * 3.0)
	check(Game.hp == Game.POISON_LEAVES and p.state != Player.State.DEAD, "sama nie zabija")
	Game.poison = 0.5
	await wait(1.0)
	check(Game.poison == 0.0 and not world.player.is_queued_for_deletion(), "po czasie sama mija")


## Zatruty i ciężko ranny idą wolniej i trzymają się za brzuch, także z długą bronią.
func _walk() -> void:
	Game.give("shotgun")
	for gun: String in ["knife", "shotgun"]:
		Game.weapon = gun
		var way := "long_" if gun == "shotgun" else ""
		for ill: Array in [[100, 0.0, "idle", "walk", "run"], [100, 60.0, "idle_hurt", "limp", "run_hurt"], [20, 0.0, "idle_hurt", "limp", "run_hurt"]]:
			Game.hp = ill[0]
			Game.poison = ill[1]
			await wait(0.4)
			check(p.anim.current_animation == way + ill[2], "%s, HP %d, trucizna %d: stoi %s" % [gun, ill[0], ill[1], p.anim.current_animation])
			Input.action_press("forward")
			await wait(0.5)
			var walking := p.anim.current_animation
			Input.action_press("run")
			await wait(0.5)
			check(walking == way + ill[3] and p.anim.current_animation == way + ill[4], "idzie %s, biegnie %s z prędkością %.1f" % [walking, p.anim.current_animation, p._speed])
			Input.action_release("forward")
			Input.action_release("run")
			if ill[1] > 0.0:
				check(p.skeleton != null and _belly() < 0.13, "dłoń leży na brzuchu: %.2f m od osi pasa" % _belly())
			main.console.run("idz 7")
			await wait(0.3)
	Game.hp = 100
	Game.poison = 0.0
	Game.weapon = "knife"
	Game.take("shotgun")


## Jak daleko w bok od środka ciała jest lewy nadgarstek.
func _belly() -> float:
	var gap := p.bone_position("hand.L") - p.bone_position("spine")
	return absf(gap.dot(p.global_basis.x))


func _cures() -> void:
	var vials := world.spots.filter(func(s: Dictionary) -> bool: return s.get("item", "") == "antidote").map(func(s: Dictionary) -> String: return s["id"])
	check(vials == ["shelf", "attic_window", "ora_table", "font", "priest_night", "doc_night"], "antidotum jest w bezpiecznym pokoju, w pokoju brata, w kościele, u księdza, u doktora i w willi: %s" % [vials])
	check("zatrucie" in Ui.ITEMS["medicine"]["about"], "opis lekarstwa mówi o zatruciu")
	Game.give("antidote", 2)
	Game.give("medicine", 1)
	Game.hp = 50
	check(not Game.wants("antidote") and main.ui._use("antidote") != "" and Game.counts["antidote"] == 2, "bez zatrucia antidotum się nie zużywa")
	Game.poison = 100.0
	check(Game.wants("antidote"), "zatruty może je wypić")
	Game.save_game(1, "próba", p.position, p.yaw)
	Game.poison = 0.0
	Game.load_game(1)
	check(Game.poison == 100.0, "zapis gry pamięta zatrucie")
	p.drink("antidote")
	await wait(1.0)
	check(p._parts["antidote"].visible and not p._parts["medicine"].visible, "w ręku ma fiolkę")
	await wait(2.5)
	check(Game.poison == 0.0 and Game.hp in [49, 50] and Game.counts["antidote"] == 1, "antidotum leczy zatrucie, ale nie rany: %d" % Game.hp)
	Game.hp = 100
	Game.poison = 100.0
	check(Game.wants("medicine"), "zdrowy, ale zatruty może wypić lekarstwo")
	p.drink("medicine")
	await wait(3.5)
	check(Game.poison == 0.0 and Game.hp == 100 and not Game.has("medicine"), "lekarstwo też leczy zatrucie")


## Plecak leży u burmistrza, wchodzi nawet przy pełnych kieszeniach i dokłada dwa miejsca.
func _bag() -> void:
	var spot: Dictionary = world.spots.filter(func(s: Dictionary) -> bool: return s["id"] == "backpack")[0]
	check(World.room_name(Vector3(spot["at"].x, 0, spot["at"].y)) == "burmistrz", "plecak jest w domu burmistrza")
	for item: String in ["ammo", "shells", "slugs", "bandage", "medicine", "bottle", "crowbar"]:
		if not Game.full():
			Game.give(item)
	check(Game.full() and not Game.fits("revolver") and Game.fits("backpack") and not p._parts["backpack"].visible, "kieszenie są pełne, a plecak się mieści")
	main.console.run("czysto; idz backpack")
	await wait(0.6)
	for i in 60:
		if Game.flags.get("backpack", false) and not main._busy:
			break
		await tap("action")
		await wait(0.2)
	await wait(0.3)
	check(Game.pockets == Game.POCKETS + 2 and Game.fits("revolver") and "backpack" not in Game.items, "dwa miejsca więcej, a sam plecak żadnego nie zajmuje: %d" % Game.pockets)
	check(p._parts["backpack"].visible, "bohater ma go na plecach")
	Game.give("backpack")
	check(Game.pockets == Game.POCKETS + 2, "drugi raz nic nie dokłada")
	Game.save_game(1, "próba", p.position, p.yaw)
	Game.reset()
	check(Game.pockets == Game.POCKETS and Game.poison == 0.0, "nowa gra zaczyna bez niego")
	Game.load_game(1)
	check(Game.pockets == Game.POCKETS + 2 and Game.flags.get("backpack", false), "zapis gry go pamięta")
