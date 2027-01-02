class_name Haunt
extends Mute
## Niemy, który mieszka w willi. Krąży po parterze i piętrze z zasłoniętą twarzą i dopóki jest cicho, nikogo nie krzywdzi.
## Budzi go strzał na tym samym piętrze, bieg w pobliżu i każdy cios. Nie da się go zabić: po kilkunastu strzałach pada, leży pół minuty i zawsze wstaje.
## Gdy długo nie widzi i nie słyszy Marka, znów zasłania twarz.
## Gdy Marek założy serce dzwonka w piwnicy, schodzi tam i czeka (post), a po rozwiązaniu zagadki można go zabić (mortal).
## Kogo raz spotka, za tym idzie (_stalks): trzyma się z tyłu, staje pod jego wzrokiem i przechodzi za nim z pokoju do pokoju. Gubi go dopiero wtedy, gdy Marek długo siedzi tam, dokąd Niemy nie wchodzi.
## Zanim kogoś spotka, krąży po domu i sam przechodzi przez DOORS z pokoju do pokoju. W pościgu za drzwi prowadzi go Villa, która pilnuje też, dokąd mu nie wolno.

## Obchód: kolejne miejsca w willi, w metrach od progu (wschód, północ), z przystankami po drodze.
const LOOP := [
	Vector2(0.0, 4.9), Vector2(-6.6, 6.2), Vector2(-12.8, 6.5), Vector2(-14.4, 10.2), Vector2(-12.6, 13.0), Vector2(-9.5, 13.2),
	Vector2(-11.8, 16.2), Vector2(-11.9, 21.6), Vector2(-3.0, 21.7), Vector2(5.9, 21.6), Vector2(6.6, 16.0),
	Vector2(7.6, 13.2), Vector2(8.7, 9.3), Vector2(12.9, 9.5), Vector2(10.7, 6.6), Vector2(15.6, 6.6), Vector2(7.2, 6.5),
]
const HOME := "willa"
## Drzwi, którymi chodzi: pokój, miejsce w progu, pokój po drugiej stronie, miejsce w jego progu, kierunek przejścia i flaga, bez której są zamknięte.
const DOORS := [
	["willa", Vector2(-15.35, 10.7), "willa_muzyczny", Vector2(-16.05, 10.7), Vector2.LEFT, ""],
	["willa", Vector2(17.25, 6.6), "willa_balowa", Vector2(17.95, 6.6), Vector2.RIGHT, ""],
	["willa_balowa", Vector2(30.0, 16.7), "willa_powozownia", Vector2(30.0, 17.5), Vector2.DOWN, ""],
	["willa", Vector2(7.75, 18.5), "willa_kuchnia", Vector2(8.45, 18.5), Vector2.RIGHT, "villa_kitchen_open"],
	["willa_kuchnia", Vector2(8.45, 24.6), "willa_galeria", Vector2(7.7, 24.6), Vector2.LEFT, ""],
	["willa", Vector2(-15.35, 3.4), "willa_gabinet", Vector2(-16.05, 3.4), Vector2.LEFT, "open_villa_study"],
	["willa_pietro", Vector2(-17.0, 17.15), "willa_dziadkowie", Vector2(-17.0, 18.05), Vector2.DOWN, ""],
	["willa_pietro", Vector2(-10.7, 17.15), "willa_szwalnia", Vector2(-10.7, 18.05), Vector2.DOWN, ""],
	["willa_pietro", Vector2(-20.3, 15.35), "willa_goscinne", Vector2(-20.3, 14.45), Vector2.UP, ""],
	["willa_pietro", Vector2(-10.4, 15.35), "willa_zabaw", Vector2(-10.4, 14.45), Vector2.UP, ""],
	[Far.HALL, Vector2(3.4, 17.15), "willa_corki", Vector2(3.4, 18.05), Vector2.DOWN, "barricade_fell"],
	[Far.HALL, Vector2(12.0, 17.15), "willa_rodzice", Vector2(12.0, 18.05), Vector2.DOWN, "barricade_fell"],
	[Cellar.HALL, Vector2(-9.0, 11.15), "willa_winiarnia", Vector2(-9.0, 11.85), Vector2.DOWN, "bell_heart_put"],
	[Cellar.HALL, Vector2(9.4, 11.15), "willa_kotlownia", Vector2(9.4, 11.85), Vector2.DOWN, "bell_heart_put"],
	[Cellar.HALL, Vector2(-10.4, 9.25), "willa_pralnia", Vector2(-10.4, 8.55), Vector2.UP, "bell_heart_put"],
	[Cellar.HALL, Vector2(0.0, 9.25), "willa_spizarnia", Vector2(0.0, 8.55), Vector2.UP, "bell_heart_put"],
	[Cellar.HALL, Vector2(10.7, 9.25), Cellar.SERVANTS, Vector2(10.7, 8.55), Vector2.UP, "bell_heart_put"],
]
## Przejścia bez drzwi: schody dla służby, wielkie schody w holu (od zawalenia się barykady) i szczelina w mięsie. Dół i góra to pokoje, a miejsca są w metrach od progu.
## Pośrodku jest punkt, w którym Niemy zmienia pokój, gdy patrzy na niego ktoś z drugiej strony.
const STAIRS := [
	{"down": "willa_galeria", "up": "willa_pietro", "foot": Vector2(-23.83, 23.4), "top": Vector2(-23.83, 18.15), "below": Vector2(-23.5, 24.2), "above": Vector2(-22.55, 18.2), "high": 4.2, "needs": ""},
	{"down": HOME, "up": Far.HALL, "foot": Vector2(0.0, 6.15), "top": Vector2(0.0, 11.45), "below": Vector2(0.0, 4.9), "above": Vector2(0.0, 12.3), "high": 4.2, "needs": "barricade_fell"},
	{"down": "willa_pietro", "up": Far.HALL, "foot": Vector2(-6.3, 16.2), "top": Vector2(-4.5, 16.25), "below": Vector2(-7.0, 16.2), "above": Vector2(-3.8, 16.25), "high": 0.0, "needs": "barricade_fell"},
]
const BEFORE := 0.55      # tyle przed progiem staje
const BEHIND := 1.65      # a tyle za nim jest już w ciemności, poza skrzydłem drzwi
const OPENS := 0.55       # tyle trwa otwarcie drzwi na obchodzie
const BURSTS := 0.16      # a tyle w pościgu
const ROOMY := 2.3        # kto stoi tak blisko drzwi, przy tym Niemy tylko porusza klamką i odchodzi
const GIVES_UP := 40.0    # po tylu sekundach drogi do jednego miejsca wybiera inne
const PACE := 0.85        # tak idzie na obchodzie
const LOSES := 20.0       # po tylu sekundach bez drogi do Marka przestaje go śledzić
const HASTE := 1.35       # a tyle razy szybciej idzie, gdy został daleko w tyle
const RATTLES := 7.0      # co tyle sekund porusza klamką, gdy Marek stoi tuż za drzwiami
const TOUGH := 100.0      # życie, którego nikt mu nie odbierze
const RUSHES := 2.6       # tak szybko wpada do pokoju
const LIES := 30.0        # tyle sekund leży powalony
const FORGETS := 30.0     # po tylu sekundach bez śladu Marka się uspokaja
const SEES := 14.0
const LAST_LIFE := 22.0    # tyle wytrzyma, gdy już można go zabić

