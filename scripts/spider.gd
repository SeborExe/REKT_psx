class_name Spider
extends Enemy
## Wielki pająk: we wnętrzach chodzi po ścianach, z bliska pluje kwasem i zeskakuje na gracza. Trafiony na ścianie spada na grzbiet
## i przez chwilę jest bezbronny. Postać zawsze stoi na podłodze, a na ścianę wchodzi tylko model, ustawiany osobno z _lay i _spot.

enum State { WAIT, ROAM, CHASE, SKITTER, TO_WALL, CLIMB, WALL, ROAR, SPIT, COIL, LEAP, BITE, HIT, FALL, DOWN, RIGHT, DEAD }

const ICHOR := Color(0.33, 0.64, 0.07)
const SPEED := 2.3
const TURN := 5.0
const NOTICE := 8.0
const LOSE := 14.0
const BODY := 0.42          # środek ciała nad stopami
const LOW := 1.15           # na jakiej wysokości najniżej siedzi na ścianie
const SPIT_RANGE := 3.6     # dalej kwas nie doleci
const SPIT_AT := 0.42       # w tej chwili animacji
const BITE_START := 1.55
const BITE_RANGE := 1.2
const BITE_AT := 0.28
const BITE_DAMAGE := 8
const VENOM := 0.6         # szansa, że ugryzienie zatruje
const LEAP_DAMAGE := 7
const GRAVITY := 11.0

var state := State.ROAM

var _body: Node3D
var _lay := Quaternion.IDENTITY  # jak leży model
var _spot := Vector3.ZERO        # gdzie ma stopy
var _wall := {}                  # ściana, na której siedzi: from, to, normal i top
var _at := Vector2.ZERO          # miejsce na niej: jak daleko od początku i jak wysoko
var _heading := 0.0              # w którą stronę po niej idzie, 0: wzdłuż, PI / 2: w górę
var _goal := Vector2.ZERO
var _rest := 1.0                 # za ile sekund znów zaatakuje
var _stall := 0.0                # od ilu sekund nie może ruszyć z miejsca
var _perch := 0.0                # za ile sekund może znów wejść na ścianę
var _whim := 2.0                 # za ile sekund wybierze nowe miejsce na ścianie
var _hidden := 0.0               # od ilu sekund kamera go nie widzi
var _done := false               # ten atak już trafił albo wypluł
var _from := Vector3.ZERO        # skok i wspinaczka: skąd, dokąd, jak długo i na jaką ścianę
var _to := Vector3.ZERO
var _time := 1.0
var _lay_from := Quaternion.IDENTITY
var _drop := 0.0
var _side := 1.0
var _steps := 0.0


var loud := 0.0  # w scence nogi stukają tak głośno (dB), wszystko jedno, jak daleko stoi gracz; 0: jak zwykle


func _init() -> void:
	heart = "hips"
	radius = 0.34
	_life = float(randi_range(6, 8))
	_nerve = 2.0


func setup(model: String, owner_world: World, solid := true) -> void:
	super(model, owner_world, solid)
	_body = get_child(0)


## mode: "wall" czeka na najbliższej ścianie, "still" i "feed" na podłodze, a "wander" chodzi w kółko.
func begin(mode: String) -> void:
	_spot = position
	_lay = Quaternion(Vector3.UP, yaw)
	state = State.ROAM
	if mode == "wall":
		_wall = _nearest_wall(position)
		if not _wall.is_empty():
			_at = Vector2(_along(_wall, position), _wall["top"])
			_goal = _at
			_heading = -PI / 2.0
			_stand_by()
			_spot = _on_wall(_at)
			_lay = _wall_lay()
			state = State.WAIT
			wakes = 3.6
	elif mode in ["still", "feed"]:
		state = State.WAIT
		wakes = 4.5
	play("idle")
	anim.seek(randf() * 2.0, true)
	_place()


