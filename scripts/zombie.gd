class_name Zombie
extends Actor
## Zombie: żeruje albo krąży po okolicy, człapie w stronę gracza, chwyta i gryzie.

enum State { FEEDING, RISING, WANDER, CHASE, LUNGE, BITE, HIT, DEAD }

const SPEED := 0.52
const TURN := 1.5
const GRAB_RANGE := 0.92
const BITE_DAMAGE := 11
const HP := 5
const NOTICE := 7.5   # z tylu metrów zauważa gracza
const LOSE := 13.0    # powyżej tylu odpuszcza
const ROAM := 1.8

var id := ""
var home := Vector3.ZERO
var state := State.FEEDING
var hp := HP

var _timer := 0.0
var _bite := 0.0
var _moan := 3.0
var _target := Vector3.ZERO
var _blocked := 0.0


func _physics_process(delta: float) -> void:
	var player := world.player
	_timer = maxf(0.0, _timer - delta)
	velocity = Vector3.ZERO
	var to_player := player.global_position - global_position
	to_player.y = 0.0
	var dist := to_player.length()
	if dist > World.AWAKE_RANGE:
		return
	match state:
		State.FEEDING:
			if anim.current_animation != "turn_head":
				play("feed")
		State.RISING:
			if _timer == 0.0:
				state = State.CHASE
		State.WANDER:
			_moans(delta)
			_roam(delta)
			if dist < NOTICE and player.state != Player.State.DEAD and _blocked <= 0.0 and world.sees(global_position + Vector3.UP, player.global_position + Vector3.UP):
				state = State.CHASE
		State.CHASE:
			_moans(delta)
			if dist > LOSE or _blocked > 5.0:
				state = State.WANDER
				home = global_position
				_target = home
			elif player.state == Player.State.DEAD:
				play("idle", 1.0, 0.3)
			else:
				var off := turn_towards(player.global_position, TURN * delta)
				play("walk", 1.0, 0.3)
				velocity = facing() * SPEED * _gait() * (1.0 if off < 1.2 else 0.3)
				if dist < 1.25 and off < 0.5 and player.state not in [Player.State.GRABBED, Player.State.PUSH]:
					state = State.LUNGE
					_timer = length_of("lunge")
					play("lunge", 1.0, 0.1, true)
					Sfx.play("zombie_attack", -2.0, randf_range(0.94, 1.05))
		State.LUNGE:
			turn_towards(player.global_position, TURN * 1.6 * delta)
			velocity = facing() * (1.1 if dist > 0.62 else 0.0)
			if _timer == 0.0:
				if dist < GRAB_RANGE and facing().dot(to_player.normalized()) > 0.6 and player.state not in [Player.State.DEAD, Player.State.PUSH]:
					_grab(player)
				else:
					state = State.CHASE
		State.BITE:
			turn_towards(player.global_position, 6.0 * delta)
			player.turn_towards(global_position, 9.0 * delta)
			_bite -= delta
			if _bite <= 0.0:
				_bite = length_of("bite")
				Sfx.play("bite", -2.0, randf_range(0.9, 1.1))
				world.blood(global_position.lerp(player.global_position, 0.6) + Vector3(0, 1.42, 0), 7)
				player.damage(BITE_DAMAGE, false)
			if player.state == Player.State.DEAD:
				state = State.CHASE
			elif _timer == 0.0 or player.struggle >= 9.0:
				player.grab_end()
				_stagger(1.0)
		State.HIT:
			if _timer > length_of("hit") * 0.45:
				velocity = -facing() * 0.8
			if _timer == 0.0:
				state = State.CHASE
	var before := global_position
	move_and_slide()
	position.y = 0.0
	# przy płocie w końcu rezygnuje, a po chwili znów zaczyna się rozglądać
	if state == State.CHASE and velocity.length() > 0.1 and global_position.distance_to(before) < 0.25 * SPEED * delta:
		_blocked += delta
	else:
		_blocked = maxf(0.0, _blocked - delta * (0.5 if state == State.WANDER else 2.0))
	animate(delta)


func _roam(delta: float) -> void:
	if _timer > 0.0:
		play("idle", 1.0, 0.3)
		return
	var to := _target - global_position
	to.y = 0.0
	if to.length() < 0.3 or _target == Vector3.ZERO or get_slide_collision_count() > 0:
		_target = home + Vector3(randf_range(-ROAM, ROAM), 0, randf_range(-ROAM, ROAM))
		_timer = randf_range(1.5, 4.5)
		return
	var off := turn_towards(_target, TURN * delta)
	play("walk", 0.8, 0.3)
	velocity = facing() * SPEED * 0.7 * _gait() * (1.0 if off < 1.0 else 0.2)


## Strzał słychać z daleka.
func hear() -> void:
	if state == State.WANDER:
		state = State.CHASE
		_blocked = 0.0


## Człapanie: przyspiesza na zdrowej nodze, zwalnia na ciągniętej.
func _gait() -> float:
	return 1.0 + 0.45 * sin(anim.current_animation_position / anim.current_animation_length * TAU * 2.0)


func _moans(delta: float) -> void:
	_moan -= delta
	if _moan <= 0.0:
		_moan = randf_range(3.5, 7.0)
		var d := global_position.distance_to(world.player.global_position)
		Sfx.play_any("zombie_idle", 2, -4.0 - minf(d, 20.0) * 0.8)


func rise() -> void:
	state = State.RISING
	_timer = length_of("rise")
	play("rise", 1.0, 0.0, true)


func _grab(player: Player) -> void:
	state = State.BITE
	_timer = 2.1
	_bite = 0.35
	play("bite", 1.0, 0.1, true)
	player.grab_start()


func _stagger(seconds: float) -> void:
	state = State.HIT
	_timer = seconds
	play("hit", length_of("hit") / seconds, 0.05, true)


func shot(damage: int) -> void:
	if state == State.DEAD:
		return
	hp -= damage
	world.blood(global_position + Vector3(0, 1.3, 0) - facing() * 0.05, 12)
	if hp <= 0:
		state = State.DEAD
		collision_layer = 0
		collision_mask = 1
		play("death", 1.0, 0.05, true)
		Sfx.play("zombie_death", -1.0)
		get_tree().create_timer(0.85).timeout.connect(func() -> void: Sfx.play("thud", -3.0))
		world.enemy_died(self)
	elif state == State.FEEDING:
		rise()
	elif state in [State.WANDER, State.CHASE, State.LUNGE, State.HIT]:
		Sfx.play("zombie_hit", -3.0, randf_range(0.92, 1.08))
		_stagger(length_of("hit"))


func alive() -> bool:
	return state != State.DEAD


func dangerous() -> bool:
	return state not in [State.DEAD, State.FEEDING, State.WANDER]
