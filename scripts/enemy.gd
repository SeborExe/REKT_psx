class_name Enemy
extends Actor
## Wspólna część przeciwników: skąd się biorą, jak przyjmują ciosy i o co może ich zapytać świat, gracz i konsola.

const ROAM := 1.8
const KNEES := 0.42      # w tej sekundzie upadku na twarz postać jest na kolanach
const LIMBS := ["arm.L", "arm.R", "thigh.L", "thigh.R"]
const HACKS := [2, 3]    # po tylu uderzeniach siekierą w leżącego coś odpada
const SINK := 0.95       # tyle sekund opadałby ten, kogo cios zastał pod sam koniec wstawania

var id := ""
var kind := ""
var home := Vector3.ZERO
var start := Vector3.ZERO  # gdzie stał na początku
var wakes := 0.0           # z jakiej odległości budzi się ten, który czeka albo żeruje; 0: sam nigdy

var _life := 6.0           # strzały do śmierci
var _nerve := 3.0          # strzały do upadku albo zachwiania
var _timer := 0.0
var _moan := 3.0
var _target := Vector3.ZERO
var _blocked := 0.0        # od ilu sekund coś nie daje mu iść
var _detour := 0.0         # przez ile sekund obchodzi przeszkodę
var _way := 1.0            # którą stroną
var _push := Vector3.ZERO  # pęd kuli
var burning := 0.0         # przez ile sekund będzie jeszcze płonął
var _heat := 0.0           # ile życia traci wtedy na sekundę
var _charred := 0.0        # jak bardzo jest już zwęglony, od 0 do 1
var _flames: Flames
var _alight: Array = []    # kości, z których biją płomienie
var _sear := 0.0
var _path: PackedVector2Array = []
var _ponder := 0.0         # za ile sekund znów sprawdzi, którędy iść
var hit_part := "chest"  # w co trafi następny cios w leżącego
var _torn: Array[String] = []  # oderwane ręce i nogi
var _bleed := 0.0
var _hacks: int = HACKS.pick_random()  # za ile uderzeń siekiery odpadnie następna


## mode: "wander" krąży, "still" stoi, dopóki ktoś nie podejdzie, "feed" żeruje, "pray" klęczy jak do modlitwy, a "lurk" leży i udaje martwego.
func begin(_mode: String) -> void:
	pass


## Budzi tego, który czekał albo żerował.
func provoke() -> void:
	pass


## Strzał słychać z daleka.
func hear() -> void:
	pass


## Niemy zwołuje wszystkich z okolicy, także tych, którzy leżą albo żerują.
func summon() -> void:
	provoke()
	hear()


## Ciosy, każdy w kierunku lotu kuli albo ręki.
func shot(_damage: int, _direction: Vector3) -> void:
	pass


func cut(_direction: Vector3) -> void:
	pass


func club(_direction: Vector3, _heavy: bool, _share := 1.0) -> void:
	pass


## Siekiera: zwykłe rąbnięcie albo cios znad głowy.
func chop(_direction: Vector3, _heavy: bool) -> void:
	pass


func stab(_direction: Vector3, _blunt := false) -> void:
	pass


## Siekierą w leżącego: at to miejsce, w które trafia ostrze. Co kilka uderzeń odpada ręka albo noga, która leży najbliżej, także martwemu.
func hew(direction: Vector3, at: Vector3) -> void:
	stab(direction, true)
	Sfx.play_any("chop", 2)
	_hacks -= 1
	var limbs := _loose()
	if _hacks > 0 or limbs.is_empty():
		return
	_hacks = HACKS.pick_random()
	limbs.sort_custom(func(a: String, b: String) -> bool: return _stump(a).distance_squared_to(at) < _stump(b).distance_squared_to(at))
	_tear(limbs[0], direction)
	_maimed()


func blast(_damage: float, _direction: Vector3, _force: float) -> void:
	pass


## Ktoś ciężki właśnie na niego wpadł.
func knock_over(_direction: Vector3) -> void:
	pass


