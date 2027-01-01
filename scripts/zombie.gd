class_name Zombie
extends Enemy
## Zombie: żeruje albo krąży po okolicy, człapie w stronę gracza, chwyta i gryzie.
## Bywa nieobliczalny: przyspiesza, rzuca się z bliska, a po kilku strzałach pada, ale nie zawsze na dobre.
## Kula szarpie tą częścią ciała, w którą trafiła, a czasem odrywa rękę albo nogę. Bez nogi zombie się czołga.

enum State { FEEDING, RISING, WANDER, CHASE, LUNGE, BITE, HIT, COIL, LEAP, FALL, DOWN, ROLL, CRAWL, DEAD, WAIT }

const MODELS := ["zombie", "zombie2", "zombie3", "zombie4", "zombie5"]
const SPEED := 0.52
const RUSH := 1.55
const LEAP_SPEED := 4.3
const TURN := 1.5
const GRAB_RANGE := 0.92
const BITE_DAMAGE := 9
const SNATCH_DAMAGE := 6
const NOTICE := 7.5   # z tylu metrów zauważa gracza
const LOSE := 13.0    # powyżej tylu odpuszcza
const SLUMP := 0.55   # o tyle ciało leży za miejscem, w którym zombie stał
const CREEP := 0.42
const REACH := 0.45   # czołgający się ma środek pod klatką piersiową, a leżący pod biodrami
const TEAR := 0.12    # szansa, że trafiona ręka albo noga odpadnie; rośnie z każdym trafieniem
const KNOCK := 0.12   # szansa, że zwykły strzał zwali go na chwilę z nóg
const CUT := 0.5      # tyle strzałów warte jest cięcie nożem, a pchnięcie w leżącego dwa razy tyle
const CLUB := 0.75    # zamach rurą
const HEAVY := 1.7    # cios rurą znad głowy
const CHOP := 1.2     # siekiera
const HEW := 2.7      # siekiera znad głowy

var state := State.FEEDING
var haste := 1.0       # ile razy jest szybszy od zwykłego zombie
var tough := false     # nie ginie od śrutu tylko dlatego, że właśnie wstawał

var _falls := 0
var _pace := randf_range(0.85, 1.25)
var _bite := 0.0
var _mood := 1.0       # za ile sekund przyjdzie mu coś do głowy
var _rush := 0.0
var _halt := 0.0
var _rest := 0.0       # przerwa między skokami
var _on_back := true
var _slump := SLUMP    # o ile leżące ciało jest za jego miejscem
var _called := 0.0     # przez ile sekund idzie za wołaniem, omijając ściany
var _lurks := false    # leży i czeka, aż gracz podejdzie
var _corpse := false   # naprawdę leży jak martwy: podniesie go dopiero wołanie Niemego
var _patience := 0.0
var _snatched := false
var _kneels := "feed"      # co robi na klęczkach: żeruje albo się modli
var _flight := 0.0         # przez ile sekund leci odrzucony śrutem
var _wounds := {}          # kończyna: ile razy trafiona
var _claw := 0.0           # przerwa między atakami z ziemi
var _strike := 0.0


func _init() -> void:
	_life = float(randi_range(5, 8))
	_nerve = float(randi_range(3, 4))


func begin(mode: String) -> void:
	match mode:
		"still":
			state = State.WAIT
			wakes = 2.7
			play("idle", 0.6)
		"feed", "pray":
			state = State.FEEDING
			wakes = 3.2
			_kneels = mode
			play(mode)
		"lurk", "corpse":
			_go_down(true, true)
			state = State.DOWN
			_lurks = true
			_corpse = mode == "corpse"
			_timer = INF
			play("death")
			anim.seek(length_of("death"), true)
			return
		_:
			state = State.WANDER
			play("idle")
	anim.seek(randf(), true)


func provoke() -> void:
	if state == State.FEEDING:
		rise()
	elif state == State.WAIT:
		state = State.CHASE
		_mood = randf_range(0.8, 2.0)
		Sfx.play_any("zombie_idle", 2)


