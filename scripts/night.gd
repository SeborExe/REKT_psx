class_name Night
extends Scenes
## Trzeci etap: pierwsza noc. Marek wychodzi z domu nr 5, woła za kimś, kto się zatacza, i znajduje go pod zadaszeniem ósemki
## przy martwym psie. Po tej scence jest pierwsza walka, a całe miasteczko należy już do zombie.
## Flagi po kolei: woke (Marek się ocknął), met_zombie (zombie wstał od psa), alone (Marek ochłonął po walce).

const DOOR := Vector2(637, 693.5)
const FROM := [Vector2(654, 597), Vector2(670, 594.5), Vector2(681, 588), Vector2(684, 575.5)]  # tędy zatacza się pod zadaszenie
const KNEELS := Vector2(684, 572.2)    # tu klęczy, twarzą do psa
const STOPS := Vector2(686, 588)       # stąd widzi go Marek
const AGAIN := Vector2(686, 596)       # a tu wraca ten, kto zginął w tej walce
const LOOKS_BACK := 1.0             # o tyle radianów odwraca się od psa, żeby spojrzeć na Marka
const ID := "pies"


## Czy po miasteczku ktoś już chodzi. Do pierwszego spotkania ulice są puste.
static func begun() -> bool:
	return not Game.day() and Game.flags.get("met_zombie", false)


## Woła to główna pętla w każdej klatce.
func watch() -> void:
	if Game.day() or _main._busy or _hero.state != Player.State.FREE or World.room_name(_hero.position) != "":
		return
	if not Game.flags.get("met_zombie", false):
		await _stranger()
	elif not Game.flags.get("alone", false) and not _world.in_danger() and not _still_there():
		await _alone()


## Powalony zombie może jeszcze wstać, więc Marek odetchnie dopiero, gdy go dobije albo ucieknie.
func _still_there() -> bool:
	return _world.enemies.any(func(e: Enemy) -> bool: return e.id == ID and not e.dead() and e.position.distance_to(_hero.position) < 12.0)


# ------------------------------------------------------------ pies pod zadaszeniem ---
func _stranger() -> void:
	var bars := _begin()
	var z := _world.add_enemy("zombie", ID, World.px(FROM[0]), 90.0, "feed", 1) as Zombie
	z.wakes = 0.0
	z.process_mode = Node.PROCESS_MODE_DISABLED
	z.animate(0.0)
	_place(DOOR, PI)
	_shot("noc_drzwi")
	_hero.play("look_around", 0.95, 0.3, true)
	await _ui.wait(2.7)
	# ktoś idzie wzdłuż domu naprzeciwko i ledwo trzyma się na nogach
	_shot("noc_sylwetka")
	_reel(z, 7.6)
	Sfx.play("zombie_idle2", -15.0, 0.85)
	await _ui.wait(3.4)
	_shot("noc_drzwi")
	_hero.play("idle", 1.0, 0.3)
	await _ui.caption(Story.SCENES["hello"], 3.2)
	_shot("noc_sylwetka")
	_place(Vector2(661, 683), PI / 2.0)
	_walk(STOPS, "", Player.RUN, "run")
	await _ui.wait(2.6)
	# dobiega i widzi, że tamten klęczy
	_kneel(z)
	_shot("zadaszenie")
	_place(Vector2(677.5, 595), PI / 2.0)
	_walk(STOPS, "", Player.WALK)
	for i in 3:
		_gnaw(z)
		await _ui.wait(0.55)
	await _arrive()
	_hero.turn_towards(z.position, PI)
	_shot("pies")
	for i in 5:
		_gnaw(z)
		await _ui.wait(0.52)
	_shot("pies_marek")
	_gnaw(z)
	await _ui.wait(0.5)
	await _ui.caption(Story.SCENES["dog"], 2.6)
	# usłyszał go: przestaje jeść i podnosi głowę znad psa
	_shot("pies")
	_gnaw(z)
	await _ui.wait(0.7)
	z.play("turn_head", 1.0, 0.25)
	_main.create_tween().tween_property(z, "yaw", PI - LOOKS_BACK, 1.5).set_trans(Tween.TRANS_SINE).set_delay(0.3)
	await _ui.wait(0.6)
	_shot("pies_zblizenie")
	await _dribble(z, 0.7)
	Sfx.play("sting", -2.0)
	while z.anim.current_animation_position < 1.35:
		await _ui.wait(0.03)
	z.anim.speed_scale = 0.05  # zamiera i patrzy, zanim znów pochyliłby się nad psem
	await _dribble(z, 2.0)
	Sfx.play("zombie_idle1")
	_shot("zadaszenie")
	_world.dim = 1.0
	z.rise()
	await _ui.wait(1.5)
	_hero.hold(Game.weapon)
	Game.flags["met_zombie"] = true
	_finish(bars)
	_main.populate()
	var at := spot(AGAIN)
	Game.save_checkpoint(at, PI)
	_main._busy = false


## Zatacza się: raz szybciej, raz wolniej, i co krok w inną stronę.
func _reel(z: Zombie, seconds: float) -> void:
	var way := Curve2D.new()
	for p: Vector2 in FROM:
		way.add_point(World.px(p))
	var step := func(k: float) -> void:
		if not is_instance_valid(z) or z.process_mode != Node.PROCESS_MODE_DISABLED:
			return
		var on := (k + 0.022 * sin(k * 31.0)) * way.get_baked_length()
		var a := way.sample_baked(on)
		var b := way.sample_baked(on + 0.25)
		var side := (b - a).orthogonal().normalized() * 0.16 * sin(k * 23.0)
		z.position = Vector3(a.x + side.x, 0, a.y + side.y)
		if b.distance_to(a) > 0.02:
			z.yaw = lerp_angle(z.yaw, atan2(b.x - a.x, b.y - a.y) + 0.45 * sin(k * 19.0), 0.12)
		z.play("walk", 1.5, 0.2)
		z.animate(_main.get_process_delta_time())
	_main.create_tween().tween_method(step, 0.0, 1.0, seconds)


func _kneel(z: Zombie) -> void:
	z.process_mode = Node.PROCESS_MODE_INHERIT
	z.position = spot(KNEELS)
	z.yaw = PI
	z.play("feed", 1.0, 0.0, true)


## Kęs: mlaśnięcie i krew, która chlapie na bruk.
func _gnaw(z: Zombie) -> void:
	Sfx.play("bite", -5.0, randf_range(0.8, 1.0))
	_world.blood(z.bone_position("head") + z.facing() * 0.18, 4, Vector3(randf_range(-0.4, 0.4), -0.6, 0), 0.028)


## Z ust kapie krew.
func _dribble(z: Zombie, seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		var head := z.bone_position("head")
		_world.blood(head + (_world.camera.global_position - head).normalized() * 0.13, 3, Vector3.DOWN * 0.6, 0.026)
		await _ui.wait(0.16)
		t += 0.16


# ---------------------------------------------------------------- po pierwszej walce ---
## Chwila oddechu: Marek mówi, co zobaczył, i dokąd może teraz iść.
func _alone() -> void:
	_main._busy = true
	Game.flags["alone"] = true
	await _ui.wait(0.8)
	if _world.in_danger() or _hero.state != Player.State.FREE:
		Game.flags["alone"] = false
		_main._busy = false
		return
	_hero.play("idle", 1.0, 0.2)
	_main._freeze()
	await _ui.say(Story.LINES["alone"] if Game.has("revolver") else Story.LINES["alone"] + Story.LINES["unarmed"])
	await _main._thaw()
	Game.save_checkpoint(_hero.position, _hero.yaw)
	_main._busy = false