# ------------------------------------------------------------------- ściany ---
func _nearest_wall(p: Vector3) -> Dictionary:
	var best := {}
	var nearest := 1e9
	for w in world.walls_of(World.room_name(p)):
		var d := _base(w, _along(w, p)).distance_to(Vector3(p.x, 0, p.z))
		if d < nearest:
			nearest = d
			best = w
	return best


func _along(w: Dictionary, p: Vector3) -> float:
	var way: Vector3 = w["to"] - w["from"]
	return clampf((p - w["from"]).dot(way.normalized()), 0.0, way.length())


func _base(w: Dictionary, along: float) -> Vector3:
	return w["from"] + (w["to"] - w["from"]).normalized() * along


func _on_wall(at: Vector2) -> Vector3:
	return _base(_wall, at.x) + Vector3.UP * at.y + _wall["normal"] * 0.05


## Model na ścianie: grzbietem do pokoju, głową tam, dokąd idzie.
func _wall_lay() -> Quaternion:
	var out: Vector3 = _wall["normal"]
	var way: Vector3 = (_wall["to"] - _wall["from"]).normalized() * cos(_heading) + Vector3.UP * sin(_heading)
	return Basis(out.cross(way), out, way).orthonormalized().get_rotation_quaternion()


## Postać stoi na podłodze pod modelem, tuż przy ścianie.
func _stand_by() -> void:
	var p: Vector3 = _base(_wall, _at.x) + _wall["normal"] * (BODY + 0.02)
	position = Vector3(p.x, 0, p.z)


## Najbliższe miejsce pod ścianą, przy którym nic nie stoi. Na dworze i w ciasnych pokojach takiego nie ma.
func _foot_of_wall() -> bool:
	var best := 5.0
	var found := {}
	for w in world.walls_of(World.room_name(position)):
		var length: float = (w["to"] - w["from"]).length()
		for i in 13:
			var u := length * i / 12.0
			var p: Vector3 = _base(w, u) + w["normal"] * (radius + 0.12)
			var far := p.distance_to(position) + (0.0 if world.camera.is_position_in_frustum(_base(w, u) + Vector3.UP * LOW) else 2.5)
			if far < best and world.fits(p):
				best = far
				found = {"wall": w, "at": u}
	if found.is_empty():
		return false
	_wall = found["wall"]
	_at = Vector2(found["at"], LOW)
	return true


## W scence: wisi na nici głową w dół, brzuchem do kogoś, kto stoi w punkcie facing.
func hang(at: Vector3, facing: Vector2) -> void:
	position = Vector3(at.x, 0, at.z)
	_spot = at
	var out := Vector3(facing.x - at.x, 0, facing.y - at.z).normalized()
	_lay = Basis(Vector3.DOWN.cross(-out).normalized() * -1.0, -out, Vector3.DOWN).orthonormalized().get_rotation_quaternion()
	_place()


## Obraca się w powietrzu nogami do podłogi: k rośnie od 0 (wisi w punkcie from) do 1 (stoi).
func drop(from: Vector3, facing: float, k: float) -> void:
	_spot = from.lerp(position, k * k)
	_lay = _lay.slerp(Quaternion(Vector3.UP, facing), k)
	_place()


## I spada z nici na nogi.
func land(facing: float) -> void:
	yaw = facing
	_spot = position
	_lay = Quaternion(Vector3.UP, yaw)
	_place()


func _place() -> void:
	_body.global_transform = Transform3D(Basis(_lay), _spot)
	grounded = _spot.y < 0.5


func airborne() -> bool:
	return state in [State.CLIMB, State.LEAP, State.FALL]


func perched() -> bool:
	return not _wall.is_empty() and state not in [State.TO_WALL, State.CLIMB]


# --------------------------------------------------------------------- myśli ---
func provoke() -> void:
	if state in [State.WAIT, State.ROAM]:
		roar()


func hear() -> void:
	provoke()


func roar() -> void:
	_start(State.ROAR, "roar")
	Sfx.play("spider_hiss", 0.0, randf_range(0.95, 1.05))


