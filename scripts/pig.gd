class_name Pig
extends Enemy
## Wieprz: człowiek-świnia w rzeźnickim fartuchu. Biega niewiele wolniej od gracza i bije mocniej niż zombie, ale nie chwyta.
## Z daleka szarżuje. Najpierw ryje racicą i parska, potem pędzi prosto przed siebie i prawie nie skręca,
## więc da się uskoczyć, a kto ustawi się przed murem, ten zyska chwilę, w której wieprz stoi oszołomiony.

enum State { FEEDING, WAIT, WANDER, RISING, ROAR, CHASE, SNORT, CHARGE, SKID, STUN, CLAW, HIT, FALL, DOWN, DEAD }

const WALK := 0.85
const TURN := 2.7
const CHARGE_SPEED := 5.2
const CHARGE_TURN := 0.38  # radiany na sekundę
const CHARGE_TIME := 1.5
const NOTICE := 9.0
const LOSE := 17.0
const CUT := 0.5
const CLUB := 0.75
const HEAVY := 1.7
const CHOP := 1.1          # siekiera: zwykłe rąbnięcie i to znad głowy
const HEW := 2.4
const MAIMED := 3.0         # tyle strzałów warta jest utrata ręki
const HUNTER := 14.0        # tyle życia ma zawsze ten, którego nie da się zabić
const GRIT := 1.5          # przez tyle sekund po wstaniu żaden cios z ręki go nie zatrzyma, więc zdąży odpowiedzieć
const DRAG := 0.22         # o tyle sekund cios z ręki spowalnia jego wstawanie
const PINNED := 0.8        # i najwyżej tyle razem można go bić na ziemi, zanim i tak zacznie wstawać
const BONES := {"head": 14, "chest": 46, "arm.L": 12, "arm.R": 12, "thigh.L": 8, "thigh.R": 8}

# czym odmiany wieprza różnią się między sobą
var run := 2.75
var rage := 3.0            # tak biegnie, gdy zostało mu niewiele życia
var tough := 4.0           # tyle strzałów, zanim się zachwieje
var steady := 1.0          # przez tyle mnoży się szansa, że cios go zatrzyma albo zwali z nóg
var charge_damage := 18
var claw_damage := 10
var claw_range := 1.35
var charges := true        # umie szarżować
var combo := 0.4           # szansa na następny cios od razu po pierwszym
var breather := Vector2(0.7, 1.3)  # od ilu do ilu sekund odpoczywa po ciosie
var voice := 1.0           # niższy głos to mniejsza liczba
var loses := LOSE          # z takiej odległości gubi Marka
var sleeps := World.AWAKE_RANGE  # a z takiej stoi w miejscu
var hunts := false         # wyszedł ze ściany jaskini: nie zgubi śladu, nie zginie i biegnie tak, żeby był tuż za plecami

var state := State.WANDER

var _rest := 1.0           # za ile sekund może znów zaszarżować
var _halt := 0.0           # chwila oddechu po ciosie
var _strike := 0.0         # za ile sekund łapa dosięgnie gracza
var _left := false
var _again := false        # po tym ciosie pójdzie następny
var _hurts := 0            # ile zabierze zadawany właśnie cios
var _reach := 0.0          # i jak daleko sięga
var _dash := 0.0           # jak szybko wieprz idzie za tym ciosem
var _hit := false          # szarża już kogoś trafiła
var _on_back := true
var _roared := false
var _step := 0.0
var _grit := 0.0
var _pinned := 0.0         # ile już przeleżał ponad to, ile sam by leżał


func _init() -> void:
	radius = 0.33
	_life = float(randi_range(12, 14))
	_nerve = tough


func begin(mode: String) -> void:
	match mode:
		"feed":
			state = State.FEEDING
			wakes = 4.0
			play("feed")
		"still", "lurk":
			state = State.WAIT
			wakes = 4.5
			play("idle")
		_:
			state = State.WANDER
			play("idle")
	anim.seek(randf(), true)


func provoke() -> void:
	if state == State.FEEDING:
		rise()
	elif state in [State.WAIT, State.WANDER]:
		_spot()


func hear() -> void:
	provoke()


func rise() -> void:
	state = State.RISING
	_timer = length_of("rise")
	play("rise", 1.0, 0.1, true)
	_grunt()