var hunting := false
var post := Vector3.INF   # miejsce, na którym stoi zamiast chodzić po domu
var mortal := false

var _goal := Vector3.INF  # dokąd idzie na obchodzie
var _gate := {}           # drzwi, przez które zamierza przejść: here i there to miejsca przed progiem i za nim, in i out to punkty w samym murze
var _came := ""           # z którego pokoju przyszedł
var _visits := 5            # po tylu przystankach zmieni pokój
var _long := 0.0          # od ilu sekund idzie do _goal
var _passing := 0         # 1: wchodzi w próg, 2: wychodzi z niego po drugiej stronie
var _hand := 0.0          # przez ile sekund trzyma jeszcze klamkę
var _still_for := 0.0     # przez ile sekund czeka w progu, aż drzwi się otworzą albo zamkną
var _through := false     # czy wypada zza drzwi, które trzeba potem zamknąć
var _points: Array[Vector3] = []     # punkty, które zostały mu w progu albo na schodach
var _rush: Array[Vector3] = []    # tędy wbiega do pokoju w pościgu, zanim zacznie patrzeć, gdzie jest Marek
var _at := 0              # do którego miejsca obchodu idzie
var _turn := 1            # i w którą stronę
var _pause := 0.0
var _stalks := false      # idzie za Markiem, bo już go spotkał
var _after := ""          # pokój Marka, do którego prowadzą wybrane drzwi
var _no_way := false      # Marek jest tam, dokąd Niemy nie wchodzi
var _astray := 0.0        # i od ilu sekund
var _quiet_for := 0.0     # za ile sekund znowu poruszy klamką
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
	_stalks = false
	_forget()
	super()