func _start(next: State, clip: String, speed := 1.0) -> void:
	state = next
	_timer = length_of(clip) / speed
	_done = false
	play(clip, speed, 0.08, true)


func _hunt() -> void:
	state = State.WALL if perched() else State.CHASE
	_blocked = 0.0
	_hidden = 0.0
	if state == State.WALL:
		_wander_on_wall()


func _calm() -> void:
	state = State.WAIT if perched() else State.ROAM
	home = global_position
	_blocked = 2.0


func _physics_process(delta: float) -> void:
	var player := world.player
	velocity = Vector3.ZERO
	var to_player := player.global_position - global_position
	to_player.y = 0.0
	var dist := to_player.length()
	if minf(dist, global_position.distance_to(world.camera.global_position)) > World.AWAKE_RANGE:
		return
	_timer = maxf(0.0, _timer - delta)
	_rest = maxf(0.0, _rest - delta)
	_perch = maxf(0.0, _perch - delta)
	match state:
		State.WAIT, State.ROAM:
			_blocked = maxf(0.0, _blocked - delta)
			if state == State.ROAM:
				_roam(delta)
			elif perched():
				if not _crawl(delta, 0.55):
					_whim -= delta
					if _whim <= 0.0:  # czasem przejdzie kawałek
						_whim = randf_range(2.0, 6.0)
						_goal.x = clampf(_at.x + randf_range(-1.2, 1.2), 0.0, _length())
						_goal.y = randf_range(LOW, _wall["top"])
			if not world.unseen and player.state != Player.State.SCRIPTED and (dist < wakes if state == State.WAIT else _blocked == 0.0 and _notices(dist, NOTICE)):
				roar()
		State.ROAR:
			_look(delta)
			if _timer == 0.0:
				_rest = randf_range(0.2, 0.8)
				_hunt()
		State.CHASE:
			_chase(player, to_player, dist, delta)
		State.SKITTER:
			turn_towards(player.global_position, TURN * delta)
			var aside := to_player.normalized().cross(Vector3.UP) * _side
			velocity = (aside - to_player.normalized() * clampf(2.2 - dist, -0.3, 0.8)) * SPEED * 0.85
			play("walk", 1.5, 0.12)
			if get_slide_collision_count() > 0:
				_side = -_side
			if _timer == 0.0:
				if _perch == 0.0 and randf() < 0.55 and _foot_of_wall():
					state = State.TO_WALL
					_timer = 3.0
				else:
					_wall = {}
					_hunt()
		State.TO_WALL:
			var foot: Vector3 = _base(_wall, _at.x) + _wall["normal"] * (radius + 0.12)
			var goal := _way_to(foot, delta)
			turn_towards(goal, TURN * 1.6 * delta)
			velocity = facing() * SPEED * 1.15
			play("walk", 1.6, 0.12)
			if global_position.distance_to(foot) < 0.5:
				_climb()
			elif _timer == 0.0:  # coś zagradza drogę
				_wall = {}
				_perch = 5.0
				_hunt()
		State.CLIMB:
			var k := 1.0 - _timer / _time
			_spot = _from.lerp(_to, k)
			_lay = _lay_from.slerp(_wall_lay(), minf(1.0, k * 1.8))
			if _timer == 0.0:
				state = State.WALL
				_stand_by()
				_hunt()
				_rest = maxf(_rest, 0.6)
		State.WALL:
			_stalk(player, dist, delta)
		State.SPIT:
			_look(delta * (1.0 if not _done else 0.3))
			if not _done and _timer < length_of("spit") - SPIT_AT:
				_done = true
				_spit(player)
			if _timer == 0.0:
				_after(player)
		State.COIL:
			_look(delta)
			if _timer == 0.0:
				_leap_at(player)
		State.LEAP:
			_fly(player, dist)
		State.BITE:
			var before := length_of("bite") - BITE_AT
			if _timer > before - 0.02:
				if _timer > before + 0.1:
					turn_towards(player.global_position, TURN * 0.7 * delta)
				elif dist > 0.75:
					velocity = facing() * 3.4
			elif not _done:
				_done = true
				Sfx.play("snap", -3.0, randf_range(0.8, 0.95))
				if dist < BITE_RANGE and _ahead(player) > 0.55 and _open(player):
					_wound_player(player, BITE_DAMAGE)
			if _timer == 0.0:
				_after(player)
		State.HIT:
			if _timer == 0.0:
				_hunt()
		State.FALL:
			_drop -= GRAVITY * delta
			_spot.y += _drop * delta
			_spot = _spot.move_toward(Vector3(_to.x, _spot.y, _to.z), 1.6 * delta)
			_lay = _lay.slerp(Quaternion(Vector3.UP, yaw), 1.0 - exp(-9.0 * delta))
			if _spot.y <= 0.0:
				_thump()
		State.DOWN:
			if _timer == 0.0:
				_start(State.RIGHT, "right")
				Sfx.play("spider_hiss", -5.0, 1.2)
		State.RIGHT:
			if _timer == 0.0:
				_wall = {}
				_perch = maxf(_perch, 1.5)
				_nerve = randf_range(2.0, 3.5)
				_hunt()
		State.DEAD:
			if _timer == 0.0 and anim.current_animation == "flip":
				play("die", 1.0, 0.0, true)
	_settle(delta)
	_tap(delta, dist)
	animate(delta)