## Pierwszy raz ryczy na cały głos, potem już tylko biegnie.
func _spot() -> void:
	_blocked = 0.0
	if _roared:
		state = State.CHASE
		return
	roar()


func roar() -> void:
	_roared = true
	state = State.ROAR
	_timer = length_of("roar")
	_rest = randf_range(0.3, 1.5)
	play("roar", 1.0, 0.1, true)
	_voice("pig_squeal", -2.0, randf_range(0.92, 1.05))


func _physics_process(delta: float) -> void:
	var player := world.player
	velocity = Vector3.ZERO
	var to_player := player.global_position - global_position
	to_player.y = 0.0
	var dist := to_player.length()
	if minf(dist, global_position.distance_to(world.camera.global_position)) > sleeps:
		return
	_timer = maxf(0.0, _timer - delta)
	_grit = maxf(0.0, _grit - delta)
	if hunts:
		_life = HUNTER
		_blocked = minf(_blocked, 2.0)
	match state:
		State.FEEDING, State.WAIT:
			if state == State.WAIT:
				_grunts(delta)
			elif anim.assigned_animation != "turn_head":
				play("feed")
			if dist < wakes and not world.unseen and player.state != Player.State.SCRIPTED:
				provoke()
		State.WANDER:
			_grunts(delta)
			_roam(delta)
			if (_blocked <= 0.0 or dist < 3.0) and _notices(dist, NOTICE):
				_spot()
		State.RISING:
			if _timer == 0.0:
				if getting_up():
					_grit = GRIT
				_spot()
		State.ROAR:
			if player.state != Player.State.SCRIPTED:
				turn_towards(player.global_position, 2.0 * delta)
			if _timer == 0.0:
				state = State.CHASE
		State.CHASE:
			_grunts(delta)
			if (dist > loses and not hunts) or _blocked > 5.0 or world.unseen:
				state = State.WANDER
				home = global_position
				_target = home
			elif player.state == Player.State.DEAD:
				play("idle", 1.0, 0.3)
			else:
				_chase(player, dist, delta)
		State.SNORT:
			turn_towards(player.global_position, 2.4 * delta)
			if _timer == 0.0:
				state = State.CHARGE
				_timer = CHARGE_TIME
				_hit = false
				play("charge", 1.0, 0.08, true)
				_voice("pig_squeal", -7.0, randf_range(1.1, 1.25))
		State.CHARGE:
			_charge(player, dist, delta)
		State.SKID:
			velocity = facing() * CHARGE_SPEED * 0.7 * _timer / 0.45
			if _timer == 0.0:
				state = State.CHASE
		State.CLAW:
			_claw(player, dist, delta)
		State.STUN, State.HIT:
			if _timer == 0.0:
				state = State.CHASE
				_rest = maxf(_rest, 0.8)
				_halt = randf_range(0.2, 0.6)
		State.FALL:
			if _timer == 0.0:
				state = State.DOWN
				_timer = randf_range(0.3, 1.1)
		State.DOWN:
			if _timer == 0.0 and player.state != Player.State.DEAD:
				_get_up()
	velocity += _push
	_push *= exp(-7.0 * delta)
	var before := global_position
	move_and_slide()
	position.y = 0.0
	if state == State.CHASE and velocity.length() > 0.5 and global_position.distance_to(before) < 0.3 * velocity.length() * delta:
		_blocked += delta
	elif _detour == 0.0:
		_blocked = maxf(0.0, _blocked - delta * (0.5 if state == State.WANDER else 2.0))
	_steps(delta)
	animate(delta)