func follow() -> void:
	super()
	if state == State.WANDER:
		state = State.CHASE
	_blocked = 0.0


func _physics_process(delta: float) -> void:
	var player := world.player
	velocity = Vector3.ZERO
	var to_player := player.global_position - global_position
	to_player.y = 0.0
	var dist := to_player.length()
	if minf(dist, global_position.distance_to(world.camera.global_position)) > World.AWAKE_RANGE:
		return
	_timer = maxf(0.0, _timer - delta)
	match state:
		State.FEEDING:
			if anim.current_animation not in ["turn_head", "pray_turn"]:
				play(_kneels)
			if dist < wakes and not world.unseen and player.state != Player.State.SCRIPTED:
				rise()
		State.WAIT:
			_moans(delta)
			if dist < wakes and not world.unseen and player.state != Player.State.SCRIPTED:
				provoke()
		State.RISING:
			if dist > 0.6 or _timer == 0.0:
				collision_layer = 4
			if _timer == 0.0:
				state = State.CHASE
		State.WANDER:
			_moans(delta)
			_roam(delta)
			# zrezygnowany znów rusza dopiero po chwili, chyba że gracz przechodzi tuż obok
			if (_blocked <= 0.0 or dist < 2.0) and _notices(dist, NOTICE):
				state = State.CHASE
				_blocked = 0.0
		State.CHASE:
			_moans(delta)
			if (dist > LOSE or _blocked > 5.0) and _called <= 0.0 or world.unseen:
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
					if _armless():
						Sfx.play("bite", -2.0)
						player.damage(SNATCH_DAMAGE)
						state = State.CHASE
					else:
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
			if _can_grab(player, dist, 0.85) and not _armless():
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
				player.grime.splash(player.global_position + Vector3(0, 1.42, 0), 9)
				player.damage(BITE_DAMAGE, false)
			if player.state == Player.State.DEAD:
				state = State.CHASE
			elif _timer == 0.0 or player.struggle >= 9.0:
				# kto szybko się wyrwie, ten przewraca napastnika i ma chwilę na ucieczkę
				var won := player.struggle >= 9.0 and player.state != Player.State.DEAD
				player.grab_end()
				_push = -facing() * 2.0
				if won:
					_fall(-facing(), true)
					_patience = randf_range(1.0, 2.2)
				else:
					_stagger("hit", 1.0)
		State.HIT:
			if _timer == 0.0:
				state = State.CHASE
		State.FALL:
			if _timer == 0.0:
				state = State.DOWN
				_timer = _patience
		State.DOWN:
			_lie(player, dist)
		State.ROLL:
			if _timer == 0.0:
				# po przewrocie głowa jest z drugiej strony, więc zombie odwraca się razem z układem
				position -= facing() * SLUMP
				yaw += PI
				_start_crawl()
		State.CRAWL:
			_crawl(player, dist, delta)
	velocity += _push
	_flight = maxf(0.0, _flight - delta)
	_push *= exp((-2.2 if _flight > 0.0 else -9.0) * delta)
	if _flight > 0.0:
		_bowl_over()
	var before := global_position
	move_and_slide()
	position.y = 0.0
	# przy płocie w końcu rezygnuje, a po chwili znów zaczyna się rozglądać
	if state == State.CHASE and velocity.length() > 0.1 and global_position.distance_to(before) < 0.25 * SPEED * delta:
		_blocked += delta
	elif _detour == 0.0:
		_blocked = maxf(0.0, _blocked - delta * (0.5 if state == State.WANDER else 2.0))
	animate(delta)


