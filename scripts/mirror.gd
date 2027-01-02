class_name Mirror
extends Actor
## Odbicie Marka w lustrze garderoby. Lustro na tle to dziura w ścianie, a za nią stoi odwrócony pokój, więc odbicie jest po prostu drugą postacią po drugiej stronie.
## Ustawia się dokładnie naprzeciwko, chyba że ma się spóźniać.

const MEMORY := 1.2        # tyle sekund ruchu pamięta

var of: Actor
var plane := 0.0           # z, na którym stoi szkło
var late := 0.0            # o ile sekund odbicie jest spóźnione
var _past: Array = []      # [chwila, położenie, kierunek, obroty kości, położenia kości]
var _now := 0.0


func reflect(who: Actor, at_z: float) -> void:
	setup("hero", who.world, false)
	of = who
	plane = at_z
	(skeleton.owner if skeleton.owner else get_child(0)).scale.x *= -1.0
	set_meta("figure", "odbicie")


## Zamiast własnej animacji powtarza to, co robi Marek.
func animate(delta: float) -> void:
	_now += delta
	var turns: Array[Quaternion] = []
	var places: Array[Vector3] = []
	for i in of.skeleton.get_bone_count():
		turns.append(of.skeleton.get_bone_pose_rotation(i))
		places.append(of.skeleton.get_bone_pose_position(i))
	_past.append([_now, of.position, of.yaw, turns, places])
	while _past.size() > 1 and _past[0][0] < _now - MEMORY:
		_past.pop_front()
	var k := _past.size() - 1
	while k > 0 and _past[k][0] > _now - late:
		k -= 1
	var then: Array = _past[k]
	var at: Vector3 = of.position if late == 0.0 else then[1]
	position = Vector3(at.x, at.y, 2.0 * plane - at.z)
	yaw = PI - then[2]
	for i in skeleton.get_bone_count():
		skeleton.set_bone_pose_rotation(i, then[3][i])
		skeleton.set_bone_pose_position(i, then[4][i])
	for part: String in _parts:
		_parts[part].visible = of._parts[part].visible
	visible = of.visible
