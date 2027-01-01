class_name Player
extends Actor
## Bohater. Domyślnie sterowanie "czołgowe" jak w Resident Evil 2: lewo i prawo obracają postać.

enum State { FREE, AIM, RELOAD, GRABBED, PUSH, HURT, DEAD, SCRIPTED, DRINK }

const WALK := 1.35
const RUN := 3.1
const HURT := [0.75, 1.7]    # chód i bieg ciężko rannego
const POISONED := [0.9, 2.3] # i zatrutego, który poza tym się trzyma
const HOBBLE := 1.2          # od tej prędkości ranny już biegnie
const BACK := 0.85
const TURN := 2.7
const MOVE_TURN := 9.0
const SPEED_UP := 9.0       # metry na sekundę kwadrat
const SLOW_DOWN := 14.0
const AIM_RANGE := 13.0
const AUTO_RANGE := 7.0    # do tylu metrów broń sama trzyma się celu
const BODY_RANGE := 1.7    # z tak bliska można celować w leżące ciało
const MELEE_RANGE := 3.0   # z nożem albo rurą w ręku patrzy na kogoś dopiero z tak bliska
const FINISH := 2.0        # tak daleko od siebie dobija leżącego nożem, rurą i siekierą
const FINISH_SHOT := 4.0   # a tak daleko strzałem
const NEARER := 0.6        # o tyle bliżej musi stać następny, żeby broń sama się na niego przestawiła
const SLASH_REACH := 1.3
const STAB_REACH := 1.35
const SWING_REACH := 1.75
const CHOP_REACH := 1.35   # siekiera jest krótsza od rury
const CHARGE := 0.17       # kto trzyma akcję przez tyle sekund, ten uderza znad głowy, a kto puści wcześniej, macha w bok
## Ciosy: animacja, po ilu sekundach dochodzi, do jakiej odległości bohater sam podchodzi, po ilu sekundach może przyjść następny i ile kosztuje tchu.
const BLOWS := {
	"slash": {"clip": "knife_slash", "hits": 0.20, "near": 0.95, "wait": 0.62, "effort": 0.0},
	"stab": {"clip": "knife_stab", "hits": 0.34, "near": 0.75, "wait": 0.90, "effort": 0.0},
	"swing": {"clip": "pipe_swing", "hits": 0.26, "near": 1.2, "wait": 0.56, "effort": 0.065},
	"swing_back": {"clip": "pipe_back", "hits": 0.25, "near": 1.2, "wait": 0.56, "effort": 0.065},
	"heavy": {"clip": "pipe_heavy", "hits": 0.42, "near": 1.15, "wait": 1.0, "effort": 0.12},
	"smash": {"clip": "pipe_smash", "hits": 0.42, "near": 1.05, "wait": 0.95, "effort": 0.08},
	"chop": {"clip": "axe_chop", "hits": 0.19, "near": 0.95, "wait": 0.42, "effort": 0.05},
	"chop_back": {"clip": "axe_back", "hits": 0.19, "near": 0.95, "wait": 0.42, "effort": 0.05},
	"cleave": {"clip": "axe_heavy", "hits": 0.36, "near": 0.92, "wait": 0.82, "effort": 0.10},
	"hew": {"clip": "axe_smash", "hits": 0.37, "near": 0.85, "wait": 0.80, "effort": 0.06},
}
## Którym ciosem bije broń oburęczna: z prawej, z lewej, znad głowy i w leżącego.
const SETS := {"pipe": ["swing", "swing_back", "heavy", "smash"], "axe": ["chop", "chop_back", "cleave", "hew"]}
## Kiedy w trakcie ładowania widać nabój w palcach i spłonki w bębnie, w sekundach animacji.
const ROUNDS := {
	"revolver_round": [[0.90, 1.26], [1.32, 1.56], [1.62, 1.86]],
	"revolver_brass": [[0.0, 0.56], [1.56, 9.0]],
	"rifle_round": [[0.72, 1.08], [1.16, 1.42], [1.50, 1.76]],
}
const MUZZLE := {"shotgun": 0.66, "rifle": 0.98}  # jak daleko od dłoni kończy się lufa
const WINDED := 13.0       # po tylu sekundach biegu brakuje mu tchu
const RECOVERY := 11.0     # a tyle trwa, zanim odetchnie
const TOUGHER := 0.9       # po alkoholu ciosy bolą odrobinę mniej
const TIRELESS := 0.8      # a zmęczenie przychodzi wolniej
## Picie w sekundach animacji: kiedy widać butelkę, kiedy słychać korek i łyki i kiedy alkohol zaczyna działać.
const BOTTLE := [0.38, 2.50]
const DRINKS := ["bottle", "medicine", "antidote"]
const SIPS := [[0.70, "cork"], [1.14, "gulp"], [1.42, "gulp"], [1.70, "gulp"]]
const THROWN := 0.30       # po tylu sekundach zamachu butelka wylatuje z ręki
const THROW_RANGE := 10.0  # tak daleko sama szuka celu
const LOB := 6.0           # a bez celu leci na tyle metrów
const PANTING := false     # głośny oddech wyłączony, dopóki nie będzie lepszego nagrania

