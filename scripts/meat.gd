class_name Meat
extends Enemy
## Ścierwo: gnijący kawał mięsa, który lata na płatach własnej skóry. Krąży poza zasięgiem rąk, wrzeszczy i nurkuje prosto w twarz.
## W chwili nurkowania najłatwiej go trafić. Postać stoi na ziemi, a model unosi się nad nią o _height.

enum State { LURK, LIFT, HOVER, HUNT, WINDUP, DIVE, SNAP, HIT, DROP, DOWN, FALLING, DEAD }

const MID := 1.42          # wysokość ciała w modelu
const HOVER_SPEED := 0.8
const HUNT_SPEED := 2.4
const DIVE_SPEED := 5.6
const DIVE_TIME := 0.72
const TURN := 4.0
const BITE_DAMAGE := 9
const BITE_RANGE := 0.72
const NOTICE := 9.0
const LOSE := 15.0
const GRAVITY := 11.0

var state := State.HOVER

var _body: Node3D
var _height := 0.15        # o ile wyżej niż w modelu
var _speed_up := 0.0       # prędkość w pionie, gdy spada
var _rest := 1.0           # za ile sekund może znów zanurkować
var _swing_time := randf() * 10.0
var _flap := 0.0
var _far := 2.7            # jak daleko od gracza krąży
var _drift := Vector3.ZERO


func _init() -> void:
	heart = "hips"
	_life = float(randi_range(2, 4))
	_way = [-1.0, 1.0].pick_random()


func setup(model: String, owner_world: World, solid := true) -> void:
	super(model, owner_world, solid)
	_body = get_child(0)
	collision_layer = 0  # wisi nad ziemią, więc nie zagradza przejścia
	collision_mask = 1


func begin(mode: String) -> void:
	if mode in ["lurk", "feed"]:
		state = State.LURK
		wakes = 3.2
		_height = 0.0
		play("lurk")
	else:
		state = State.HOVER
		if mode == "still":
			wakes = 5.0
		play("idle")
	anim.seek(randf(), true)
	_body.position.y = _height


func provoke() -> void:
	if state == State.LURK:
		rise()
	elif state == State.HOVER:
		_hunt()


func hear() -> void:
	provoke()


func rise() -> void:
	state = State.LIFT
	_timer = length_of("lift")
	play("lift", 1.0, 0.05, true)
	Sfx.play("splat", -8.0, 1.3)
	Sfx.play("meat_screech", -4.0, randf_range(1.0, 1.12))


func _hunt() -> void:
	state = State.HUNT
	_blocked = 0.0
	_rest = randf_range(0.5, 1.4)
	_far = randf_range(2.2, 3.2)


func _physics_process(delta: float) -> void:
	var player := world.player
	velocity = Vector3.ZERO
	var to_player := player.global_position - global_position
	to_player.y = 0.0
	var dist := to_player.length()
	if minf(dist, global_position.distance_to(world.camera.global_position)) > World.AWAKE_RANGE:
		return
	_timer = maxf(0.0, _timer - delta)
	_swing_time += delta
	var high := 0.12 + 0.10 * sin(_swing_time * 1.9)
	match state:
		State.LURK:
			high = 0.0
			if dist < wakes and not world.unseen and player.state != Player.State.SCRIPTED:
				rise()
		State.LIFT:
			high = 0.0
			turn_towards(player.global_position, 3.0 * delta)
			if _timer == 0.0:
				_hunt()
		State.HOVER:
			_roam(delta)
			if _blocked <= 0.0 and _notices(dist, NOTICE):
				_hunt()
				Sfx.play("meat_screech", -7.0, randf_range(1.0, 1.15))
			_blocked = maxf(0.0, _blocked - delta)
		State.HUNT:
			if dist > LOSE or world.unseen or player.state == Player.State.DEAD:
				state = State.HOVER
				home = global_position
				_blocked = 2.0
			else:
				_circle(player, to_player, dist, delta)
		State.WINDUP:
			high = 0.3
			turn_towards(player.global_position, 7.0 * delta)
			velocity = -facing() * 0.8
			if _timer == 0.0:
				state = State.DIVE
				_timer = DIVE_TIME
				play("dive", 1.0, 0.04, true)
				Sfx.play("heave", -6.0, 1.3)
		State.DIVE:
			high = 0.02
			if _ahead(player) > 0.3:
				turn_towards(player.global_position, 1.3 * delta)
			velocity = facing() * DIVE_SPEED
			if dist < BITE_RANGE and _ahead(player) > 0.2 and _open(player):
				_bite(player)
			elif _timer == 0.0 or get_slide_collision_count() > 0:
				_retreat()
		State.SNAP:
			velocity = -facing() * 2.4
			if _timer == 0.0:
				_retreat()
		State.HIT:
			if _timer == 0.0:
				_retreat()
		State.DROP, State.FALLING:
			_speed_up -= GRAVITY * delta
			_height += _speed_up * delta
			if _height <= -MID + 0.35:
				_land()
		State.DOWN:
			high = 0.0
			if _timer == 0.0:
				rise()
	if state in [State.LURK, State.LIFT, State.DOWN, State.DEAD]:
		_height = 0.0  # tu wysokość jest już w animacji
	elif state not in [State.DROP, State.FALLING]:
		_height = move_toward(_height, high, delta * (3.0 if state == State.DIVE else 0.9))
	_keep_apart()
	velocity += _push
	_push *= exp((-6.0 if state != State.FALLING else -2.5) * delta)
	move_and_slide()
	position.y = 0.0
	_body.position.y = _height
	if state in [State.HOVER, State.HUNT, State.WINDUP, State.LIFT]:
		_buzz(delta, dist)
	animate(delta)