func _chase(player: Player, dist: float, delta: float) -> void:
	_mood -= delta
	_rest = maxf(0.0, _rest - delta)
	_rush = maxf(0.0, _rush - delta)
	_halt = maxf(0.0, _halt - delta)
	_detour = maxf(0.0, _detour - delta)
	if _detour == 0.0 and _blocked > 0.6:
		_detour = randf_range(0.8, 1.6)
		_way = [-1.0, 1.0].pick_random()
	_called = maxf(0.0, _called - delta)
	var goal := _way_to(player.global_position, delta) if _called > 0.0 else player.global_position
	if _detour > 0.0:
		goal = global_position + (goal - global_position).rotated(Vector3.UP, 1.2 * _way)
	var off := turn_towards(goal, TURN * haste * (1.8 if _rush > 0.0 else 1.0) * delta)
	if _mood <= 0.0:
		_mood = randf_range(0.6, 1.2)
		_decide(player, dist, off)
		if state != State.CHASE:
			return
	if _halt > 0.0:
		play("idle", 1.0, 0.25)
	elif _rush > 0.0:
		play("rush", haste, 0.15)
		velocity = facing() * RUSH * haste * (1.0 if off < 1.0 else 0.4)
	else:
		play("walk", _pace * haste, 0.3)
		velocity = facing() * SPEED * _pace * haste * _gait() * (1.0 if off < 1.2 else 0.3)
	if dist < 1.25 and off < 0.5 and _detour == 0.0 and player.grace == 0.0 and player.state not in [Player.State.GRABBED, Player.State.PUSH]:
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


func _can_grab(player: Player, dist: float, reach: float) -> bool:
	return dist < reach and _open(player) and _ahead(player) > 0.5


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


func hear() -> void:
	if state == State.WANDER:
		state = State.CHASE
		_blocked = 0.0
	elif wakes > 0.0:
		provoke()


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
	play("rise", 1.0, 0.3, true)


func _grab(player: Player) -> void:
	state = State.BITE
	_timer = 2.1
	_bite = 0.35
	play("bite", 1.0, 0.1, true)
	player.grab_start()


func _stagger(clip: String, seconds: float) -> void:
	state = State.HIT
	_timer = seconds
	play(clip, length_of(clip) / seconds, 0.04, true)


# ---------------------------------------------------------------- trafienia ---
## direction: kierunek lotu kuli.
func shot(damage: int, direction: Vector3) -> void:
	var part := _pick_part()
	var at := _wound(part)
	world.wound(at, 14, direction)
	Sfx.play("impact", -5.0, randf_range(0.9, 1.15))
	_jolt(part, at, direction, 1.0 + 0.4 * (damage - 1))
	var torn := part in LIMBS and randf() < _tear_chance(part, damage)
	if torn:
		_tear(part, direction)
	if state == State.DEAD:
		return
	_push = direction * (1.1 if lying() or crawling() else 2.0 + 0.9 * (damage - 1))
	_life -= damage
	_nerve -= damage
	match state:
		State.FALL, State.DOWN, State.ROLL:
			Sfx.play("zombie_hit", -6.0, randf_range(0.8, 0.95))
			if state == State.DOWN:
				_writhe()
			if state != State.ROLL and (_life <= 0 or randf() < 0.4):
				_die()
		State.CRAWL:
			Sfx.play("zombie_hit", -3.0, randf_range(0.85, 1.0))
			if _life <= 0:
				_end_crawl()
		State.FEEDING:
			rise()
		State.RISING:
			if _half_risen():
				if _life <= 0 or _legless():
					_drop_back()
			elif _legless():
				_topple(part, direction)
		_:
			if state == State.BITE and (torn or _nerve <= 0 or _life <= 0):
				world.player.grab_end()
			if torn and _legless():
				_topple(part, direction)
			elif _nerve <= 0 or _life <= 0 or state in [State.COIL, State.LEAP]:
				_fall(direction)
			elif state != State.BITE and randf() < KNOCK * damage:
				_fall(direction, true)
			else:
				Sfx.play("zombie_hit", -3.0, randf_range(0.92, 1.08))
				# trafienie nie zawsze go zatrzymuje, a czasem tylko rozjusza
				if state != State.BITE and (torn or damage > 1 or randf() < 0.55):
					_stagger(_hit_clip(part, direction), randf_range(0.62, 0.85))
				elif state == State.CHASE and randf() < 0.35:
					_rush = randf_range(0.8, 1.6)


