extends "res://tests/molotov.gd"
## Próba czołgających się: zombie bez nogi ma dojść do bohatera także wtedy, gdy dzieli ich ławka, lada albo fontanna.
##   godot --headless --path . --fixed-fps 30 res://tests/crawl.tscn

## Pokój ("" to ulica) i miejsce, w którym stoi bohater.
const STANDS := [["kosciol", Vector2(6.6, 0.0)], ["kosciol", Vector2(-3.0, 3.75)], ["sklep", Vector2(1.75, 0.35)], ["", Vector2(666, 640)], ["", Vector2(757.75, 534)]]
const CRAWLERS := 14
const PATIENCE := 45.0  # tyle sekund wystarcza na najdłuższą z tych dróg


func _join() -> void:
	Game.god = true
	for s: Array in STANDS:
		await _around(s[0], World.px(s[1]) if s[0] == "" else World.in_room(s[0], s[1]))


func _around(room: String, at: Vector2) -> void:
	main.console.run("czysto")
	p.position = world.free_spot(Vector3(at.x, 0, at.y))
	var stand := p.position
	var left := {}
	var tries := 0
	while left.size() < CRAWLERS and tries < 600:
		tries += 1
		var spot := stand + Vector3(randf_range(1.8, 4.5), 0, 0).rotated(Vector3.UP, randf() * TAU)
		if World.room_name(spot) != World.room_name(stand) or not world.fits(spot):
			continue
		var way := world.route(spot, stand)
		if way.size() < 2 or way[0].distance_to(Vector2(spot.x, spot.z)) > 0.3:  # za ścianą albo w kącie, do którego nikt nie wejdzie
			continue
		var z: Zombie = world.add_enemy("zombie", "konsola_%d" % tries, Vector2(spot.x, spot.z), randf_range(-180, 180), "still", 0)
		z._torn.append("thigh.L")
		z._start_crawl()
		left[z] = spot
	var end := PATIENCE
	while end > 0.0 and left:
		await get_tree().physics_frame
		end -= get_physics_process_delta_time()
		p.position = stand
		p.state = Player.State.FREE
		for z: Zombie in left.keys():
			if z._strike > 0.0:  # już sięga po bohatera
				left.erase(z)
				z.perish()
	var lost := left.keys().map(func(z: Zombie) -> String: return "%s, %.1f m od bohatera" % [z.position, z.position.distance_to(stand)])
	check(left.is_empty(), "%s: do bohatera doczołgało się %d z %d%s" % [room if room else "ulica", CRAWLERS - left.size(), CRAWLERS, "" if left.is_empty() else ", utknęli: %s" % [lost]])


## Reszta prób z koktajlem należy do molotov.gd.
func _direct() -> void:
	print("OK, czołganie" if failed == 0 else "BŁĄD: czołganie, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))
	await get_tree().create_timer(60.0).timeout
