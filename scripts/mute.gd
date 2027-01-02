class_name Mute
extends Pig
## Niemy: zasłania sobie oczy i usta cudzymi rękami, a własnych nie ma już do czego użyć. Dopóki jest cicho, nikogo nie krzywdzi.
## Gdy Marek na niego patrzy, stoi bez ruchu. Gdy się odwróci, skrada się za nim, ale czai się w pewnym oddaleniu i nie wychodzi poza swoje pomieszczenie.
## Bieg, strzał albo cios sprawiają, że odrywa ręce od twarzy, zwołuje potwory z okolicy i atakuje.

const CREEP := 1.1         # odrobinę wolniej, niż Marek chodzi
const KEEP := 2.9          # bliżej pleców sam nie podchodzi
const SHY := 2.1           # a kiedy to Marek się do niego cofa, od tej odległości sam ustępuje
const LEASH := 12.0        # pod gołym niebem nie odchodzi dalej od swojego miejsca
const HEARS := 9.0         # z tylu metrów słyszy bieg
const PATIENCE := 0.15     # i tyle sekund biegu znosi
const LAG := 0.35          # tyle sekund po odwróceniu wzroku znów rusza
const CONE := 0.42         # cosinus kąta, w którym Marek go widzi
const CALLS := 16.0        # z tylu metrów przychodzą inne, a w budynku słyszą go wszyscy
const SOUNDS := {"pig_squeal": "mute_hurt", "pig_hurt": "mute_hurt", "pig_death": "mute_death", "pig_snort": "mute_breath"}

var _met := false          # Marek już go widział albo stanął tuż obok
var _unwatched := 0.0
var _noise := 0.0
var _call := 0.0           # za ile sekund zawoła inne
var _leap := 2.0           # za ile sekund może znów rzucić się z wszystkimi rękami
var _walks := false
var _shies := false        # właśnie się cofa


func _init() -> void:
	super()
	radius = 0.27
	_life = float(randi_range(17, 19))
	run = 2.0
	rage = 2.3
	tough = 4.5
	charges = false
	claw_damage = 11
	claw_range = 1.6       # długie ręce sięgają dalej niż racica
	combo = 0.5
	breather = Vector2(0.6, 1.1)
	_nerve = tough


## Zawsze zaczyna z twarzą w dłoniach, bez względu na to, co robią inne.
func begin(_mode: String) -> void:
	_cover()
	anim.seek(randf(), true)


func _cover() -> void:
	state = State.WAIT
	collision_layer = 0    # spokojny nikogo nie zatrzymuje, więc nie zagrodzi drzwi
	collision_mask = 1
	_met = false
	_walks = false
	_noise = 0.0
	_call = 0.0
	home = start
	play("hush", 1.0, 0.4)


## Za drzwiami znów jest cicho, więc wraca na swoje miejsce i zasłania twarz.
func release() -> void:
	if not lying():
		go_home()


func go_home() -> void:
	super()
	_cover()


func hear() -> void:
	provoke()


## Na wołanie innego Niemego odpowiada tak samo jak na strzał.
func _spot() -> void:
	_blocked = 0.0
	roar()


func roar() -> void:
	_roared = true
	collision_layer = 4
	collision_mask = 5
	state = State.ROAR
	_timer = length_of("roar")
	_call = 0.62
	play("roar", 1.0, 0.08, true)


func _physics_process(delta: float) -> void:
	_leap = maxf(0.0, _leap - delta)
	if _call > 0.0 and not dead():
		_call -= delta
		if _call <= 0.0:
			_call_out()
	if state == State.WAIT:
		_linger(delta)
		return
	super(delta)
	if state == State.WANDER:  # zgubił Marka
		start = global_position
		_cover()


## Usta otwierają się szeroko, a słychać z nich samo powietrze. To wystarcza, żeby przyszły inne.
func _call_out() -> void:
	Sfx.play("mute_call", 0.0, randf_range(0.95, 1.05))
	var here := World.room_name(global_position)
	for e in world.enemies:
		if e != self and not e.dead() and (e.global_position.distance_to(global_position) < CALLS or here != "" and World.room_name(e.global_position) == here):
			e.summon()