signal died
signal poisoned(now: bool)  # trucizna zaczęła albo przestała działać
signal fired(origin: Vector3, direction: Vector3, target: Enemy)
signal threw(from: Vector3, to: Vector3)
signal struck(target: Enemy, blow: String)  # cios dosięga celu albo jego miejsca

var state := State.FREE
var grime: Grime           # krew na ubraniu
var struggle := 0.0
var lift := 0.0            # w scence: jak wysoko nad podłogą jest postać
var prop := ""             # i co trzyma w lewej ręce, na przykład "bottle"
var grace := 0.0           # chwila spokoju po wyrwaniu się z uścisku

var _way := []             # w scence: miejsca, do których jeszcze idzie
var _going := ["walk", 0.95]
var _timer := 0.0
var _cooldown := 0.0
var _turn_left := 0.0
var _last_phase := 0.0
var _move_basis := Basis.IDENTITY
var _last_input := Vector2.ZERO
var _target: Enemy
var _fallen: Enemy         # leżący, którego bohater dobija; stojący obok nie odciągają od niego broni
var _beaten := false       # i czy oberwał już na ziemi
var _turned := false       # gracz sam obrócił broń, więc liczy się to, na kogo teraz patrzy
var _manual := 0.0         # gracz sam obraca bronią, więc celowanie na chwilę odpuszcza
var _queued := 0.0         # strzał wciśnięty odrobinę za wcześnie
var _pitch := 0.0          # pochylenie broni ku leżącym i czołgającym się
var _speed := 0.0
var _drift := Vector3.ZERO # prędkość, gdy patrzy się z jego oczu
var _walked := 0.0         # i droga od ostatniego kroku
var _wedged := 0.0
var _strike := 0.0         # za ile sekund dojdzie cios
var _blow := ""
var _charge := 0.0         # za ile sekund okaże się, czy to zwykły zamach, czy cios znad głowy; do tego czasu broń się nie rusza
var _sideways := ""        # zwykły zamach, na który wtedy czeka
var _shove := Vector3.ZERO # pęd po uderzeniu czegoś ciężkiego
var _step := Vector3.ZERO  # krok ku celowi podczas ciosu
var _tired := 0.0          # 0: wypoczęty, 1: bez tchu
var _cup := "bottle"       # z czego pije
var _sip := 0              # ile dźwięków z SIPS już było
var _daze := 0.0           # zegar chwiejnego kroku
var _release := 0.0        # za ile sekund butelka wyleci z ręki
var _spare := ""           # broń, do której wraca po ostatnim rzucie
var _wick: Flames          # płonący bandaż w szyjce
var _venom := 0.0          # za ile sekund trucizna zabierze następny punkt zdrowia
var _lens := Vector3.ZERO  # szkło latarki względem klatki piersiowej
var _breath := 0.0         # za ile sekund następny oddech, który słychać


func _physics_process(delta: float) -> void:
	_timer = maxf(0.0, _timer - delta)
	_cooldown = maxf(0.0, _cooldown - delta)
	grace = maxf(0.0, grace - delta)
	Game.drunk = maxf(0.0, Game.drunk - delta)
	_daze += delta
	_ail(delta)
	velocity = Vector3.ZERO
	if state != State.FREE:
		_speed = 0.0
	if state not in [State.FREE, State.AIM, State.RELOAD]:
		_drift = Vector3.ZERO
	match state:
		State.FREE: _free(delta)
		State.AIM: _aim(delta)
		State.RELOAD:
			play(_clip("reload"))
			if world.eyes.active:
				_wander(delta, 0.6)
			if _timer == 0.0:
				Game.reload()
				state = State.AIM if Input.is_action_pressed("aim") else State.FREE
		State.DRINK: _drink()
		State.GRABBED:
			play("grabbed")
			for a in ["action", "left", "right", "forward", "back", "aim"]:
				if Input.is_action_just_pressed(a):
					struggle += 1.0
		State.PUSH, State.HURT:
			if _timer == 0.0:
				state = State.FREE
		State.SCRIPTED: _stroll(delta)
	velocity += _shove
	_shove *= exp(-6.0 * delta)
	var before := position
	if state != State.SCRIPTED:  # w scence przesuwa go sama scenka, także przez ściany
		move_and_slide()
		_unwedge(before, delta)
		lift = 0.0
		prop = ""
		_way.clear()
	position.y = lift
	_tilt(delta)
	animate(delta)
	_footsteps()
	_breathe(delta)
	grime.dry(delta)
	_show_rounds()
	_light_wick(delta)
	_switch_torch()