func _forget() -> void:
	if _rush:  # nie zostanie w połowie schodów
		global_position = _rush[-1]
		reset_physics_interpolation()
		_rush = []
	_points = []
	_goal = Vector3.INF
	_gate = {}
	_passing = 0
	_still_for = 0.0
	_through = false
	world.shut_door()
	_hand = 0.0
	_long = 0.0


func calm_down() -> void:
	_lost = FORGETS
	_cover()


func provoke() -> void:
	_come_out()
	super()


func roar() -> void:
	if _passing:
		_come_out()
	elif not _rush:
		_forget()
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
	if post != Vector3.INF:
		_rush = []
		global_position = post
		reset_physics_interpolation()
		_push = Vector3.ZERO
		turn_towards(from, PI)
		calm_down()
		return
	var far := range(LOOP.size())
	far.sort_custom(func(a: int, b: int) -> bool: return place(a).distance_squared_to(from) > place(b).distance_squared_to(from))
	_at = far[randi_range(0, 3)]
	_rush = []
	global_position = place(_at)
	reset_physics_interpolation()
	_push = Vector3.ZERO
	_came = ""
	_visits = randi_range(3, 8)
	calm_down()


## Marek wszedł tam, gdzie on właśnie jest: odsuwa się w najdalszy kąt pokoju.
func stand_aside(from: Vector3) -> void:
	if post != Vector3.INF:
		return
	var room := _room()
	var stalks := _stalks   # zniknie mu z oczu, ale nie zrezygnuje
	if room == HOME:
		return_home(from)
		_stalks = stalks
		_met = stalks
		return
	var best := global_position
	for p in _places(room):
		if p.distance_squared_to(from) > best.distance_squared_to(from):
			best = p
	_rush = []
	global_position = best
	reset_physics_interpolation()
	_push = Vector3.ZERO
	calm_down()
	_stalks = stalks
	_met = stalks


## Wchodzi za Markiem do innego pokoju i goni go dalej. Wybiega z drzwi, którymi wszedł Marek, a na piętrze i w galerii ze schodów.
func arrive(at: Vector3) -> void:
	var inside := World.room_name(at)
	var from := {}
	var nearest := 3.0
	for g in gates(where()):
		if g["to"] == inside and g["there"].distance_to(at) < nearest:
			nearest = g["there"].distance_to(at)
			from = g
	if from.is_empty():  # był dalej niż za ścianą, ale i tak wejdzie drzwiami, a nie przez mur
		for g in gates(inside):
			if g["here"].distance_to(at) < nearest:
				nearest = g["here"].distance_to(at)
				for back in gates(g["to"]):
					if back["to"] == inside and back["there"].distance_to(g["here"]) < 0.1:
						from = back
	_came = ""
	_visits = randi_range(1, 3)
	_forget()
	global_position = from["out"] if from else at
	reset_physics_interpolation()
	if from:
		_rush.assign(from["after"] + [from["there"]])
		_bursts(inside, from)
	turn_towards(_rush[0] if _rush else world.player.global_position, PI)
	_path = PackedVector2Array()
	hunting = true
	_lost = 0.0
	_last = world.player.global_position
	collision_layer = 4
	collision_mask = 5
	state = State.CHASE
	play("run", 0.8, 0.1)


func _physics_process(delta: float) -> void:
	if not mortal:
		_life = TOUGH
	elif dead():
		super(delta)
		return
	_quiet_for = maxf(0.0, _quiet_for - delta)
	_astray = _astray + delta if _stalks and _no_way else 0.0
	if _astray > LOSES:
		_stalks = false
		_no_way = false
	if state == State.DOWN and _out > 0.0:
		_out -= delta
		_timer = maxf(_timer, 0.05)
		animate(delta)
		return
	if _rush:
		if state == State.CHASE:
			_run_in(delta)
			return
		var high := position.y
		super(delta)
		if _rush:
			position.y = high
		return
	super(delta)