## Cios rurą: prawie zawsze zatrzymuje, a znad głowy często od razu powala. share: ile siły zostało na tego zombie.
func club(direction: Vector3, heavy: bool, share := 1.0) -> void:
	var part := "head" if heavy or randf() < 0.3 else ["chest", "arm.L", "arm.R"].pick_random() as String
	if part in _torn:
		part = "chest"
	var at := _wound(part)
	world.wound(at, int((18 if heavy else 11) * share), direction)
	Sfx.play_any("club", 3, 0.0 if heavy else -3.0)
	_jolt(part, at, direction, (1.35 if heavy else 0.95) * share)
	_push = direction * (2.6 if heavy else 1.9) * share
	_suffer(part, direction, (HEAVY if heavy else CLUB) * share, 0.85 if heavy else 0.12, 0.72 * share)


## Rąbnięcie siekierą: mocniejsze od rury i potrafi odrąbać rękę.
func chop(direction: Vector3, heavy: bool) -> void:
	var arms := ["arm.L", "arm.R"].filter(func(l: String) -> bool: return l not in _torn)
	var part: String = "head" if randf() < 0.25 else "chest"
	if arms and randf() < 0.6:
		part = arms.pick_random()
	var at := _wound(part)
	world.wound(at, 24 if heavy else 15, direction)
	Sfx.play_any("chop", 2)
	_jolt(part, at, direction, 1.4 if heavy else 1.0)
	if part in LIMBS and randf() < (0.5 if heavy else 0.18):
		_tear(part, direction)
	if state == State.DEAD:
		return
	_push = direction * (2.0 if heavy else 1.4)
	_suffer(part, direction, HEW if heavy else CHOP, 0.6 if heavy else 0.08, 0.75)


## Cięcie nożem: rzadko kogoś zatrzyma, ale po kilku nogi się uginają.
func cut(direction: Vector3) -> void:
	var part := "head" if randf() < 0.2 else ["chest", "chest", "arm.L", "arm.R"].pick_random() as String
	if part in _torn:
		part = "chest"
	var at := _wound(part)
	world.wound(at, 8, direction)
	Sfx.play("stab", -3.0, randf_range(1.0, 1.2))
	_jolt(part, at, direction, 0.45)
	_push = direction * 0.7
	_suffer(part, direction, CUT, 0.0, 0.3)


## Skutek ciosu bronią białą. fells: szansa, że zwali z nóg od razu, stops: że zatrzyma.
func _suffer(part: String, direction: Vector3, worth: float, fells: float, stops: float) -> void:
	_life -= worth
	_nerve -= worth
	if crawling():
		Sfx.play("zombie_hit", -4.0, randf_range(0.85, 1.0))
		if _life <= 0.0:
			_end_crawl()
	elif state == State.FEEDING:
		rise()
	elif state == State.BITE:
		return
	elif state == State.RISING:  # kto właśnie wstaje, tego łatwo posłać z powrotem na ziemię
		if _life <= 0.0 or worth >= HEAVY or randf() < maxf(0.6, fells):
			if _half_risen():
				_drop_back()
			else:
				_fall(direction, _life > 0.0)
	elif _nerve <= 0.0 or _life <= 0.0:
		_fall(direction)
	elif randf() < fells:
		_fall(direction, true)
	else:
		Sfx.play("zombie_hit", -8.0, randf_range(0.95, 1.15))
		if randf() < stops:
			_stagger(_hit_clip(part, direction), randf_range(0.5, 0.65) + 0.3 * maxf(0.0, worth - CUT))
		elif state == State.WAIT or state == State.WANDER:
			state = State.CHASE