func _chase(player: Player, dist: float, delta: float) -> void:
	_rest = maxf(0.0, _rest - delta)
	_halt = maxf(0.0, _halt - delta)
	_detour = maxf(0.0, _detour - delta)
	if _detour == 0.0 and _blocked > 0.35:
		_detour = randf_range(0.5, 1.1)
		_way = [-1.0, 1.0].pick_random()
	var goal := _way_to(player.global_position, delta)
	var around := goal != player.global_position
	if _detour > 0.0:
		goal = global_position + (goal - global_position).rotated(Vector3.UP, 1.25 * _way)
	var off := turn_towards(goal, TURN * (1.6 if around else 1.0) * delta)
	if _halt > 0.0:
		play("idle", 1.3, 0.2)
		return
	var open := _open(player)
	if charges and open and _detour == 0.0 and not around and _rest == 0.0 and dist > 2.8 and dist < 8.5 and off < 0.25 and _notices(dist, 9.0) and _clear_way(dist):
		state = State.SNORT
		_timer = length_of("snort")
		play("snort", 1.0, 0.1, true)
		_voice("pig_snort", 0.0, randf_range(0.94, 1.06))
		return
	if open and _detour == 0.0 and not around and _pounces(dist, off):
		return
	if dist < claw_range and off < 0.6 and _detour == 0.0 and not around:
		if open:
			_again = randf() < combo
			_swipe()
		else:
			play("idle", 1.3, 0.2)
		return
	var speed := _pursuit(player, dist) if hunts else rage if _life < 5.0 else run
	if dist < 1.0 and _detour == 0.0 and not around:
		play("walk", 1.0, 0.2)
		return
	play("run", speed / 2.75, 0.15)
	velocity = facing() * speed * (1.0 if off < 0.8 else 0.35)


## Kto biegnie bez potknięcia, tego nie dogoni, a kto staje, błądzi albo idzie, ten poczuje pazury. Z daleka nadrabia.
func _pursuit(player: Player, dist: float) -> float:
	var prey := player.velocity.length()
	if dist > 6.0:
		return 3.6
	return maxf(2.1, prey * (1.08 if dist > 2.3 else 0.95))


## Pędzi przed siebie. Zatrzymuje go dopiero trafienie, mur albo brak tchu.
func _charge(player: Player, dist: float, delta: float) -> void:
	if not _hit and _ahead(player) > 0.0:
		turn_towards(player.global_position, CHARGE_TURN * delta)
	velocity = facing() * CHARGE_SPEED
	if not _hit and dist < 0.95 and _ahead(player) > 0.35 and _open(player):
		_hit = true
		var side := signf(facing().cross(player.global_position - global_position).y)
		player.damage(charge_damage, true, facing() * 5.0 + facing().rotated(Vector3.UP, PI / 2.0) * side * 1.6)
		player.grace = 1.6
		world.wound(player.global_position + Vector3.UP, 12, facing())
		Sfx.play_any("club", 3)
		_grunt(2.0)
		play("gore", 1.0, 0.05, true)
		state = State.SKID
		_timer = 0.45
		_rest = randf_range(3.5, 5.5)
		_halt = 1.0
		return
	for e in world.enemies:  # kto wejdzie mu w drogę, ten leci na bok
		if e != self and e.upright() and e.global_position.distance_to(global_position) < 0.95 and facing().dot((e.global_position - global_position).normalized()) > 0.2:
			e.knock_over((facing() + (e.global_position - global_position).normalized()).normalized())
	var wall := move_and_collide(velocity * delta, true)
	if wall and wall.get_collider() is StaticBody3D and absf(wall.get_normal().dot(facing())) > 0.6:
		_crash(wall.get_normal())
	elif _timer == 0.0 or _ahead(player) < -0.2 and dist > 1.8:
		state = State.SKID
		_timer = 0.45
		_rest = randf_range(2.5, 4.5)
		play("run", 0.6, 0.15)


func _crash(normal: Vector3) -> void:
	state = State.STUN
	_timer = length_of("stun")
	_rest = randf_range(2.0, 4.0)
	_push = normal * 2.0
	_life = maxf(1.0, _life - 1.0)
	play("stun", 1.0, 0.03, true)
	Sfx.play("crash", 0.0, randf_range(0.92, 1.05))
	_voice("pig_hurt", -2.0, 0.85)
	world.blood(bone_position("head"), 10, normal)


## Miejsce na atak z rozbiegu, którego zwykły wieprz nie zna. Zwraca, czy właśnie się zaczął.
func _pounces(_dist: float, _off: float) -> bool:
	return false


func _swipe() -> void:
	_left = not _left and "arm.L" not in _torn
	_strike_with("claw_left" if _left else "claw", 0.36, claw_damage, claw_range + 0.05)


