class_name Sight
extends Control
## Środek ekranu, gdy patrzy się z oczu Marka: kropka, celownik albo nawias, gdy jest coś do zbadania.

const LOOK := Color(0.85, 0.80, 0.66, 0.55)
const READY := Color(0.95, 0.86, 0.60, 0.9)

var _main: Node


func _init(main: Node) -> void:
	_main = main
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	var w: World = _main.world
	if w == null or w.player == null or not w.eyes.active or w.process_mode == PROCESS_MODE_DISABLED or _main.ui.modal:
		return
	var c := Vector2(160, 120)
	var p := w.player
	if p.state in [Player.State.AIM, Player.State.FREE] and p.state == Player.State.AIM and not Game.melee():
		for d: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
			draw_rect(Rect2(c + d * 5.0 - Vector2(0.5, 0.5) + d.min(Vector2.ZERO) * 2.0, Vector2.ONE + d.abs() * 2.0), READY)
	elif p.state == Player.State.FREE and not w.in_danger(7.0) and not w.spot_in_reach().is_empty():
		for s: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
			var q := c + s * 6.0
			draw_rect(Rect2(q - Vector2(0.5, 0.5), Vector2.ONE).expand(q - Vector2(s.x * 3.0, 0)), READY)
			draw_rect(Rect2(q - Vector2(0.5, 0.5), Vector2.ONE).expand(q - Vector2(0, s.y * 3.0)), READY)
	elif p.state in [Player.State.FREE, Player.State.AIM]:
		draw_rect(Rect2(c - Vector2(0.5, 0.5), Vector2.ONE), LOOK)