## Pchnięcie nożem albo cios rurą z góry. Najtańszy sposób, żeby leżący już nie wstał.
func stab(direction: Vector3, blunt := false) -> void:
	var part := hit_part if hit_part not in _torn else "chest"
	hit_part = "chest"
	var at := _wound(part)
	world.wound(at, 16, Vector3.UP * 0.4 - direction * 0.4)
	if blunt:
		Sfx.play_any("club", 3)
	else:
		Sfx.play("stab", 0.0, randf_range(0.85, 1.0))
	_jolt(part, at, Vector3.DOWN, 0.9 if blunt else 0.5)
	if state == State.DEAD:
		return
	_life -= HEAVY if blunt else CUT * 2.0
	if crawling():
		Sfx.play("zombie_hit", -4.0, randf_range(0.85, 1.0))
		if _life <= 0.0:
			_end_crawl()
		return
	_lurks = false
	if state == State.DOWN:
		_writhe()
	if state != State.ROLL and (_life <= 0.0 or randf() < (0.8 if blunt else 0.5)):
		Sfx.play("zombie_death", -9.0, randf_range(0.75, 0.85))  # tym razem słychać, że to koniec
		_die()
	else:
		Sfx.play("zombie_hit", -5.0, randf_range(0.8, 0.95))


## Śrut z dwururki. damage: ile strzałów z rewolweru jest warta ta część ładunku, force: 1 to pełny ładunek z bliska.
## Z bliska zombie odlatuje do tyłu, z daleka tylko się zatacza.
func blast(damage: float, direction: Vector3, force: float) -> void:
	for part: String in ["chest", _pick_part()]:
		var at := _wound(part)
		world.wound(at, 16 + int(20.0 * force), direction, 0.036 + 0.02 * force)
		_jolt(part, at, direction, 1.0 + force)
	Sfx.play("impact", -1.0, randf_range(0.7, 0.85))
	var limbs := LIMBS.filter(func(l: String) -> bool: return l not in _torn)
	if limbs and randf() < 0.55 * force:
		_tear(limbs.pick_random(), direction)
	if state == State.DEAD:
		return
	if state == State.BITE:
		world.player.grab_end()
	_life -= damage
	_nerve -= damage
	if lying():
		_push = direction * (1.0 + 2.0 * force)
		if state == State.DOWN:
			_writhe()
		if state != State.ROLL and (_life <= 0.0 or randf() < 0.4 + 0.5 * force):
			_die()
	elif _half_risen():
		_push = direction * (1.0 + 2.0 * force)
		if not tough and randf() < 0.4 + 0.5 * force:
			_life = 0.0
		_drop_back()
	elif crawling():
		_push = direction * (1.0 + 3.0 * force)
		Sfx.play("zombie_hit", -3.0, randf_range(0.85, 1.0))
		if _life <= 0.0:
			_end_crawl()
	elif force > 0.2:
		_fly(direction, force)
	elif _nerve <= 0.0 or _life <= 0.0 or _legless():
		_fall(direction)
	elif state == State.FEEDING:
		rise()
	elif state != State.RISING:
		Sfx.play("zombie_hit", -2.0, randf_range(0.92, 1.08))
		_push = direction * 2.5
		_stagger(_hit_clip("chest", direction), randf_range(0.7, 0.9))


## Odlatuje do tyłu i pada. Kto przeżył, po chwili się podnosi.
func _fly(direction: Vector3, force: float) -> void:
	var low := _kneeling()
	var from_front := not low and direction.dot(facing()) < 0.2
	_go_down(from_front, false, 0.46 if from_front else 0.7)
	if from_front:
		yaw = atan2(-direction.x, -direction.z)
	if low:
		_tip_over()
	else:
		play("blast" if from_front else "fall_front", 1.0, 0.0, true)
	_push = direction * lerpf(2.6, 7.0, force)
	_flight = 0.46
	_timer = 1.4
	_falls += 1
	world.enemy_fell(self)
	if _life <= 0.0:
		_die()
		return
	_nerve = float(randi_range(2, 3))
	_lurks = randf() < 0.25
	_patience = randf_range(8.0, 15.0) if _lurks else randf_range(1.5, 5.0)


## Kto stoi na drodze lecącego, ten też ląduje na ziemi.
func _bowl_over() -> void:
	for e in world.enemies:
		if e != self and e.upright() and e.global_position.distance_to(global_position) < 0.75:
			e.knock_over((e.global_position - global_position).normalized())


