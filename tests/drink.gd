extends Node
## Próba butelki whisky: znajduje wszystkie trzy, pije i sprawdza zdrowie, zmęczenie, chwiejny krok i trzeźwienie.
##   godot --headless --path . --fixed-fps 30 res://tests/drink.tscn
##   z --shots=KATALOG robi zrzuty (bez --headless)

const PLACES := {"schronienie": "armchair", "chata": "hut_bed", "sklep": "shop_scales"}

var main: Control
var shots := ""
var failed := 0
var _n := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			shots = a.trim_prefix("--shots=")
			DirAccess.make_dir_recursive_absolute(shots)
	Game.save_path = "user://proba_picia_%d.sav"
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	add_child(main)
	await wait(1.0)
	while main.world == null or main._busy or main._fade < 1.0:
		await tap("action")
		await wait(0.1)
	main.console.run("etap port")  # w dzień nie ma jeszcze wszystkich butelek
	await wait(0.2)
	while main.world == null or Game.day() or main._busy or main._fade < 1.0:
		await wait(0.1)
	main.console.run("czysto")
	await _find()
	main.console.run("czysto; daj butelka 4; daj strzelba; daj srut; idz sklep")
	await wait(0.5)
	await _swig()
	await _effects()
	await _broken()
	print("OK, picie" if failed == 0 else "BŁĄD: picie, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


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
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [shots, _n, what])


func _find() -> void:
	for room: String in PLACES:
		var had: int = Game.counts.get("bottle", 0)
		main.console.run("idz %s; idz %s; czysto" % [room, PLACES[room]])
		await wait(0.6)
		await snap("miejsce_" + room)
		var stood: bool = main.world._props.has(PLACES[room])
		for i in 30:
			await tap("action")
			if Game.counts.get("bottle", 0) > had and not main._busy:
				break
		check(stood and Game.counts.get("bottle", 0) == had + 1 and not main.world._props.has(PLACES[room]), "butelka: " + room)
		await wait(0.3)


## Otwiera ekwipunek i używa butelki.
func _use() -> void:
	await tap("inventory")
	await wait(0.2)
	for i in Game.items.find("bottle"):
		await tap("right")
	await snap("ekwipunek")
	await tap("action")
	await tap("action")


func _swig() -> void:
	var p: Player = main.world.player
	for gun: String in ["revolver", "shotgun"]:
		Game.give("revolver")
		Game.weapon = gun
		p.hold(gun)
		Game.hp = 50
		Game.drunk = 0.0
		var had: int = Game.counts["bottle"]
		await _use()
		await wait(0.2)
		check(not main.ui.modal and p.state == Player.State.DRINK and p.anim.current_animation == ("long_drink" if gun == "shotgun" else "drink"), "użycie butelki zamyka ekwipunek i zaczyna picie: " + gun)
		await wait(0.45)
		check(p._parts["bottle"].visible and Game.hp == 50, "butelka w ręku, zdrowie jeszcze bez zmian")
		await snap("lyk_a_" + gun)
		await wait(0.65)
		await snap("lyk_b_" + gun)
		await wait(1.9)
		check(p.state == Player.State.FREE and not p._parts["bottle"].visible, "po piciu bohater wraca do gry, a butelka znika")
		check(Game.hp == 65 and Game.counts["bottle"] == had - 1 and Game.drunk > 40.0, "zdrowie 50 i 15, jedna butelka mniej, w głowie szumi")


func _effects() -> void:
	var p: Player = main.world.player
	Game.drunk = 1000.0
	Game.weapon = "revolver"
	main.console.run("idz 7; czysto")
	await wait(3.0)
	await snap("pijany")
	Game.hp = 100
	p.damage(20, false)
	check(Game.hp == 82, "cios boli odrobinę mniej: %d" % Game.hp)
	var turn := 0.0
	var worn := []
	for tipsy: float in [1000.0, 0.0]:
		var at := World.px(Vector2(692, 661))
		p.position = Vector3(at.x, 0, at.y)
		p.yaw = PI
		p._tired = 0.0
		Game.drunk = tipsy
		Input.action_press("forward")
		Input.action_press("run")
		var most := 0.0
		for i in 60:
			await get_tree().physics_frame
			most = maxf(most, absf(rad_to_deg(wrapf(p.yaw - PI, -PI, PI))))
			if i == 45 and tipsy > 0.0:
				await snap("bieg_po_pijaku")
		Input.action_release("forward")
		Input.action_release("run")
		worn.append(p._tired)
		if tipsy > 0.0:
			turn = most
		else:
			check(most < 0.01, "na trzeźwo biegnie prosto")
		await wait(0.5)
	check(turn > 3.0 and turn < 40.0, "po alkoholu znosi go na boki: %.0f stopni" % turn)
	check(worn[0] < worn[1] * 0.9 and worn[0] > worn[1] * 0.7, "i męczy się odrobinę wolniej: %.3f zamiast %.3f" % worn)
	Game.drunk = 3.0
	await wait(6.0)
	check(Game.drunk == 0.0 and main._woozy == 0.0 and main._muffled == 0.0, "trzeźwieje do końca")
	await snap("trzezwy")


## Trzecia butelka z rzędu to za dużo, a przerwane picie nie marnuje butelki.
func _broken() -> void:
	var p: Player = main.world.player
	Game.give("bottle", 3)
	var had: int = Game.counts["bottle"]
	Game.drunk = Game.DRUNK * 2.0
	await _use()
	await wait(0.2)
	check(main.ui.modal and Game.counts["bottle"] == had, "bardzo pijany nie pije dalej")
	await tap("action")
	await tap("cancel")
	await wait(0.3)
	Game.drunk = 0.0
	Game.hp = 50
	p.drink()
	await wait(1.0)
	p.damage(5)
	await wait(2.5)
	check(Game.hp == 45 and Game.counts["bottle"] == had and Game.drunk == 0.0 and p.state == Player.State.FREE and not p._parts["bottle"].visible, "cios przerywa picie, butelka zostaje")