## Krąży wokół gracza bokiem, to bliżej, to dalej, i co jakiś czas zmienia stronę.
func _circle(player: Player, to_player: Vector3, dist: float, delta: float) -> void:
	_rest = maxf(0.0, _rest - delta)
	var goal := _way_to(player.global_position, delta) if dist > 2.0 else player.global_position
	var around := goal != player.global_position
	turn_towards(goal, TURN * delta)
	var ahead := to_player.normalized()
	var side := ahead.rotated(Vector3.UP, PI / 2.0) * _way
	var gap := dist - _far - 0.4 * sin(_swing_time * 2.3)
	var want := ahead * clampf(gap * 1.6, -1.0, 1.2) + side * (0.75 if dist < _far + 2.0 else 0.25)
	if around:
		want = global_position.direction_to(goal) * 1.1
	elif get_slide_collision_count() > 0:  # przy murze zawraca
		_way = -_way if randf() < 0.1 else _way
		want += get_last_slide_collision().get_normal() * 0.6
	elif randf() < delta * 0.35:
		_way = -_way
	_drift = _drift.lerp(want.limit_length(1.25) * HUNT_SPEED, 1.0 - exp(-4.0 * delta))
	velocity = _drift
	play("fly" if _drift.dot(facing()) > 1.4 else "idle", 1.25, 0.2)
	if _rest == 0.0 and dist < 4.4 and dist > 1.2 and _open(player) and _ahead(player) > 0.8 and _notices(dist, 5.0) and _clear_way(dist):
		state = State.WINDUP
		_timer = 0.44
		play("windup", length_of("windup") / 0.44, 0.06, true)
		Sfx.play("meat_screech", -1.0, randf_range(0.94, 1.1))


func _bite(player: Player) -> void:
	state = State.SNAP
	_timer = length_of("snap")
	play("snap", 1.0, 0.03, true)
	Sfx.play("snap", 1.0, randf_range(0.92, 1.08))
	player.damage(BITE_DAMAGE, true, facing() * 1.6)
	player.grace = 1.0
	world.blood(player.global_position + Vector3(0, 1.45, 0), 10, -facing())


func _retreat() -> void:
	_hunt()
	_rest = randf_range(1.1, 2.6)
	_way = [-1.0, 1.0].pick_random()
	_drift = velocity


func _roam(delta: float) -> void:
	var to := _target - global_position
	to.y = 0.0
	if to.length() < 0.4 or _target == Vector3.ZERO or get_slide_collision_count() > 0:
		_target = home + Vector3(randf_range(-ROAM, ROAM), 0, randf_range(-ROAM, ROAM)) * 1.4
		return
	turn_towards(_target, 1.5 * delta)
	_drift = _drift.lerp(facing() * HOVER_SPEED, 1.0 - exp(-2.0 * delta))
	velocity = _drift
	play("idle", 1.0, 0.3)


## Dwa ścierwa nie wiszą w tym samym miejscu.
func _keep_apart() -> void:
	if lying():
		return
	for e in world.enemies:
		if e != self and e is Meat and not e.lying():
			var gap := global_position - e.global_position
			if gap.length() < 1.1 and gap.length() > 0.01:
				velocity += gap.normalized() * (1.1 - gap.length()) * 2.5


