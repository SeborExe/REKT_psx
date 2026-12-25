class_name Player
extends Actor
## Bohater. Domyślnie sterowanie "czołgowe" jak w Resident Evil 2: lewo i prawo obracają postać.

enum State { FREE, AIM, RELOAD, GRABBED, PUSH, HURT, DEAD, SCRIPTED }

const WALK := 1.35
const RUN := 3.1
const BACK := 0.85
const TURN := 2.7
const MOVE_TURN := 9.0
const SPEED_UP := 9.0       # metry na sekundę kwadrat
const SLOW_DOWN := 14.0
const AIM_RANGE := 13.0
const AUTO_RANGE := 7.0    # do tylu metrów broń sama trzyma się celu
const BODY_RANGE := 2.2    # z tak bliska można celować w leżące ciało

signal died
signal fired(origin: Vector3, direction: Vector3, target: Zombie)

var state := State.FREE
var struggle := 0.0
var grace := 0.0           # chwila spokoju po wyrwaniu się z uścisku

var _timer := 0.0
var _cooldown := 0.0
var _turn_left := 0.0
var _last_phase := 0.0
var _move_basis := Basis.IDENTITY
var _last_input := Vector2.ZERO
var _target: Zombie
var _manual := 0.0         # gracz sam obraca bronią, więc celowanie na chwilę odpuszcza
var _queued := 0.0         # strzał wciśnięty odrobinę za wcześnie
var _pitch := 0.0          # pochylenie broni ku leżącym i czołgającym się
var _speed := 0.0
var _wedged := 0.0


func _physics_process(delta: float) -> void:
	_timer = maxf(0.0, _timer - delta)
	_cooldown = maxf(0.0, _cooldown - delta)
	grace = maxf(0.0, grace - delta)
	velocity = Vector3.ZERO
	if state != State.FREE:
		_speed = 0.0
	match state:
		State.FREE: _free(delta)
		State.AIM: _aim(delta)
		State.RELOAD:
			play("reload")
			if _timer == 0.0:
				Game.reload()
				state = State.AIM if Input.is_action_pressed("aim") else State.FREE
		State.GRABBED:
			play("grabbed")
			for a in ["action", "left", "right", "forward", "back", "aim"]:
				if Input.is_action_just_pressed(a):
					struggle += 1.0
		State.PUSH, State.HURT:
			if _timer == 0.0:
				state = State.FREE
	var before := position
	move_and_slide()
	position.y = 0.0
	_unwedge(before, delta)
	_tilt(delta)
	animate(delta)
	_footsteps()


## Ostatnia deska ratunku: jeśli gracz chce iść, a nie może ruszyć w żadną stronę, przestawia go na najbliższe wolne miejsce.
func _unwedge(before: Vector3, delta: float) -> void:
	_wedged = _wedged + delta if velocity.length() > 0.1 and position.distance_to(before) < 0.001 else 0.0
	if _wedged < 0.4:
		return
	_wedged = 0.0
	for i in 8:
		if not test_move(global_transform, Vector3(0.12, 0, 0).rotated(Vector3.UP, i * PI / 4.0)):
			return
	var spot := world.free_spot(position)
	if spot != Vector3.INF:
		position = spot


func _free(delta: float) -> void:
	gun.visible = Game.has("revolver")
	if Input.is_action_pressed("aim") and gun.visible:
		_start_aim()
		return
	if Input.is_action_just_pressed("reload") and _start_reload():
		return
	if Input.is_action_just_pressed("turn_around") and _turn_left == 0.0:
		_turn_left = PI
	if _turn_left > 0.0:
		var step := minf(_turn_left, delta * 9.0)
		_turn_left -= step
		yaw += step
	var hurt := Game.condition() == 2
	var speed := 0.0
	if Game.modern_controls:
		speed = _modern_input(delta, hurt)
	else:
		speed = _tank_input(delta, hurt)
	_speed = move_toward(_speed, speed, (SPEED_UP if absf(speed) > absf(_speed) else SLOW_DOWN) * delta)
	velocity = facing() * _speed
	if _speed > WALK * 1.15 and not hurt:
		play("run", clampf(_speed / RUN, 0.75, 1.0) * 0.9, 0.18)
	elif _speed > 0.15:
		play("limp" if hurt else "walk", _speed / 0.6 if hurt else maxf(_speed / WALK, 0.6), 0.18)
	elif _speed < -0.1:
		play("back", 1.0, 0.18)
	elif not Game.modern_controls and Input.get_axis("left", "right") != 0.0 or _turn_left > 0.0:
		play("turn", 1.0, 0.15)
	else:
		play("idle_hurt" if hurt else "idle", 1.0, 0.25)


func _tank_input(delta: float, hurt: bool) -> float:
	yaw -= Input.get_axis("left", "right") * TURN * delta
	if Input.is_action_pressed("forward"):
		if Input.is_action_pressed("run"):
			return 1.7 if hurt else RUN
		return 0.75 if hurt else WALK
	if Input.is_action_pressed("back"):
		return -BACK
	return 0.0