## W scence: idzie po kolei przez podane miejsca. clip: "walk" albo "run", pace: metry na sekundę.
func walk_to(points: PackedVector2Array, pace := 0.95, clip := "walk") -> void:
	_way = Array(points)
	_going = [clip, pace]


func walking() -> bool:
	return not _way.is_empty()


func _stroll(delta: float) -> void:
	if _way.is_empty():
		return
	var to: Vector2 = _way[0]
	var off := turn_towards(Vector3(to.x, 0, to.y), 4.5 * delta)
	velocity = facing() * _going[1] * (1.0 if off < 0.9 else 0.25)
	position += velocity * delta
	play(_going[0], _going[1] / (RUN if _going[0] == "run" else WALK), 0.25)
	if Vector2(position.x, position.z).distance_to(to) < (0.10 if _way.size() == 1 else 0.3):
		_way.pop_front()
		if _way.is_empty():
			velocity = Vector3.ZERO
			play("idle", 1.0, 0.3)


func torch_lit() -> bool:
	return not Game.flags.get("torch_off", false) and visible


## Szkło latarki na prawej piersi, razem z ruchem tułowia.
func torch_point() -> Vector3:
	if world.eyes.active:  # trochę z boku i poniżej oczu, żeby skała miała cienie
		return world.eyes.at() + world.camera.global_basis * Vector3(-0.16, -0.24, 0.0)
	if _lens == Vector3.ZERO:
		var box: AABB = (_parts["torch"] as MeshInstance3D).get_aabb()
		_lens = skeleton.get_bone_global_rest(bone_index("chest")).affine_inverse() * Vector3(box.get_center().x, box.end.y - 0.025, box.end.z)
	return skeleton.global_transform * skeleton.get_bone_global_pose(bone_index("chest")) * _lens


## Świeci przed siebie i lekko w dół, a snop kołysze się razem z tułowiem.
func torch_way() -> Vector3:
	if world.eyes.active:  # świeci tam, gdzie patrzy
		return (world.eyes.way() + Vector3.DOWN * 0.04).normalized()
	var i := bone_index("chest")
	var turn := (skeleton.get_bone_global_pose(i).basis * skeleton.get_bone_global_rest(i).basis.inverse()).orthonormalized()
	var chest := (skeleton.global_basis.orthonormalized() * turn * Vector3.BACK).normalized()
	var way := facing().lerp(Vector3(chest.x, clampf(chest.y, -0.5, 0.3), chest.z), 0.35).normalized()
	return (way + Vector3.DOWN * 0.13).normalized()


func _switch_torch() -> void:
	if Input.is_action_just_pressed("torch") and state in [State.FREE, State.AIM]:
		Game.flags["torch_off"] = torch_lit()
		Sfx.play("torch", -4.0, 1.0 if torch_lit() else 0.88)


## Nabój znika z palców, gdy wejdzie do komory, a następny pojawia się, gdy ręka się cofnie.
func _show_rounds() -> void:
	for part: String in ROUNDS:
		var loading := state == State.RELOAD and part.begins_with(Game.weapon)
		var t := anim.current_animation_position if loading else 0.0
		var seen: bool = part == "revolver_brass" and not loading or loading and ROUNDS[part].any(func(w: Array) -> bool: return t >= w[0] and t < w[1])
		_parts[part].visible = seen and part.begins_with(Game.weapon) and Game.weapon != ""
	_parts["backpack"].visible = Game.flags.get("backpack", false)
	for part: String in DRINKS:
		_parts[part].visible = part == prop or part == _cup and state == State.DRINK and anim.current_animation_position >= BOTTLE[0] and anim.current_animation_position < BOTTLE[1]


## Wyciąga butelkę i pije. Kto przerwie mu przed ostatnim łykiem, ten ratuje butelkę, ale nie zdrowie.
func drink(what := "bottle") -> void:
	_cup = what
	state = State.DRINK
	_sip = 0
	play(_carry("drink"), 1.0, 0.12, true)
	_timer = length_of(_carry("drink"))


func _drink() -> void:
	if _sip < SIPS.size() and anim.current_animation_position >= SIPS[_sip][0]:
		Sfx.play(SIPS[_sip][1], -3.0, randf_range(0.94, 1.06))
		_sip += 1
		if _sip == SIPS.size():
			var ill := Game.poison > 0.0
			Game.drink(_cup)
			if ill and Game.poison == 0.0:
				poisoned.emit(false)
			_tired = maxf(0.0, _tired - 0.25)
	if _timer == 0.0:
		state = State.FREE


## Jad dostaje się do krwi z podaną szansą. Kolejna dawka tylko przedłuża zatrucie.
func envenom(chance: float) -> void:
	if state in [State.DEAD, State.SCRIPTED] or Game.god or randf() >= chance:
		return
	var fresh := Game.poison == 0.0
	Game.poison = Game.POISON
	if fresh:
		_venom = Game.POISON_EVERY
		poisoned.emit(true)