## Trzepot mokrej skóry i muchy, tym głośniejsze, im bliżej.
func _buzz(delta: float, dist: float) -> void:
	_flap -= delta
	if _flap <= 0.0 and dist < 14.0:
		_flap = 0.55
		Sfx.play("flutter", -2.0 - dist * 1.6, randf_range(0.92, 1.1))


# ---------------------------------------------------------------- trafienia ---
func shot(damage: int, direction: Vector3) -> void:
	_burst(14, direction)
	Sfx.play("impact", -4.0, randf_range(1.0, 1.2))
	_suffer(damage, direction * 3.5, 0.25)


func cut(direction: Vector3) -> void:
	_burst(10, direction)
	Sfx.play("stab", -1.0, randf_range(1.0, 1.2))
	_suffer(1.0, direction * 2.5, 0.3)


func club(direction: Vector3, heavy: bool, share := 1.0) -> void:
	_burst(18 if heavy else 13, direction)
	Sfx.play_any("club", 3, 1.0)
	_suffer((3.0 if heavy else 1.6) * share, direction * (3.0 if heavy else 6.5) * share, 0.9 if heavy else 0.6)


func stab(direction: Vector3, blunt := false) -> void:
	_burst(18, Vector3.UP * 0.6 - direction * 0.3)
	Sfx.play("splat", -4.0, 1.2)
	if blunt:
		Sfx.play_any("club", 3, -2.0)
	if dead():
		play("twitch", 1.0, 0.0, true)
		return
	_life -= 4.0 if blunt else 2.0
	if _life <= 0.0:
		_expire()
	else:
		play("twitch", 1.0, 0.0, true)
		_timer = maxf(_timer, 0.5)
		Sfx.play("meat_hurt", -2.0)


func blast(damage: float, direction: Vector3, force: float) -> void:
	_burst(24 + int(26.0 * force), direction)
	Sfx.play("impact", 0.0, randf_range(0.75, 0.9))
	_suffer(damage, direction * (3.0 + 6.0 * force), 1.0)


func knock_over(direction: Vector3) -> void:
	_push = direction * 3.0


func _burst(amount: int, direction: Vector3) -> void:
	world.blood(bone_position("hips"), amount, direction)


## drops: szansa, że spadnie na ziemię, choć jeszcze żyje.
func _suffer(worth: float, push: Vector3, drops: float) -> void:
	if dead():
		return
	_life -= worth
	if lying():
		if state == State.FALLING:
			return
		if _life <= 0.0:
			_expire()
		else:
			rise()
		return
	_push = push
	if _life <= 0.0:
		_tumble(State.FALLING)
		Sfx.play("meat_screech", -2.0, randf_range(1.25, 1.4))
		_died()
	elif randf() < drops:
		_tumble(State.DROP)
		Sfx.play("meat_hurt", 0.0, randf_range(0.85, 1.0))
	else:
		state = State.HIT
		_timer = length_of("hit")
		play("hit", 1.0, 0.03, true)
		Sfx.play("meat_hurt", -1.0, randf_range(0.95, 1.15))


func _tumble(next: State) -> void:
	state = next
	_height += bone_position("hips").y - MID - _height
	_speed_up = randf_range(0.8, 1.8)
	play("tumble", 1.0, 0.03, true)


func _land() -> void:
	var over := state == State.FALLING
	state = State.DEAD if over else State.DOWN
	_timer = randf_range(1.3, 2.2)
	_height = 0.0
	play("splat", 1.0, 0.0, true)
	Sfx.play("splat", 1.0, randf_range(0.92, 1.08))
	_burst(26 if over else 12, Vector3.UP * 0.8)
	if over:
		world.pool_of_blood(global_position, 0.8, true)


## Koniec na ziemi.
func _expire() -> void:
	state = State.DEAD
	_died()
	_burst(20, Vector3.UP * 0.6)
	play("twitch", 1.0, 0.0, true)
	Sfx.play("meat_hurt", -3.0, 0.7)
	world.pool_of_blood(global_position, 0.8, true)


func perish() -> void:
	if not dead():
		_suffer(99.0, Vector3.ZERO, 1.0)


func go_home() -> void:
	super()
	state = State.HOVER
	_blocked = 1.0


func lying() -> bool:
	return state in [State.LURK, State.DROP, State.DOWN, State.FALLING, State.DEAD]


func getting_up() -> bool:
	return state == State.LIFT


func dead() -> bool:
	return state in [State.DEAD, State.FALLING]


func dangerous() -> bool:
	return not lying() and state != State.HOVER


func state_name() -> String:
	return State.keys()[state]