## Koniec bez względu na to, ile zostało mu życia.
func perish() -> void:
	pass


## Oparzenie: zabiera życie po trochu, bez krwi i bez przewracania. Kto spłonął, ten już nie wstanie.
func _singe(worth: float) -> void:
	if dead():
		return
	_life -= worth
	if _life <= 0.0:
		perish()


## Zajmuje się ogniem. Dopóki płonie mocno, słabszy ogień niczego nie zmienia.
func ignite(seconds: float, heat: float) -> void:
	if burning > 0.0 and heat < _heat:
		return
	if burning <= 0.0:
		_sear = 0.4
	burning = maxf(burning, seconds)
	_heat = heat
	if _flames == null:
		_flames = Flames.new()
		world.add_child(_flames)
		_alight = _tinder()
		for bone: String in _alight:
			_flames.add(global_position, (0.85 if bone == heart else 0.55) * clampf(radius / 0.28, 0.9, 1.4))
	if not dead():
		provoke()


## Woła to świat co klatkę fizyki, bo każdy rodzaj przeciwnika ma własne _physics_process.
func smoulder(delta: float) -> void:
	_drip(delta)
	if _flames == null:
		return
	burning = maxf(0.0, burning - delta * (2.0 if dead() else 1.0))  # na trupie ogień przygasa szybciej
	_charred = minf(1.0, _charred + delta * _heat / 5.0)
	material.set_shader_parameter("charred", _charred)
	for i in _flames.count():
		var at := bone_position(_alight[i]) - Vector3(0, 0.12, 0)
		_flames.move(i, at + (world.camera.global_position - at).normalized() * radius)  # przed ciałem, a nie w jego środku
	_flames.power = clampf(burning / 1.2, 0.0, 1.0) * clampf(0.55 + _heat * 0.6, 0.0, 1.0)
	_flames.burn(delta)
	if burning == 0.0:
		_flames.queue_free()
		_flames = null
		return
	_sear -= delta
	if _sear <= 0.0:
		_sear = 0.5
		world.soot_smoke(bone_position(heart) + Vector3(0, 0.6, 0))
		if not dead():
			_singe(_heat * 0.5)
			for bone: String in _alight:  # szarpie się z bólu
				kick(bone, Vector3.UP, Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)), randf_range(1.5, 3.5))


## Kości, z których biją płomienie.
func _tinder() -> Array:
	return [heart]


## Czy butelka lecąca przez punkt p właśnie w niego trafiła.
func touched_by(p: Vector3) -> bool:
	if dead():
		return false
	var at := aim_point()
	var flat := Vector2(p.x - at.x, p.z - at.z).length()
	return flat < radius + 0.22 and p.y < 1.85 and p.y > -0.1 if upright() and touches_ground() else p.distance_to(at + Vector3.UP * aim_height()) < 0.55


## Stoi albo leży na ziemi, więc dosięgnie go ogień z kałuży.
func touches_ground() -> bool:
	return true


func _exit_tree() -> void:
	if _flames:
		_flames.queue_free()
		_flames = null


## Puszcza gracza, jeśli go trzyma.
func release() -> void:
	pass


## Wraca tam, skąd przyszedł, i zapomina o graczu.
func go_home() -> void:
	position = start
	home = start


func lying() -> bool:
	return false


func crawling() -> bool:
	return false


## Właśnie się podnosi, więc bije się go z góry.
func getting_up() -> bool:
	return false


func dead() -> bool:
	return false


func dangerous() -> bool:
	return false


## Dopiero zaczął się podnosić, więc wciąż jest przy ziemi. Upadek i zachwianie zaczynają się od pozycji stojącej, dlatego tu nie pasują.
func _half_risen() -> bool:
	return getting_up() and anim.current_animation.begins_with("rise_") and anim.current_animation_position < 0.72 * anim.current_animation_length


## Klęczy nad zdobyczą albo dopiero się znad niej podnosi.
func _kneeling() -> bool:
	return anim.current_animation in ["feed", "turn_head", "pray", "pray_turn"] or anim.current_animation == "rise" and anim.current_animation_position < 0.55 * anim.current_animation_length


