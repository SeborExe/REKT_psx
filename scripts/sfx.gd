extends Node
## Odtwarzanie dźwięków, tła dźwiękowego i muzyki.

const VOICES := 14

var _pool: Array[AudioStreamPlayer] = []
var _next := 0
var _ambience: AudioStreamPlayer
var _music: AudioStreamPlayer
var _cache := {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i in VOICES:
		_pool.append(_player())
	_ambience = _player()
	_music = _player()


func _player() -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	add_child(p)
	return p


func _stream(sound: String, looped := false) -> AudioStream:
	if not _cache.has(sound):
		var s: AudioStreamOggVorbis = load("res://assets/audio/%s.ogg" % sound)
		s.loop = looped
		_cache[sound] = s
	return _cache[sound]


func play(sound: String, volume_db := 0.0, pitch := 1.0) -> void:
	var p := _pool[_next]
	_next = (_next + 1) % VOICES
	p.stream = _stream(sound)
	p.volume_db = volume_db
	p.pitch_scale = pitch
	p.play()


## Losowy wariant, np. play_any("step_wood", 3) wybiera step_wood1..3.
func play_any(sound: String, variants: int, volume_db := 0.0) -> void:
	play("%s%d" % [sound, randi_range(1, variants)], volume_db, randf_range(0.93, 1.07))


func ambience(sound: String, volume_db := -4.0) -> void:
	_swap(_ambience, sound, volume_db)


func music(sound: String, volume_db := -4.0) -> void:
	_swap(_music, sound, volume_db)


func _swap(p: AudioStreamPlayer, sound: String, volume_db: float) -> void:
	if p.get_meta("sound", "") == sound:
		return
	p.set_meta("sound", sound)
	if p.has_meta("tween"):
		(p.get_meta("tween") as Tween).kill()
	var t := create_tween()
	p.set_meta("tween", t)
	if p.playing:
		t.tween_property(p, "volume_db", -50.0, 0.9)
	t.tween_callback(p.stop)
	if sound != "":
		t.tween_callback(func() -> void:
			p.stream = _stream(sound, true)
			p.volume_db = -40.0
			p.play())
		t.tween_property(p, "volume_db", volume_db, 1.2)