## Ruch względem kamery. Po cięciu kierunek zostaje ten sam, dopóki gracz nie zmieni wychylenia.
func _modern_input(delta: float, hurt: bool) -> float:
	var v := Input.get_vector("left", "right", "forward", "back")
	if v.length() < 0.2:
		_last_input = Vector2.ZERO
		return 0.0
	if _last_input == Vector2.ZERO or absf(_last_input.angle_to(v)) > 0.5:
		_last_input = v
		_move_basis = world.camera.global_basis
	var right := _move_basis.x
	var ahead := Vector3.UP.cross(right)
	var dir := (right * v.x - ahead * v.y).normalized()
	var diff := turn_towards(global_position + dir, MOVE_TURN * delta)
	if diff > 1.9:
		return 0.01
	if Input.is_action_pressed("run"):
		return 1.7 if hurt else RUN
	return 0.75 if hurt else WALK


func _start_aim() -> void:
	state = State.AIM
	play("aim", 1.0, 0.1, true)
	_timer = length_of("aim")


func _start_reload() -> bool:
	if not Game.has("revolver") or Game.loaded == Game.CYLINDER or not Game.has("ammo"):
		return false
	state = State.RELOAD
	_timer = length_of("reload")
	play("reload", 1.0, 0.1, true)
	Sfx.play("reload", -4.0)
	return true


func _aim(delta: float) -> void:
	if not Input.is_action_pressed("aim") and _cooldown == 0.0:
		state = State.FREE
		_target = null
		_queued = 0.0
		return
	_queued = maxf(0.0, _queued - delta)
	if Input.is_action_just_pressed("action"):
		_queued = 0.3
	var turn := Input.get_axis("left", "right")
	_manual = 0.35 if turn != 0.0 else maxf(0.0, _manual - delta)
	if turn != 0.0:
		yaw -= turn * TURN * 0.6 * delta
	var ready_to_fire := _track(delta)
	if _timer > 0.0 or _cooldown > 0.0:
		return
	play("aim_idle", 1.0, 0.1)
	if Input.is_action_just_pressed("reload"):
		_start_reload()
	elif _queued > 0.0 and ready_to_fire:
		_queued = 0.0
		if Game.loaded > 0:
			Game.loaded -= 1
			_cooldown = 0.55
			play("shoot", 1.0, 0.0, true)
			kick("chest", Vector3.UP, -facing() + global_basis.x * randf_range(-0.6, 0.6), 1.6)
			kick("head", Vector3.UP, -facing(), -2.0)
			Sfx.play("gunshot", -1.0, randf_range(0.97, 1.03))
			fired.emit(muzzle(), facing(), _target)
		elif not _start_reload():
			_cooldown = 0.3
			Sfx.play("empty")


## Broń sama trzyma się bliskiego celu, a przy podnoszeniu obraca się też do dalszego.
## Leżące ciała liczą się tylko z bardzo bliska i tak samo, czy zombie nie żyje, czy udaje.
## Zwraca, czy lufa patrzy już mniej więcej na cel.
func _track(delta: float) -> bool:
	_target = null
	if _manual > 0.0:
		return true
	_target = world.closest_enemy(global_position, AIM_RANGE if _timer > 0.0 else AUTO_RANGE)
	if _target == null:
		_target = world.closest_body(global_position, facing(), BODY_RANGE)
	if _target == null:
		return true
	return turn_towards(_target.aim_point(), delta * 12.0) < 0.12


## Pochyla ręce i głowę ku celowi: do stojącego odrobinę, do leżącego albo czołgającego się mocno.
func _tilt(delta: float) -> void:
	var want := 0.0
	if state == State.AIM and _target:
		want = clampf(atan2(0.15 if _target.upright() else 1.2, _target.aim_point().distance_to(global_position)), 0.0, 0.8)
	_pitch = move_toward(_pitch, want, delta * 4.0)
	bend("arm.L", Vector3(_pitch * 0.85, 0, 0))
	bend("arm.R", Vector3(_pitch * 0.9, 0, 0))
	bend("chest", Vector3(_pitch * 0.12, 0, 0))
	bend("head", Vector3(_pitch * 0.45, 0, 0))


func muzzle() -> Vector3:
	return bone_position("hand.R") + (facing() * cos(_pitch) + Vector3.DOWN * sin(_pitch)) * 0.42 + Vector3(0, 0.04, 0)


func grab_start() -> void:
	state = State.GRABBED
	struggle = 0.0
	play("grabbed", 1.0, 0.08, true)


func grab_end() -> void:
	if state == State.GRABBED:
		state = State.PUSH
		grace = 1.6
		_timer = length_of("push")
		play("push", 1.0, 0.05, true)


func damage(amount: int, stagger := true) -> void:
	if state == State.DEAD:
		return
	Game.hp = maxi(0, Game.hp - amount)
	if Game.hp == 0:
		state = State.DEAD
		play("death", 1.0, 0.1, true)
		Sfx.play("hero_death")
		died.emit()
		return
	Sfx.play("hero_hurt", -3.0, randf_range(0.94, 1.06))
	if stagger:
		state = State.HURT
		_timer = length_of("hurt")
		play("hurt", 1.0, 0.05, true)


func _footsteps() -> void:
	if velocity.length() < 0.1 or anim.current_animation not in ["walk", "run", "limp", "back"]:
		_last_phase = 0.25
		return
	var phase := fposmod(anim.current_animation_position / anim.current_animation_length, 1.0)
	if (_last_phase > 0.75 and phase < 0.5) or (_last_phase < 0.5 and phase >= 0.5):
		var wood := world.on_wood(position)
		Sfx.play_any("step_wood" if wood else "step_stone", 3, -5.0 if velocity.length() > 2.0 else -10.0)
	_last_phase = phase