## Porusza postać i ustawia model: na podłodze idzie z nią, a na ścianie i w powietrzu rządzi się sam.
func _settle(delta: float) -> void:
	var up := perched() or airborne()
	collision_layer = 0 if up or dead() else 4
	collision_mask = 1 if dead() else 5  # gracz przechodzi nad martwym i go nie przesuwa
	velocity += _push
	_push *= exp(-6.0 * delta)
	if not up:
		move_and_slide()
		position.y = 0.0
		_spot = global_position
		_lay = _lay.slerp(Quaternion(Vector3.UP, yaw), 1.0 - exp(-14.0 * delta))
	elif perched() and state not in [State.LEAP, State.FALL]:
		_stand_by()
		_spot = _spot.lerp(_on_wall(_at), 1.0 - exp(-12.0 * delta))
		_lay = _lay.slerp(_wall_lay(), 1.0 - exp(-10.0 * delta))
	elif state == State.LEAP or state == State.FALL:
		position = Vector3(_spot.x, 0, _spot.z)
	_place()


func _look(delta: float) -> void:
	if perched():
		_face_player(delta)
	else:
		turn_towards(world.player.global_position, TURN * delta)


## Na ścianie obraca się głową w stronę gracza.
func _face_player(delta: float) -> void:
	var to := world.player.global_position + Vector3.UP * 1.1 - _spot
	var flat := Vector2(to.dot((_wall["to"] - _wall["from"]).normalized()), to.y)
	_turn_on_wall(flat.angle(), TURN * delta)
	yaw = atan2(to.x, to.z)


func _turn_on_wall(angle: float, step: float) -> void:
	_heading += clampf(wrapf(angle - _heading, -PI, PI), -step, step)


func _lost(player: Player, dist: float) -> bool:
	return dist > LOSE or world.unseen or player.state == Player.State.DEAD


func _roam(delta: float) -> void:
	var to := _target - global_position
	to.y = 0.0
	if _timer > 0.0:
		play("idle", 1.0, 0.25)
		return
	if to.length() < 0.4 or _target == Vector3.ZERO or get_slide_collision_count() > 0:
		_target = home + Vector3(randf_range(-ROAM, ROAM), 0, randf_range(-ROAM, ROAM)) * 1.3
		_timer = randf_range(0.6, 2.4)
		return
	turn_towards(_target, 2.4 * delta)
	velocity = facing() * 0.95
	play("walk", 0.75, 0.2)