## Trucizna powoli zabiera zdrowie, ale nie zabija, a po dłuższym czasie sama mija.
func _ail(delta: float) -> void:
	if Game.poison == 0.0 or state in [State.DEAD, State.SCRIPTED]:
		return
	Game.poison = maxf(0.0, Game.poison - delta)
	_venom -= delta
	if _venom <= 0.0:
		_venom += Game.POISON_EVERY
		if not Game.god and Game.hp > Game.POISON_LEAVES:
			Game.hp -= 1
	if Game.poison == 0.0:
		poisoned.emit(false)


## Chwiejny krok: wolna, nierówna fala od -1 do 1, tym większa, im bardziej jest pijany.
func _stagger(shift := 0.0) -> float:
	return (sin(_daze * 1.15 + shift) + 0.6 * sin(_daze * 1.9 + 1.0 + shift)) / 1.6 * Game.tipsy()


## Ostatnia deska ratunku: jeśli gracz chce iść, a nie może ruszyć w żadną stronę, przestawia go na najbliższe wolne miejsce.
func _unwedge(before: Vector3, delta: float) -> void:
	_wedged = _wedged + delta if velocity.length() > 0.1 and _shove.length() < 0.1 and position.distance_to(before) < 0.001 else 0.0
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
	_choose_weapon()
	if Input.is_action_pressed("aim") and Game.weapon != "":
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
	if world.eyes.active:
		_look_around(delta)
		return
	var hurt := Game.ailing()
	var speed := 0.0
	if not Game.tank():
		speed = _modern_input(delta)
	else:
		speed = _tank_input(delta)
	_speed = move_toward(_speed, speed, (SPEED_UP if absf(speed) > absf(_speed) else SLOW_DOWN) * delta)
	velocity = facing() * _speed
	if Game.tank():  # po alkoholu znosi go na boki
		yaw += _stagger() * 0.55 * clampf(absf(_speed) / WALK, 0.0, 1.0) * delta
	if hurt and _speed > HOBBLE:
		play(_carry("run_hurt"), _speed / 2.33, 0.18)
	elif _speed > WALK * 1.15:
		play(_carry("run"), clampf(_speed / RUN, 0.75, 1.0) * 0.9, 0.18)
	elif _speed > 0.15:
		play(_carry("limp" if hurt else "walk"), _speed / 0.6 if hurt else maxf(_speed / WALK, 0.6), 0.18)
	elif _speed < -0.1:
		play(_carry("back_hurt" if hurt else "back"), 1.0, 0.18)
	elif Game.tank() and Input.get_axis("left", "right") != 0.0 or _turn_left > 0.0:
		play(_carry("turn_hurt" if hurt else "turn"), 1.0, 0.15)
	else:
		play(_carry("idle_hurt" if hurt else ("idle_tired" if _tired > 0.5 else "idle")), 1.0, 0.25)


## Z oczu Marka: mysz i prawa gałka obracają, a ruch idzie względem wzroku. Broń cały czas jest w rękach, tylko opuszczona, patrz Eyes.
func _look_around(delta: float) -> void:
	if world.eyes.strikes():
		state = State.AIM
		_timer = 0.0
		_queued = 0.3
		return
	_wander(delta, 1.0)
	play(_clip("idle" if Game.melee() else "aim_idle") if Game.weapon != "" else "idle", 1.0, 0.15)


func _wander(delta: float, part: float) -> void:
	var v := Input.get_vector("left", "right", "forward", "back")
	if world.eyes.turning():
		yaw -= v.x * TURN * delta
		v.x = 0.0
	if Game.drunk > 0.0:
		yaw += _stagger() * 0.35 * v.length() * delta
	var pace := _pace() if part == 1.0 else WALK * part
	var want := (facing() * -v.y * (1.0 if v.y < 0.0 else 0.7) - global_basis.x * v.x * 0.8) * pace  # +X to lewa strona bohatera
	_drift = _drift.move_toward(want, (SPEED_UP if want.length() > _drift.length() else SLOW_DOWN) * delta)
	_speed = _drift.length()
	velocity = _drift


## Nazwa ruchu z bronią w ręku. Długa broń wymaga obu rąk także w marszu.
func _clip(what: String) -> String:
	var w: Dictionary = Game.WEAPONS[Game.weapon]
	return w.get(what, w["clips"] + what)


func _carry(what: String) -> String:
	return "long_" + what if Game.two_handed() else what


## Zmiana broni klawiszem, bez otwierania ekwipunku.
func _choose_weapon() -> bool:
	var before := Game.weapon
	if Input.is_action_just_pressed("next_weapon"):
		Game.next_weapon()
	for w: String in Game.WEAPONS:
		if Input.is_action_just_pressed(w) and Game.has(w):
			Game.weapon = w
	hold(Game.weapon)
	if not Game.thrown():
		_spare = Game.weapon
	if Game.weapon != before:
		Sfx.play("draw", -7.0)
	return Game.weapon != before


