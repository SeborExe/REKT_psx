class_name Haunt
extends Mute
## Niemy, który mieszka w willi. Krąży po parterze z zasłoniętą twarzą i dopóki jest cicho, nikogo nie krzywdzi.
## Budzi go strzał na tym samym piętrze, bieg w pobliżu i każdy cios. Nie da się go zabić: po kilkunastu strzałach pada, leży pół minuty i zawsze wstaje.
## Gdy długo nie widzi i nie słyszy Marka, znów zasłania twarz. Przez drzwi przechodzi tylko za sprawą Villa, która pilnuje też, dokąd mu nie wolno.

## Obchód: kolejne miejsca w willi, w metrach od progu (wschód, północ), z przystankami po drodze.
const LOOP := [
	Vector2(0.0, 4.9), Vector2(-6.6, 6.2), Vector2(-12.8, 6.5), Vector2(-14.4, 10.2), Vector2(-12.6, 13.0), Vector2(-9.5, 13.2),
	Vector2(-11.8, 16.2), Vector2(-11.9, 21.6), Vector2(-3.0, 21.7), Vector2(5.9, 21.6), Vector2(6.6, 16.0),
	Vector2(7.6, 13.2), Vector2(8.7, 9.3), Vector2(12.9, 9.5), Vector2(10.7, 6.6), Vector2(15.6, 6.6), Vector2(7.2, 6.5),
]
const HOME := "willa"
const PACE := 0.85        # tak idzie na obchodzie
const TOUGH := 100.0      # życie, którego nikt mu nie odbierze
const LIES := 30.0        # tyle sekund leży powalony
const FORGETS := 30.0     # po tylu sekundach bez śladu Marka się uspokaja
const SEES := 14.0

var hunting := false
var way_out := Vector3.INF  # w cudzym pokoju: drzwi, którymi wyjdzie, gdy się uspokoi

var _at := 0              # do którego miejsca obchodu idzie
var _turn := 1            # i w którą stronę
var _pause := 0.0
var _tail := 0.0          # przez ile sekund jeszcze skrada się za Markiem
var _shy_for := 0.0       # i za ile może zacząć znowu
var _toll := 0.0          # ile strzałów już przyjął
var _limit := 18.0        # po tylu pada
var _out := 0.0           # ile sekund jeszcze poleży
var _lost := 0.0          # od ilu sekund nie wie, gdzie jest Marek
var _last := Vector3.ZERO # a tu widział go ostatnio
var _hum := 4.0


func _init() -> void:
	super()
	_life = TOUGH
	loses = 999.0
	sleeps = 999.0
	_limit = randf_range(17.0, 19.0)


static func place(i: int) -> Vector3:
	var p := World.in_room(HOME, LOOP[posmod(i, LOOP.size())])
	return Vector3(p.x, 0, p.y)


func begin(mode: String) -> void:
	super(mode)
	_turn = [-1, 1].pick_random()


## Zasłania twarz dopiero wtedy, gdy naprawdę zgubił Marka.
func _cover() -> void:
	if hunting and _lost < FORGETS and not world.unseen and state != State.WAIT:
		state = State.CHASE
		return
	hunting = false
	_lost = 0.0
	_out = 0.0
	_toll = 0.0
	_tail = 0.0
	super()


func calm_down() -> void:
	_lost = FORGETS
	_cover()


func roar() -> void:
	super()
	hunting = true
	_lost = 0.0
	_last = world.player.global_position


## Drzwi go nie uspokajają, o tym, co robi za nimi, decyduje Villa.
func release() -> void:
	pass


func go_home() -> void:
	return_home(world.player.global_position)


## Wraca na obchód w miejscu, z którego nie widać Marka.
func return_home(from: Vector3) -> void:
	var far := range(LOOP.size())
	far.sort_custom(func(a: int, b: int) -> bool: return place(a).distance_squared_to(from) > place(b).distance_squared_to(from))
	_at = far[randi_range(0, 3)]
	global_position = place(_at)
	reset_physics_interpolation()
	way_out = Vector3.INF
	_push = Vector3.ZERO
	calm_down()


## Wchodzi za Markiem do innego pokoju i goni go dalej.
func arrive(at: Vector3) -> void:
	global_position = at
	reset_physics_interpolation()
	way_out = at
	turn_towards(world.player.global_position, PI)
	_path = PackedVector2Array()
	hunting = true
	_lost = 0.0
	_last = world.player.global_position
	collision_layer = 4
	collision_mask = 5
	state = State.CHASE
	play("run", 0.8, 0.1)


func _physics_process(delta: float) -> void:
	_life = TOUGH
	_shy_for = maxf(0.0, _shy_for - delta)
	if state == State.DOWN and _out > 0.0:
		_out -= delta
		_timer = maxf(_timer, 0.05)
		animate(delta)
		return
	super(delta)


func _rises_for(player: Player) -> bool:
	return player.global_position.distance_to(global_position) < 9.0 and player.state != Player.State.DEAD and not world.unseen


## Podniósł się. Jeśli Marek jest blisko, rusza na niego, a jeśli nie, znów zasłania twarz.
func _spot() -> void:
	if state == State.RISING and not _rises_for(world.player):
		calm_down()
	else:
		super()