## Drzwi odskakują przed nim i zamykają się, gdy wybiegnie na środek.
func _bursts(room: String, gate: Dictionary) -> void:
	if not gate.has("stairs"):
		_through = world.open_door(room, _rush[-1], BURSTS)


## Wypada zza drzwi albo ze schodów. Ściany go wtedy nie zatrzymują, bo idzie przez próg.
func _run_in(delta: float) -> void:
	turn_towards(_rush[0], 9.0 * delta)
	play("run", 0.8, 0.15)
	global_position = global_position.move_toward(_rush[0], RUSHES * delta)
	velocity = facing() * RUSHES
	_steps(delta)
	if global_position.distance_to(_rush[0]) < 0.05:
		global_position = _rush.pop_front()
		if _rush.is_empty() and _through:
			_through = false
			world.shut_door()
			_heard("door_shut", -3.0, 0.95)
	animate(delta)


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
	if _passing:
		_pass(delta)
		animate(delta)
		return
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
	if here and (seen or dist < 3.0):
		_met = true
		_stalks = post == Vector3.INF
	_pause = maxf(0.0, _pause - delta)
	if here and dist < 0.6:  # ustępuje, kiedy Marek na niego wchodzi
		velocity = -to.normalized() * 1.2 if dist > 0.05 else facing() * -1.2
		play("hush_walk", 1.0, 0.1)
	elif seen:  # zastyga w pół kroku
		anim.speed_scale = 0.0
	elif _unwatched < LAG and _met:
		pass
	elif post != Vector3.INF:
		_keep_post(delta)
	elif _stalks and here:
		_no_way = false
		_gate = {}
		_goal = Vector3.INF
		_hand = 0.0
		_follow(player, dist, delta)
	elif _hand > 0.0:
		_turn_handle(delta)
	elif _stalks and not world.unseen and (_gate.is_empty() and not _no_way or _after != World.room_name(player.global_position)) and _goes_after():
		pass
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


## Dzwonki zawołały go na dół: wraca na swoje miejsce i stoi tam przodem do Marka.
func _keep_post(delta: float) -> void:
	_forget()
	if World.room_name(post) != _room():
		return_home(world.player.global_position)
	elif Vector2(post.x - global_position.x, post.z - global_position.z).length() > 0.25:
		var off := turn_towards(_way_to(post, delta), 3.0 * delta)
		play("hush_walk", PACE / CREEP, 0.25)
		velocity = facing() * PACE * (1.0 if off < 0.9 else 0.15)
	else:
		turn_towards(world.player.global_position, 1.5 * delta)
		play("hush", 1.0, 0.3)


func _patrol(delta: float) -> void:
	_long += delta
	if _goal == Vector3.INF or _long > GIVES_UP:
		_choose()
	if Vector2(_goal.x - global_position.x, _goal.z - global_position.z).length() < (0.3 if _gate else 0.5):
		if _gate:
			_hand = randf_range(0.5, 0.9) if _stalks else randf_range(0.7, 1.3)
			return
		if _room() == HOME:
			_at = posmod(_at + _turn, LOOP.size())
		_visits -= 1
		_goal = Vector3.INF
		_pause = randf_range(1.5, 5.0) if randf() < 0.4 else 0.0
		return
	var off := turn_towards(_way_to(_goal, delta), 3.0 * delta)
	var pace := CREEP * HASTE if _stalks else PACE
	play("hush_walk", pace / CREEP, 0.25)
	velocity = facing() * pace * (1.0 if off < 0.9 else 0.15)


func _room() -> String:
	return World.room_name(global_position)


## Pokój, w którym jest, także wtedy, gdy stoi akurat w progu.
func where() -> String:
	if _rush:  # wypada zza drzwi, więc zaczyna jeszcze za ścianą
		return World.room_name(_rush.back())
	return _room() if _passing == 0 else _gate["from"] if _passing == 1 else _gate["to"]


static func _spot_in(room: String, p: Vector2) -> Vector3:
	var at := World.in_room(room, p)
	return Vector3(at.x, 0, at.y)