func knock_over(direction: Vector3) -> void:
	if state not in [State.BITE, State.RISING] and upright():
		_fall(direction, true)


func _end_crawl() -> void:
	play("crawl_death", 1.0, 0.05, true)
	Sfx.play("zombie_death", -3.0, randf_range(0.94, 1.05))
	collision_layer = 0
	world.enemy_fell(self)
	_die()


## W co trafiła kula. Leżący i czołgający się wystawiają inne części niż stojący.
func _pick_part() -> String:
	var odds := {"head": 10, "chest": 44, "arm.L": 15, "arm.R": 15, "thigh.L": 9, "thigh.R": 9}
	if crawling():
		odds = {"head": 26, "chest": 40, "arm.L": 13, "arm.R": 13, "thigh.L": 4, "thigh.R": 4}
	elif lying():
		odds = {"head": 12, "chest": 40, "arm.L": 10, "arm.R": 10, "thigh.L": 14, "thigh.R": 14}
	for limb in _torn:
		odds.erase(limb)
	var total := 0
	for o: int in odds.values():
		total += o
	var roll := randi() % total
	for part: String in odds:
		roll -= odds[part]
		if roll < 0:
			return part
	return "chest"


func _hit_clip(part: String, direction: Vector3) -> String:
	if part.begins_with("thigh"):
		return "hit_leg_left" if part.ends_with("L") else "hit_leg_right"
	if direction.dot(facing()) > 0.3:
		return "hit_back"
	match part:
		"head": return "hit_head"
		"arm.L": return "hit_left"
		"arm.R": return "hit_right"
	return ["hit", "hit_left", "hit_right"].pick_random()


# ------------------------------------------------------- utrata ręki lub nogi ---
func _tear_chance(limb: String, damage: int) -> float:
	_wounds[limb] = _wounds.get(limb, 0) + damage
	return TEAR * (_wounds[limb] * 2 - 1) if limb not in _torn else 0.0


func _legless() -> bool:
	return "thigh.L" in _torn or "thigh.R" in _torn


func _armless() -> bool:
	return "arm.L" in _torn and "arm.R" in _torn


## Traci nogę i wali się na ziemię, ale to jeszcze nie koniec.
func _topple(limb: String, direction: Vector3) -> void:
	var low := _kneeling()
	_go_down(false)
	var left := limb == "thigh.L" if limb.begins_with("thigh") else "thigh.L" in _torn
	if low:
		_tip_over()
	else:
		play("fall_leg_left" if left else "fall_leg_right", 1.0, 0.04, true)
	_push = direction * 1.2
	_timer = 1.0
	if _life <= 0 and randf() < 0.5:
		_die()
		return
	_life = maxf(_life, 2.0)
	_patience = randf_range(0.1, 1.2)


func _start_crawl() -> void:
	state = State.CRAWL
	if not test_move(global_transform, facing() * REACH):
		position += facing() * REACH
	collision_layer = 0  # gracz może nad nim przejść, inaczej korkowałby wąskie przejścia
	collision_mask = 5
	_timer = length_of("crawl_start")
	_claw = 0.5
	_strike = 0.0
	play("crawl_start", 1.0, 0.0, true)
	Sfx.play_any("zombie_idle", 2)


## Wypełza z pieca: zwęglony i bez nogi.
func crawl_out() -> void:
	_tear("thigh.L", facing() * -0.6)
	_charred = 0.75
	material.set_shader_parameter("charred", _charred)
	_life = 3.0
	_start_crawl()