## hits: po ilu sekundach cios dochodzi, dash: jak szybko wieprz idzie za nim do przodu.
func _strike_with(clip: String, hits: float, hurts: int, reach: float, dash := 1.6) -> void:
	state = State.CLAW
	_timer = length_of(clip)
	_strike = hits
	_hurts = hurts
	_reach = reach
	_dash = dash
	play(clip, 1.0, 0.08, true)
	_grunt(1.0)


func _claw(player: Player, dist: float, delta: float) -> void:
	if _strike > 0.0:
		turn_towards(player.global_position, 2.2 * delta)
		velocity = facing() * (_dash if dist > 0.85 else 0.0)
		_strike = maxf(0.0, _strike - delta)
		if _strike == 0.0:
			_whoosh()
			if dist < _reach and _ahead(player) > 0.4 and _open(player):
				player.damage(_hurts, true, facing() * 2.2)
				player.grace = 0.9
				_again = false
				_landed(player)
	if _timer == 0.0:
		if _again and dist < 1.8:
			_again = false
			_swipe()
			return
		state = State.CHASE
		_halt = randf_range(breather.x, breather.y)


func _whoosh() -> void:
	Sfx.play("heave", -6.0, 1.15)


func _landed(player: Player) -> void:
	world.wound(player.global_position + Vector3(0, 1.25, 0), 9, facing())
	Sfx.play("stab", 0.0, 0.8)


func _roam(delta: float) -> void:
	if _timer > 0.0:
		play("idle", 1.0, 0.3)
		return
	var to := _target - global_position
	to.y = 0.0
	if to.length() < 0.3 or _target == Vector3.ZERO or get_slide_collision_count() > 0:
		_target = home + Vector3(randf_range(-ROAM, ROAM), 0, randf_range(-ROAM, ROAM)) * 1.5
		_timer = randf_range(1.5, 4.0)
		return
	var off := turn_towards(_target, TURN * 0.6 * delta)
	play("walk", 1.0, 0.3)
	velocity = facing() * WALK * (1.0 if off < 1.0 else 0.2)


func _voice(sound: String, volume_db: float, pitch: float) -> void:
	Sfx.play(sound, volume_db, pitch * voice)


func _grunt(volume_db := 0.0) -> void:
	_voice("pig_grunt%d" % randi_range(1, 3), volume_db, randf_range(0.93, 1.07))


func _grunts(delta: float) -> void:
	_moan -= delta
	if _moan <= 0.0:
		_moan = randf_range(1.4, 3.2) if state == State.CHASE else randf_range(3.0, 6.0)
		_grunt(-3.0 - minf(global_position.distance_to(world.player.global_position), 20.0) * 0.8)


## Ciężkie kroki słychać, zanim zobaczy się, kto biegnie.
func _steps(delta: float) -> void:
	if state not in [State.CHASE, State.CHARGE, State.WANDER] or velocity.length() < 0.5:
		return
	_step -= delta * anim.speed_scale
	if _step <= 0.0:
		_step = length_of(anim.current_animation) / 2.0
		var far := minf(global_position.distance_to(world.player.global_position), 20.0)
		if far < 16.0:
			Sfx.play_any("step_" + ("flesh" if world.ground(position) == "flesh" else "stone"), 3, (-6.0 if state == State.WANDER else 0.0) - far * 0.9)


# ---------------------------------------------------------------- trafienia ---
func _pick_part() -> String:
	var roll := randi() % 100
	for part: String in BONES:
		roll -= BONES[part]
		if roll < 0:
			return part
	return "chest"


func shot(damage: int, direction: Vector3) -> void:
	var part := _pick_part()
	var at := _wound(part)
	world.wound(at, 14, direction)
	Sfx.play("impact", -5.0, randf_range(0.8, 1.0))
	_jolt(part, at, direction, 0.7 + 0.3 * (damage - 1))
	_suffer(damage, direction, 0.0, 0.1 * damage)


func cut(direction: Vector3) -> void:
	var part: String = ["head", "chest", "chest", "arm.L", "arm.R"].pick_random()
	var at := _wound(part)
	world.wound(at, 8, direction)
	Sfx.play("stab", -3.0, randf_range(0.95, 1.1))
	_jolt(part, at, direction, 0.35)
	_suffer(CUT, direction, 0.0, 0.05, true)