## Jak szybko teraz idzie albo biegnie.
func _pace() -> float:
	var run := Input.is_action_pressed("run")
	if Game.ailing():
		return (HURT if Game.condition() == 2 else POISONED)[int(run)]
	return RUN if run else WALK


func _tank_input(delta: float) -> float:
	yaw -= Input.get_axis("left", "right") * TURN * delta
	if Input.is_action_pressed("forward"):
		return _pace()
	if Input.is_action_pressed("back"):
		return -BACK
	return 0.0


## Ruch względem kamery. Po cięciu kierunek zostaje ten sam, dopóki gracz nie zmieni wychylenia.
func _modern_input(delta: float) -> float:
	var v := Input.get_vector("left", "right", "forward", "back")
	if v.length() < 0.2:
		_last_input = Vector2.ZERO
		return 0.0
	if _last_input == Vector2.ZERO or absf(_last_input.angle_to(v)) > 0.5:
		_last_input = v
		_move_basis = world.camera.global_basis
	var right := _move_basis.x
	var ahead := Vector3.UP.cross(right)
	var dir := (right * v.x - ahead * v.y).normalized().rotated(Vector3.UP, _stagger() * 0.35)
	var diff := turn_towards(global_position + dir, MOVE_TURN * delta)
	if diff > 1.9:
		return 0.01
	return _pace()


func _start_aim() -> void:
	state = State.AIM
	if Game.thrown():
		Sfx.play("lighter", -4.0)
	play(_clip("aim"), 1.0, 0.1, true)
	_timer = length_of(_clip("aim"))


func _start_reload() -> bool:
	if Game.loadable() == 0:
		return false
	state = State.RELOAD
	_timer = length_of(_clip("reload"))
	play(_clip("reload"), 1.0, 0.1, true)
	Sfx.play(_clip("reload"), -4.0)
	if Game.weapon == "shotgun":  # po złamaniu luf wypadają puste łuski
		get_tree().create_timer(0.5).timeout.connect(func() -> void: world.casings(bone_position("hand.R") + facing() * 0.12, -facing()))
	elif Game.weapon == "revolver":  # a z odchylonego bębna wysypują się prosto na ziemię
		get_tree().create_timer(0.56).timeout.connect(func() -> void: world.casings(bone_position("hand.R") + facing() * 0.05 + global_basis.x * 0.04, facing() * 0.2 - Vector3.UP, 6 - Game.rounds(), Color(0.62, 0.44, 0.16)))
	return true


func _aim(delta: float) -> void:
	var eyes := world.eyes.active
	if not Input.is_action_pressed("aim") and _cooldown == 0.0 and _charge == 0.0 and not (eyes and _queued > 0.0):
		state = State.FREE
		_target = null
		_queued = 0.0
		return
	_queued = maxf(0.0, _queued - delta)
	if Input.is_action_just_pressed("action"):
		_queued = 0.3
	var turn := Input.get_axis("left", "right") if not eyes else 0.0
	if eyes:
		_wander(delta, 0.7)
	_manual = 0.35 if turn != 0.0 else maxf(0.0, _manual - delta)
	if turn != 0.0:
		yaw -= turn * TURN * 0.6 * delta
	if _cooldown == 0.0 and _charge == 0.0 and _choose_weapon():
		_start_aim()
		return
	var ready_to_fire := _track(delta)
	if _release > 0.0:
		_release = maxf(0.0, _release - delta)
		if _release == 0.0:
			_let_go()
	_swing_weapon(delta)
	if _timer > 0.0 or _cooldown > 0.0 or _charge > 0.0:
		return
	if not (Game.melee() and anim.current_animation in ["pipe_swing", "pipe_back", "axe_chop", "axe_back"]):  # po zamachu broń sama wraca do gardy
		play(_clip("idle" if Game.melee() else "aim_idle"), 1.0, 0.1)
	if Input.is_action_just_pressed("reload"):
		_start_reload()
	elif _queued > 0.0 and ready_to_fire:
		_queued = 0.0
		if Game.melee():
			_attack()
		elif Game.thrown():
			_cooldown = length_of("throw")
			_release = THROWN
			play("throw", 1.0, 0.06, true)
		elif Game.spend():
			var heavy := Game.two_handed()
			_cooldown = length_of(_clip("shoot")) if heavy else 0.55
			play(_clip("shoot"), 1.0, 0.0, true)
			kick("chest", Vector3.UP, -facing() + global_basis.x * randf_range(-0.6, 0.6), 3.0 if heavy else 1.6)
			kick("head", Vector3.UP, -facing(), -3.5 if heavy else -2.0)
			Sfx.play({"shotgun": "shotgun", "rifle": "rifle"}.get(Game.weapon, "gunshot"), -1.0, randf_range(0.97, 1.03))
			_beaten = _beaten or _target != null and _target == _fallen
			fired.emit(muzzle(), facing(), _target)
		elif not _start_reload():
			_cooldown = 0.3
			Sfx.play("empty")