## Pada na twarz prosto z klęczek. Upadek ma w tym miejscu gotową pozę, więc zaczyna się od niej, a nie od stania.
func _tip_over() -> void:
	play("fall_front", 1.0, 0.15)
	anim.seek(KNEES)


## Opada z powrotem tą samą drogą, którą się podnosił. Zwraca, po ilu sekundach leży.
func _sink() -> float:
	var speed := anim.current_animation_length / SINK
	var seconds := anim.current_animation_position / speed
	anim.speed_scale = -speed
	collision_layer = 0
	collision_mask = 1
	get_tree().create_timer(seconds).timeout.connect(func() -> void: Sfx.play("thud", -4.0))
	return seconds


## Leżący drga od ciosu, ale nie rusza się z miejsca.
func _flinch(force: float) -> void:
	for bone: String in ["head", "arm.L", "arm.R", "shin.L", "shin.R"]:
		if randf() < 0.75:
			kick(bone, Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)), Vector3.UP, randf_range(3.0, 6.0) * force)


## Krótka nazwa tego, co robi, dla testów i konsoli.
func state_name() -> String:
	return ""


## Stoi na nogach, choćby chwiejnie.
func upright() -> bool:
	return not lying() and not crawling()


## Punkt, w który celuje gracz: środek ciała na wysokości stóp.
func aim_point() -> Vector3:
	return global_position


## Jak wysoko nad podłogą gracz ma wtedy trzymać broń.
func aim_height() -> float:
	return 1.2 if upright() else 0.15


## Jeszcze nic nie zauważył: żeruje, leży albo siedzi na ścianie. Tylko takiego można pokazać w scence.
func calm() -> bool:
	return false


## Najbliższy kawałek ciała.
func near_point(_from: Vector3) -> Vector3:
	return global_position


## Z czego składa się leżące ciało: część i łamana, wzdłuż której leży.
func limbs() -> Dictionary:
	return {"chest": [global_position, aim_point()]}


func _died() -> void:
	if not id.begins_with("konsola_"):  # ci z konsoli nie liczą się do wyniku
		Game.flags["dead_" + id] = true


## Widzi gracza, który żyje i którego wolno ścigać.
func _notices(dist: float, reach: float) -> bool:
	return dist < reach and not world.unseen and world.player.state != Player.State.DEAD and world.sees(global_position + Vector3.UP, world.player.global_position + Vector3.UP)


## Czy gracza można teraz zranić: nie leży, nie patrzy na scenkę i nie zbiera się właśnie po poprzednim ciosie.
func _open(player: Player) -> bool:
	return player.grace == 0.0 and not world.unseen and player.state not in [Player.State.DEAD, Player.State.PUSH, Player.State.GRABBED, Player.State.SCRIPTED]


func _ahead(player: Player) -> float:
	var to := player.global_position - global_position
	to.y = 0.0
	return facing().dot(to.normalized()) if to.length() > 0.05 else 1.0


## Dokąd iść teraz, żeby dojść do celu: prosto, a gdy coś stoi na drodze, po kolejnych punktach trasy przez miasteczko.
func _way_to(goal: Vector3, delta: float) -> Vector3:
	_ponder -= delta
	if _ponder <= 0.0:
		_ponder = randf_range(0.35, 0.5)
		var to := goal - global_position
		to.y = 0.0
		var straight := not test_move(global_transform, to.normalized() * maxf(0.0, to.length() - 0.8))
		_path = PackedVector2Array() if straight else world.route(global_position, goal)
	while _path.size() > 1 and Vector2(global_position.x, global_position.z).distance_to(_path[0]) < 0.55:
		_path.remove_at(0)
	return Vector3(_path[0].x, 0, _path[0].y) if _path.size() > 1 else goal


## Przeszedł za graczem przez wyłamane drzwi ratusza i goni go dalej.
func follow() -> void:
	_path = PackedVector2Array()
	_ponder = 0.0
	provoke()


