class_name Player
extends Actor
## Bohater. Domyślnie sterowanie "czołgowe" jak w Resident Evil 2: lewo i prawo obracają postać.

enum State { FREE, AIM, RELOAD, GRABBED, PUSH, HURT, DEAD, SCRIPTED }

const WALK := 1.35
const RUN := 3.1
const BACK := 0.85
const TURN := 2.7
const MOVE_TURN := 9.0
const AIM_RANGE := 13.0

signal died
signal fired(origin: Vector3, direction: Vector3)

var state := State.FREE
var struggle := 0.0

var _timer := 0.0
var _cooldown := 0.0
var _turn_left := 0.0
var _last_phase := 0.0
var _move_basis := Basis.IDENTITY
var _last_input := Vector2.ZERO


func _physics_process(delta: float) -> void:
	_timer = maxf(0.0, _timer - delta)
	_cooldown = maxf(0.0, _cooldown - delta)
	velocity = Vector3.ZERO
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
	move_and_slide()
	position.y = 0.0
	animate(delta)
	_footsteps()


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
	velocity = facing() * speed
	if speed > WALK * 1.1:
		play("run" if not hurt else "limp", 1.0 if not hurt else speed / 0.75, 0.15)
	elif speed > 0.0:
		play("limp" if hurt else "walk", 1.0, 0.15)
	elif speed < 0.0:
		play("back", 1.0, 0.15)
	elif not Game.modern_controls and Input.get_axis("left", "right") != 0.0 or _turn_left > 0.0:
		play("walk", 0.75, 0.15)
	else:
		play("idle_hurt" if hurt else "idle", 1.0, 0.2)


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
		return
	var turn := Input.get_axis("left", "right")
	if turn != 0.0:
		yaw -= turn * TURN * 0.6 * delta
	elif _timer > 0.0:
		var target := world.closest_enemy(global_position, AIM_RANGE)
		if target:
			turn_towards(target.global_position, delta * 12.0)
	if _timer > 0.0 or _cooldown > 0.0:
		return
	play("aim_idle", 1.0, 0.1)
	if Input.is_action_just_pressed("reload"):
		_start_reload()
	elif Input.is_action_just_pressed("action"):
		if Game.loaded > 0:
			Game.loaded -= 1
			_cooldown = 0.55
			play("shoot", 1.0, 0.0, true)
			Sfx.play("gunshot", -1.0, randf_range(0.97, 1.03))
			fired.emit(muzzle(), facing())
		elif not _start_reload():
			_cooldown = 0.3
			Sfx.play("empty")


func muzzle() -> Vector3:
	return bone_position("hand.R") + facing() * 0.42 + Vector3(0, 0.04, 0)


func grab_start() -> void:
	state = State.GRABBED
	struggle = 0.0
	play("grabbed", 1.0, 0.08, true)


func grab_end() -> void:
	if state == State.GRABBED:
		state = State.PUSH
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
		var wood := absf(position.x) < 1.6 and position.z > 7.9
		Sfx.play_any("step_wood" if wood else "step_stone", 3, -5.0 if velocity.length() > 2.0 else -10.0)
	_last_phase = phase