# ------------------------------------------------------------------- obchód ---
func _linger(delta: float) -> void:
	var player := world.player
	velocity = Vector3.ZERO
	var to := player.global_position - global_position
	to.y = 0.0
	var dist := to.length()
	var here := not world.unseen and player.state not in [Player.State.DEAD, Player.State.SCRIPTED] and World.room_name(global_position) == World.room_name(player.global_position)
	_noise = _noise + delta if here and dist < HEARS and player.running() else 0.0
	if _noise > PATIENCE:
		provoke()
		return
	var seen := here and dist < SEES and watched(player)
	_unwatched = 0.0 if seen else _unwatched + delta
	if here and seen:
		_met = true
	_pause = maxf(0.0, _pause - delta)
	_tail = maxf(0.0, _tail - delta)
	if here and dist < 0.6:  # ustępuje, kiedy Marek na niego wchodzi
		velocity = -to.normalized() * 1.2 if dist > 0.05 else facing() * -1.2
		play("hush_walk", 1.0, 0.1)
	elif seen:  # zastyga w pół kroku
		anim.speed_scale = 0.0
	elif _unwatched < LAG and _met:
		pass
	elif _tail > 0.0 and here:
		_follow(player, dist, delta)
	elif here and _met and dist < 6.0 and _shy_for == 0.0 and randf() < 0.4 * delta:
		_tail = randf_range(7.0, 13.0)
		_shy_for = _tail + randf_range(25.0, 45.0)
	elif _pause > 0.0:
		play("hush", 1.0, 0.3)
	else:
		_patrol(delta)
	if here:
		_hum -= delta
		if _hum <= 0.0:
			_hum = randf_range(3.5, 6.5)
			if dist < 15.0:
				Sfx.play("mute_breath", -3.0 - dist * 1.1, randf_range(0.88, 1.02))
	velocity += _push
	_push *= exp(-7.0 * delta)
	move_and_slide()
	position.y = 0.0
	_steps(delta)
	animate(delta)


func _patrol(delta: float) -> void:
	var goal := way_out if way_out != Vector3.INF else place(_at)
	if Vector2(goal.x - global_position.x, goal.z - global_position.z).length() < 0.5:
		if way_out != Vector3.INF:  # wychodzi, a drzwi zamykają się za nim po cichu
			Sfx.play("door_shut", -12.0, 0.9)
			return_home(world.player.global_position)
			return
		_at = posmod(_at + _turn, LOOP.size())
		_pause = randf_range(1.5, 5.0) if randf() < 0.4 else 0.0
		return
	var off := turn_towards(_way_to(goal, delta), 3.0 * delta)
	play("hush_walk", PACE / CREEP, 0.25)
	velocity = facing() * PACE * (1.0 if off < 0.9 else 0.15)


## Słychać go, zanim go widać.
func _steps(delta: float) -> void:
	if state != State.WAIT:
		super(delta)
		return
	if velocity.length() < 0.5:
		return
	_step -= delta * absf(anim.speed_scale)
	if _step <= 0.0:
		_step = length_of(anim.current_animation) / 2.0
		var far := global_position.distance_to(world.player.global_position)
		if far < 20.0:
			Sfx.play_any("mute_step", 2, -4.0 - far * 1.1)


# ------------------------------------------------------------------- pościg ---
func _chase(player: Player, dist: float, delta: float) -> void:
	var knows := dist < 1.8 or dist < SEES and world.sees(global_position + Vector3.UP * 1.7, player.global_position + Vector3.UP) or dist < HEARS and player.running()
	if knows:
		_lost = 0.0
		_last = player.global_position
	else:
		_lost += delta
	if _lost >= FORGETS:
		calm_down()
	elif _lost < 1.5:
		super(player, dist, delta)
	else:
		_search(delta)


## Idzie tam, gdzie ostatnio widział albo słyszał Marka, a potem zagląda w kolejne miejsca w pobliżu.
func _search(delta: float) -> void:
	if Vector2(_last.x - global_position.x, _last.z - global_position.z).length() < 0.7 or _blocked > 1.5:
		_blocked = 0.0
		var next := world.open_spot(global_position + Vector3(randf_range(-5.0, 5.0), 0, randf_range(-5.0, 5.0)))
		if next != Vector3.INF:
			_last = next
		_halt = randf_range(0.6, 1.4)
	_halt = maxf(0.0, _halt - delta)
	if _halt > 0.0:
		play("idle", 1.2, 0.2)
		return
	var off := turn_towards(_way_to(_last, delta), 4.0 * delta)
	play("run", 0.62, 0.2)
	velocity = facing() * 1.6 * (1.0 if off < 0.9 else 0.3)


## Strzał słychać na całym piętrze.
func hear() -> void:
	_lost = 0.0
	_last = world.player.global_position
	provoke()


# ------------------------------------------------------------------- ciosy ---
## Nic go nie zabije, ale każdy cios się liczy i po kilkunastu strzałach nie ma już siły stać.
func _suffer(worth: float, direction: Vector3, fells: float, stops: float, by_hand := false) -> void:
	_life = TOUGH
	hunting = true
	_lost = 0.0
	_last = world.player.global_position
	var down := lying()
	super(worth, direction, fells, stops, by_hand)
	if not down:
		_toll += worth
		_tire(direction)


func _singe(worth: float) -> void:
	super(worth)
	if not lying():
		_toll += worth
		_tire(-facing())


func _tire(direction: Vector3) -> void:
	if _toll < _limit:
		return
	_toll = 0.0
	_limit = randf_range(17.0, 19.0)
	hunting = true
	if _half_risen():
		_drop_back()
	elif not lying():
		_fall(direction)
	_out = LIES
	_voice("pig_death", 0.0, randf_range(0.94, 1.04))
	world.enemy_fell(self)


func perish() -> void:
	if not lying():
		_toll = _limit
		_tire(-facing())


## Kto zawsze wstaje, temu niczego się nie odrąbie.
func _loose() -> Array:
	return []


## Leży po tylu ciosach, że wstanie dopiero po dłuższej chwili.
func knocked_out() -> bool:
	return _out > 0.0