func _crawl(player: Player, dist: float, delta: float) -> void:
	_moans(delta)
	_claw = maxf(0.0, _claw - delta)
	if _timer > 0.0:
		if _strike > 0.0:
			turn_towards(player.global_position, 1.2 * delta)
			_strike = maxf(0.0, _strike - delta)
			if _strike == 0.0 and dist < 1.35 and player.grace == 0.0 and player.state in [Player.State.FREE, Player.State.AIM, Player.State.RELOAD, Player.State.DRINK]:
				Sfx.play("zombie_attack", 0.0, 1.15)
				player.damage(SNATCH_DAMAGE)
		return
	if dist > LOSE or world.unseen or player.state == Player.State.DEAD:
		play("crawl_idle", 1.0, 0.3)
		return
	# do kogoś za ławką albo ladą czołga się dookoła, po trasie, a nie prosto w przeszkodę
	var goal := _way_to(player.global_position, delta)
	var direct := goal == player.global_position
	var off := turn_towards(goal, 0.8 * delta)
	if dist < 1.2 and direct and off < 0.6 and _claw == 0.0:
		_timer = length_of("crawl_bite")
		_strike = 0.36
		_claw = _timer + randf_range(0.5, 1.4)
		play("crawl_bite", 1.0, 0.1, true)
	elif dist < 0.8 and direct:
		play("crawl_idle", 1.0, 0.25)
	else:
		# rusza się tylko wtedy, gdy ręka akurat ciągnie
		var pull := absf(sin(anim.current_animation_position / anim.current_animation_length * TAU))
		play("crawl", _pace * (0.55 if "arm.L" in _torn or "arm.R" in _torn else 1.0), 0.25)
		velocity = facing() * CREEP * anim.speed_scale * (0.35 + pull) * (0.25 if _armless() else 1.0) * (1.0 if off < 1.0 else 0.4)


# ------------------------------------------------------- upadek i wstawanie ---
## Pada tak samo, czy to już koniec, czy tylko chwila przerwy. Gracz nie ma po czym poznać.
## brief: strzał tylko zwalił go z nóg, zaraz się pozbiera.
func _fall(direction: Vector3, brief := false) -> void:
	var from_front := direction.dot(facing()) < 0.2
	var low := _kneeling()
	var on_back := not low and state != State.LEAP and randf() < (0.8 if from_front else 0.1)
	_go_down(on_back)
	if low:
		_tip_over()
	else:
		play("death" if _on_back else "fall_front", 1.25 if brief else 1.0, 0.05, true)
	_push = direction * 1.6
	if brief:
		state = State.FALL
		_timer = 1.15
		_patience = randf_range(0.2, 0.9)
		return
	_falls += 1
	world.enemy_fell(self)
	# pierwszy powalony w grze zawsze jeszcze wstaje
	var returns: bool = not Game.flags.get("riser", false) or randf() < [0.65, 0.4, 0.0][mini(_falls, 3) - 1]
	if _life <= 0 and _falls > 1 or not returns:
		_die()
		return
	Game.flags["riser"] = true
	_timer = length_of(anim.current_animation)
	_life = maxf(_life, 2.0)
	_nerve = float(randi_range(2, 3))
	_lurks = randf() < 0.4
	_patience = randf_range(9.0, 20.0) if _lurks else (randf_range(0.6, 2.5) if randf() < 0.5 else randf_range(4.0, 9.0))


## Oberwał, zanim się podniósł, więc osuwa się z powrotem i zostaje na ziemi.
func _drop_back() -> void:
	_timer = _sink()
	state = State.FALL
	_patience = randf_range(0.6, 1.6)
	if _life <= 0.0:
		Sfx.play("zombie_death", -3.0, randf_range(0.8, 0.95))
		world.enemy_fell(self)
		_die()
	else:
		Sfx.play("zombie_hit", -4.0, randf_range(0.8, 0.95))


## Drga od ciosu i przez chwilę nie zbiera się do wstawania.
func _writhe() -> void:
	_timer = maxf(_timer, 0.6)
	_flinch(1.0)


func _go_down(on_back: bool, silent := false, thud := 0.85) -> void:
	state = State.FALL
	_on_back = on_back
	_slump = SLUMP
	_snatched = false
	_lurks = false
	collision_layer = 0
	collision_mask = 1
	if silent:
		return
	Sfx.play("zombie_death", -1.0, randf_range(0.94, 1.05))
	get_tree().create_timer(thud).timeout.connect(func() -> void: Sfx.play("thud", -3.0))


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
	_died()


