class_name Butcher
extends Pig
## Rzeźnik: większy wieprz w białym fartuchu, z tasakiem. Wytrzymalszy, prawie nie odpoczywa i bije seriami do trzech ciosów.
## Z kilku kroków doskakuje z tasakiem nad łbem. Szarżuje rzadziej niż zwykły wieprz, ale wtedy tak samo rozbija się o mur.

const CHOP_DAMAGE := 22
const POUNCE_SPEED := 4.3

var _chain := 0            # który to cios w serii
var _gloat := 0.0          # po trafieniu czeka chwilę dłużej, żeby dało się odskoczyć
var _leap := 1.5           # za ile sekund może znów doskoczyć


func _init() -> void:
	super()
	radius = 0.35
	_life = float(randi_range(18, 20))
	run = 2.9
	rage = 3.2             # odrobinę szybciej, niż biega gracz
	tough = 5.5
	steady = 0.75
	charge_damage = 20
	claw_damage = 13
	claw_range = 1.45
	combo = 0.75
	breather = Vector2(0.35, 0.8)
	voice = 0.8
	_nerve = tough


func _physics_process(delta: float) -> void:
	_leap = maxf(0.0, _leap - delta)
	super(delta)
	if _gloat > 0.0 and state == State.CHASE:
		_halt += _gloat
		_gloat = 0.0


func _pounces(dist: float, off: float) -> bool:
	if _leap > 0.0 or dist < 1.7 or dist > 3.4 or off > 0.35 or not _clear_way(dist):
		return false
	_leap = randf_range(2.5, 4.5)
	_chain = 0
	_again = randf() < 0.5
	_strike_with("chop", 0.52, CHOP_DAMAGE, 1.45, POUNCE_SPEED)
	_voice("pig_squeal", -5.0, 1.15)
	return true


## Tasak chodzi z prawej, z lewej, a serię kończy cios znad łba.
func _swipe() -> void:
	_chain += 1
	if _chain >= 3 or _chain == 1 and randf() < 0.25:
		_chain = 0
		_again = false
		_strike_with("chop", 0.52, CHOP_DAMAGE, 1.5)
		return
	_left = _chain == 2 and "arm.L" not in _torn
	_strike_with("claw_left" if _left else "claw", 0.31 if _left else 0.34, claw_damage, 1.55, 1.9)
	_again = randf() < combo


func _whoosh() -> void:
	Sfx.play("swing", 0.0, 0.75)
	Sfx.play("heave", -6.0, 1.0)


func _landed(player: Player) -> void:
	world.wound(player.global_position + Vector3(0, 1.25, 0), 18, facing())
	Sfx.play_any("chop", 2, 1.0)
	_chain = 0
	_gloat = 0.5