func _clear_way(dist: float) -> bool:
	return not test_move(global_transform, facing() * maxf(0.2, dist - 0.8))


# ------------------------------------------------------- utrata ręki lub nogi ---
## Co można mu teraz odrąbać. Pająk i kawał mięsa nie mają takich części.
func _loose() -> Array:
	return LIMBS.filter(func(l: String) -> bool: return l not in _torn and _parts.has("cut_" + l.replace(".", "_")))


## Skutek odrąbania. Zombie prawie tego nie zauważa.
func _maimed() -> void:
	pass


func _tear(limb: String, direction: Vector3) -> void:
	_torn.append(limb)
	_bleed = 2.6
	var side := global_basis.x * (1.0 if limb.ends_with("L") else -1.0)
	sever(limb, direction * randf_range(1.4, 2.6) + side * randf_range(0.3, 1.0) + Vector3.UP * randf_range(1.2, 2.4))
	world.wound(_stump(limb), 22, direction)
	Sfx.play("rip", 0.0, randf_range(0.9, 1.1))


func _stump(limb: String) -> Vector3:
	return bone_position(limb).lerp(bone_position(_next(limb)), 0.6)


## Z kikuta przez chwilę jeszcze tryska.
func _drip(delta: float) -> void:
	if _bleed == 0.0:
		return
	var before := _bleed
	_bleed = maxf(0.0, _bleed - delta)
	if ceilf(before / 0.16) != ceilf(_bleed / 0.16):
		var limb: String = _torn.back()
		world.blood(_stump(limb), 3, (bone_position(_next(limb)) - bone_position(limb)).normalized())


# ---------------------------------------------------------------- trafienia ---
func _wound(part: String) -> Vector3:
	match part:
		"head":
			return bone_position("head") + Vector3.UP * 0.1
		"chest":
			return bone_position("chest").lerp(bone_position("neck"), randf_range(0.2, 0.8)) + global_basis.x * randf_range(-0.14, 0.14)
	return bone_position(part).lerp(bone_position(_next(part)), randf_range(0.5, 0.9))


func _next(limb: String) -> String:
	return limb.replace("arm", "fore").replace("thigh", "shin")


## Szarpnięcie w stronę lotu kuli. Reszta ciała, której kula nie pchnęła, zostaje w tyle i leci w drugą stronę.
func _jolt(part: String, at: Vector3, direction: Vector3, force: float) -> void:
	var up := bone_position("neck") - bone_position("chest")
	var wild := (direction + Vector3(randf_range(-0.25, 0.25), randf_range(-0.1, 0.2), randf_range(-0.25, 0.25))).normalized()
	match part:
		"head":
			kick("head", up, wild, 17.0 * force)
			kick("neck", up, wild, 8.0 * force)
			kick("chest", up, wild, 3.0 * force)
		"chest":
			kick("chest", at - bone_position("spine"), wild, 9.0 * force)
			kick("spine", up, wild, 5.0 * force)
			kick("head", up, wild, -9.0 * force)
			for s: String in [".L", ".R"]:
				kick("arm" + s, bone_position("fore" + s) - bone_position("arm" + s), wild, -5.0 * force)
				kick("fore" + s, bone_position("hand" + s) - bone_position("fore" + s), wild, -6.0 * force)
		"arm.L", "arm.R":
			var fore := _next(part)
			kick(part, bone_position(fore) - bone_position(part), wild, 19.0 * force)
			kick(fore, bone_position(fore.replace("fore", "hand")) - bone_position(fore), wild, -9.0 * force)
			kick("chest", bone_position(part) - bone_position("chest"), wild, 10.0 * force)
			kick("spine", bone_position(part) - bone_position("chest"), wild, 5.0 * force)
			kick("head", bone_position(part) - bone_position("chest"), wild, -6.0 * force)
		_:
			var shin := _next(part)
			kick(part, bone_position(shin) - bone_position(part), wild, 9.0 * force)
			kick(shin, bone_position(shin.replace("shin", "foot")) - bone_position(shin), wild, 12.0 * force)
			kick("spine", up, wild, -5.0 * force)