func _linger(delta: float) -> void:
	var player := world.player
	velocity = Vector3.ZERO
	var to := player.global_position - global_position
	to.y = 0.0
	var dist := to.length()
	if minf(dist, global_position.distance_to(world.camera.global_position)) > World.AWAKE_RANGE:
		return
	var here := not world.unseen and player.state not in [Player.State.DEAD, Player.State.SCRIPTED] and World.room_name(global_position) == World.room_name(player.global_position)
	_noise = _noise + delta if here and dist < HEARS and player.running() else 0.0
	if _noise > PATIENCE:
		provoke()
		return
	var seen := here and watched(player)
	_unwatched = 0.0 if seen else _unwatched + delta
	if here and (seen and dist < 10.0 or dist < 3.0):
		_met = true
	if here and dist < 0.6:  # ustępuje, kiedy Marek na niego wchodzi
		velocity = -to.normalized() * 1.2 if dist > 0.05 else facing() * -1.2
		play("hush_walk", 1.0, 0.1)
	elif seen:
		anim.speed_scale = 0.0
	elif here and _met and _unwatched > LAG:
		_follow(player, dist, delta)
		_breathe(dist, delta)
	elif anim.assigned_animation == "hush_walk" and not here:
		play("hush", 1.0, 0.3)
	velocity += _push
	_push *= exp(-7.0 * delta)
	move_and_slide()
	position.y = 0.0
	_steps(delta)
	animate(delta)


## Marek patrzy w jego stronę i nic mu go nie zasłania. Liczy się to, dokąd zwrócony jest Marek, a nie to, co pokazuje kamera.
func watched(player: Player) -> bool:
	var to := global_position - player.global_position
	to.y = 0.0
	return to.length() < 0.05 or player.facing().dot(to.normalized()) > CONE and world.sees(player.global_position + Vector3.UP * 1.6, global_position + Vector3.UP * 1.8)


func _follow(player: Player, dist: float, delta: float) -> void:
	var goal := player.global_position
	if World.room_name(global_position) == "" and goal.distance_to(start) > LEASH:
		goal = start
		dist = global_position.distance_to(start) + KEEP - 0.3
	elif dist < SHY + (0.4 if _shies else 0.0):
		_shies = true
		_retreat(player, dist, delta)
		return
	_shies = false
	_walks = dist > KEEP + (0.0 if _walks else 0.3)  # zapas, żeby nie dreptał w miejscu
	if not _walks:
		turn_towards(player.global_position, 2.0 * delta)
		play("hush", 1.0, 0.3)
		return
	var off := turn_towards(_way_to(goal, delta), 3.2 * delta)
	play("hush_walk", 1.0, 0.25)
	velocity = facing() * CREEP * (1.0 if off < 0.9 else 0.15)


## Cofa się, nie odwracając twarzy od Marka, dopóki ma dokąd.
func _retreat(player: Player, dist: float, delta: float) -> void:
	_walks = false
	turn_towards(player.global_position, 2.0 * delta)
	var back := (global_position - player.global_position) / maxf(dist, 0.05)
	if test_move(global_transform, back * 0.12):
		play("hush", 1.0, 0.3)
		return
	play("hush_walk", -1.0, 0.25)
	velocity = Vector3(back.x, 0, back.z) * CREEP * 0.9


## Z bliska słychać, jak oddycha przez palce.
func _breathe(dist: float, delta: float) -> void:
	_moan -= delta
	if _moan <= 0.0:
		_moan = randf_range(2.6, 4.2)
		if dist < 7.0:
			Sfx.play("mute_breath", -1.0 - dist * 2.0, randf_range(0.92, 1.06))


## Długi skok z wszystkimi rękami wyciągniętymi do twarzy.
func _pounces(dist: float, off: float) -> bool:
	if _leap > 0.0 or dist < 1.7 or dist > 2.9 or off > 0.35 or not _clear_way(dist):
		return false
	_leap = randf_range(3.0, 5.0)
	_again = false
	_strike_with("chop", 0.52, 20, 1.5, 3.4)
	return true


func _swipe() -> void:
	_left = not _left and "arm.L" not in _torn
	_strike_with("claw_left" if _left else "claw", 0.39, claw_damage, claw_range + 0.1, 1.5)


func _suffer(worth: float, direction: Vector3, fells: float, stops: float, by_hand := false) -> void:
	var quiet := state == State.WAIT
	super(worth, direction, fells, stops, by_hand)
	if not quiet or dead():
		return
	if state == State.CHASE:  # cios go nie zatrzymał, więc najpierw odrywa ręce od twarzy
		roar()
	else:
		_call = 0.5
		if not lying():
			collision_layer = 4
			collision_mask = 5


func _voice(sound: String, volume_db: float, pitch: float) -> void:
	Sfx.play(SOUNDS.get(sound, "mute_breath"), volume_db, pitch * voice)


func _steps(delta: float) -> void:
	if velocity.length() < 0.5 or state not in [State.WAIT, State.CHASE]:
		return
	_step -= delta * absf(anim.speed_scale)
	if _step <= 0.0:
		_step = length_of(anim.current_animation) / 2.0
		var far := global_position.distance_to(world.player.global_position)
		if far < 12.0:
			Sfx.play_any("mute_step", 2, (-9.0 if state == State.WAIT else -2.0) - far * 1.2)