func club(direction: Vector3, heavy: bool, share := 1.0) -> void:
	var part: String = "head" if heavy else ["head", "chest", "arm.L", "arm.R"].pick_random()
	var at := _wound(part)
	world.wound(at, int((16 if heavy else 9) * share), direction)
	Sfx.play_any("club", 3, 0.0 if heavy else -3.0)
	_jolt(part, at, direction, (1.0 if heavy else 0.7) * share)
	_suffer((HEAVY if heavy else CLUB) * share, direction, 0.12 if heavy else 0.0, 0.6 if heavy else 0.25 * share, true)


func chop(direction: Vector3, heavy: bool) -> void:
	var part: String = "head" if heavy else ["head", "chest", "chest", "arm.L", "arm.R"].pick_random()
	var at := _wound(part)
	world.wound(at, 20 if heavy else 13, direction)
	Sfx.play_any("chop", 2)
	_jolt(part, at, direction, 1.0 if heavy else 0.7)
	_suffer(HEW if heavy else CHOP, direction, 0.15 if heavy else 0.0, 0.65 if heavy else 0.25, true)


func stab(direction: Vector3, blunt := false) -> void:
	var at := _wound("chest")
	world.wound(at, 16, Vector3.UP * 0.4 - direction * 0.4)
	if blunt:
		Sfx.play_any("club", 3)
	else:
		Sfx.play("stab", 0.0, randf_range(0.85, 1.0))
	_jolt("chest", at, Vector3.DOWN, 0.6)
	if dead():
		return
	_life -= HEAVY if blunt else CUT * 2.5
	_writhe()


func blast(damage: float, direction: Vector3, force: float) -> void:
	for part: String in ["chest", _pick_part()]:
		var at := _wound(part)
		world.wound(at, 16 + int(20.0 * force), direction, 0.036 + 0.02 * force)
		_jolt(part, at, direction, 0.7 + 0.8 * force)
	Sfx.play("impact", -1.0, randf_range(0.65, 0.8))
	if dead():
		return
	if lying() or _half_risen():
		_life -= damage
		if lying():
			_writhe()
		else:
			_drop_back()
		return
	_push = direction * (1.0 + 3.0 * force)
	_suffer(damage, direction, 1.0 if force > 0.45 else 0.0, 1.0)


func knock_over(direction: Vector3) -> void:
	if state not in [State.CHARGE, State.STUN, State.RISING] and not lying():
		_push = direction * 2.5
		_stagger()


## fells: szansa, że zwali go z nóg, stops: że zatrzyma. Poza tym liczy się suma ciosów, bo po kilku musi się zachwiać.
## by_hand: cios z bliska. Kto już wstaje, tego taki cios tylko spowolni, a z powrotem na ziemię rzuci go dopiero kula.
func _suffer(worth: float, direction: Vector3, fells: float, stops: float, by_hand := false) -> void:
	if dead():
		return
	fells *= steady
	stops *= steady
	_life -= worth
	if lying():
		_writhe()
		return
	if by_hand and _life > 0.0 and (getting_up() or _grit > 0.0):
		if getting_up():
			_drag()
		elif randf() < 0.5:
			_grunt(0.0)
		return
	if _half_risen():
		if _life <= 0.0 or randf() < maxf(0.6 * steady, stops):
			_drop_back()
		return
	_nerve -= worth
	if _life <= 0.0:
		_fall(direction)
		return
	if randf() < fells or _nerve <= 0.0 and state == State.CHARGE:
		_nerve = tough
		_fall(direction)
	elif _nerve <= 0.0 or state != State.CHARGE and randf() < stops:
		_nerve = maxf(_nerve, 0.0) if _nerve > 0.0 else tough
		_stagger()
	else:
		if randf() < 0.5:
			_grunt(0.0)
		if state == State.FEEDING:
			rise()
		elif state in [State.WAIT, State.WANDER]:
			_roared = true
			state = State.CHASE


## Reszta wstawania rozciąga się o DRAG, ale nigdy się nie cofa.
func _drag() -> void:
	_timer += DRAG
	anim.speed_scale = maxf(0.05, (anim.current_animation_length - anim.current_animation_position) / _timer)
	_voice("pig_hurt", -4.0, randf_range(0.85, 1.0))


