extends Node
## Próba latarki: gdzie jest, dokąd świeci, czy da się ją zgasić i czy każde ujęcie wie, z czego są jego powierzchnie.
##   godot --headless --path . --fixed-fps 60 res://tests/torch.tscn

var world: World
var failed := 0


func _ready() -> void:
	Game.reset()
	world = World.new()
	add_child(world)
	world.build()
	var at := World.in_room("willa", Vector2(3.4, 7.0))
	world.add_player(Vector3(at.x, 0, at.y), PI)
	await wait(0.5)
	_maps()
	var p := world.player
	var from := p.torch_point() - p.global_position
	var right := p.facing().cross(Vector3.UP)
	check(from.y > 1.0 and from.y < 1.5, "latarka jest na wysokości piersi (%.2f m)" % from.y)
	check(from.dot(right) > 0.03 and from.dot(p.facing()) > 0.05, "po prawej stronie i z przodu (%.2f, %.2f m)" % [from.dot(right), from.dot(p.facing())])
	check(p.torch_way().dot(p.facing()) > 0.93, "świeci przed siebie")
	check(world.torch_power() == World.TORCH, "od początku się świeci")
	await tap("torch")
	await wait(0.4)
	check(world.torch_power() == 0.0 and Game.flags["torch_off"], "przycisk ją gasi")
	await tap("torch")
	await wait(0.4)
	check(world.torch_power() == World.TORCH, "i zapala")
	var z := world.add_enemy("zombie", "proba", World.in_room("willa", Vector2(3.9, 9.1)), 0.0, "still", 0)
	await wait(0.6)
	check((z.material.get_shader_parameter("torch_at") as Vector4).w > 1.0, "oświetla tego, kto stoi z przodu")
	check(p.material.get_shader_parameter("torch_at") == null, "ale nie samego bohatera")
	var far := World.in_room("willa", Vector2(-9.0, 13.0))
	z.position = Vector3(far.x, 0, far.y)
	await wait(0.6)
	check((z.material.get_shader_parameter("torch_at") as Vector4).w < 0.01, "a przez ścianę już nie")
	print("OK, latarka" if failed == 0 else "BŁĄD: latarka, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))


func _maps() -> void:
	var changes: Dictionary = load("res://scripts/main.gd").CHANGES
	var pictures: Array = World.data()["cameras"].keys()
	for event: String in changes:
		pictures.append_array(changes[event].values())
	var missing := pictures.filter(func(n: String) -> bool: return ["", "_depth", "_kolor", "_strona"].any(func(end: String) -> bool: return not ResourceLoader.exists(World.BG_PATH % (n + end))))
	check(missing.is_empty(), "wszystkie %d ujęcia mają komplet map (brakuje: %s)" % [pictures.size(), missing])
	var stale: Array = World.data()["cameras"].keys().filter(func(n: String) -> bool: return not World.data()["cameras"][n].get("flicker", false) and ResourceLoader.exists(World.BG_PATH % (n + "_off")))
	check(stale.is_empty(), "żadne ujęcie nie migocze starym obrazem (%s)" % [stale])


func tap(action: String) -> void:
	for down: bool in [true, false]:
		var e := InputEventAction.new()
		e.action = action
		e.pressed = down
		Input.parse_input_event(e)
		await wait(0.05)


func wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func check(ok: bool, what: String) -> void:
	print("ok  " if ok else "ŹLE ", what)
	if not ok:
		failed += 1