func perish() -> void:
	if state == State.DEAD:
		return
	if state == State.BITE:
		world.player.grab_end()
	if crawling():
		_end_crawl()
		return
	if _half_risen():
		_life = 0.0
		_drop_back()
		return
	if upright():
		var low := _kneeling()
		_go_down(not low)
		if low:
			_tip_over()
		else:
			play("death", 1.0, 0.05, true)
		world.enemy_fell(self)
	_die()


## Zwołany przez Niemego wstaje, nawet jeśli udawał martwego, i przez jakiś czas zna drogę do gracza.
func summon() -> void:
	super()
	_called = 45.0
	if _lurks:
		_lurks = false
		_corpse = false
		_timer = minf(_timer, randf_range(0.3, 1.4))


func release() -> void:
	_called = 0.0
	if state == State.BITE:
		state = State.CHASE


func go_home() -> void:
	super()
	state = State.WANDER


func _lie(player: Player, dist: float) -> void:
	var near := global_position.distance_to(player.global_position) if not _on_back else player.global_position.distance_to(aim_point())
	if _lurks and not _corpse and near < 1.5:
		_lurks = false
		_timer = minf(_timer, randf_range(0.05, 0.5))
	if _timer > 0.0 or player.state == Player.State.DEAD:
		return
	if not _on_back and dist < 1.6 and dist > 0.5 and facing().dot((player.global_position - global_position).normalized()) > 0.7 and player.state in [Player.State.FREE, Player.State.AIM, Player.State.DRINK] and not _snatched:
		# łapie za kostkę, zanim wstanie
		_snatched = true
		play("snatch", 1.0, 0.0, true)
		Sfx.play("zombie_attack", 0.0, 1.15)
		player.damage(SNATCH_DAMAGE)
		_timer = length_of("snatch")
		return
	_get_up()


func _get_up() -> void:
	if _legless():
		if _on_back:
			state = State.ROLL
			position += facing() * (SLUMP - _slump)
			_slump = SLUMP
			_timer = length_of("roll_over")
			play("roll_over", 1.0, 0.0, true)
		else:
			_start_crawl()
		return
	if _on_back:
		move_and_collide(-facing() * _slump)
		_slump = 0.0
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


func aim_point() -> Vector3:
	return global_position - facing() * (_slump + 0.35) if lying() and _on_back else (global_position + facing() * 0.35 if lying() else global_position)


## Leżący zajmuje miejsce od nóg po głowę.
func near_point(from: Vector3) -> Vector3:
	if upright():
		return global_position
	var along := (aim_point() - global_position) * 1.3
	return Geometry3D.get_closest_point_to_segment(Vector3(from.x, global_position.y, from.z), global_position, global_position + along)


func limbs() -> Dictionary:
	var out := {"head": [bone_position("neck"), _wound("head")], "chest": [bone_position("spine"), bone_position("chest").lerp(bone_position("neck"), 0.4)]}
	for limb: String in LIMBS:
		if limb not in _torn:
			out[limb] = [limb, _next(limb), limb.replace("arm", "hand").replace("thigh", "foot")].map(bone_position)
	return out


func _singe(worth: float) -> void:
	super(worth)
	if state == State.WANDER:
		state = State.CHASE
	if not dead() and randf() < 0.22:
		Sfx.play("zombie_hit", -5.0, randf_range(1.05, 1.25))


func _tinder() -> Array:
	return ["chest", "head", "hips", "arm.L", "arm.R", "thigh.L", "thigh.R"].filter(func(b: String) -> bool: return b not in _torn)


func lying() -> bool:
	return state in [State.FALL, State.DOWN, State.ROLL, State.DEAD]


func crawling() -> bool:
	return state == State.CRAWL


func getting_up() -> bool:
	return state == State.RISING


func dead() -> bool:
	return state == State.DEAD


func state_name() -> String:
	return State.keys()[state]


func dangerous() -> bool:
	return not lying() and state not in [State.FEEDING, State.WANDER, State.WAIT]
