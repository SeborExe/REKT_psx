extends Node
## Odtwarzanie dźwięków, tła dźwiękowego i muzyki.

const VOICES := 14

var _pool: Array[AudioStreamPlayer] = []
var _next := 0
var _ambience: AudioStreamPlayer
var _music: AudioStreamPlayer
var _fire: AudioStreamPlayer
var _film: AudioStreamPlayer
var _cache := {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i in VOICES:
		_pool.append(_player())
	_ambience = _player()
	_music = _player()
	_fire = _player()
	_film = _player()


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


## Cisza na czas pomijania scenki. Po niej nic z jej dźwięków nie dogrywa.
func hush(on: bool) -> void:
	AudioServer.set_bus_mute(0, on or Game.volume == 0)
	if not on:
		for p in _pool:
			p.stop()


## Ścieżka dźwiękowa filmu. Pusty tekst ją wycisza.
func film(sound: String, volume_db := 0.0) -> void:
	if sound != "":
		_film.stream = _stream(sound)
		_film.volume_db = volume_db
		_film.play()
	elif _film.playing:
		var t := create_tween()
		t.tween_property(_film, "volume_db", -50.0, 0.8)
		t.tween_callback(_film.stop)


## Huk pobliskiego ognia. amount: od 0, czyli cisza, do 1.
func blaze(amount: float) -> void:
	if amount <= 0.01:
		_fire.stop()
		return
	if not _fire.playing:
		_fire.stream = _stream("fire", true)
		_fire.play()
	_fire.volume_db = linear_to_db(amount)


## Przytłumia wszystko, jakby głowa była pod wodą. amount: od 0 do 1.
func muffle(amount: float) -> void:
	if AudioServer.get_bus_effect_count(0) == 0:
		AudioServer.add_bus_effect(0, AudioEffectLowPassFilter.new())
	(AudioServer.get_bus_effect(0, 0) as AudioEffectLowPassFilter).cutoff_hz = 10000.0 * pow(0.14, amount)
	AudioServer.set_bus_effect_enabled(0, 0, amount > 0.01)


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