## Butelka leci do celu, a bez celu kawałek przed siebie. Po ostatniej bohater wraca do poprzedniej broni.
func _let_go() -> void:
	var to := global_position + facing() * LOB * (clampf(1.0 + world.eyes.pitch * 1.4, 0.35, 1.7) if world.eyes.active else 1.0)
	if _target:
		to = _target.bone_position(_target.heart)
		to += _target.velocity * maxf(0.28, wick().distance_to(to) / Firebomb.SPEED) * 0.8  # tam, gdzie zaraz będzie
	Sfx.play("heave", -3.0, 1.15)
	threw.emit(wick(), to)
	_parts["molotov"].visible = false
	Game.take("molotov")
	if not Game.has("molotov") and Game.has(_spare):
		Game.weapon = _spare


## Koniec bandaża wystającego z butelki.
func wick() -> Vector3:
	var m: MeshInstance3D = _parts["molotov"]
	var box := m.mesh.get_aabb()
	var i := bone_index("hand.R")
	return skeleton.global_transform * skeleton.get_bone_global_pose(i) * skeleton.get_bone_global_rest(i).affine_inverse() * Vector3(box.get_center().x, box.get_center().y, box.end.z)


## Bandaż płonie tylko wtedy, gdy bohater szykuje się do rzutu.
func _light_wick(delta: float) -> void:
	var lit_up: bool = state == State.AIM and Game.thrown() and _parts["molotov"].visible and _timer < 0.25
	if lit_up and _wick == null:
		_wick = Flames.new()
		world.add_child(_wick)
		_wick.add(wick(), 0.30)
		_wick.add(wick(), 0.18)
	if _wick == null:
		return
	_wick.visible = lit_up
	if lit_up:
		_wick.move(0, wick() - Vector3(0, 0.03, 0))
		_wick.move(1, wick() - Vector3(0, 0.05, 0))
		_wick.burn(delta)


## Zaczyna cios: stojącego tnie albo wali rurą czy siekierą na przemian z prawej i z lewej, a leżącego i czołgającego się bije z góry.
func _attack() -> void:
	var low := _target != null and (not _target.upright() or _target.getting_up())
	if Game.weapon == "knife":
		_begin("stab" if low else "slash")
		return
	var blows: Array = SETS[Game.weapon]
	if low:
		_begin(blows[3])
	else:
		_sideways = blows[1] if anim.current_animation == BLOWS[blows[0]]["clip"] else blows[0]
		_charge = CHARGE


## Dopóki nie wiadomo, czy gracz przytrzyma cios, bohater czeka w gardzie, żeby nie zaczynać zamachu w złą stronę.
func _decide(delta: float) -> void:
	if not Input.is_action_pressed("action"):
		_begin(_sideways, minf(CHARGE - _charge, 0.07))  # to, co stracił na czekaniu, nadrabia na początku zamachu
		return
	_charge = maxf(0.0, _charge - delta)
	if _charge == 0.0:
		_begin(SETS[Game.weapon][2])


## Sam robi brakujący krok. skip: ile sekund z początku animacji pominąć.
func _begin(blow: String, skip := 0.0) -> void:
	var b: Dictionary = BLOWS[blow]
	var pace := 1.0 if b["effort"] == 0.0 else clampf(remap(_tired, 0.45, 1.0, 1.0, 0.7), 0.7, 1.0)  # bez tchu każda broń robi się ciężka
	_blow = blow
	_cooldown = (b["wait"] - skip) / pace
	_strike = (b["hits"] - skip) / pace
	_charge = 0.0
	_tired = minf(1.0, _tired + b["effort"] * (TIRELESS if Game.drunk > 0.0 else 1.0))
	_step = Vector3.ZERO
	if _target:
		var gap := _target.near_point(global_position) - global_position
		gap.y = 0.0
		_step = gap.normalized() * clampf(gap.length() - b["near"], 0.0, 0.35 if Game.weapon == "axe" else 0.55) / _strike
	play(b["clip"], pace, 0.04 if Game.weapon == "knife" else 0.07, true)
	if skip > 0.0:
		anim.seek(skip)
	if Game.weapon == "knife":
		Sfx.play("swing", -5.0, randf_range(0.9, 1.1))


func _swing_weapon(delta: float) -> void:
	if _charge > 0.0:
		_decide(delta)
		return
	if _strike == 0.0:
		return
	velocity = _step
	var before := _strike
	_strike = maxf(0.0, _strike - delta)
	if Game.weapon == "pipe" and before > 0.12 and _strike <= 0.12:  # świst wyprzedza uderzenie
		Sfx.play("heave", -5.0, randf_range(0.92, 1.08) * (0.88 if _blow in ["heavy", "smash"] else 1.0))
	elif Game.weapon == "axe" and before > 0.10 and _strike <= 0.10:
		Sfx.play("swing", -3.0, randf_range(0.78, 0.9))
	if _strike == 0.0:
		_beaten = _beaten or _target != null and _target == _fallen
		struck.emit(_target, _blow)


