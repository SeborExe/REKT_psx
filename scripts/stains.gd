class_name Stains
extends RefCounted
## Krew, która zostaje na otoczeniu. Każde trafienie to jeden rozbryzg: skąd, w którą stronę i jak mocno trysnęło.
## Samo malowanie robi shaders/background.gdshader: zna głębię każdego piksela tła, więc plamy
## siadają dokładnie na ścianach, podłodze i meblach, które widać na obrazku.

const SHOWN := 64      # tyle rozbryzgów naraz maluje shader
const KEPT := 240      # tyle pamięta świat, potem znikają najstarsze
const DRYING := 8.0    # tyle sekund ściekają zacieki
const REACH := 3.8     # tak daleko w metrach leci krew przy zwykłym trafieniu
const NEAR := 2.4      # ściana albo mebel tak blisko za trafionym zbiera na siebie prawie całą krew
const BEHIND := 0.45   # budynek zatrzymuje krew, ale jego ściana może stać trochę dalej niż bryła, która go zasłania

var all: Array[Dictionary] = []   # {"at", "way", "power", "green", "reach", "seed", "age"}
var shown: Array[Dictionary] = []


func add(at: Vector3, way: Vector3, power: float, green: bool, reach: float) -> void:
	all.append({"at": at, "way": way, "power": power, "green": green, "reach": reach, "seed": randf() * 40.0, "age": 0.0})
	if all.size() > KEPT:
		all.pop_front()


func clear() -> void:
	all.clear()
	shown.clear()


## Wybiera to, co widać z kamery, a gdy jest tego za dużo, zostawia najświeższe.
func choose(camera: Camera3D) -> void:
	shown.clear()
	for i in range(all.size() - 1, -1, -1):
		var s := all[i]
		var middle: Vector3 = s["at"] + s["way"] * s["reach"] * 0.5
		if (camera.global_transform.affine_inverse() * middle).z < s["reach"] and middle.distance_to(camera.global_position) < World.AWAKE_RANGE:
			shown.append(s)
			if shown.size() == SHOWN:
				return


## Świeża krew jeszcze leci i ścieka.
func wet() -> bool:
	return shown.any(func(s: Dictionary) -> bool: return s["age"] < DRYING)


func grow(delta: float) -> void:
	for s in all:
		s["age"] = minf(s["age"] + delta, DRYING)


func paint(m: ShaderMaterial) -> void:
	var at := PackedVector4Array()
	var way := PackedVector4Array()
	var more := PackedVector4Array()
	for s in shown:
		var a: Vector3 = s["at"]
		var w: Vector3 = s["way"]
		at.append(Vector4(a.x, a.y, a.z, s["reach"]))
		way.append(Vector4(w.x, w.y, w.z, s["power"]))
		more.append(Vector4(s["seed"], s["age"], float(s["green"]), 0.0))
	for list: PackedVector4Array in [at, way, more]:
		list.resize(SHOWN)
	m.set_shader_parameter("stain_count", shown.size())
	m.set_shader_parameter("stain_at", at)
	m.set_shader_parameter("stain_way", way)
	m.set_shader_parameter("stain_more", more)
