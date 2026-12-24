class_name Zombie
extends Actor
## Zombie: żeruje albo krąży po okolicy, człapie w stronę gracza, chwyta i gryzie.
## Bywa nieobliczalny: przyspiesza, rzuca się z bliska, a po kilku strzałach pada, ale nie zawsze na dobre.

enum State { FEEDING, RISING, WANDER, CHASE, LUNGE, BITE, HIT, COIL, LEAP, FALL, DOWN, DEAD }

const MODELS := ["zombie", "zombie2", "zombie3"]
const SPEED := 0.52
const RUSH := 1.55
const LEAP_SPEED := 4.3
const TURN := 1.5
const GRAB_RANGE := 0.92
const BITE_DAMAGE := 11
const SNATCH_DAMAGE := 6
const NOTICE := 7.5   # z tylu metrów zauważa gracza
const LOSE := 13.0    # powyżej tylu odpuszcza
const ROAM := 1.8
const SLUMP := 0.55   # o tyle ciało leży za miejscem, w którym zombie stał

var id := ""
var home := Vector3.ZERO
var state := State.FEEDING

var _life := randi_range(5, 8)   # strzały do śmierci
var _nerve := randi_range(3, 4)  # strzały do upadku
var _falls := 0
var _pace := randf_range(0.85, 1.25)
var _timer := 0.0
var _bite := 0.0
var _moan := 3.0
var _target := Vector3.ZERO
var _blocked := 0.0
var _mood := 1.0       # za ile sekund przyjdzie mu coś do głowy
var _rush := 0.0
var _halt := 0.0
var _rest := 0.0       # przerwa między skokami
var _on_back := true
var _lurks := false    # leży i czeka, aż gracz podejdzie
var _patience := 0.0
var _snatched := false


func _physics_process(delta: float) -> void:
	var player := world.player
	velocity = Vector3.ZERO
	var to_player := player.global_position - global_position
	to_player.y = 0.0
	var dist := to_player.length()
	if dist > World.AWAKE_RANGE:
		return
	_timer = maxf(0.0, _timer - delta)
	match state:
		State.FEEDING:
			if anim.current_animation != "turn_head":
				play("feed")
		State.RISING:
			if dist > 0.6 or _timer == 0.0:
				collision_layer = 4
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
				_chase(player, dist, delta)
		State.LUNGE:
			turn_towards(player.global_position, TURN * 1.6 * delta)
			velocity = facing() * (1.1 if dist > 0.62 else 0.0)
			if _timer == 0.0:
				if _can_grab(player, dist, GRAB_RANGE):
					_grab(player)
				else:
					state = State.CHASE
		State.COIL:
			turn_towards(player.global_position, 2.6 * delta)
			if _timer == 0.0:
				state = State.LEAP
				_timer = length_of("leap")
				play("leap", 1.0, 0.05, true)
		State.LEAP:
			velocity = facing() * LEAP_SPEED
			if _can_grab(player, dist, 0.85):
				_grab(player)
			elif _timer == 0.0:
				_trip()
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
		State.FALL:
			if _timer == 0.0:
				state = State.DOWN
				_timer = _patience
		State.DOWN:
			_lie(player, dist)
	var before := global_position
	move_and_slide()
	position.y = 0.0
	# przy płocie w końcu rezygnuje, a po chwili znów zaczyna się rozglądać
	if state == State.CHASE and velocity.length() > 0.1 and global_position.distance_to(before) < 0.25 * SPEED * delta:
		_blocked += delta
	else:
		_blocked = maxf(0.0, _blocked - delta * (0.5 if state == State.WANDER else 2.0))
	animate(delta)


func _chase(player: Player, dist: float, delta: float) -> void:
	_mood -= delta
	_rest = maxf(0.0, _rest - delta)
	_rush = maxf(0.0, _rush - delta)
	_halt = maxf(0.0, _halt - delta)
	var off := turn_towards(player.global_position, TURN * (1.8 if _rush > 0.0 else 1.0) * delta)
	if _mood <= 0.0:
		_mood = randf_range(0.6, 1.2)
		_decide(player, dist, off)
		if state != State.CHASE:
			return
	if _halt > 0.0:
		play("idle", 1.0, 0.25)
	elif _rush > 0.0:
		play("rush", 1.0, 0.15)
		velocity = facing() * RUSH * (1.0 if off < 1.0 else 0.4)
	else:
		play("walk", _pace, 0.3)
		velocity = facing() * SPEED * _pace * _gait() * (1.0 if off < 1.2 else 0.3)
	if dist < 1.25 and off < 0.5 and player.grace == 0.0 and player.state not in [Player.State.GRABBED, Player.State.PUSH]:
		state = State.LUNGE
		_halt = 0.0
		_timer = length_of("lunge")
		play("lunge", 1.0, 0.1, true)
		Sfx.play("zombie_attack", -2.0, randf_range(0.94, 1.05))


## Co jakiś czas robi coś, czego gracz się nie spodziewa.
func _decide(player: Player, dist: float, off: float) -> void:
	var busy := player.state in [Player.State.GRABBED, Player.State.PUSH, Player.State.SCRIPTED] or player.grace > 0.0
	var roll := randf()
	if dist > 1.3 and dist < 3.4 and off < 0.4 and _rest == 0.0 and not busy and roll < 0.5 and _clear_way(dist):
		state = State.COIL
		_rest = randf_range(4.0, 8.0)
		_timer = length_of("coil")
		play("coil", 1.0, 0.08, true)
		Sfx.play("zombie_scream", 0.0, randf_range(0.92, 1.1))
	elif dist > 2.2 and dist < 8.0 and roll < 0.30:
		_rush = randf_range(0.9, 2.2)
		Sfx.play("zombie_attack", -7.0, randf_range(0.75, 0.9))
	elif roll > 0.88:
		_halt = randf_range(0.4, 1.0)