## Rura odbiła się od muru: ręce odskakują.
func bounce() -> void:
	kick("arm.R", Vector3.DOWN, -facing(), 6.0)
	kick("arm.L", Vector3.DOWN, -facing(), 6.0)
	kick("chest", Vector3.UP, -facing(), 2.5)


func running() -> bool:
	return state == State.FREE and _speed > WALK * 1.15


## Po długim biegu albo kilku zamachach rurą brakuje mu tchu, aż odetchnie. Słychać to tylko przy włączonym PANTING.
func _breathe(delta: float) -> void:
	var worn := Game.condition()
	if running():
		_tired = minf(1.0, _tired + delta / WINDED * (1.0 + 0.4 * worn) * (TIRELESS if Game.drunk > 0.0 else 1.0))
	elif _cooldown == 0.0:  # w trakcie ciosu nie odpoczywa
		_tired = maxf(0.0, _tired - delta / RECOVERY)
	_breath = maxf(0.0, _breath - delta)
	if not PANTING or _breath > 0.0 or state in [State.GRABBED, State.HURT, State.DEAD, State.SCRIPTED]:
		return
	if _tired > 0.45:
		_breath = lerpf(1.75, 1.18, _tired)
		Sfx.play_any("pant", 4, lerpf(-14.0, -3.0, _tired))
	elif worn == 2:
		_breath = 2.3
		Sfx.play_any("wheeze", 3, -6.0)
	elif worn == 1:
		_breath = 3.6
		Sfx.play_any("wheeze", 3, -15.0)


## Broń sama trzyma się bliskiego celu, a przy podnoszeniu obraca się też do dalszego.
## Kto padnie, ten zostaje celem, dopóki bohater go nie dobije albo gracz sam nie obróci broni.
## Inne leżące ciała liczą się tylko z bardzo bliska i tak samo, czy zombie nie żyje, czy udaje.
## Zwraca, czy lufa patrzy już mniej więcej na cel.
func _track(delta: float) -> bool:
	var before := _target if is_instance_valid(_target) and _target in world.enemies else null
	_target = null
	if world.eyes.active and not world.eyes.guided:
		_target = _sight()
		return true
	if _manual > 0.0:
		_fallen = null
		_turned = true
		return true
	if before and before != _fallen and before.lying():
		_fallen = before
		_beaten = false
	if _finishing():
		_target = _fallen
	else:
		_fallen = null
		_target = _pick(before)
	_turned = false
	if _target == null:
		return true
	return turn_towards(_target.near_point(global_position) if Game.melee() else _target.aim_point(), delta * 12.0) < 0.12


## W kogo teraz celuje, albo null.
func aimed_at() -> Enemy:
	return _target if state == State.AIM and is_instance_valid(_target) else null


## Z oczu Marka broń nie szuka celu sama: trafia to, co jest pod celownikiem, a nożem, rurą i siekierą tego, kto stoi tuż przed nim.
func _sight() -> Enemy:
	_fallen = null
	if not Game.melee():
		return world.eyes.sighted(THROW_RANGE if Game.thrown() else AIM_RANGE, 0.6 if Game.thrown() else 0.16)
	var body := world.closest_body(global_position, facing(), BODY_RANGE, 0.5)
	var ahead := world.closest_enemy(global_position, MELEE_RANGE, facing(), 0.6)
	return body if ahead == null or body and world.eyes.pitch < -0.55 else ahead


func _pick(before: Enemy) -> Enemy:
	var reach := MELEE_RANGE if Game.melee() else (THROW_RANGE if Game.thrown() else (AIM_RANGE if _timer > 0.0 else AUTO_RANGE))
	if _turned:
		var body := world.closest_body(global_position, facing(), BODY_RANGE, 0.85)
		var ahead := body if body else world.closest_enemy(global_position, reach, facing(), 0.85)
		if ahead:
			return ahead
	var best := world.closest_enemy(global_position, reach)
	if best == null:
		return world.closest_body(global_position, facing(), BODY_RANGE)
	if before and before != best and not before.lying() and world.sees(global_position + Vector3.UP, before.global_position + Vector3.UP):
		var gap := before.global_position.distance_to(global_position)
		if gap < reach and gap < best.global_position.distance_to(global_position) + NEARER:
			return before
	return best


