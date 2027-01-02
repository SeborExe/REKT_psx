class_name Lit
extends RefCounted
## Światło dla jednego modelu: wybiera najsilniejsze lampy, które naprawdę widać z jego miejsca.

const LIGHTS := 6

var material: ShaderMaterial
var refresh := 0.0

var _seen := {}
var _reached := false
var _beam := 0.0  # jak dobrze widzi to miejsce latarka


func _init(m: ShaderMaterial) -> void:
	material = m


func update(world: World, here: Vector3, delta: float) -> void:
	refresh -= delta
	var look := refresh <= 0.0
	if look:
		refresh = 0.12
	var key := "shown%d" % get_instance_id()
	var found: Array[Dictionary] = []
	for l: Dictionary in world.active_lights():
		var p: Vector3 = l["pos"]
		var d2 := maxf(here.distance_squared_to(p), 0.4)
		if l["power"] / d2 < 0.12:
			continue
		if look and not l.get("fire", false):
			_seen[p] = 1.0 if l.get("fill", false) or world.sees(here, p) else 0.0
		var target: float = 1.0 if l.get("fire", false) else _seen.get(p, 0.0)  # ogień się rusza, więc nie ma stałego miejsca do sprawdzenia
		var shown: float = l.get_or_add(key, target)
		shown = move_toward(shown, target, delta * 5.0)
		l[key] = shown
		if shown > 0.01:
			found.append({"p": p, "c": (l["color"] as Vector3) * l["power"] * shown, "s": l["power"] * shown / d2})
	found.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["s"] > b["s"])
	var pos := PackedVector3Array()
	var col := PackedVector3Array()
	for i in LIGHTS:
		pos.append(found[i]["p"] if i < found.size() else Vector3.ZERO)
		col.append(found[i]["c"] if i < found.size() else Vector3.ZERO)
	material.set_shader_parameter("light_pos", pos)
	material.set_shader_parameter("light_col", col)
	if world.player == null or material == world.player.material:
		return
	var torch := world.player.torch_point()
	if look:
		_reached = world.sees(torch, here)
	_beam = move_toward(_beam, 1.0 if _reached else 0.0, delta * 8.0)
	material.set_shader_parameter("torch_at", Vector4(torch.x, torch.y, torch.z, world.torch_power() * _beam * (clampf(torch.distance_to(here) / 5.0, 0.10, 0.5) if world.eyes.active else 1.0)))  # z oczu Marka ktoś tuż przed nim byłby cały biały
	material.set_shader_parameter("torch_dir", world.player.torch_way())