func _chase(player: Player, to_player: Vector3, dist: float, delta: float) -> void:
	if _lost(player, dist):
		_calm()
		return
	var goal := _way_to(player.global_position, delta)
	turn_towards(goal, TURN * delta)
	var going := dist > 1.15 or _path.size() > 1  # gracza zza ławki trzeba obejść, choćby był blisko
	if going:
		velocity = facing() * SPEED * clampf(facing().dot(global_position.direction_to(goal)), 0.0, 1.0)
	play("walk" if going else "idle", SPEED / 1.4, 0.15)
	_stall = _stall + delta if going and get_position_delta().length() < 0.1 * SPEED * delta else 0.0
	if _stall > 0.7:  # utknął za ławką, więc przez nią przeskakuje
		_stall = 0.0
		_jump(_landing(global_position), 0.5)
		return
	if _rest > 0.0 or not _open(player) or _ahead(player) < 0.75:
		return
	if dist < BITE_START:
		_start(State.BITE, "bite")
		Sfx.play("spider_hiss", -4.0, randf_range(1.15, 1.3))
	elif dist < SPIT_RANGE and world.sees(global_position + Vector3.UP, player.global_position + Vector3.UP):
		if randf() < 0.6:
			_start(State.SPIT, "spit")
			Sfx.play("spider_hiss", -7.0, 1.35)
		else:
			_rest = randf_range(0.5, 1.0)  # tym razem woli podejść
	elif _perch == 0.0 and dist < 7.0 and to_player.length() > 2.5 and randf() < 0.5 * delta and _foot_of_wall():
		state = State.TO_WALL
		_timer = 3.0


## Idzie po ścianie w stronę gracza i z góry wybiera: opluć go czy na niego skoczyć.
func _stalk(player: Player, dist: float, delta: float) -> void:
	if _lost(player, dist) or World.room_name(player.position) != World.room_name(position):
		_calm()
		play("idle", 1.0, 0.2)
		return
	_hidden = 0.0 if world.camera.is_position_in_frustum(_spot) else _hidden + delta
	var settled := not _crawl(delta, 1.35)
	if settled:
		_face_player(delta)
		_whim -= delta
		if _whim <= 0.0:
			_wander_on_wall()
	if _rest > 0.0 or not _open(player):
		return
	var clear := world.sees(_spot + _wall["normal"] * 0.5, player.global_position + Vector3.UP)
	if _hidden > 1.0:  # poza kadrem nie atakuje, tylko schodzi do gracza
		_hop(player)
	elif _hidden == 0.0 and dist < SPIT_RANGE and clear:
		if randf() < 0.75 or dist < 1.0:
			_start(State.SPIT, "spit")
			Sfx.play("spider_hiss", -7.0, 1.35)
		else:
			_start(State.COIL, "coil")
			Sfx.play("spider_hiss", 0.0, randf_range(1.05, 1.2))
	elif dist > SPIT_RANGE and settled and randf() < 0.7 * delta:
		_hop(player)


## Krok po ścianie w stronę _goal. Zwraca, czy jeszcze idzie.
func _crawl(delta: float, pace: float) -> bool:
	var way := _goal - _at
	if way.length() < 0.2:
		play("idle", 1.0, 0.15)
		return false
	_turn_on_wall(way.angle(), TURN * minf(pace, 1.0) * delta)
	var ahead := maxf(0.0, Vector2.from_angle(_heading).dot(way.normalized()))
	_at += Vector2.from_angle(_heading) * SPEED * 0.61 * pace * ahead * delta
	_at.x = clampf(_at.x, 0.0, _length())
	_at.y = clampf(_at.y, LOW, _wall["top"])
	play("walk", pace, 0.15)
	return true


## Do scenki: przechodzi kawałek wzdłuż ściany, tam, gdzie ma więcej miejsca.
func prowl() -> void:
	if perched():
		_whim = 9.0
		_goal = Vector2(_at.x + (1.7 if _at.x < _length() / 2.0 else -1.7), maxf(LOW, _wall["top"] - 0.25))


