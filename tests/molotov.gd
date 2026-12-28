extends Node
## Próba łączenia przedmiotów i koktajlu Mołotowa: składa go w ekwipunku, rzuca i sprawdza trafienie, płomienie, ogień na ziemi i samego gracza.
##   godot --headless --path . --fixed-fps 30 res://tests/molotov.tscn
##   z --shots=KATALOG robi zrzuty (bez --headless)

const PLACE := Vector2(692, 661)

var main: Control
var world: World
var p: Player
var shots := ""
var failed := 0
var _n := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			shots = a.trim_prefix("--shots=")
			DirAccess.make_dir_recursive_absolute(shots)
			RenderingServer.render_loop_enabled = false  # rysuje tylko przed zrzutem; wymaga --fixed-fps i trzeba to usunąć, jeśli gra dostanie cząsteczki GPU
	seed(7)
	Game.save_path = "user://proba_koktajlu_%d.sav"
	for slot in range(1, Game.SLOTS + 1):  # zapis z poprzedniej próby zmieniłby ekran tytułowy
		DirAccess.remove_absolute(Game.save_path % slot)
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	add_child(main)
	await wait(1.0)
	while main.world == null or main._busy or main._fade < 1.0:
		await tap("action")
		await wait(0.1)
	await _nightfall()
	world = main.world
	p = world.player
	for kind: String in ["zombie", "pig", "butcher", "meat", "spider"]:
		Game.flags["met_" + kind] = true
	main.console.run("czysto; idz 7")
	await wait(0.5)
	await _join()
	await _direct()
	await _roast()
	await _ground()
	await _miss()
	await _others()
	await _hurt()
	print("OK, koktajl" if failed == 0 else "BŁĄD: koktajl, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


## Nowa gra zaczyna się przed zmrokiem, gdy nie ma jeszcze ani wrogów, ani noża. Próba potrzebuje nocy.
func _nightfall() -> void:
	main.console.run("etap port")
	await wait(0.2)
	while main.world == null or Game.day() or main._busy or main._fade < 1.0:
		await wait(0.1)


func check(ok: bool, what: String) -> void:
	print("ok  " if ok else "ŹLE ", what)
	failed += int(not ok)


func tap(action: String) -> void:
	for down: bool in [true, false]:
		var e := InputEventAction.new()
		e.action = action
		e.pressed = down
		Input.parse_input_event(e)
		for i in 3:
			await get_tree().process_frame


func snap(what: String) -> void:
	if shots == "":
		return
	_n += 1
	RenderingServer.render_loop_enabled = true
	for i in 5:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [shots, _n, what])
	RenderingServer.render_loop_enabled = false


## Pusty plac, nowy przeciwnik i bohater z koktajlami przed nim.
func _face(kind: String, ahead: float, mode := "wander") -> Enemy:
	main.console.run("czysto")
	for b: Blaze in world.blazes.duplicate():
		world.blazes.erase(b)
		b.queue_free()
	Game.weapon = "knife"
	if Game.counts.get("molotov", 0) < 5:
		Game.give("molotov", 30)
	Game.weapon = "molotov"
	Game.hp = 100
	p.grace = 0.0
	var at := World.px(PLACE)
	p.position = Vector3(at.x, 0, at.y)
	p.yaw = PI
	p.state = Player.State.FREE
	await get_tree().physics_frame
	return world.add_enemy(kind, "konsola_ogien", at + Vector2(0, -ahead), 0.0, mode) if kind != "" else null


func _throw() -> void:
	Input.action_press("aim")
	await wait(0.6)
	await tap("action")
	await wait(0.35)
	Input.action_release("aim")


# ------------------------------------------------------------------ łączenie ---
func _pick(item: String) -> void:
	for i in 12:
		await tap("left")
	var at := 0
	for i in 40:  # od pierwszego pola w prawo
		if at == Game.items.find(item):
			return
		await tap("right")
		at += 1