func _stagger() -> void:
	if state == State.STUN:  # oszołomiony i tak już stoi
		return
	if _kneeling():
		if state != State.RISING:
			rise()
		return
	state = State.HIT
	_roared = true
	_timer = length_of("hit")
	play("hit", 1.0, 0.04, true)
	_push += -facing() * 1.6
	_voice("pig_hurt", -1.0, randf_range(0.9, 1.08))


func _fall(direction: Vector3) -> void:
	var low := _kneeling()
	_on_back = not low and direction.dot(facing()) < 0.2 and state != State.CHARGE
	var clip := "fall_back" if _on_back else "fall_front"
	state = State.FALL
	_pinned = 0.0
	_roared = true
	_timer = length_of(clip)
	collision_layer = 0
	collision_mask = 1
	if low:
		_tip_over()
		_timer -= KNEES
	else:
		play(clip, 1.0, 0.05, true)
	get_tree().create_timer(0.6 if _on_back else 0.85).timeout.connect(func() -> void: Sfx.play("thud", 1.0, 0.8))
	if _life <= 0.0:
		_voice("pig_death", 0.0, randf_range(0.94, 1.04))
		_die()
		world.enemy_fell(self)
	else:
		_voice("pig_hurt", 0.0, 0.8)


## Oberwał, zanim się podniósł, więc wali się z powrotem na ziemię.
func _drop_back() -> void:
	_timer = _sink()
	state = State.FALL
	if _life <= 0.0:
		_voice("pig_death", 0.0, randf_range(0.94, 1.04))
		_die()
		world.enemy_fell(self)
	else:
		_voice("pig_hurt", 0.0, 0.8)


func _writhe() -> void:
	var landed := state != State.FALL
	if _life <= 0.0:
		_voice("pig_death", -2.0, randf_range(0.9, 1.0))
		_die()
		world.enemy_fell(self)
	elif state == State.DOWN:
		_voice("pig_hurt", -3.0, randf_range(0.8, 0.95))
	if landed:
		var more := minf(maxf(0.0, 0.6 - _timer), PINNED - _pinned)
		_pinned += more
		_timer += more
		_flinch(1.0)


## Żywemu siekiera odbierze najwyżej lewą rękę, bo bez prawej nie miałby czym bić, a bez nogi nie wstałby wcale. Martwemu wszystko.
func _loose() -> Array:
	return super().filter(func(l: String) -> bool: return dead() or l == "arm.L")


func _maimed() -> void:
	if not dead():
		_life -= MAIMED
		_writhe()


func _get_up() -> void:
	state = State.RISING
	collision_layer = 4
	collision_mask = 5
	var clip := "rise_back" if _on_back else "rise_front"
	_timer = length_of(clip)
	play(clip, 1.0, 0.0, true)
	_grunt(2.0)


func _die() -> void:
	state = State.DEAD
	collision_layer = 0
	_died()


func perish() -> void:
	if not dead():
		_life = 0.0
		if lying():
			_writhe()
		elif _half_risen():
			_drop_back()
		else:
			_fall(-facing())


func go_home() -> void:
	super()
	state = State.WANDER


func aim_point() -> Vector3:
	return global_position + facing() * (-0.7 if _on_back else 0.5) if lying() else global_position


func near_point(from: Vector3) -> Vector3:
	if not lying():
		return global_position
	return Geometry3D.get_closest_point_to_segment(Vector3(from.x, global_position.y, from.z), global_position, aim_point() + (aim_point() - global_position) * 0.4)


func _singe(worth: float) -> void:
	super(worth)
	if not dead() and randf() < 0.22:
		_voice("pig_squeal", -6.0, randf_range(1.0, 1.15))


func _tinder() -> Array:
	return ["chest", "head", "hips", "belly", "arm.L", "arm.R", "thigh.L", "thigh.R"].filter(func(b: String) -> bool: return bone_index(b) >= 0 and b not in _torn)


func lying() -> bool:
	return state in [State.FALL, State.DOWN, State.DEAD]


func getting_up() -> bool:
	return state == State.RISING and anim.current_animation != "rise"


func calm() -> bool:
	return state == State.FEEDING


func dead() -> bool:
	return state == State.DEAD


func dangerous() -> bool:
	return not lying() and state not in [State.FEEDING, State.WAIT, State.WANDER]


func state_name() -> String:
	return State.keys()[state]