## Do scenki: schodzi po ścianie w stronę gracza, choć jeszcze go nie goni.
func creep() -> void:
	if perched():
		_goal = Vector2(move_toward(_at.x, _along(_wall, world.player.global_position), 1.6), LOW)


func _length() -> float:
	return (_wall["to"] - _wall["from"]).length()


## Nowe miejsce na ścianie: możliwie blisko gracza, ale trochę w bok i wyżej albo niżej.
func _wander_on_wall() -> void:
	_whim = randf_range(0.5, 1.4)
	var near := world.player.global_position.distance_to(global_position) < 3.0
	_goal = Vector2(clampf(_along(_wall, world.player.global_position) + randf_range(-1.3, 1.3), 0.0, _length()), randf_range(LOW, minf(_wall["top"], 1.8 if near else 9.0)))


func _climb() -> void:
	_from = _spot
	_lay_from = _lay
	_to = _on_wall(_at)
	_heading = PI / 2.0
	_time = 0.6
	state = State.CLIMB
	_timer = _time
	play("walk", 1.8, 0.1)


# --------------------------------------------------------------------- ataki ---
func _spit(player: Player) -> void:
	var mouth := bone_position("fang.L").lerp(bone_position("fang.R"), 0.5)
	var lead := player.velocity * 0.3
	var to := player.global_position + Vector3(lead.x, 1.15, lead.z)
	var way := to - mouth
	Acid.spit(world, mouth, mouth + way.limit_length(SPIT_RANGE + 0.6))
	world.blood(mouth, 7, way.normalized(), 0.028, Acid.COLOR)
	Sfx.play("spit", 0.0, randf_range(0.92, 1.08))


func _leap_at(player: Player) -> void:
	var gap := player.global_position - _spot
	gap.y = 0.0
	var to := player.global_position - gap.normalized() * 0.7
	_jump(_landing(to), 0.55)


## Zeskakuje pod ścianę bez ataku.
func _hop(player: Player) -> void:
	var to: Vector3 = _base(_wall, _at.x) + _wall["normal"] * 1.0
	to = _landing(to)
	_jump(to, 0.15)
	_done = true
	_perch = 6.0
	yaw = atan2(player.global_position.x - to.x, player.global_position.z - to.z)


## Gdzie wylądować: nie w kącie między ławką a ścianą, z którego nie ma wyjścia.
func _landing(to: Vector3) -> Vector3:
	var open := world.open_spot(to)
	if world.fits(to) and open.distance_to(to) < 0.3:
		return to
	return open if open != Vector3.INF else world.free_spot(to)


func _jump(to: Vector3, high: float) -> void:
	if to == Vector3.INF:
		_rest = 1.0
		_hunt()
		return
	_from = _spot
	_to = Vector3(to.x, 0, to.z)
	_lay_from = _lay
	_drop = high
	_time = 0.34 + 0.06 * _from.distance_to(_to)
	_start(State.LEAP, "leap")
	_timer = _time
	yaw = atan2(_to.x - _from.x, _to.z - _from.z)
	Sfx.play("heave", -5.0, 1.15)


func _fly(player: Player, dist: float) -> void:
	var k := 1.0 - _timer / _time
	_spot = _from.lerp(_to, k) + Vector3.UP * _drop * 4.0 * k * (1.0 - k)
	_lay = _lay_from.slerp(Quaternion(Vector3.UP, yaw), minf(1.0, k * 1.5))
	if k > 0.65 and not _done and dist < 1.0 and _open(player):
		_done = true
		_wound_player(player, LEAP_DAMAGE)
	if _timer == 0.0:
		_wall = {}
		_perch = maxf(_perch, 2.5)
		_start(State.SKITTER, "land")
		_timer = 0.35
		_side = [-1.0, 1.0].pick_random()
		_rest = randf_range(0.7, 1.3)
		Sfx.play("thud", -6.0, 1.3)