## Drzwi, którymi może teraz wyjść z tego pokoju.
static func gates(room: String) -> Array:
	var list := []
	for d: Array in DOORS:
		if d[5] and not Game.flags.get(d[5], false):
			continue
		if d[0] == room:
			list.append({"to": d[2], "from": room, "here": _spot_in(room, d[1] - d[4] * BEFORE), "in": _spot_in(room, d[1] + d[4] * BEHIND), "out": _spot_in(d[2], d[3] - d[4] * BEHIND), "there": _spot_in(d[2], d[3] + d[4] * BEFORE)})
		elif d[2] == room:
			list.append({"to": d[0], "from": room, "here": _spot_in(room, d[3] + d[4] * BEFORE), "in": _spot_in(room, d[3] - d[4] * BEHIND), "out": _spot_in(d[0], d[1] + d[4] * BEHIND), "there": _spot_in(d[0], d[1] - d[4] * BEFORE)})
	for g: Dictionary in list:
		g["before"] = []
		g["after"] = []
	for way: Dictionary in STAIRS:
		if room in [way["down"], way["up"]] and (way["needs"] == "" or Game.flags.get(way["needs"], false)):
			list.append(_stairs(room == way["down"], way))
	return list


## Przejście bez drzwi. Kto patrzy z dołu, widzi, jak Niemy wchodzi na samą górę, a kto czeka na piętrze, widzi, jak się z nich wyłania.
static func _stairs(up: bool, way: Dictionary = STAIRS[0]) -> Dictionary:
	var g := {"stairs": true, "from": way["down"] if up else way["up"], "to": way["up"] if up else way["down"]}
	var at := func(room: String, t: float) -> Vector3:  # t: 0 na dole, 1 na górze
		return _spot_in(room, (way["foot"] as Vector2).lerp(way["top"], t)) + Vector3(0, way["high"] * (t if room == way["down"] else t - 1.0), 0)
	g["here"] = _spot_in(g["from"], way["below"] if up else way["above"])
	g["there"] = _spot_in(g["to"], way["above"] if up else way["below"])
	g["before"] = [at.call(g["from"], 0.0 if up else 1.0)]
	g["in"] = at.call(g["from"], 0.95 if up else 0.33)
	g["out"] = at.call(g["to"], 0.33 if up else 0.95)
	g["after"] = [at.call(g["to"], 1.0 if up else 0.0)]
	return g


## Czy to miejsce jest przy takim przejściu, a nie przy drzwiach.
static func by_stairs(p: Vector3) -> bool:
	return gates(World.room_name(p)).any(func(g: Dictionary) -> bool: return g.has("stairs") and p.distance_to(g["here"]) < 2.0)


## Czy da się dojść jego drzwiami z jednego pokoju do drugiego.
static func reaches(from: String, to: String) -> bool:
	var seen := [from]
	var i := 0
	while i < seen.size() and to not in seen:
		for g: Dictionary in gates(seen[i]):
			if g["to"] not in seen:
				seen.append(g["to"])
		i += 1
	return to in seen

## Miejsca, do których zagląda poza głównym korytarzem: wszędzie tam, gdzie Marek miałby czego szukać.
func _places(room: String) -> Array[Vector3]:
	var list: Array[Vector3] = []
	for s: Dictionary in Story.ROOMS[room]["spots"]:
		var p := world.open_spot(_spot_in(room, s["at"]))
		if p != Vector3.INF:
			list.append(p)
	return list


func _choose() -> void:
	_long = 0.0
	_gate = {}
	var room := _room()
	var ways := gates(room)
	if _visits <= 0 and ways:
		var onward := ways.filter(func(g: Dictionary) -> bool: return g["to"] != _came)
		if room == HOME:  # wchodzi tam, gdzie akurat przechodzi
			onward = onward.filter(func(g: Dictionary) -> bool: return g["here"].distance_to(global_position) < 7.0)
			ways = onward
		if onward and randf() < 0.75:
			ways = onward
		if ways:
			_gate = ways.pick_random()
			_goal = _gate["here"]
			return
	_goal = place(_at) if room == HOME else _places(room).pick_random()


