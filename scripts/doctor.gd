class_name Doctor
extends Zombie
## Doktor z jaskini pod basenem. Unosi się na wodzie jak zwłoki, dopóki Marek nie sięgnie mu do kieszeni albo go nie zrani.
## Rusza się o jedną trzecią szybciej niż zwykły zombie i naprawdę trzeba mu zabrać całe życie: nie ginie od przypadkowego ciosu w leżącego.

const LIFE := 14.0
const FLOAT := 0.27   # o tyle leżące ciało unosi się nad dnem, bo woda sięga do kolan

var _low := 0.0


func _init() -> void:
	super()
	_life = LIFE
	_nerve = 5.0
	haste = 1.33 if not Game.eyes else 1.15  # z oczu Marka trudniej go wymanewrować
	tough = true


func begin(mode: String) -> void:
	super(mode)
	_low = FLOAT if lying() else 0.0
	_sway()


## Leży i nikt go jeszcze nie ruszył.
func asleep() -> bool:
	return state == State.DOWN and _corpse


## Marek sięgnął do kieszeni.
func wake() -> void:
	_corpse = false
	_lurks = false
	_timer = 0.0
	_mood = 1.6


func animate(delta: float) -> void:
	_low = move_toward(_low, FLOAT if lying() or crawling() else 0.0, delta * 0.45)
	_sway()
	super(delta)


func _sway() -> void:
	var body := get_child(0) as Node3D
	body.position.y = _low + (0.012 * sin(Time.get_ticks_msec() * 0.0013) if _low > 0.2 else 0.0)


## Zwykły zombie czasem ginie, zanim skończy mu się życie. Doktor wtedy tylko opada z powrotem i zaraz się zbiera.
func _die() -> void:
	if _life > 0.0:
		state = State.FALL
		_timer = maxf(_timer, 0.9)
		_nerve = 4.0
		_patience = randf_range(0.5, 1.8)
		return
	super()


func perish() -> void:
	_life = 0.0
	super()