func _wound_player(player: Player, amount: int) -> void:
	player.damage(amount, true, facing() * 2.2)
	player.envenom(VENOM)
	player.grace = 1.1
	Sfx.play("bite", -1.0, 1.15)
	world.wound(player.global_position + Vector3(0, 1.1, 0), 10, -facing())


func _after(_player: Player) -> void:
	_rest = randf_range(1.5, 2.8)
	if perched():
		_hunt()
	else:
		state = State.SKITTER
		_timer = randf_range(0.6, 1.2)
		_side = [-1.0, 1.0].pick_random()


## Stukot ośmiu nóg.
func _tap(delta: float, dist: float) -> void:
	_steps -= delta * anim.speed_scale
	if _steps <= 0.0 and anim.current_animation == "walk" and dist < 12.0:
		_steps = 0.15
		Sfx.play_any("spider_tap", 3, loud if loud < 0.0 else -9.0 - dist * 1.3)


# ---------------------------------------------------------------- trafienia ---
func shot(damage: int, direction: Vector3) -> void:
	_burst(14, direction)
	Sfx.play("impact", -4.0, randf_range(1.0, 1.2))
	_suffer(damage, direction * 1.2)


func cut(direction: Vector3) -> void:
	_burst(10, direction)
	Sfx.play("stab", -1.0, randf_range(1.0, 1.2))
	_suffer(0.85, direction)


func club(direction: Vector3, heavy: bool, share := 1.0) -> void:
	_burst(18 if heavy else 12, direction)
	Sfx.play_any("club", 3, 1.0)
	_suffer((2.4 if heavy else 1.25) * share, direction * (3.5 if heavy else 2.5) * share)


func chop(direction: Vector3, heavy: bool) -> void:
	_burst(24 if heavy else 16, direction)
	Sfx.play_any("chop", 2, 1.0)
	_suffer(3.0 if heavy else 1.7, direction * 2.5)


## Z góry: na stojącego tak samo jak zwykły cios, a w odsłonięty brzuch dwa razy mocniej.
func stab(direction: Vector3, blunt := false) -> void:
	_burst(18, Vector3.UP * 0.6 - direction * 0.3)
	Sfx.play("splat", -4.0, 1.3)
	if blunt:
		Sfx.play_any("club", 3, -2.0)
	if dead():
		if anim.current_animation != "flip":
			play("twitch", 1.0, 0.0, true)
		return
	_suffer((2.0 if blunt else 1.1) * (2.0 if state == State.DOWN else 1.0), direction * 1.5)


func blast(damage: float, direction: Vector3, force: float) -> void:
	_burst(24 + int(26.0 * force), direction)
	Sfx.play("impact", 0.0, randf_range(0.75, 0.9))
	_suffer(damage, direction * (2.0 + 5.0 * force))


func knock_over(direction: Vector3) -> void:
	_push = direction * 3.0


## Zielona krew tryska od ściany do pokoju, a z leżącego na podłodze w górę, żeby było ją widać.
func _burst(amount: int, direction: Vector3) -> void:
	var at := bone_position("hips").lerp(bone_position("belly"), randf_range(0.0, 0.6))
	var out: Vector3 = _wall["normal"] if perched() else Vector3.UP
	world.blood(at + out * 0.18, amount, direction * 0.35 + out * 0.9, 0.05, ICHOR)
	world.blood(at + out * 0.22, int(amount * 0.5), Vector3.ZERO, 0.03, ICHOR.lightened(0.15))
	world.stain(at + out * 0.1, amount, direction - out * 0.5 if perched() else direction, true)


func _suffer(worth: float, push: Vector3) -> void:
	if dead():
		return
	_life -= worth
	_nerve -= worth
	if not perched():
		_push = push
	if _life <= 0.0:
		_expire()
		return
	Sfx.play("spider_hurt", -2.0, randf_range(0.92, 1.12))
	if state in [State.FALL, State.CLIMB, State.LEAP, State.RIGHT]:
		return
	if state == State.TO_WALL:  # trafiony w drodze do ściany zostaje na podłodze
		_wall = {}
	if state == State.DOWN:
		play("squirm", 1.8, 0.1)
		_timer = maxf(_timer, 0.4)
	elif _nerve <= 0.0:
		_topple()
	elif state != State.BITE or randf() < 0.65:  # trafienie najczęściej przerywa atak
		_rest = maxf(_rest, 0.7)
		_start(State.HIT, "hit")