## Zostaje kilka kroków z tyłu, ale nie daje się zgubić na długim korytarzu.
func _follow(player: Player, dist: float, delta: float) -> void:
	super(player, dist, delta)
	if _walks and dist > KEEP + 1.5:
		velocity *= HASTE
		anim.speed_scale = HASTE


## Marek jest w innym pokoju: wybiera drzwi, które do niego prowadzą. Zwraca false, gdy na razie nie ma takiej drogi.
func _goes_after() -> bool:
	_after = World.room_name(world.player.global_position)
	var g := towards(_room(), _after)
	if g.is_empty():
		_no_way = true
		return false
	_no_way = false
	return trail(g["to"], randf_range(0.3, 1.0))


## Pierwsze drzwi na najkrótszej drodze z jednego pokoju do drugiego albo pusty słownik.
static func towards(from: String, to: String) -> Dictionary:
	var first := {from: {}}
	var line := [from]
	while line and to not in first:
		var room: String = line.pop_front()
		for g: Dictionary in gates(room):
			if g["to"] not in first:
				first[g["to"]] = first[room] if room != from else g
				line.append(g["to"])
	return first.get(to, {})


## Wybiera te drzwi i po chwili rusza w ich stronę.
func trail(to: String, wait := 1.0) -> bool:
	for g in gates(_room()):
		if g["to"] == to:
			_forget()
			_gate = g
			_goal = g["here"]
			_pause = wait
			return true
	return false


## Stoi przed drzwiami z ręką na klamce. Jeśli Marek jest tuż za nimi albo zasłania próg, klamka tylko drgnie.
func _turn_handle(delta: float) -> void:
	turn_towards(_gate["before"][0] if _gate["before"] else _gate["in"], 4.0 * delta)
	play("hush", 1.0, 0.3)
	_hand -= delta
	if _hand > 0.0:
		return
	var player := world.player.global_position
	if _stalks and player.distance_to(_gate["there"]) < ROOMY:  # czeka, aż Marek odejdzie od drzwi
		_hand = 0.5
		if _quiet_for == 0.0 and not _gate.has("stairs"):
			_quiet_for = RATTLES
			_heard("locked", -9.0, 0.8)
		return
	if player.distance_to(_gate["there"]) < ROOMY or player.distance_to(_gate["here"]) < 1.0:
		if not _gate.has("stairs"):
			_heard("locked", -8.0, 0.8)
		_came = _gate["to"]
		_visits = randi_range(1, 3)
		_forget()
		return
	if not _gate.has("stairs"):
		_heard("door_open", -4.0, 0.85)
		world.open_door(_gate["from"], _gate["here"], OPENS)
		_still_for = OPENS
	_passing = 1
	_points.assign(_gate["before"] + [_gate["in"]])
	if _gate.has("stairs") and _gate["to"] == World.room_name(player):  # po tej stronie nikt go nie widzi, więc od razu jest w połowie drogi
		_points.assign([_gate["before"][0]])
	collision_mask = 0


## Przechodzi przez próg: znika w ciemności za drzwiami, drzwi się za nim zamykają, a po drugiej stronie otwierają się następne.
func _pass(delta: float) -> void:
	if _still_for > 0.0:
		_still_for -= delta
		play("hush", 1.0, 0.25)
		if _still_for <= 0.0 and not _points:
			_cross()
		return
	var to := _points[0]
	turn_towards(to, 5.0 * delta)
	play("hush_walk", PACE / CREEP, 0.2)
	global_position = global_position.move_toward(to, PACE * delta)
	_steps(delta)
	if global_position.distance_to(to) > 0.02:
		return
	global_position = to
	_points.pop_front()
	if _points:
		return
	if _passing == 2:
		if not _gate.has("stairs"):
			_heard("door_shut", -7.0, 0.9)
		_arrived()
	elif _gate.has("stairs"):
		_cross()
	else:
		world.shut_door(OPENS)
		_still_for = OPENS + 0.15
		if _gate["from"] == World.room_name(world.player.global_position):
			_heard("door_shut", -7.0, 0.9)