## Czy wciąż jest kogo dobijać. Martwego puszcza po ciosie, który dostał już na ziemi, bo skąd bohater ma wiedzieć, że to koniec.
func _finishing() -> bool:
	if not is_instance_valid(_fallen) or _fallen not in world.enemies or _fallen.upright() or Game.thrown():
		return false
	if _beaten and _fallen.dead() and _cooldown == 0.0:
		return false
	var to := _fallen.near_point(global_position) - global_position
	to.y = 0.0
	var gap := to.length()
	if gap > (FINISH if Game.melee() else FINISH_SHOT) or gap > 0.4 and facing().dot(to / gap) < 0.2:
		return false
	if Game.melee():
		return true
	var other := world.closest_enemy(global_position, minf(gap, 2.0))  # z bronią palną ważniejszy jest ten, kto podszedł bliżej
	return other == null or not other.dangerous()


## Pochyla ręce i głowę ku celowi: do stojącego odrobinę, do leżącego albo czołgającego się mocno, a do pająka na ścianie unosi.
func _tilt(delta: float) -> void:
	var want := 0.0
	if state == State.AIM and _target and not world.eyes.active and not Game.melee() and not Game.thrown():  # nóż i rura mają osobny ruch w dół
		want = clampf(atan2(1.35 - _target.aim_height(), _target.aim_point().distance_to(global_position)), -0.5, 0.8)
	_pitch = move_toward(_pitch, want, delta * 4.0)
	var sway := _stagger(0.8) if state in [State.FREE, State.AIM, State.RELOAD] else 0.0  # pijany kołysze tułowiem, a broń pływa mu w rękach
	var arms := Vector3(0.05 * _stagger(2.0), 0.05 * sway, 0) if state == State.AIM else Vector3.ZERO
	bend("arm.L", Vector3(_pitch * 0.85, 0, 0) + arms)
	bend("arm.R", Vector3(_pitch * 0.9, 0, 0) + arms)
	bend("spine", Vector3(0.05 * absf(sway), 0, 0.10 * sway))
	bend("chest", Vector3(_pitch * 0.12, 0, 0.05 * sway))
	bend("head", Vector3(_pitch * 0.45 + 0.10 * absf(sway), 0, -0.22 * sway))


func muzzle() -> Vector3:
	if world.eyes.active:
		return bone_position("hand.R") + world.eyes.way() * (MUZZLE.get(Game.weapon, 0.42) as float) + Vector3(0, 0.04, 0)
	return bone_position("hand.R") + (facing() * cos(_pitch) + Vector3.DOWN * sin(_pitch)) * (MUZZLE.get(Game.weapon, 0.42) as float) + Vector3(0, 0.04, 0)


func grab_start() -> void:
	state = State.GRABBED
	_strike = 0.0
	_charge = 0.0
	_release = 0.0
	struggle = 0.0
	play("grabbed", 1.0, 0.08, true)


func grab_end() -> void:
	if state == State.GRABBED:
		state = State.PUSH
		grace = 1.6
		_timer = length_of("push")
		play("push", 1.0, 0.05, true)


## push: w którą stronę i z jaką prędkością cios odrzuca bohatera.
func damage(amount: int, stagger := true, push := Vector3.ZERO) -> void:
	if state == State.DEAD or Game.god:
		return
	_shove = push
	if Game.drunk > 0.0:
		amount = ceili(amount * TOUGHER)
	Game.hp = maxi(0, Game.hp - amount)
	if Game.hp == 0:
		state = State.DEAD
		play("death", 1.0, 0.1, true)
		Sfx.play("hero_death")
		died.emit()
		return
	Sfx.play("hero_hurt", -3.0, randf_range(0.94, 1.06))
	_breath = 1.2
	if stagger:
		_strike = 0.0
		_charge = 0.0
		_release = 0.0
		state = State.HURT
		_timer = length_of("hurt")
		play("hurt", 1.0, 0.05, true)


func _footsteps() -> void:
	if world.eyes.active:
		_wade()
		return
	if velocity.length() < 0.1 or anim.current_animation.trim_prefix("long_") not in ["walk", "run", "limp", "back", "run_hurt", "back_hurt"]:
		_last_phase = 0.25
		return
	var phase := fposmod(anim.current_animation_position / anim.current_animation_length, 1.0)
	if (_last_phase > 0.75 and phase < 0.5) or (_last_phase < 0.5 and phase >= 0.5):
		Sfx.play_any("step_" + world.ground(position), 3, -5.0 if velocity.length() > 2.0 else -10.0)
		world.footprints.step(self)
	_last_phase = phase


## Z oczu Marka nogi nie mają animacji, więc krok liczy się z drogi.
func _wade() -> void:
	if state == State.SCRIPTED:
		return
	_walked += velocity.length() * get_physics_process_delta_time()
	var fast := velocity.length() > 2.0
	if _walked > (0.95 if fast else 0.68):
		_walked = 0.0
		Sfx.play_any("step_" + world.ground(position), 3, -5.0 if fast else -10.0)
		world.eyes.ripple(position + facing() * 0.2, 1.5 if fast else 0.9)