## Traci oparcie: ze ściany spada, a na podłodze przewraca się na grzbiet.
func _topple() -> void:
	_nerve = randf_range(2.0, 3.5)
	if perched():
		_fall()
	else:
		_start(State.DOWN, "flip")
		_timer = randf_range(1.5, 2.2)


func _fall() -> void:
	var to: Vector3 = _base(_wall, _at.x) + _wall["normal"] * 0.8
	_to = to if world.fits(to) else world.free_spot(to)
	if _to == Vector3.INF:
		_to = to
	yaw = atan2(_wall["normal"].x, _wall["normal"].z)
	_drop = 0.6
	if not dead():
		state = State.FALL
	play("flip", 1.0, 0.05, true)


func _thump() -> void:
	_spot.y = 0.0
	_wall = {}
	_drop = 0.0
	_perch = randf_range(5.0, 9.0)
	Sfx.play("thud", -2.0, 1.15)
	Sfx.play("splat", -5.0, 1.1)
	if _life <= 0.0:
		_finish()
		return
	state = State.DOWN
	play("squirm", 1.0, 0.1)
	_timer = randf_range(1.6, 2.4)


func _expire() -> void:
	_died()
	Sfx.play("spider_die", 0.0, randf_range(0.94, 1.06))
	if perched() or airborne():  # dokończy, gdy spadnie
		if airborne():
			_to = Vector3(_spot.x, 0, _spot.z) if world.fits(Vector3(_spot.x, 0, _spot.z)) else world.free_spot(Vector3(_spot.x, 0, _spot.z))
			_drop = 0.6
			state = State.FALL
			play("flip", 1.0, 0.05, true)
		else:
			_fall()
			state = State.FALL
	else:
		_finish()


func _finish() -> void:
	var on_back := state in [State.DOWN, State.FALL]
	state = State.DEAD
	_burst(22, Vector3.UP * 0.7)
	if on_back:
		play("die", 1.0, 0.08, true)
		_timer = 0.0
	else:
		play("flip", 1.0, 0.04, true)
		_timer = length_of("flip")
	world.pool_of_blood(global_position, 0.95, true, "ichor")


func perish() -> void:
	if not dead():
		_burst(20, Vector3.UP)
		_suffer(99.0, Vector3.ZERO)


func go_home() -> void:
	super()
	_wall = {}
	begin("wall" if not world.walls_of(World.room_name(position)).is_empty() else "wander")
	_blocked = 1.0


func _tinder() -> Array:
	return ["hips", "belly", "mid1.L", "mid1.R", "mid3.L", "mid3.R"]


func touched_by(p: Vector3) -> bool:
	return not dead() and p.distance_to(bone_position(heart)) < 0.65


func touches_ground() -> bool:
	return not perched()


func lying() -> bool:
	return state in [State.FALL, State.DOWN, State.DEAD]


## Na podłodze jest niski, więc bije się go z góry tak samo jak kogoś, kto się czołga.
func crawling() -> bool:
	return not perched() and state != State.LEAP


func getting_up() -> bool:
	return state == State.RIGHT


func calm() -> bool:
	return state == State.WAIT


func dead() -> bool:
	return state == State.DEAD or _life <= 0.0


func dangerous() -> bool:
	return not lying() and state not in [State.WAIT, State.ROAM]


func aim_height() -> float:
	return _spot.y + (0.25 if not perched() else 0.0)


func near_point(from: Vector3) -> Vector3:
	var to := from - global_position
	to.y = 0.0
	return global_position + to.limit_length(0.4)


func state_name() -> String:
	return State.keys()[state]