func _join() -> void:
	Game.items.assign(["knife"])
	Game.counts = {"knife": 1}
	Game.weapon = "knife"
	Game.give("bandage", 2)
	Game.give("bottle")
	Game.give("ammo", 6)
	await tap("inventory")
	await wait(0.3)
	await tap("right")
	await tap("action")
	await snap("menu")
	await tap("back")
	await tap("back")
	await tap("action")
	await tap("right")
	await tap("right")
	await wait(0.3)
	await snap("polacz_zle")
	check(_shows("Tego nie da się ze sobą połączyć."), "przy nabojach od razu widać, że się nie da")
	await tap("action")
	check(Game.counts == {"knife": 1, "bandage": 2, "bottle": 1, "ammo": 6}, "bandaża z nabojami nie da się połączyć")
	await tap("left")
	await wait(0.3)
	await snap("polacz")
	check(_shows("Powstanie: Koktajl Mołotowa"), "przy whisky widać, co powstanie")
	await tap("action")
	await wait(0.2)
	await snap("koktajl")
	check(Game.counts == {"knife": 1, "bandage": 1, "molotov": 1, "ammo": 6} and not Game.has("bottle"), "bandaż i whisky dają koktajl: %s" % Game.counts)
	await tap("action")
	await tap("action")
	check(Game.weapon == "molotov", "koktajl bierze się do ręki")
	await tap("cancel")
	await wait(0.3)
	check(not main.ui.modal and p._parts["molotov"].visible, "bohater trzyma go po zamknięciu ekwipunku")
	check(Game.recipe("bottle", "bandage") == "molotov" and Game.recipe("bottle", "bottle") == "", "kolejność nie ma znaczenia")
	Game.give("bottle", 2)
	Game.take("molotov")
	Game.counts["bandage"] = 2
	Game.items.assign(["knife", "bandage", "bottle", "pipe", "axe", "revolver", "ammo", "crowbar"])
	check(Game.full() and not Game.fits("shotgun"), "osiem rzeczy to pełny ekwipunek")
	check(not Game.combine("bandage", "bottle") and Game.counts["bandage"] == 2 and Game.counts["bottle"] == 2, "bez wolnego miejsca nic nie przepada")
	Game.counts["bottle"] = 1
	check(Game.combine("bandage", "bottle") and Game.items.size() == Game.POCKETS, "ostatnia butelka zwalnia miejsce dla koktajlu")


	Game.add_pockets(2)
	check(Game.pockets == 10 and Ui.cell_of(7) == Vector2i(1, 3) and Ui.cell_of(9) == Vector2i(2, 1) and Ui.pocket_at(Vector2i(2, 2)) == -1, "dwa dołożone miejsca otwierają trzecią kolumnę")
	Game.items.append_array(["shotgun", "shells"])
	Game.counts.merge({"shotgun": 1, "shells": 4})
	Game.save_checkpoint(Vector3.ZERO, 0.0)
	var saved := Game.checkpoint
	Game.reset()
	Game.checkpoint = saved
	check(Game.pockets == Game.POCKETS, "nowa gra zaczyna z ośmioma")
	Game.restore_checkpoint()
	check(Game.pockets == 10, "zapis pamięta liczbę miejsc")
	await tap("inventory")
	await wait(0.3)
	await tap("forward")
	await tap("left")
	await tap("back")
	await wait(0.3)
	await snap("dziesiec")
	check(_shows(Ui.ITEMS["shotgun"]["name"]), "z zakładki Pióra schodzi się do trzeciej kolumny")
	await tap("cancel")
	await wait(0.3)
	Game.checkpoint.erase("pockets")
	Game.items.append("slugs")
	Game.save_checkpoint(Vector3.ZERO, 0.0)
	Game.checkpoint.erase("pockets")
	Game.restore_checkpoint()
	check(Game.pockets == 11 and Game.items.size() == 11, "ze starego zapisu nic nie przepada")
	Game.pockets = Game.MOST_POCKETS


func _shows(what: String) -> bool:
	return main.ui.find_children("*", "Label", true, false).any(func(l: Label) -> bool: return l.text == what)


# --------------------------------------------------------------------- ogień ---
func _direct() -> void:
	var dead := 0
	for i in 6:
		var z := await _face("zombie", 5.0)
		z.provoke()
		var had: int = Game.counts["molotov"]
		if i == 0:
			Input.action_press("aim")
			await wait(0.6)
			await snap("zamach")
			await tap("action")
			await wait(0.1)
			await snap("rzut")
			await wait(0.25)
			Input.action_release("aim")
			await snap("lot")
		else:
			await _throw()
		for k in 30:
			if z.burning > 0.0:
				break
			await wait(0.05)
		if i == 0:
			check(z.burning > 6.0 and world.blazes.size() == 1 and Game.counts["molotov"] == had - 1, "butelka trafia, zombie płonie, na ziemi zostaje ogień")
			await wait(0.1)
			await snap("wybuch")
			await wait(0.5)
			await snap("plonie1")
			var life := z._life
			await wait(1.0)
			check(z._life < life - 0.5, "płonąc, stale traci życie: %.1f, potem %.1f" % [life, z._life])
			await wait(1.0)
			await snap("plonie2")
		main.world.unseen = true
		await wait(8.0)
		main.world.unseen = false
		dead += int(z.dead())
		if i == 0:
			await snap("zgliszcza")
			check(z.burning == 0.0 and z._charred > 0.6, "ogień gaśnie i zostaje zwęglone ciało")
			await wait(3.0)
			check(world.blazes.is_empty(), "ogień na ziemi też gaśnie")
	print("jeden koktajl zabił %d z 6 zombie" % dead)
	check(dead >= 4, "prosto w zombie: prawie zawsze go zabija")