## Jest już w drugim pokoju, jeszcze za jego drzwiami.
func _cross() -> void:
	if not _gate.has("stairs") and world.player.global_position.distance_to(_gate["there"]) < 1.6:  # ktoś stanął tuż za drzwiami: porusza klamką i czeka w ciemności
		_heard("locked", -8.0, 0.8)
		_still_for = randf_range(1.5, 3.0)
		return
	_came = _gate["from"]
	_passing = 2
	global_position = _gate["out"]
	_points.assign(_gate["after"] + [_gate["there"]])
	yaw = atan2(_points[0].x - global_position.x, _points[0].z - global_position.z)
	reset_physics_interpolation()
	if not _gate.has("stairs"):
		world.open_door(_gate["to"], _gate["there"], OPENS)
		_still_for = OPENS
		if _gate["to"] == World.room_name(world.player.global_position):
			_heard("door_open", -4.0, 0.85)


## Coś go spłoszyło w samym progu: kończy przejście od razu.
func _come_out() -> void:
	if _passing and _gate.has("stairs"):  # ze schodów zbiega albo wbiega tam, gdzie miał bliżej
		var rest := _points.duplicate()
		if _passing == 1:
			rest.assign((_gate["before"] if absf(global_position.y) > 0.01 else []) + [_gate["here"]])
		_arrived()
		_rush = rest
	elif _passing:
		var gate := _gate
		var out: Vector3 = gate["here"] if _passing == 1 else gate["there"]
		var room: String = gate["from"] if _passing == 1 else gate["to"]
		_arrived()
		_rush = [out]
		_bursts(room, gate)


func _arrived() -> void:
	var inside := _room()
	_forget()
	collision_mask = 1
	_visits = randi_range(3, 8) if inside == HOME else randi_range(1, 4)
	if inside == HOME:
		for i in LOOP.size():
			if place(i).distance_squared_to(global_position) < place(_at).distance_squared_to(global_position):
				_at = i


## Jak daleko jest dla ucha: przez zamknięte drzwi też go słychać, ale słabiej.
func _distance_heard() -> float:
	var player := world.player.global_position
	var mine := where()
	var his := World.room_name(player)
	if mine == his:
		return global_position.distance_to(player)
	var far := INF
	for g in gates(mine):
		if g["to"] == his:
			far = minf(far, global_position.distance_to(g["here"]) + player.distance_to(g["there"]) + 4.0)
	return far


func _heard(sound: String, volume_db: float, pitch: float) -> void:
	var far := _distance_heard()
	if far < 22.0:
		Sfx.play(sound, volume_db - far * 0.9, pitch)


## Słychać go, zanim go widać.
func _steps(delta: float) -> void:
	if state != State.WAIT:
		super(delta)
		return
	if velocity.length() < 0.5 and not _passing:
		return
	_step -= delta * absf(anim.speed_scale)
	if _step <= 0.0:
		_step = length_of(anim.current_animation) / 2.0
		var far := _distance_heard()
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


## Na którym piętrze jest ten pokój. Strzał słychać tylko na tym samym.
static func floor_of(room: String) -> int:
	if room in Cellar.ROOMS:
		return -1
	return 2 if room == Attic.ROOM else int(room in Upper.ROOMS or room in Far.ROOMS)


## Strzał słychać na całym piętrze.
func hear() -> void:
	_lost = 0.0
	_last = world.player.global_position
	provoke()


# ------------------------------------------------------------------- ciosy ---
## Nic go nie zabije, ale każdy cios się liczy i po kilkunastu strzałach nie ma już siły stać.
func _suffer(worth: float, direction: Vector3, fells: float, stops: float, by_hand := false) -> void:
	if mortal:
		hunting = true
		_lost = 0.0
		super(worth, direction, fells, stops, by_hand)
		return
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
	if not mortal and not lying():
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
	if mortal:
		super()
	elif not lying():
		_toll = _limit
		_tire(-facing())


## Kto zawsze wstaje, temu niczego się nie odrąbie.
func _loose() -> Array:
	return []


## Dzwonki zadzwoniły tak jak tamtej nocy. Nic go już nie trzyma na nogach poza nim samym.
func free_at_last() -> void:
	mortal = true
	sleeps = 6.0
	_life = LAST_LIFE
	_toll = 0.0
	_out = 0.0
	_shots_heard()


func _shots_heard() -> void:
	_forget()
	hear()


## Leży po tylu ciosach, że wstanie dopiero po dłuższej chwili.
func knocked_out() -> bool:
	return _out > 0.0
