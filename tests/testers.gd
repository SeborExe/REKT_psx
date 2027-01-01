extends "res://tests/molotov.gd"
## Próba uwag testerów z wersji 2.9: dobijanie leżącego, siekiera odcinająca kończyny, wyrzucanie rzeczy, krew na twarzy i rękach, umywalka.
##   godot --headless --path . --fixed-fps 30 res://tests/testers.tscn
##   z --shots=KATALOG robi zrzuty (bez --headless)


func _join() -> void:
	await _stay()
	await _hew()
	await _discard()
	await _blood()
	print("OK, uwagi testerów" if failed == 0 else "BŁĄD: uwagi testerów, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))


func _arm(weapon: String) -> void:
	Game.give(weapon)
	Game.weapon = weapon
	Game.loaded = {"revolver": 6, "shotgun": 2, "rifle": 3}
	Game.hp = 100


## Dwóch obok siebie: jeden pada, drugi stoi bliżej. Broń ma zostać przy leżącym.
func _pair(weapon: String, kind := "zombie") -> Array[Enemy]:
	var a := await _face(kind, 1.25, "still")
	var at := World.px(PLACE)
	var b := world.add_enemy("zombie", "konsola_drugi", at + Vector2(1.15, -0.55), 0.0, "still")
	for z: Enemy in [a, b]:
		z.wakes = 0.0
		z._life = 60.0
		z.collision_layer = 0
	_arm(weapon)
	return [a, b]


func _floor(z: Enemy) -> void:
	z._go_down(true, true)
	z.play("death", 1.0, 0.0, true)
	z.anim.seek(z.length_of("death"), true)
	z.state = Zombie.State.DOWN
	z._timer = 999.0


func _stay() -> void:
	for weapon: String in ["axe", "pipe", "knife", "revolver", "shotgun"]:
		var two := await _pair(weapon)
		p.yaw = PI
		two[1].position.x += 1.0  # na razie dalej, żeby bohater zajął się pierwszym
		Input.action_press("aim")
		await wait(0.7)
		check(p._target == two[0], "%s: celuje w bliższego" % weapon)
		_floor(two[0])
		two[1].position.x -= 1.0
		var kept := true
		for i in 30:
			await get_tree().physics_frame
			kept = kept and p._target == two[0]
		check(kept, "%s: przeciwnik pada, a cel zostaje na nim, choć obok stoi drugi" % weapon)
		var life := two[0]._life
		await tap("action")
		await wait(1.1)
		check(two[0]._life < life and two[1]._life == 60.0, "%s: cios trafia leżącego (%.1f z %.1f)" % [weapon, two[0]._life, life])
		if weapon == "axe":
			await snap("dobijanie")
		two[0]._die()
		await wait(0.3)
		await tap("action")
		await wait(1.3)
		check(p._target == two[1], "%s: po dobiciu przechodzi na stojącego" % weapon)
		Input.action_release("aim")
		await wait(0.2)
	# gracz sam obraca broń, więc wybiera tego, na kogo teraz patrzy
	var two := await _pair("axe")
	two[1].position.x += 1.0
	Input.action_press("aim")
	await wait(0.6)
	_floor(two[0])
	await wait(0.3)
	Input.action_press("right")
	await wait(0.35)
	Input.action_release("right")
	await wait(0.5)
	check(p._target == two[1], "obrót w bok puszcza leżącego i wybiera drugiego")
	Input.action_release("aim")
	await wait(0.2)


## Kilka uderzeń siekierą w leżącego odcina mu kolejne ręce i nogi.
func _hew() -> void:
	for kind: String in ["zombie", "pig", "butcher", "mute"]:
		var z := await _face(kind, 1.3, "still")
		z.wakes = 0.0
		_arm("axe")
		p.hold("axe")
		if z is Zombie:
			_floor(z)
		else:
			z._fall(-z.facing())
			await wait(1.7)
			z._timer = 999.0
		z._life = 60.0
		var hits := 0
		while z._torn.is_empty() and hits < 12:
			hits += 1
			world._on_struck(z, "hew")
			await wait(0.1)
		check(hits >= 2 and hits <= 3, "%s: pierwsza kończyna odpada po %d uderzeniach (%s)" % [kind, hits, z._torn])
		if not z.dead():
			z._life = 60.0
			check(z is Zombie or z._torn == ["arm.L"], "%s: żywy traci najwyżej to, bez czego dalej walczy" % kind)
			for i in 6:
				world._on_struck(z, "hew")
				z._life = 60.0
			z._life = 0.1
			world._on_struck(z, "hew")
			z._die()
		for i in 14:
			p.position = z.near_point(p.position) + Vector3(0, 0, 0.9) if i % 2 else z.global_position + Vector3(0.6, 0, 0.6)
			p.yaw = atan2(z.global_position.x - p.position.x, z.global_position.z - p.position.z)
			world._on_struck(z, "hew")
			await wait(0.05)
		check(z._torn.size() == 4 and world.gibs.size() >= 4, "%s: martwemu można odrąbać wszystko (%d)" % [kind, z._torn.size()])
		check(["arm_L", "arm_R", "thigh_L", "thigh_R"].all(func(l: String) -> bool: return not z._parts["cut_" + l].visible and z._parts["stump_" + l].visible), "%s: zostają same kikuty" % kind)
		await wait(1.0)
		await snap("bez_konczyn_" + kind)
	# zombie bez nogi i ręki dalej się czołga
	var z := await _face("zombie", 1.3, "still")
	_floor(z)
	z._life = 60.0
	z._tear("thigh.L", Vector3.BACK)
	z._timer = 0.1
	z._corpse = false
	await wait(5.0)
	check(z.crawling(), "zombie bez nogi się czołga (%s)" % z.state_name())


## Ustawia zaznaczenie na rzeczy i otwiera jej małe menu.
func _open(item: String) -> void:
	await tap("inventory")
	await wait(0.3)
	for i in Game.items.find(item):
		await tap("right")
	await tap("action")


func _discard() -> void:
	main.console.run("czysto; idz schronienie")
	await wait(0.6)
	Game.items.assign(["knife", "axe", "ammo", "bandage", "shop_key", "molotov"])
	Game.counts = {"knife": 1, "axe": 1, "ammo": 24, "bandage": 2, "shop_key": 1, "molotov": 1}
	Game.weapon = "knife"
	check(Game.WEAPONS.keys().all(func(w: String) -> bool: return w == "molotov" or not Game.disposable(w)), "broni nie da się wyrzucić")
	check(["shop_key", "barn_key", "church_key", "town_hall_key", "foreman_key", "mayor_key", "cutters", "gear", "axle", "clockwork", "clock_hand", "crowbar", "medal", "pen", "rope", "hay_hook", "rope_hook", "guest_key", "crank", "maid_key", "villa_key", "study_key", "hatch_pole", "father_doll", "bell_heart"].all(func(k: String) -> bool: return not Game.disposable(k)), "kluczy i rzeczy potrzebnych dalej też nie")
	await _open("ammo")
	await tap("forward")  # z pierwszego wiersza na ostatni
	await snap("wyrzuc_menu")
	await tap("action")
	await wait(2.2)
	await snap("wyrzuc_pytanie")
	await tap("action")   # zaznaczone jest NIE
	await wait(0.2)
	check(Game.counts.get("ammo", 0) == 24 and main.ui.modal, "samo potwierdzenie nic nie wyrzuca, bo zaznaczone jest NIE")
	await tap("action")
	await tap("forward")
	await tap("action")
	await wait(2.2)
	await tap("left")
	await tap("action")
	await wait(0.2)
	check(not Game.has("ammo") and Game.items.size() == 5 and main.ui.modal, "po wybraniu TAK cała kupka przepada, a ekwipunek zostaje otwarty")
	await snap("po_wyrzuceniu")
	await tap("cancel")
	await wait(0.3)
	await _open("shop_key")
	await tap("forward")
	await tap("action")
	await wait(0.4)
	check(Game.has("shop_key") and main.ui.modal, "klucz nie ma tej opcji")
	await tap("cancel")
	for i in 4:
		if main.ui.modal:
			await tap("cancel")
			await wait(0.2)


func _blood() -> void:
	main.console.run("czysto; idz schronienie; idz washbasin")
	await wait(0.6)
	var g := p.grime
	check(g._face.size() > 20 and g._hands.size() > 20, "zna twarz i ręce: %d i %d" % [g._face.size(), g._hands.size()])
	Game.grime.clear()
	check(not g.on_skin(), "czysty")
	Game.weapon = "axe"
	var face := false
	var hands := false
	for i in 12:
		g.splash(p.position + p.facing() * 0.9 + Vector3.UP * 1.1, 18, -p.facing())
	for s: Dictionary in Game.grime:
		for v in g._face:
			face = face or s["at"].distance_to(g._skin[v]) < 0.03
		for v in g._hands:
			hands = hands or s["at"].distance_to(g._skin[v]) < 0.03
	check(face and hands and g.on_skin(), "po walce krew jest na twarzy i na rękach")
	await wait(0.2)
	await snap("krew_na_twarzy")
	await tap("inventory")
	await wait(0.5)
	await snap("ekwipunek_przed")
	await tap("cancel")
	await wait(0.3)
	var life := Game.hp
	var spot: Dictionary = world.spot_in_reach()
	check(spot.get("id", "") == "washbasin", "umywalka w zasięgu: %s" % spot.get("id", ""))
	await tap("action")
	await wait(1.4)
	await snap("umywalka_pytanie")
	await tap("action")
	await wait(4.2)
	await snap("umywalka_po")
	for i in 40:
		if not main._busy:
			break
		await tap("action")
		await wait(0.1)
	check(not g.on_skin() and not Game.grime.is_empty(), "twarz i ręce są czyste, a ubranie dalej w plamach (%d)" % Game.grime.size())
	check(Game.hp == life, "mycie nie zmienia zdrowia")
	await tap("inventory")
	await wait(0.5)
	await snap("ekwipunek_po")
	await tap("cancel")
	await wait(0.3)
	await tap("action")
	await wait(0.5)
	check(main._busy, "czysty dostaje tylko opis umywalki")