func _clear_way(dist: float) -> bool:
	return not test_move(global_transform, facing() * maxf(0.2, dist - 0.8))


func _can_grab(player: Player, dist: float, reach: float) -> bool:
	return dist < reach and player.grace == 0.0 and facing().dot((player.global_position - global_position).normalized()) > 0.5 \
		and player.state not in [Player.State.DEAD, Player.State.PUSH, Player.State.GRABBED, Player.State.SCRIPTED]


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


# ------------------------------------------------------- upadek i wstawanie ---
func shot(damage: int) -> void:
	world.blood(aim_point() + Vector3(0, 0.15 if lying() else 1.3, 0) - facing() * 0.05, 12)
	if state == State.DEAD:
		return
	_life -= damage
	_nerve -= damage
	match state:
		State.FALL, State.DOWN:
			Sfx.play("zombie_hit", -6.0, randf_range(0.8, 0.95))
			if state == State.DOWN:
				play("twitch_back" if _on_back else "twitch_front", 1.0, 0.0, true)
			if _life <= 0 or randf() < 0.4:
				_die()
		State.FEEDING:
			rise()
		State.RISING:
			pass
		_:
			if _nerve <= 0 or _life <= 0 or state in [State.COIL, State.LEAP] or randf() < 0.05:
				if state == State.BITE:
					world.player.grab_end()
				_fall()
			else:
				Sfx.play("zombie_hit", -3.0, randf_range(0.92, 1.08))
				# trafienie nie zawsze go zatrzymuje, a czasem tylko rozjusza
				if state != State.BITE and randf() < 0.5:
					_stagger(length_of("hit"))
				elif state == State.CHASE and randf() < 0.35:
					_rush = randf_range(0.8, 1.6)


## Pada tak samo, czy to już koniec, czy tylko chwila przerwy. Gracz nie ma po czym poznać.
func _fall() -> void:
	_falls += 1
	_on_back = state != State.LEAP and randf() < 0.6
	_snatched = false
	collision_layer = 0
	collision_mask = 1
	play("death" if _on_back else "fall_front", 1.0, 0.05, true)
	Sfx.play("zombie_death", -1.0, randf_range(0.94, 1.05))
	get_tree().create_timer(0.85).timeout.connect(func() -> void: Sfx.play("thud", -3.0))
	world.enemy_fell(self)
	# pierwszy powalony w grze zawsze jeszcze wstaje
	var returns: bool = not Game.flags.get("riser", false) or randf() < [0.65, 0.4, 0.0][mini(_falls, 3) - 1]
	if _life <= 0 and _falls > 1 or not returns:
		_die()
		return
	Game.flags["riser"] = true
	state = State.FALL
	_timer = length_of(anim.current_animation)
	_life = maxi(_life, 2)
	_nerve = randi_range(2, 3)
	_lurks = randf() < 0.4
	_patience = randf_range(9.0, 20.0) if _lurks else (randf_range(0.6, 2.5) if randf() < 0.5 else randf_range(4.0, 9.0))


## Chybiony skok kończy się na twarzy, ale zombie szybko się zbiera.
func _trip() -> void:
	state = State.FALL
	_on_back = false
	_snatched = true
	collision_layer = 0
	collision_mask = 1
	play("leap_miss", 1.0, 0.05, true)
	Sfx.play("thud", -4.0)
	_timer = 0.4
	_lurks = false
	_patience = randf_range(0.3, 1.0)


func _die() -> void:
	state = State.DEAD
	Game.flags["dead_" + id] = true


func _lie(player: Player, dist: float) -> void:
	var near := global_position.distance_to(player.global_position) if not _on_back else player.global_position.distance_to(aim_point())
	if _lurks and near < 1.5:
		_lurks = false
		_timer = minf(_timer, randf_range(0.05, 0.5))
	if _timer > 0.0 or player.state == Player.State.DEAD:
		return
	if not _on_back and dist < 1.6 and dist > 0.5 and facing().dot((player.global_position - global_position).normalized()) > 0.7 and player.state in [Player.State.FREE, Player.State.AIM] and not _snatched:
		# łapie za kostkę, zanim wstanie
		_snatched = true
		play("snatch", 1.0, 0.0, true)
		Sfx.play("zombie_attack", 0.0, 1.15)
		player.damage(SNATCH_DAMAGE)
		_timer = length_of("snatch")
		return
	_get_up()


func _get_up() -> void:
	if _on_back:
		move_and_collide(-facing() * SLUMP)
	collision_mask = 5
	state = State.RISING
	_mood = randf_range(0.2, 0.9)
	_rest = randf_range(0.0, 3.0)
	var clip := "rise_back" if _on_back else "rise_front"
	var haste := randf_range(1.0, 1.45)
	_timer = length_of(clip) / haste
	play(clip, haste, 0.0, true)
	Sfx.play_any("zombie_idle", 2, 0.0)
	if global_position.distance_to(world.player.global_position) < 5.0:
		Sfx.play("sting", -9.0, 1.1)


## Punkt, w który celuje gracz: środek ciała na wysokości stóp.
func aim_point() -> Vector3:
	return global_position - facing() * (SLUMP + 0.35) if lying() and _on_back else (global_position + facing() * 0.35 if lying() else global_position)


func standing() -> bool:
	return state not in [State.FALL, State.DOWN, State.DEAD]


func lying() -> bool:
	return not standing()


func dangerous() -> bool:
	return state not in [State.DEAD, State.FALL, State.DOWN, State.FEEDING, State.WANDER]