## Jeden koktajl prosto w wieprza: ma paść najpóźniej wtedy, gdy ogień zgaśnie, ale nie od samego trafienia.
func _roast() -> void:
	var dead := 0
	var quick := 0
	for i in 6:
		var e := await _face("pig", 4.5, "still")
		p.grace = 5.0
		await _throw()
		for k in 20:
			if e.burning > 0.0:
				break
			await wait(0.05)
		world.unseen = true
		await wait(4.0)
		quick += int(e.dead())
		await wait(5.0)
		world.unseen = false
		dead += int(e.dead())
	print("jeden koktajl zabił %d z 6 wieprzy, w tym %d w pierwszych 4 sekundach" % [dead, quick])
	check(dead == 6 and quick == 0, "pełne wypalenie zabija zwykłego wieprza")


func _ground() -> void:
	var z := await _face("zombie", 9.0)
	var life := z._life
	var at := z.global_position + Vector3(0.7, 0, 0)
	world.explode(at, null, Vector3.FORWARD)
	z.begin("still")
	await wait(0.6)
	check(z.burning > 0.0 and z.burning <= Blaze.CATCH and z._heat < World.HEAT, "od ognia na ziemi zajmuje się słabiej")
	world.unseen = true
	z.position += Vector3(6, 0, 0)
	await wait(4.0)
	world.unseen = false
	check(z.burning == 0.0 and z._life < life - 0.8 and z._life > life - 3.2, "i traci mniej: %.1f z %.1f" % [life - z._life, life])


func _miss() -> void:
	await _face("", 0.0)
	Game.counts["molotov"] = 1
	p._spare = "knife"
	var from := p.position
	await _throw()
	await wait(1.2)
	check(world.blazes.size() == 1 and world.blazes[0].global_position.distance_to(from + p.facing() * Player.LOB) < 1.5, "bez celu rozbija się kilka kroków przed bohaterem")
	await wait(0.6)
	check(not Game.has("molotov") and Game.weapon == "knife" and p._parts["knife"].visible and not p._parts["molotov"].visible, "po ostatnim rzucie wraca poprzednia broń")


func _others() -> void:
	for kind: String in ["pig", "butcher", "meat", "spider"]:
		var e := await _face(kind, 4.5, "wander" if kind == "meat" else "still")  # leżącego ścierwa nie widać z daleka
		var life := e._life
		p.grace = 5.0
		for i in 3 if kind == "meat" else 1:  # ścierwo lata, więc czasem zrobi unik
			await _throw()
			for k in 20:
				if e.burning > 0.0:
					break
				await wait(0.05)
			if e.burning > 0.0:
				break
		var caught := e.burning > 0.0
		await wait(0.4)
		await snap("plonie_" + kind)
		world.unseen = true
		await wait(9.0)
		world.unseen = false
		if kind == "butcher":
			check(not e.dead(), "rzeźnik przeżywa jeden koktajl")
		check(caught and (e.dead() or life - e._life > 4.0), "%s: trafiony, stracił %.1f z %.1f życia" % [kind, life - e._life, life])


func _hurt() -> void:
	await _face("", 0.0)
	world.explode(p.global_position, null, Vector3.FORWARD)
	await wait(2.0)
	check(Game.hp < 95 and Game.hp >= 80, "stojąc w ogniu, bohater też się parzy: %d" % Game.hp)
	var hp := Game.hp
	p.position += Vector3(4, 0, 0)
	await wait(1.5)
	check(Game.hp == hp, "poza ogniem już nie")
	Game.weapon = "molotov"
	var had: int = Game.counts["molotov"]
	Input.action_press("aim")
	await wait(0.6)
	await tap("action")
	p.damage(5)
	await wait(1.0)
	Input.action_release("aim")
	check(Game.counts["molotov"] == had, "cios w trakcie zamachu nie marnuje butelki")
