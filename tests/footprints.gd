extends "res://tests/molotov.gd"
## Próba krwawych śladów: wejście w kałużę, kilkanaście coraz słabszych odcisków, ich znikanie i koszt rysowania.
##   godot --headless --path . --fixed-fps 30 res://tests/footprints.tscn
##   z --shots=KATALOG robi zrzuty (bez --headless), z --cost mierzy czas klatki (bez --headless i bez --fixed-fps)


func _join() -> void:
	if "--cost" in OS.get_cmdline_user_args():
		await _cost()
		return
	var prints := world.footprints
	var at := World.px(PLACE)
	var from := Vector3(at.x, 0, at.y)
	await _walk(from, 0.0, 2.0, "walk")
	check(prints.count() == 0, "czyste buty nie zostawiają śladów")

	world.pool_of_blood(from + Vector3(0, 0, 1.0), 0.9, false)
	await _walk(from, 0.0, 4.6, "walk")
	var many := prints.count()
	check(many >= 4 and many <= 20, "po wejściu w kałużę zostają ślady (%d)" % many)
	await snap("slady")
	var powers := prints._prints.map(func(q: Dictionary) -> float: return q["power"])
	check(powers.max() > 0.8 and powers.back() < powers.max(), "każdy następny jest słabszy (od %.2f do %.2f)" % [powers.max(), powers.back()])
	check(prints._prints.all(func(q: Dictionary) -> bool: return q["color"] == Footprints.BLOOD), "krew ludzi jest czerwona")
	var red: Array = Game.grime.filter(func(s: Dictionary) -> bool: return s["at"].y < 0.12)
	check(red.size() >= 2 and red.size() <= 4, "zakrwawione są same buty (plam: %d)" % red.size())

	await _walk(p.position, 0.6, 20.0, "run")
	var clean := prints.count()
	await _walk(p.position, 0.6, 3.0, "run")
	check(prints.count() == clean, "po kilkunastu krokach buty są już czyste (%d śladów)" % clean)
	await wait(Footprints.STAYS + Footprints.FADES + 1.0)
	check(prints.count() == 0 and prints.multimesh.visible_instance_count == 0, "po pół minuty ślady znikają")

	world.pools.clear()
	world.pool_of_blood(from + Vector3(0, 0, 1.0), 0.95, false, "ichor")
	await _walk(from, 0.0, 4.0, "back")
	check(prints.count() >= 4 and prints._prints.back()["color"] == Footprints.ICHOR, "po krwi pająka ślady są zielone, także przy cofaniu (%d)" % prints.count())
	await snap("zielone")
	for i in 5:
		prints._wet = [1.0, 1.0]
		await _walk(from, 0.3 * i, 5.0, "run")
		prints._wet = [1.0, 1.0]
	check(prints._prints.size() <= Footprints.MOST, "śladów nigdy nie jest za dużo (%d)" % prints._prints.size())
	main.console.run("czysto")
	check(prints.count() == 0, "polecenie czysto zmywa też ślady")


## Prowadzi bohatera prosto przez tyle metrów, bez klawiatury, ale z prawdziwymi krokami animacji.
func _walk(from: Vector3, yaw: float, metres: float, clip: String) -> void:
	p.set_physics_process(false)
	p.position = from
	p.yaw = yaw + (PI if clip == "back" else 0.0)
	var way := Vector3(sin(yaw), 0, cos(yaw))
	var speed: float = {"walk": 1.25, "run": 2.9, "back": 0.9}[clip]
	var gone := 0.0
	p.play(clip)
	while gone < metres:
		p.velocity = way * speed
		await get_tree().physics_frame
		p.position = from + way * gone
		p.velocity = way * speed
		p.animate(1.0 / Engine.physics_ticks_per_second)
		p._footsteps()
		gone += speed / Engine.physics_ticks_per_second


func _cost() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var at := World.px(PLACE)
	var prints := world.footprints
	p.position = Vector3(at.x, 0, at.y)
	var sums := [0.0, 0.0]
	var calls := [0, 0]
	for round in 8:
		var i := round % 2
		prints.clear()
		if i == 1:
			for n in Footprints.MOST:
				prints._leave({"at": p.position + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2)), "yaw": randf() * TAU, "left": n % 2 == 1, "color": Footprints.BLOOD, "power": 1.0, "age": 0.0})
		await wait(0.5)
		var began := Time.get_ticks_usec()
		var frames := 0
		while Time.get_ticks_usec() - began < 4000000:
			await get_tree().process_frame
			frames += 1
		sums[i] += float(Time.get_ticks_usec() - began) / frames / 1000.0
		calls[i] = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
	print("     klatka bez śladów %.2f ms (%d poleceń rysowania), z %d śladami %.2f ms (%d)" % [sums[0] / 4.0, calls[0], Footprints.MOST, sums[1] / 4.0, calls[1]])
	prints._wet = [0.0, 0.0]
	for n in 60:
		world.pool_of_blood(p.position + Vector3(50, 0, n), 0.9, false)
	var t := Time.get_ticks_usec()
	for n in 1000:
		prints._blood_at(p.position, p.position + Vector3(0.7, 0, 0))
	print("     szukanie krwi pod butem przy 60 kałużach: %.4f ms na krok" % ((Time.get_ticks_usec() - t) / 1000.0 / 1000.0))


func _direct() -> void:
	pass


func _roast() -> void:
	pass


func _ground() -> void:
	pass


func _miss() -> void:
	pass


func _others() -> void:
	pass


func _hurt() -> void:
	pass
