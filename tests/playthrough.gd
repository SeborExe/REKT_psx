extends Node
## Automatyczne przejście gry: steruje postacią wirtualnymi klawiszami i robi zrzuty ekranu.
##   godot --path . --fixed-fps 30 res://tests/playthrough.tscn -- --shots=/tmp/shots
## Domyślnie przechodzi cały wstęp: od przybycia przez dziurę w kominku i przebudzenie do pierwszej walki w nocy.
## --noc przechodzi miasteczko po tej walce, a --quick jego najkrótszą drogę.
##   --reach tylko liczy, z ilu pól da się sięgnąć do każdego miejsca, --menus sprawdza menu, śmierć i sterowanie nowoczesne,
##   a --tour=a,b,c idzie tylko do wybranych miejsc i nie spotyka zombie,
##   --seed=5 powtarza zawsze ten sam przebieg,
##   --etap=gospodyni zaczyna od tego etapu z konsoli i przechodzi już tylko drogę do willi, --bog robi to bez ran,
##   z --give=shop_key,ammo:20 zaczyna wycieczkę z tymi przedmiotami
## Kończy się kodem 0, gdy bot zobaczy ekran końcowy, a w nocy, gdy odkryje wszystkie 17 miejsc.

const LIMIT := 2400.0
const CELL := 0.25
## Przed zmrokiem: każde miejsce w miasteczku, a na końcu dom przy placu.
const ROUTE_DAY := ["journal", "notice", "sailor", "hut", "ladder", "tower", "hatch", "shop", "cart", "house4", "pool", "town_hall", "stall", "house8", "shrine", "mayor", "barn11",
	"mine", "salt", "field", "house16", "bridge", "barn13", "hay", "well", "priest", "chained", "villa", "gazebo", "stairs", "church", "grave", "boat", "tomb", "cross", "boat_back", "house5"]
const INSIDE_DAY := {
	"chata": ["crowbar", "hut_knife", "hut_bed", "hut_crates", "hut_ladder", "hut_net"],
	"dom": ["house_table", "house_fire", "house_books", "house_shelf", "house_wine", "house_photos", "house_dog", "house_stairs"],
	"pokoj": ["notes", "attic_bottle", "attic_plan", "attic_bed", "attic_helmet", "attic_window", "attic_wardrobe"],
}
## Całość nocy: najpierw zamknięty sklep, potem wszystko, co się da, a kościół na końcu.
const ROUTE := ["journal", "notice", "sailor", "hut", "ladder", "hatch", "shop", "house5", "stairs", "cart", "house4", "pool", "shop", "town_hall", "stall", "house8", "townsman", "shrine", "mayor", "town_hall", "mayor", "barn11",
	"mine", "salt", "field", "house16", "bridge", "barn13", "hay", "well", "priest", "chained", "villa_note", "villa", "grave", "boat", "tomb", "cross", "boat_back", "town_hall", "church", "priest", "barn13", "barn11", "grave_klos", "grave_ryba", "grave_kielich", "balcony", "church"]
## Najkrótsza droga gracza, który nie zagląda wszędzie: --quick.
const QUICK := ["notice", "sailor", "hut", "stairs", "hatch", "shop", "town_hall", "stall", "barn13", "mayor", "town_hall", "house16", "chained", "town_hall", "church", "priest", "barn13", "barn11", "grave_klos", "grave_ryba", "grave_kielich", "balcony", "church"]
## Po obu medalionach: klucz od doktora i willa aż po zagadkę z domkiem dla lalek i drzwi do piwnicy, które kończą demo. W willi nikt Marka nie widzi, bo bot nie umie się kryć przed Niemym.
const VILLA := ["house8", "house4", "shed", "valve", "pool", "villa"]
const NEEDED := ["crank", "villa_key", "rope_hook", "revolver", "ammo", "crowbar", "shop_key", "barn_key", "clock_hand", "town_hall_key", "foreman_key", "cutters", "axle", "gear", "church_key", "rope", "hay_hook", "study_key", "hatch_pole", "shotgun", "shells", "bell_heart"]  # po te rzeczy bot wróci, gdy nie ma na nie miejsca
const KEY_THINGS := ["crank", "villa_key", "revolver", "crowbar", "shop_key", "barn_key", "clock_hand", "town_hall_key", "foreman_key", "cutters", "axle", "gear", "church_key", "rope", "hay_hook", "study_key", "hatch_pole"]  # bez tych nie ma przejścia
const GUNS := ["revolver", "shotgun", "rifle"]
const INSIDE := {
	"chata": ["crowbar", "note", "hut_ammo", "hut_ladder", "hut_bed", "hut_net"],
	"dom": ["house_table", "house_fire", "house_books", "house_photos", "house_dog", "house_stairs"],
	"pietro": ["landing_window", "landing_flowers", "landing_host", "landing_brother"],
	"gospodarz": ["host_bandage", "host_bed", "host_stand", "host_wardrobe", "host_drawers", "host_window"],
	"pokoj": ["letter", "attic_plan", "attic_bed", "attic_helmet", "attic_window", "attic_wardrobe"],
	"sklep": ["shotgun", "shop_crate", "shop_meat", "shop_scales", "shop_back", "ledger", "hand"],
	"burmistrz": ["backpack", "mayor_fire", "mayor_portrait", "mayor_gate", "mayor_books", "mayor_letter", "mayor_ammo", "clock"],
	"ratusz": ["hall_table", "hall_banner", "hall_portraits", "register", "payroll", "archive_shelves", "archive_slate", "widow", "mayor_key", "key_rack", "office_safe", "office_cabinet", "tag_board"],
	"wieza": ["wheel_note", "foreman_key", "tower_ammo", "tower_dial", "tower_bench", "mechanism"],
	"sztygar": ["foreman_table", "foreman_stove", "foreman_cabinet", "foreman_coat", "foreman_store", "cutters", "axle", "foreman_stairs"],
	"sztygar_gora": ["foreman_diary", "foreman_bed", "foreman_shoes", "girl_drawing", "girl_bed", "girl_blocks"],
	"kopalnia14": ["hydra", "mine14_fall", "mine14_crates", "mine14_sacks", "mine14_hooks", "furnaces", "gear"],
	"pietro9": ["mayor_diary", "mayor_dresser", "mayor_wardrobe", "mayor_bed"],
	"stodola11": ["barn11_bandage", "barn11_rope", "barn11_ladder", "barn11_wheel", "hay_hook"],
	"ksiadz": ["priest_cupboard", "priest_sink", "priest_table", "priest_coat", "priest_paint", "priest_files", "priest_cross", "priest_notes", "priest_stairs"],
	"ksiadz_gora": ["priest_night", "priest_body", "priest_bed", "balcony_door", "guest_door", "casket"],
	"ksiadz_gosc": ["guest_drawer", "guest_trunk", "guest_chair"],
	"kosciol": ["church_ammo", "church_bandage", "prayer", "font", "altar", "flesh_cross", "slab"],
	"stodola": ["axe", "rope", "barn_medicine", "barn_tools", "barn_ladder", "barn_cocoon", "barn_meat"],
	"podziemia": ["crypt_rubble", "crypt_brine", "crypt_table", "crypt_signs", "medal"],
	"pod_wieza": ["board", "notebook", "den_claws", "den_bed", "den_crates"],
	"gospodyni": ["maid_suitcase", "maid_letter", "maid_bar", "maid_sofa", "maid_clock", "maid_kitchen", "maid_shelf", "maid_cabinet", "maid_apron", "maid_tub"],
	"doktor": ["doc_desk", "doc_papers", "doc_case", "patient", "doc_couch", "doc_chart", "doc_drawer", "doc_stairs"],
	"doktor_gora": ["doc_night", "doc_balcony", "doc_bed", "doc_wardrobe", "doc_mirror"],
	"szopa": ["shed_plan", "shed_sacks", "crank"],
	"jaskinia_basen": ["cave_crate", "cave_bag", "doctor", "doctor_key"],
	"willa": ["servant", "villa_stairs", "villa_pram", "villa_reading", "villa_shelves", "villa_study", "villa_cellar", "villa_music", "villa_shut", "villa_portrait", "villa_belt", "villa_set", "villa_hearth", "villa_ball", "villa_table", "villa_sideboard", "villa_kitchen", "villa_maids", "villa_study", "villa_maids"],  # z piętra wraca z kluczem do gabinetu, a potem znowu na górę, na strych
	"willa_muzyczny": ["mus_piano", "mus_chairs", "mus_cabinet", "mus_stand"],
	"willa_balowa": ["ball_crate", "ball_chandelier", "ball_piano", "ball_guests", "ball_coach"],
	"willa_powozownia": ["coach_car", "coach_gate", "coach_traps", "coach_carriage", "coach_bench"],
	"willa_sluzba": ["maids_pen", "maids_cupboard", "maids_bells", "maids_beds", "maids_stove", "maids_coal", "maids_gallery"],
	"willa_galeria": ["gal_boots", "ora_table", "ora_plants", "ora_bench", "gal_window", "gal_kitchen", "villa_up"],
	"willa_gabinet": ["gab_drawing", "gab_desk", "gab_drawer", "gab_case", "gab_hearth"],
	"willa_pietro": ["up_window", "up_chair", "up_dresser", "up_hatch", "up_meat", "up_bath", "up_guests", "up_grandparents", "up_playroom", "up_sewing"],
	"willa_strych": ["att_cradle", "att_portraits", "att_trunk", "att_mangle", "att_cocoon", "att_linen", "att_bed", "att_box", "att_house"],
	"willa_wschod": ["wsc_dresser", "wsc_window", "wsc_bust", "wsc_jammed", "wsc_stairs", "wsc_daughter", "wsc_wardrobe", "wsc_parents", "wsc_stairs"],  # z kluczem z sypialni schodzi już do holu
	"willa_corki": ["cor_shelf", "cor_drawings", "cor_diary", "cor_chair", "cor_medicine", "cor_bed"],
	"willa_rodzice": ["par_floor", "par_vanity", "par_belts", "par_bed", "par_night"],
	"willa_garderoba": ["war_rail", "war_dress", "war_bag", "war_mirror", "war_drawer"],
	"willa_podziemie": ["pod_wires", "pod_bell", "pod_wine", "pod_boiler", "pod_laundry", "pod_larder", "pod_servants"],
	"willa_winiarnia": ["wine_table", "wine_rack", "wine_empty"],
	"willa_kotlownia": ["boil_ash", "boil_cabinet", "boil_coal", "boil_bench"],
	"willa_pralnia": ["wash_table", "wash_tubs", "wash_sheets"],
	"willa_spizarnia": ["lard_shelf", "lard_bed", "lard_salt", "lard_scratch"],
	"willa_izba": ["izb_table", "izb_bed", "izb_aprons", "izb_board", "medal_willa"],
	"willa_dziadkowie": ["old_dresser", "old_chairs", "old_beds"],
	"willa_szwalnia": ["sew_shelves", "sew_dummies", "sew_table", "sew_machine", "hatch_pole"],
	"willa_goscinne": ["guest_wash", "guest_night", "guest_coat", "guest_suitcase"],
	"willa_zabaw": ["play_marks", "play_tea", "play_shelf", "play_horse", "play_blocks"],
	"willa_kuchnia": ["kit_cupboard", "kit_barrel", "kit_meat", "kit_range", "kit_sink"],
}

## Pokoje, z których wychodzi się do innego pokoju, a nie na ulicę.
const BACK := {"pokoj": "attic_door", "gospodarz": "host_door", "pietro": "landing_stairs", "wieza": "tower_stairs", "pietro9": "mayor_stairs", "sztygar_gora": "foreman_down", "ksiadz_gora": "priest_down", "ksiadz_gosc": "guest_out", "doktor_gora": "doc_down", "jaskinia_basen": "cave_rope", "willa_muzyczny": "mus_door", "willa_gabinet": "gab_door", "willa_balowa": "ball_door", "willa_powozownia": "coach_door", "willa_sluzba": "maids_door", "willa_galeria": "gal_maids", "willa_kuchnia": "kit_gallery", "willa_pietro": "up_down", "willa_dziadkowie": "old_door", "willa_szwalnia": "sew_door", "willa_goscinne": "guests_door", "willa_zabaw": "play_door", "willa_strych": "att_down", "willa_wschod": "wsc_meat", "willa_corki": "cor_door", "willa_rodzice": "par_door", "willa_garderoba": "war_door", "willa_podziemie": "pod_stairs", "willa_winiarnia": "wine_door", "willa_kotlownia": "boil_door", "willa_pralnia": "wash_door", "willa_spizarnia": "lard_door", "willa_izba": "izb_door"}

var main: Control
var shots := ""
var tour: PackedStringArray = []
var gifts: PackedStringArray = []
var nav: AStarGrid2D
var seen_cameras := {}
var menus := false
var quick := false
var night := false
var from_stage := ""
var reach := false
var shots_fired := 0
var stabs := 0
var swings := 0
var toured := {}  # pokoje już zwiedzone: za drugim razem liczą się tylko drzwi, maszyna i to, czego nie dało się zabrać
var _path: Array = []     # którędy właśnie idzie
var _plan := 0.0          # kiedy znów rozejrzy się za lepszą drogą
var _wary: Array[Rect2i] = []
var _checked := {}
var _dead := false
var _lost := false
var _last_shot := 0.0
var _held := {}
var _where := ""  # pokój, dla którego policzona jest mapa przejść
var _t := 0.0
var _n := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			shots = a.trim_prefix("--shots=")
			DirAccess.make_dir_recursive_absolute(shots)
			RenderingServer.render_loop_enabled = false  # rysuje tylko przed zrzutem; wymaga --fixed-fps i trzeba to usunąć, jeśli gra dostanie cząsteczki GPU
		if a.begins_with("--tour="):
			tour = a.trim_prefix("--tour=").split(",")
		if a.begins_with("--give="):
			gifts = a.trim_prefix("--give=").split(",")
		if a.begins_with("--seed="):
			seed(int(a.trim_prefix("--seed=")))
		if a.begins_with("--etap="):
			from_stage = a.trim_prefix("--etap=")
			night = true
		Game.god = Game.god or a == "--bog"
		menus = menus or a == "--menus"
		quick = quick or a == "--quick"
		night = night or a in ["--noc", "--quick"]
		reach = reach or a == "--reach"
	Game.modern_controls = false
	Eyes.arrows = true  # bot obraca się klawiszami, tak jak ktoś bez myszy
	Game.save_path = "user://bot_%d.sav"  # nie rusza zapisów gracza
	for slot in range(1, Game.SLOTS + 1):
		DirAccess.remove_absolute(Game.save_path % slot)
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	add_child(main)
	_script()


func _process(delta: float) -> void:
	_t += delta
	if main.world and main.world.player:
		seen_cameras[main.world.camera_name] = true
		if not menus and main.world.player.state in [Player.State.FREE, Player.State.AIM]:
			_heal()
		if not menus and main.world.player.state == Player.State.DEAD and not _dead:
			_dead = true
			print("bot zginął, naboje %d + %d, bandaże %d, pokonane zombie %d, czas %.0f s" % [ammo_left("revolver"), ammo_left("shotgun"), Game.counts.get("bandage", 0), Game.kills(), Game.played])
			for z: Enemy in main.world.enemies:
				if z.dangerous() and z.position.distance_to(main.world.player.position) < 8.0:
					print("  obok: %s %s, %s, %.1f m" % [z.kind, z.id, z.state_name(), z.position.distance_to(main.world.player.position)])
			fail("bot zginął")
	if _t > _last_shot + 200.0 and main.world and not _dead:
		_dead = true
		var pl: Player = main.world.player
		print("broń %s, nabojów %s, cel %s, przerwa %.2f, czas %.2f, animacja %s, klawisze %s" % [Game.weapon, Game.loaded, "%s %s %.1f m" % [pl._target.kind, pl._target.state_name(), pl._target.position.distance_to(pl.position)] if pl._target else "brak", pl._cooldown, pl._timer, pl.anim.current_animation, _held])
		for z: Enemy in main.world.enemies:
			if z.position.distance_to(pl.position) < 12.0:
				print("  %s %s %s %.1f m" % [z.kind, z.id, z.state_name(), z.position.distance_to(pl.position)])
		print("cisza: zajęte %s, jasność %.2f, wyjście %s, stan gracza %s, okna %s" % [main._busy, main._fade, main._leave, Player.State.keys()[main.world.player.state], main.ui.get_children()])
		fail("nic się nie dzieje od 200 sekund")
	if _t > LIMIT:
		fail("przekroczony czas")


func fail(why: String) -> void:
	print("BŁĄD: ", why, "  kamera=", main.world.camera_name if main.world else "-", " gracz=", World.map_px(main.world.player.position) if main.world else Vector2.ZERO)
	await shot("blad")
	get_tree().quit(1)


func shot(label: String) -> void:
	print("%5.1f s gry, %5.1f s zegara: %s" % [_t, Time.get_ticks_msec() / 1000.0, label])
	_n += 1
	_last_shot = _t
	if shots == "":
		return
	RenderingServer.render_loop_enabled = true
	for i in 5:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [shots, _n, label])
	RenderingServer.render_loop_enabled = false


## Zdarzenia idą przez zwykłą kolejkę wejścia, tak samo jak klawisze gracza.
func press(action: String, down: bool) -> void:
	if _held.get(action, false) == down:
		return
	_held[action] = down
	var e := InputEventAction.new()
	e.action = action
	e.pressed = down
	Input.parse_input_event(e)


func tap(action: String) -> void:
	press(action, true)
	await get_tree().process_frame
	await get_tree().process_frame
	press(action, false)
	await get_tree().process_frame
	await get_tree().process_frame


## Naboje do broni, którą bot trzyma w ręku.
func ammo_left(weapon := Game.weapon) -> int:
	return Game.rounds(weapon) + Game.counts.get(Game.WEAPONS.get(weapon, {}).get("ammo", ""), 0)


func wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


## Przeklikuje okna tekstu, dopóki gracz nie odzyska sterowania.
func skip_text() -> void:
	await wait(0.2)
	while main._busy and main._leave == "" and main._fade > 0.9:
		await tap("action")
		await wait(0.15)  # dłużej niż gra oddaje sterowanie, inaczej kolejne wciśnięcie zagadnie to samo miejsce


func release() -> void:
	for a in ["forward", "back", "left", "right", "run", "aim", "action"]:
		press(a, false)


func turn_to(p: Vector2) -> void:
	var pl: Player = main.world.player
	while not main._busy:  # w scence i tak się nie obróci
		var d := p - Vector2(pl.position.x, pl.position.z)
		var diff := wrapf(atan2(d.x, d.y) - pl.yaw, -PI, PI)
		if absf(diff) < 0.12:
			break
		press("left" if diff < 0 else "right", false)
		press("right" if diff < 0 else "left", true)
		await get_tree().physics_frame
	press("left", false)
	press("right", false)


func go(points: Array, run := true, stop := Callable(), near := 0.35) -> void:
	var pl: Player = main.world.player
	for p: Vector2 in points:
		await turn_to(p)
		var stuck := 0.0
		press("forward", true)
		if run:
			press("run", true)
		while Vector2(pl.position.x, pl.position.z).distance_to(p) > near:
			if stop.is_valid() and stop.call():
				release()
				return
			var d := p - Vector2(pl.position.x, pl.position.z)
			var diff := wrapf(atan2(d.x, d.y) - pl.yaw, -PI, PI)
			press("left", false)
			press("right", false)
			if absf(diff) > 0.1:
				press("right" if diff < 0 else "left", true)
			var before := pl.position
			await get_tree().physics_frame
			stuck = stuck + get_physics_process_delta_time() if pl.position.distance_to(before) < 0.001 else 0.0
			if stuck > 0.6:  # walka zepchnęła go z trasy i idzie w róg ściany
				release()
				_lost = true
				return
		release()


func use(at: Vector2) -> void:
	await turn_to(at)
	await tap("action")


## Siatka przejść z tych samych danych, z których gra buduje ściany: całe miasteczko albo jeden pokój.
func _build_nav(room := "") -> void:
	_where = room
	nav = AStarGrid2D.new()
	nav.region = Rect2i(-240, -320, 620, 560)
	var starts := [World.px(Story.START), World.px(Story.LANDING)]
	if room != "":
		var start: Array = World.data()["rooms"][room]["start"]
		starts = [Vector2(start[0], start[1])]
		nav.region = Rect2i(Vector2i((starts[0] / CELL).round()) - Vector2i(80, 80), Vector2i(160, 160))
		if World.data()["rooms"][room].has("area"):
			var a: Array = World.data()["rooms"][room]["area"]
			nav.region = Rect2i(Vector2i((Vector2(a[0], a[1]) / CELL).floor()), Vector2i((Vector2(a[2] - a[0], a[3] - a[1]) / CELL).ceil()))
	nav.cell_size = Vector2(CELL, CELL)
	nav.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	nav.update()
	nav.fill_solid_region(nav.region, true)
	var d := World.data()
	for c: Dictionary in d["cameras"].values():
		for r: Array in c["zone"]:
			var from := Vector2i(floori(r[0] / CELL), floori(r[1] / CELL))
			nav.fill_solid_region(Rect2i(from, Vector2i(ceili(r[2] / CELL), ceili(r[3] / CELL)) - from).intersection(nav.region), false)
	var m := 0.38
	for c: Array in d["colliders"]:
		var r: Array = c.slice(1) if c[0] == "r" else [c[1] - c[3], c[2] - c[3], c[1] + c[3], c[2] + c[3]]
		var from := Vector2i(ceili((r[0] - m) / CELL), ceili((r[1] - m) / CELL))
		var to := Vector2i(floori((r[2] + m) / CELL), floori((r[3] + m) / CELL))
		nav.fill_solid_region(Rect2i(from, to - from + Vector2i.ONE).intersection(nav.region), true)
	if room == "willa" and main.villa._pram:  # wózek stoi raz tu, raz tam, więc nie ma go w danych
		var at := Vector2(main.villa._pram.position.x, main.villa._pram.position.z)
		var low := Vector2i(((at - Vector2.ONE * 0.74) / CELL).ceil())
		nav.fill_solid_region(Rect2i(low, Vector2i(((at + Vector2.ONE * 0.74) / CELL).floor()) - low + Vector2i.ONE).intersection(nav.region), true)
	if room == Upper.HALL and Game.flags.get("open_up_hatch", false):  # drabiny z klapy też nie ma w danych
		var at := Scenes.spot(Upper.FOOT, room)
		var low := Vector2i(((Vector2(at.x, at.z) - Vector2.ONE * 0.5) / CELL).ceil())
		nav.fill_solid_region(Rect2i(low, Vector2i(((Vector2(at.x, at.z) + Vector2.ONE * 0.5) / CELL).floor()) - low + Vector2i.ONE).intersection(nav.region), true)
	# odcięte skrawki, na przykład za stertą siana, nie mogą być celem
	var todo: Array[Vector2i] = []
	for p: Vector2 in starts:
		todo.append(_nearest(p))
	var reached := {}
	while not todo.is_empty():
		var q: Vector2i = todo.pop_back()
		if reached.has(q) or nav.is_point_solid(q):
			continue
		reached[q] = true
		for step: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			todo.append(q + step)
	nav.fill_solid_region(nav.region, true)
	for q: Vector2i in reached:
		nav.set_point_solid(q, false)


func _nearest(p: Vector2) -> Vector2i:
	var c := Vector2i((p / CELL).round())
	for r in 14:
		var best := Vector2i.MAX
		for x in range(-r, r + 1):
			for y in range(-r, r + 1):
				var q := c + Vector2i(x, y)
				if nav.region.has_point(q) and not nav.is_point_solid(q) and (best == Vector2i.MAX or (Vector2(q) * CELL).distance_to(p) < (Vector2(best) * CELL).distance_to(p)):
					best = q
		if best != Vector2i.MAX:
			return best
	return c


func here() -> Vector2:
	return Vector2(main.world.player.position.x, main.world.player.position.z)


## Idzie najkrótszą drogą, a po drodze walczy, jeśli coś go goni.
func travel(to: Vector2) -> void:
	var end := _t + 150.0
	var patient := _t + 40.0  # potem przestaje kluczyć i idzie prosto, choćby przez kogoś
	while _t < end:
		if main.world and main.world.player.state == Player.State.DEAD:  # zanim fail() zakończy próbę, musi minąć kilka klatek
			await get_tree().process_frame
			continue
		if Gateway.open() and World.room_name(main.world.player.position) != _where:  # w walce ktoś przepchnął go przez próg ratusza
			_build_nav(World.room_name(main.world.player.position))
			await _cross()
		_steer_clear(_t < patient)
		var cells := nav.get_id_path(_nearest(here()), _nearest(to))
		if cells.is_empty():
			await fail("brak drogi do %s" % World.map_px(Vector3(to.x, 0, to.y)))
			return
		var points: Array = []
		for i in cells.size():
			if i == cells.size() - 1 or i > 0 and cells[i + 1] - cells[i] != cells[i] - cells[i - 1]:
				points.append(Vector2(cells[i]) * CELL)
		var tight := _lost  # zahaczył o futrynę, więc teraz idzie powoli i dokładnie środkiem przejścia
		_lost = false
		_path = points
		_plan = _t + 2.0
		await go(points, not tight, func() -> bool: return _threat() or _plan < _t and _on_street() and main.world.in_danger(8.0), 0.14 if tight else 0.35)
		if _lost and not main._busy:  # zahaczył o róg, więc robi krok w tył
			press("back", true)
			await wait(0.4)
			release()
		if main._busy:
			await _cutscene()
			if main.world == null:  # to była scenka końcowa
				return
			if not _threat():
				continue
		if _threat():
			await fight()
		elif not _lost and here().distance_to(Vector2(_nearest(to)) * CELL) < 0.6:
			return
	if _lost or _t >= end:
		for z: Enemy in main.world.enemies:
			if z.position.distance_to(main.world.player.position) < 3.0:
				print("obok: %s, stan %s, %s, warstwa %d, czołga się %s" % [z.id, z.state_name(), z.position, z.collision_layer, z.crawling()])
		await fail("utknął w drodze do %s, gracz %s" % [World.map_px(Vector3(to.x, 0, to.y)), here()])


func _on_street() -> bool:
	return World.room_at(main.world.player.position).is_empty()


## Nabojów nie wystarczy na wszystkich, więc na ulicy bot szuka drogi z dala od tych, którzy stoją na nogach.
func _steer_clear(wary := true) -> void:
	for r: Rect2i in _wary:
		nav.fill_weight_scale_region(r, 1.0)
	_wary.clear()
	if not wary or not _on_street():
		return
	for z: Enemy in main.world.enemies:
		if (z.dangerous() or z is Pig and not z.dead()) and z.position.distance_to(main.world.player.position) < 14.0:
			var c := Vector2i((Vector2(z.position.x, z.position.z) / CELL).round())
			for reach: Array in [[8, 4.0], [5, 14.0]]:
				var area := Rect2i(c - Vector2i.ONE * reach[0], Vector2i.ONE * (2 * reach[0] + 1)).intersection(nav.region)
				nav.fill_weight_scale_region(area, reach[1])
				_wary.append(area)


## Czy ktoś stoi na drodze, którą bot właśnie biegnie.
func _in_way(z: Enemy) -> bool:
	var at := Vector2(z.position.x, z.position.z)
	var from := here()
	var far := 0.0
	for p: Vector2 in _path.slice(_path.find_custom(func(q: Vector2) -> bool: return q.distance_to(from) > 0.4 and (q - from).dot(Vector2(sin(main.world.player.yaw), cos(main.world.player.yaw))) > 0.0)):
		if Geometry2D.get_closest_point_to_segment(at, from, p).distance_to(at) < 1.25:
			return true
		far += from.distance_to(p)
		if far > 4.0:
			break
		from = p
	return false


func _threat() -> bool:
	if main._busy or main.world.player.state == Player.State.GRABBED:
		return true
	if _best_gun() == "":
		return false
	var outside := _on_street()
	var z: Enemy = main.world.closest_enemy(main.world.player.position, 4.5 if outside else 6.5)
	if outside and z is Pig and not z is Mute:  # wieprza też da się zgubić, byle nie stać mu na drodze
		return z.dangerous() and (_in_way(z) or z.position.distance_to(main.world.player.position) < 2.4)
	if outside and z is Zombie:  # obok zombie da się przebiec
		return z.dangerous() and (_in_way(z) or z.position.distance_to(main.world.player.position) < (2.0 if z.state in [Zombie.State.LUNGE, Zombie.State.COIL] else 1.5))
	if z is Butcher and World.room_name(main.world.player.position) == "sklep" and Game.has("clock_hand"):
		return false  # z ciasnego sklepu lepiej uciec
	return z != null and z.dangerous()


## Dwururka na bliskich i na kilku naraz, strzelba myśliwska na wieprze, rewolwer na resztę, a bez nabojów "".
func _best_gun() -> String:
	var pl: Player = main.world.player
	var near := 0
	for z: Enemy in main.world.enemies:
		near += int(z.dangerous() and z.position.distance_to(pl.position) < 3.2)
	var guns: Array = GUNS.filter(func(g: String) -> bool: return Game.has(g) and ammo_left(g) > 0)
	var pig: bool = main.world.closest_enemy(pl.position, 9.0) is Pig
	var close: Enemy = main.world.closest_enemy(pl.position, 2.4)
	var order: Array = ["revolver", "shotgun", "rifle"]
	if pig:
		order = ["shotgun", "rifle", "revolver"] if close else ["rifle", "shotgun", "revolver"]
	elif near > 1 or close and close.dangerous():
		order = ["shotgun", "revolver", "rifle"]
	for g: String in order:
		if g in guns:
			return g
	return ""


func _bullets() -> int:
	return GUNS.reduce(func(sum: int, g: String) -> int: return sum + ammo_left(g), 0)


func _cutscene() -> void:
	await wait(1.0)
	await shot("zombie_zeruje")
	await wait(2.6)
	await shot("zombie_odwraca_glowe")
	while main._busy:
		await get_tree().physics_frame
	if main.world == null or main.world.enemies.any(func(e: Enemy) -> bool: return e.id == "rzeznik"):
		return  # przed rzeźnikiem trzeba uciekać od razu
	await wait(1.6)
	await shot("zombie_wstaje")


func fight() -> void:
	release()
	var pl: Player = main.world.player
	var hp := Game.hp
	var ammo := _bullets()
	var photo := false
	var last: Enemy = null
	var outcome := ""
	var fled := -9.0
	var waited := _t
	while pl.state != Player.State.DEAD:
		var z: Enemy = main.world.closest_enemy(pl.position, Player.AUTO_RANGE)
		if pl.state == Player.State.GRABBED:
			await tap("left")
			continue
		var down: bool = main.world.enemies.any(func(e: Enemy) -> bool: return e is Pig and e.lying() and not e.dead() and e.position.distance_to(pl.position) < 9.0)
		if z == null and down and _bullets() > 0:  # wieprz zaraz wstanie, więc jest chwila na przeładowanie
			if pl.state != Player.State.RELOAD:
				release()
				await wait(0.1)
				if Game.has("shotgun") and ammo_left("shotgun") > 0 and Game.weapon != "shotgun":
					await tap("shotgun")
				await tap("reload")
			await wait(0.2)
			continue
		if z == null or not z.dangerous():
			outcome = "nikogo w zasięgu" if z == null else z.state_name()
			break
		if last and z != last and _on_street() and z is Zombie and not _threat():
			outcome = "droga wolna"
			break
		last = z
		var gun := _best_gun()
		if gun != "" or z.position.distance_to(pl.position) < 2.5:
			waited = _t
		elif _t > waited + 12.0:  # czołgający się utknął za ławką, więc nie ma na co czekać
			outcome = "nie podchodzi"
			break
		if gun == "" and _club_name() != "knife":
			await _club(z)
			continue
		if gun == "":
			outcome = "koniec nabojów"
			break
		var empty: bool = Game.rounds(gun) == 0
		if empty and gun != Game.weapon and Game.rounds() > 0:
			gun = Game.weapon  # lepiej strzelić z tego, co załadowane
			empty = false
		if empty and z.global_position.distance_to(pl.position) < 2.6 and _t > fled + 3.0:  # kto odbiega bez przerwy, ten nigdy nie przeładuje
			await _retreat()
			fled = _t
		if gun != Game.weapon:
			await tap(gun)
		press("aim", true)
		for i in 4:  # najpierw broń w górę, inaczej akcja otworzyłaby drzwi obok
			await get_tree().physics_frame
		if pl.state in [Player.State.FREE, Player.State.HURT]:
			continue
		# broń sama trzyma się celu, więc bot tylko strzela
		var before := Game.rounds()
		press("action", true)
		await get_tree().physics_frame
		await get_tree().physics_frame
		press("action", false)
		if Game.rounds() < before and not photo:
			photo = true
			await shot("strzal_" + gun)
		await wait(0.3)
	release()
	print("walka: naboje %d, HP %d -> %d, zostało %d + %d, koniec: %s, ostatni zombie: %s, %.1f m" % [ammo - _bullets(), hp, Game.hp, ammo_left("revolver"), ammo_left("shotgun"), outcome,
		last.state_name() if last else "-", last.global_position.distance_to(pl.position) if last else 0.0])
	shots_fired += ammo - _bullets()
	if pl.state == Player.State.DEAD:
		return
	_heal()
	await _finish_off()
	for gun: String in GUNS:
		if Game.has(gun) and Game.loadable(gun) > 0 and not _threat():
			while pl.state != Player.State.FREE:
				await wait(0.05)
			await tap(gun)
			await tap("reload")
			await wait(0.2)
			while pl.state == Player.State.RELOAD:
				await wait(0.05)


func _club_name() -> String:
	return "axe" if Game.has("axe") else ("pipe" if Game.has("pipe") else "knife")


## Bez nabojów zostaje siekiera albo rura: czeka z uniesioną i bije, gdy zombie podejdzie.
func _club(z: Enemy) -> void:
	if Game.weapon != _club_name():
		await tap(_club_name())
	press("aim", true)
	await get_tree().physics_frame
	if z.near_point(main.world.player.position).distance_to(main.world.player.position) < (1.65 if Game.weapon == "axe" else 1.9):
		press("action", true)
		await wait(0.1)
		press("action", false)
		swings += 1
	await wait(0.15)


## Rozsądny gracz sprawdza ostrzem albo rurą każde leżące obok ciało, zanim się od niego odwróci.
func _finish_off() -> void:
	var pl: Player = main.world.player
	await wait(0.5)
	for z: Enemy in main.world.enemies.duplicate():
		if not z.lying() or z is Pig and not z.dead() or z.near_point(pl.position).distance_to(pl.position) > 4.0 or z.dead() and _checked.has(z):
			continue
		_checked[z] = true
		var to := z.near_point(pl.position)
		var cells := nav.get_id_path(_nearest(here()), _nearest(Vector2(to.x, to.z)))
		if cells.size() > 30:
			continue
		var points: Array = cells.map(func(c: Vector2i) -> Vector2: return Vector2(c) * CELL)
		await go(points, false, func() -> bool: return _threat() or z.near_point(pl.position).distance_to(pl.position) < 1.1)
		if _threat() or not z.lying():
			return
		await tap(_club_name())
		await turn_to(Vector2(to.x, to.z))
		for i in 4:
			press("aim", true)
			await wait(0.3)
			if pl.state != Player.State.AIM:
				break
			press("action", true)
			await wait(0.1)
			press("action", false)
			await wait(0.9)
			stabs += 1
			if z.dead() or not z.lying() or pl.state != Player.State.AIM:
				break
		release()
		await wait(0.1)
		if _threat():
			return


func _heal() -> void:
	for cure: String in ["antidote", "medicine"]:
		if Game.poison > 0.0 and Game.has(cure) and (cure == "antidote" or Game.hp < 45):
			Game.drink(cure)
			print("%s na truciznę, HP %d" % [cure, Game.hp])
	for cure: String in ["bandage", "medicine"]:
		if Game.hp < 45 and Game.has(cure):
			Game.take(cure)
			Game.hp = mini(100, Game.hp + Game.HEALS[cure])
			print("%s, HP %d, zostało %d" % [cure, Game.hp, Game.counts.get(cure, 0)])


## Z pustym bębnem odbiega tam, gdzie do najbliższego zombie jest najdalej, żeby zdążyć przeładować.
func _retreat(reach := 20) -> void:
	release()
	_heal()
	var best: Array = []
	var best_d := 0.0
	var from := _nearest(here())
	for i in 40:
		var to := from + Vector2i(Vector2.from_angle(TAU * i / 20.0) * (12.0 if i < 20 else float(reach)))
		if not nav.region.has_point(to) or nav.is_point_solid(to):
			continue
		var path: Array = nav.get_id_path(from, to)
		if path.size() > reach + 10:
			continue
		var d := INF
		for z: Enemy in main.world.enemies:
			if z.dangerous():
				for q: Vector2i in path.slice(3):
					d = minf(d, 2.0 * (Vector2(q) * CELL).distance_to(Vector2(z.position.x, z.position.z)))
				d = minf(d, (Vector2(to) * CELL).distance_to(Vector2(z.position.x, z.position.z)))
		if d > best_d:
			best_d = d
			best = path
	var points: Array = []
	for i in best.size():
		if i == best.size() - 1 or i > 0 and best[i + 1] - best[i] != best[i] - best[i - 1]:
			points.append(Vector2(best[i]) * CELL)
	await go(points, true, func() -> bool: return main.world.player.state != Player.State.FREE)


func spot(id: String) -> Dictionary:
	return main.world.spots.filter(func(q: Dictionary) -> bool: return q["id"] == id)[0]


## Kto zebrał wszystko, ma pełne kieszenie. Najłatwiej zwolnić miejsce, wypijając whisky, a po rzecz niezbędną warto pójść do skrzyni.
func _make_room(item: String) -> void:
	while not Game.fits(item) and Game.has("bottle") and main.world.player.state == Player.State.FREE:
		main.world.player.drink()
		await wait(3.2)
		print("whisky na zwolnienie miejsca, zostało %d" % Game.counts.get("bottle", 0))
	if not Game.fits(item) and item in NEEDED and tour.is_empty():
		await _errand()
	if not Game.fits(item):
		print("nie zabiera: %s, ma %s" % [item, Game.items])


## Rzeczy, które można zostawić, od najmniej potrzebnej.
func _surplus() -> Array:
	var out := []
	if Game.has("axe") or Game.has("pipe"):
		out.append("knife")
	if Game.has("axe"):
		out.append("pipe")
	for gun: String in ["rifle", "shotgun"]:
		if Game.has(gun) and ammo_left(gun) == 0:
			out.append(gun)
		elif Game.counts.has(Game.WEAPONS[gun]["ammo"]) and not Game.has(gun):
			out.append(Game.WEAPONS[gun]["ammo"])
	out = out.filter(Game.has)
	for last: String in ["antidote", "pipe"]:  # z pełnymi kieszeniami lepiej zostawić rurę niż rzecz, bez której nie ma przejścia
		if out.is_empty() and Game.has(last):
			out.append(last)
	return out


## Wychodzi z budynku, zanosi zbędne rzeczy do skrzyni w domu przy kościele i wraca w to samo miejsce.
func _errand() -> void:
	var things := _surplus()
	var room := World.room_name(main.world.player.position)
	print("do skrzyni z %s: %s" % [room, things])
	if room == "wieza" and not things.is_empty():
		await _pass("tower_stairs")
		await _errand()
		await _pass("tag_board")
		return
	if room == "ksiadz_gora" and not things.is_empty():
		await _pass("priest_down")
		await _errand()
		await _pass("priest_stairs")
		return
	if room == "willa_gabinet" and not things.is_empty():  # najbliżej jest kufer służby
		await _pass("gab_door")
		await _pass("villa_maids")
		await _stow(things, "maids_trunk")
		await _pass("maids_door")
		await _pass("villa_study")
		return
	if things.is_empty() or room not in ["chata", "stodola11", "ksiadz", "sklep", "burmistrz", "stodola", "ratusz", "sztygar", "kopalnia14", ""]:
		return
	if room != "":
		await _pass("" if room == "ratusz" and Gateway.open() else main.world.spots.filter(func(s: Dictionary) -> bool: return s.get("room", "") == room and s.has("exit"))[0]["id"])
	await _pass("stairs")
	await _stow(things, "trunk")
	await _pass("room_door")
	if room != "":
		await _pass("" if room == "ratusz" and Gateway.open() else main.world.spots.filter(func(s: Dictionary) -> bool: return s.get("room", "") == "" and s.get("door", "") == room)[0]["id"])


func _stow(things: Array, trunk: String) -> void:
	await _open_trunk(trunk)
	var at := Vector2i.ZERO
	for item: String in things:
		var to := Ui.cell_of(Game.items.find(item))
		for i in absi(to.x - at.x):
			await tap("right" if to.x > at.x else "left")
		for i in absi(to.y - at.y):
			await tap("back" if to.y > at.y else "forward")
		at = to
		await tap("action")
		await check(Game.box.has(item) and not Game.has(item), "zostawiono w skrzyni: " + item)
	await tap("cancel")
	await _settle()


## Przechodzi przez drzwi: idzie do nich, otwiera i rozgląda się w nowym miejscu.
func _pass(door: String) -> void:
	if door == "":
		await _cross()
		return
	var from := World.room_name(main.world.player.position)
	for i in 6:
		await travel(spot(door)["at"])
		await use(spot(door)["at"])
		await wait(0.4)
		if main._busy:
			break
		await fight()
	await skip_text()
	while World.room_name(main.world.player.position) == from:
		await wait(0.05)
	await _settle()
	_build_nav(World.room_name(main.world.player.position))


func _open_trunk(id := "trunk") -> void:
	await travel(spot(id)["at"])
	await shot("skrzynia")
	await use(spot(id)["at"])
	await wait(0.6)
	while Game.flags.get(id, false) and not main.ui.modal:
		await wait(0.05)
	for i in 6:
		if main.ui.get_children().any(func(n: Node) -> bool: return n is TextureRect and n.texture.resource_path.ends_with("skrzynia.png")):
			break
		await tap("action")
		await wait(0.1)
	await wait(0.3)


func visit(id: String) -> void:
	if id == "town_hall" and Gateway.open():
		await _cross()
		await _inside("ratusz")
		return
	if id == "wsc_stairs" and Game.flags.get("par_night", false):  # najpierw musi się zawalić barykada
		await _watch_scene(func() -> bool:
			if main.ui.modal:
				tap("action")
			return Game.flags.get("barricade_fell", false) and not main._busy)
	var s := spot(id)
	if s.has("machine"):
		Game.combine("gear", "axle")
	var at: Vector2 = s["at"]
	await travel(at)
	await shot(id)
	var taken: bool = Game.flags.get(id, false)
	if s.has("item") and not taken:
		await _make_room(s["item"])
	if s.get("parish", "") == "casket" and not taken:
		await _make_room("church_key")
	if s.get("parish", s.get("road", "")) in ["balcony", "pool"]:
		Game.combine("rope", "hay_hook")
	if s.has("gives") and not taken:
		await _make_room(s["gives"])
	if here().distance_to(at) > 2.5:  # wrócił właśnie od skrzyni i stoi w drzwiach
		await travel(at)
	var full: bool = s.has("item") and not Game.fits(s["item"])
	for i in 4:  # po drodze mogło coś przeszkodzić
		await use(at)
		await wait(0.3)
		if main._busy:
			break
		print("bez reakcji: %s, stan %d, odległość %.2f, w zasięgu %s" % [id, main.world.player.state, here().distance_to(at), main.world.spot_in_reach().get("id", "-")])
		if main.world.player.state != Player.State.FREE:
			await fight()
		await travel(at)
		if here().distance_to(at) > s.get("r", 1.2) - 0.1:  # stoi tuż poza zasięgiem, więc robi jeszcze krok
			await go([at], false, _threat, s.get("r", 1.2) - 0.2)
			_lost = false
	if not main._busy:
		await fail("miejsce %s nie reaguje, odległość %.2f" % [id, here().distance_to(at)])
		return
	await wait(0.7)
	await shot(id + "_tekst")
	if s.has("place"):
		await check(Game.flags.get("place_%d" % s["place"], false), "odkryto miejsce %d" % s["place"])
	if s.has("clock"):
		await _solve_clock()
		return
	if s.get("parish", "") == "casket":
		await _solve_casket()
		return
	if s.get("parish", "") == "balcony" and Game.has("rope_hook") and not Game.flags.get("climbed", false):
		while World.room_name(main.world.player.position) != "ksiadz_gora" or main._busy:
			if main.ui.modal:
				await tap("action")
			await wait(0.1)
		await _inside("ksiadz_gora")
		await _pass("priest_door")
		return
	if s.has("road") and await _on_the_road(id):
		return
	if id == "villa_cellar" and (Game.has("cellar_key") or Game.flags.get("open_villa_cellar", false)):
		while World.room_name(main.world.player.position) != Cellar.HALL:
			if main.ui.modal:
				await tap("action")
			await wait(0.1)
		await _inside(Cellar.HALL)
		return
	if id == "izb_board":
		await _solve_bells()
		return
	if id == "medal_willa":
		await _the_end()
		return
	if id == "up_meat" and Game.flags.get("dolls_done", false) or id == "wsc_stairs" and Game.flags.get("barricade_fell", false):  # „tak” jest zaznaczone od razu
		var beyond := Far.HALL if id == "up_meat" else "willa"
		while World.room_name(main.world.player.position) != beyond:
			if main.ui.modal:
				await tap("action")
			await wait(0.1)
		if id == "up_meat":
			await _inside(Far.HALL)
			return
		await _settle()
		_build_nav("willa")
		await visit("villa_cellar")
		return
	if id == "up_hatch" and (Game.has("hatch_pole") or Game.flags.get("open_up_hatch", false)):
		while World.room_name(main.world.player.position) != Attic.ROOM:
			if main.ui.modal:
				await tap("action")
			await wait(0.1)
		await _inside(Attic.ROOM)
		return
	if id == "att_house":
		await _solve_dolls()
		return
	if id in ["up_hatch", "gab_case"]:  # zbliżenie, a po nim jeszcze jeden tekst
		while main._busy:
			if main.ui.modal:
				await tap("action")
			await wait(0.1)
		return
	if id == "villa_kitchen":
		while not Game.flags.get(Villa.DOOR_OPEN, false) or main._busy:
			if main.ui.modal:
				await tap("action")
			await wait(0.1)
		await check(true, "deski z drzwi do kuchni zerwane")
		return
	if s.has("puzzle") and not Game.flags.get(id, false):
		if s["puzzle"] == "tags":
			await _solve_tags()
		else:
			await _solve_furnaces()
		if s.has("door"):  # teraz jest już dokąd iść
			await visit(id)
		return
	if s.has("machine") and Game.has("clockwork"):
		await _tower_medal()
		return
	var locked: bool = s.has("needs") and not Game.has(s["needs"]) and not Game.flags.get("open_" + id, false)
	await skip_text()
	while s.has("wash") and main._busy:  # przy myciu obraz ciemnieje, a potem jest jeszcze jeden tekst
		if main.ui.modal:
			await tap("action")
		await wait(0.1)
	while s.has("camera") and s.has("item") and main._busy:  # zbliżenie przygasza obraz, zanim zapyta, czy wziąć
		if main.ui.modal:
			await tap("action")
		await wait(0.15)
	if s.has("boat"):
		while main._fade > 0.05:
			await wait(0.1)
		while main._fade < 0.95:
			await wait(0.1)
		await wait(1.0)
		await shot(id + "_przeprawa")
		while main.world.player.state != Player.State.FREE or main._busy:
			await wait(0.1)
	if id == "hand":
		await wait(1.0)
		await shot("dzwon")
		while main._busy:
			await tap("action")
			await wait(0.3)
	if s.has("item") and not taken:
		var refused: bool = s["item"] not in KEY_THINGS and (full or not Game.fits(s["item"]))  # nabojów czasem nie ma za co wymienić
		await check(refused or Game.flags.get(id, false), "zabrano: " + id)
	if s.has("doc") and not taken:
		await check((id if s["doc"] is bool else s["doc"]) in Game.docs, "przeczytano: " + id)
	if s.has("door"):
		if locked:
			await _settle()
			await check(World.room_name(main.world.player.position) == s.get("room", ""), "zamknięte bez klucza: " + id)
		elif s["door"] == "schronienie":
			await _refuge(s["door"])
		else:
			await _inside(s["door"])


## Zwiedza pokój i wraca tam, skąd przyszedł. Pod kościołem demo się kończy.
## Wyłamanymi drzwiami ratusza przechodzi się bez pytania i bez ekranu ładowania.
func _cross() -> void:
	var from := World.room_name(main.world.player.position)
	var sill := Gateway.sill(from == "ratusz")
	var back := Vector2(1.6 if from == "ratusz" else -1.6, 0.0)
	var end := _t + 60.0
	while World.room_name(main.world.player.position) == from and _t < end:
		await travel(sill + back)
		await go([sill], false, func() -> bool: return _threat() or World.room_name(main.world.player.position) != from)
		if _threat():
			await fight()
	if _t >= end:
		await fail("nie przeszedł przez próg ratusza")
	await _settle()
	_build_nav(World.room_name(main.world.player.position))


func _inside(room: String) -> void:
	while World.room_name(main.world.player.position) != room:
		await wait(0.05)
	if room == "kosciol":
		while main.world.camera_name != "kosciol_wierni":
			await wait(0.1)
		await wait(1.5)
		await shot("wierni")
		await wait(2.6)
		await shot("wierni_wstaja")
	while room == "willa" and (main._busy or main._fade < 0.99):  # za łukiem przechodzi Niemy
		if main.ui.modal:
			await tap("action")
		await wait(0.1)
	await _settle()
	if room in Villa.HOUSE:
		main.world.unseen = true
		for z: Enemy in main.world.enemies.duplicate():
			if World.room_name(z.position) == room and not z is Haunt:
				main.world.enemies.erase(z)
				z.queue_free()
	_build_nav(room)
	await shot("wnetrze_" + room)
	var things: Array = INSIDE_DAY[room] if Game.day() and INSIDE_DAY.has(room) else INSIDE[room]
	if toured.has(room) and toured.has("willa_gabinet"):  # druga droga na górę prowadzi już prosto na strych
		things = {"willa_sluzba": ["maids_gallery"], "willa_galeria": ["villa_up"], "willa_pietro": ["up_hatch", "up_meat"]}.get(room, things)
	for id: String in things:
		if id in ["rope", "hay_hook"] and not Game.flags.get("priest_notes", false):  # na razie nie wie, że się przydadzą
			continue
		if quick and not (spot(id).has("item") or spot(id).has("doc") or spot(id).has("door") or id in ["clock", "slab", "medal", "furnaces", "mechanism", "casket", "izb_board"]):
			continue
		if room in toured and id not in ["up_hatch", "up_meat"] and not (spot(id).has("door") or spot(id).has("machine") or spot(id).has("item") and not Game.flags.get(id, false)):
			continue
		await visit(id)
	toured[room] = true
	if room == "kosciol":
		await _bottom()
		return
	if main.world == null:  # szczelina w mięsie skończyła demo
		return
	if room == "dom" and Game.day():
		await _hearth()
		return
	var back: String = BACK.get(room, "")
	for s: Dictionary in main.world.spots:
		if s.get("room", "") == room and s.has("exit"):
			back = s["id"]
	if room == "ratusz" and Gateway.open():
		await _cross()
		return
	await travel(spot(back)["at"])
	await shot(back)
	await use(spot(back)["at"])
	while World.room_name(main.world.player.position) == room:
		if main.ui.modal:
			await tap("action")
		await wait(0.05)
	while room == "pietro" and Game.day() and main._busy:  # na dole czeka dziura w kominku
		if main.ui.modal:
			await shot("odkrycie_dziury")
		await tap("action")
		await wait(0.3)
	await _settle()
	_build_nav(World.room_name(main.world.player.position))
	await shot(back + "_po")


## Dziura w kominku: bot pyta sam siebie, czy skoczyć, i skacze.
func _hearth() -> void:
	await check(Game.flags.get("cold", false) and main.world.hearth == World.HOLE, "w kominku jest dziura")
	await check(main.world.camera_name.begins_with("dom_"), "gracz znów steruje w domu przy placu")
	var at: Vector2 = spot("house_fire")["at"]
	await travel(at)
	await shot("dziura_w_kominku")
	await use(at)
	while not main.ui.find_children("*", "Label", true, false).any(func(l: Label) -> bool: return l.text == "Skoczyć do dziury?"):
		await tap("action")
		await wait(0.1)
	await wait(1.0)
	await tap("left")
	await shot("pytanie")
	await tap("action")
	await _cave()


## Jaskinia: do butelki idzie, a z powrotem ucieka i nie ogląda się za siebie.
func _cave() -> void:
	while not (Game.flags.get("hole", false) and not main._busy and main.world.player.state == Player.State.FREE):
		if main.ui.modal:
			await tap("action")
		await wait(0.1)
	_build_nav(Hole.CAVE)
	await shot("jaskinia")
	var at: Vector2 = spot("cave_bottle")["at"]
	await travel(at + Vector2(-0.6, 0.0))
	await shot("pusta_butelka")
	await use(at)
	while not (Game.flags.get("chase", false) and not main._busy):
		await wait(0.1)
	await shot("ucieczka")
	var cells := nav.get_id_path(_nearest(here()), _nearest(World.in_room(Hole.CAVE, Vector2(-8.3, 7.5))))
	var points: Array = []
	for i in range(6, cells.size(), 6):
		points.append(Vector2(cells[i]) * CELL)
	await go(points, true, func() -> bool: return main._busy)
	await check(Game.flags.get("woke", false), "bot dobiegł tam, gdzie była dziura")
	await _watch_scene(func() -> bool: return not Game.day() and main.world != null and main.world.player != null and not main._busy and main._fade > 0.99)
	await _first_night()


## Ogląda scenkę ujęcie po ujęciu, aż spełni się warunek.
func _watch_scene(over: Callable) -> void:
	var last := ""
	while not over.call():
		if main.world and main.world.camera_name != last and main._fade > 0.9:
			last = main.world.camera_name
			await shot("scena_" + last)
		await wait(0.1)


## Wychodzi z domu nr 5, ogląda scenkę z psem i walczy z pierwszym zombie.
func _first_night() -> void:
	_build_nav("dom")
	await shot("noc_w_domu")
	await check(main.world.enemies.is_empty(), "do pierwszego spotkania w nocy nikogo nie ma")
	await travel(spot("house_door")["at"])
	await use(spot("house_door")["at"])
	await _watch_scene(func() -> bool: return Game.flags.get("met_zombie", false) and not main._busy)
	_build_nav()
	await shot("pierwsza_walka")
	await check(main.world.enemies.size() > 20, "w mieście jest już %d przeciwników" % main.world.enemies.size())
	while not Game.flags.get("alone", false) or main._busy:
		if main.ui.modal:
			await tap("action")
		elif main.world.in_danger(7.0) and not main._busy:
			await fight()
		await wait(0.1)
	await visit("pipe")
	print("po pierwszej walce: HP %d, naboje %d" % [Game.hp, ammo_left("revolver")])
	await shot("miasto_do_zwiedzania")


## Zaczyna tam, gdzie kończy się drugi etap: w domu nr 5, z tym, co gracz ma ze sobą po przebudzeniu.
## Wycieczki i próby menu zaczynają w porcie, już po pierwszej walce i z pustymi rękami.
func _nightfall() -> void:
	var whole := tour.is_empty() and not menus and not reach and from_stage == ""
	main.console.run("etap " + from_stage if from_stage != "" else "etap noc" if whole else "etap port")
	await wait(0.2)
	while main.world == null or Game.day() or main._busy or main._fade < 1.0:
		await wait(0.1)
	if whole:
		await _first_night()
	else:
		_build_nav()


## Zegar: najpierw zła godzina, potem trzecia siedem.
func _solve_clock() -> void:
	while not main.ui.puzzle:
		await tap("action")
		await wait(0.1)
	await shot("zegar")
	await tap("action")
	await wait(2.6)
	await shot("zegar_zle")
	await tap("action")
	await tap("action")
	await wait(0.4)
	await check(not Game.flags.get("clock_open", false), "zła godzina nie otwiera zegara")
	for i in 5:
		await tap("forward")
	for i in 7:
		await tap("right")
	await wait(0.3)
	await shot("zegar_307")
	await tap("action")
	await wait(9.6)
	await shot("zegar_otwarty")
	while not Game.flags.get("town_hall_key", false):
		await tap("action")
		await wait(0.1)
	await check(Game.has("town_hall_key"), "klucz do ratusza")
	await wait(1.6)
	await shot("okno")
	await _settle()


## Czeka, aż zagadka będzie na ekranie. Po drodze przeklikuje opisy.
func _puzzle() -> void:
	while not main.ui.puzzle:
		if main.ui.modal:
			await tap("action")
		await wait(0.15)
	await wait(0.2)


## Tablica w ratuszu: zdejmuje pięć znaczków i przesuwa ją w bok.
func _solve_tags() -> void:
	await _puzzle()
	await shot("tablica")
	var at := 0
	for n: int in Story.LOST:
		var i := Story.TAGS.find(n)
		if i >= 7 and at < 7:
			await tap("back")
			at += 7
		while at != i:
			await tap("right")
			at = at / 7 * 7 + (at + 1) % 7
		await tap("action")
	await shot("tablica_bez_pieciu")
	await tap("back")
	await tap("action")
	while not Game.flags.get("tag_board", false):
		await tap("action")
		await wait(0.1)
	await wait(1.4)
	await shot("przejscie")
	while main._busy:
		if main.ui.modal:
			await tap("action")
		await wait(0.1)
	await _settle()
	await check(Game.flags.get("tag_board", false), "za tablicą są schody na wieżę")


## Kasetka księdza: trzy znaki w kolejności, w jakiej odeszli ci z grobów.
func _solve_casket() -> void:
	await _puzzle()
	await shot("kasetka")
	for i in 3:
		for k in Story.EMBLEMS.find(Story.DEPARTED[i]):
			await tap("back")
		if i < 2:
			await tap("right")
	await shot("kasetka_ustawiona")
	await tap("action")
	while not Game.flags.get("casket", false):
		await tap("action")
		await wait(0.1)
	await check(Game.has("church_key"), "klucz do kościoła")
	await _settle()


## Domek dla lalek: każda lalka z ławeczki trafia do swojego pokoju.
func _solve_dolls() -> void:
	await _puzzle()
	await shot("domek")
	for who: String in Attic.ANSWER:
		var k := Attic.WHO.find(who)
		var cell: int = Attic.ANSWER[who]
		for to: Array in [[2, k], [0 if cell < Attic.UP else 1, cell % Attic.UP]]:
			for i in 40:
				var now: Array = _dolls_cursor()
				if now == to:
					break
				await tap(("forward" if now[0] > to[0] else "back") if now[0] != to[0] else "left" if now[1] > to[1] else "right")
			await tap("action")
	while main._busy:
		if main.ui.modal:
			await tap("action")
		await wait(0.1)
	await check(Game.flags.get("dolls_done", false), "lalki są u siebie, mięso puściło")
	await _settle()


## Dzwonki: jedna pomyłka, potem kolejność z zeszytu gospodyni, a na koniec walka z Niemym.
func _solve_bells() -> void:
	await _bells_ready()
	await shot("dzwonki")
	await check(not Game.has("bell_heart") and Game.flags.get("bell_heart_put", false), "serce dzwonka założone, Niemy zszedł na dół")
	await _pull_bell(3)
	while int(Game.flags.get("bells_missed", 0)) < 1 or main.ui.puzzle:
		await wait(0.05)
	await _bells_ready()
	for i: int in Cellar.NIGHT:
		await _pull_bell(i)
	while not Game.flags.get("bells_done", false) or main._busy or main._fade < 0.9:
		await wait(0.1)
	await check(true, "dzwonki odezwały się we właściwej kolejności")
	var him: Haunt = main.villa._haunt
	main.world.unseen = false
	_build_nav(Cellar.SERVANTS)
	for i in 8:
		await shot("walka")
		await fight()
		if him == null or him.dead():
			break
		await wait(1.0)
	if not him.dead():  # skończyły się naboje
		print("Niemy jeszcze żyje, zostało mu %.1f" % him._life)
		while not him.dead():
			him._suffer(2.0, Vector3.FORWARD, 0.2, 0.5)
			await wait(0.4)
	await wait(1.5)
	await check(Game.flags.get("dead_niemy_willa", false), "Niemy z willi nie żyje")
	await _settle()


func _bells_ready() -> void:
	while _bells_marker() < 0 or not main.ui.puzzle or main._fade < 0.9:
		if main.ui.modal and not main.ui.puzzle:
			await tap("action")
		await wait(0.1)


func _bells_marker() -> int:
	for c: Control in main.ui.find_children("*", "Control", true, false):
		if c.has_meta("bells_marker") and c.is_visible_in_tree():
			return c.get_meta("bells_marker")
	return -1


func _pull_bell(i: int) -> void:
	for n in 12:
		var on := _bells_marker()
		if on == i:
			break
		await tap("right" if on % 4 != i % 4 else "back")
		await wait(0.1)
	await tap("action")
	await wait(0.4)


## Rząd i miejsce, na którym stoi teraz ramka w domku dla lalek.
func _dolls_cursor() -> Array:
	for c in main.ui.find_children("*", "Control", true, false):
		if c.has_meta("dolls_marker"):
			return c.get_meta("dolls_marker")
	return []


## Piece: mięso trafia do czwartego, ósmego i jedenastego, a potem dźwignia.
func _solve_furnaces() -> void:
	await _puzzle()
	await shot("piece")
	var at := 0
	for n: int in Story.HEADS:
		if n > 6 and at < 6:
			await tap("back")
			at += 6
		while at != n - 1:
			await tap("right")
			at = at / 6 * 6 + (at + 1) % 6
		await tap("action")
	await shot("piece_z_miesem")
	await tap("forward")
	await tap("forward")
	await tap("action")
	await wait(0.9)
	await shot("piece_ogien")
	while not Game.flags.get("furnaces", false):
		await tap("action")
		await wait(0.1)
	await wait(1.2)
	await shot("krata")
	await _settle()


## Zegar na wieży rusza i oddaje medalion burmistrza.
func _tower_medal() -> void:
	var last := ""
	while not Game.flags.get("clock_runs", false) or main._busy:
		var now: String = main.world.camera_name
		if now != last:
			last = now
			await wait(0.6)
			await shot("zegar_na_wiezy_" + now)
		if main.ui.modal:
			await tap("action")
		await wait(0.1)
	await _settle()
	await visit("medal_ratusz")
	await check(Game.has("medal") and Game.flags.get("medal_1", false), "medalion burmistrza")


## Zejście pod kościół, medalion i ekran końcowy.
func _bottom() -> void:
	await _descend()
	await shot("podziemia")
	for id: String in INSIDE["podziemia"]:
		if id != "medal":
			await visit(id)
	await travel(spot("crypt_ladder")["at"])  # drabiną da się wrócić do kościoła
	await use(spot("crypt_ladder")["at"])
	while World.room_name(main.world.player.position) != "kosciol":
		await wait(0.05)
	await _settle()
	_build_nav("kosciol")
	await shot("powrot_do_kosciola")
	await _descend()
	var medal: Vector2 = spot("medal")["at"]
	while not Game.flags.get("medal", false):
		if not main._busy and main.world.in_danger(8.0):
			if _best_gun() != "" or _club_name() != "knife":
				await fight()
			else:
				await _retreat(48)
			await wait(0.1)
			continue
		if not main._busy and here().distance_to(medal) > 1.1:
			await travel(medal)
			await turn_to(medal)
			await shot("medalion")
		await tap("action")
		await wait(0.2)
	await check(Game.has("medal"), "medalion księdza")
	release()
	while main._busy:
		await tap("action")
		await wait(0.1)
	await _settle()
	await shot("medalion_po")
	await travel(spot("crypt_ladder")["at"])
	await use(spot("crypt_ladder")["at"])
	while World.room_name(main.world.player.position) != "kosciol":
		await wait(0.05)
	await _settle()
	_build_nav("kosciol")
	await _pass("church_door")


## Droga do willi: zawór, zejście do jaskini i doktor. Zwraca false, gdy na razie jest tylko opis do przeczytania.
func _on_the_road(id: String) -> bool:
	if id == "valve" and Game.has("crank"):
		await _insist(id, func() -> bool: return Game.flags.get("pool_dry", false))
		return true
	if id == "pool" and Game.flags.get("pool_dry", false) and (Game.has("rope_hook") or Game.flags.get("pool_rope", false)):
		await _insist(id, func() -> bool: return World.room_name(main.world.player.position) == Road.CAVE)
		await _inside(Road.CAVE)
		return true
	if id == "doctor":
		await _insist(id, func() -> bool: return Game.flags.get("met_doctor", false))
		var doctor: Enemy = main.world.enemies.filter(func(e: Enemy) -> bool: return e is Doctor)[0]
		while not doctor.dead():
			await fight()
			await wait(0.1)
		await check(true, "doktor pokonany, HP %d, naboje %d + %d" % [Game.hp, ammo_left("revolver"), ammo_left("shotgun")])
		await wait(2.0)
		await shot("doktor_po")
		return true
	return false


## Próbuje tak długo, aż się uda: gdy ktoś jest za blisko, najpierw się z nim rozprawia.
func _insist(id: String, over: Callable) -> void:
	var last := ""
	while not over.call() or main._busy:
		if main.world.camera_name != last and main._fade > 0.9:
			last = main.world.camera_name
			await shot("scena_" + last)
		if main.ui.modal:
			await tap("action")
		elif not main._busy and main.world.in_danger(8.0):
			await fight()
		elif not main._busy:
			await travel(spot(id)["at"])
			await use(spot(id)["at"])
		await wait(0.1)
	await _settle()


## Ostatnie sceny i ekran końcowy.
func _the_end() -> void:
	release()
	var last := ""
	while main._leave != "end":
		var now: String = main.world.camera_name
		if now != last:
			last = now
			await wait(0.8)
			await shot("final_" + now)
		await tap("action")
		await wait(0.1)
	while main.world != null:
		await wait(0.1)
	await wait(1.6)
	await shot("koniec_dema")


## Podchodzi do płyty za ołtarzem i schodzi pod kościół.
func _descend() -> void:
	while World.room_name(main.world.player.position) != "podziemia":
		if not main._busy and main.world.in_danger(4.0):
			if _best_gun() != "" or _club_name() != "knife":
				await fight()
			else:
				await _retreat(48)
			await wait(0.1)
			continue
		if not main._busy and here().distance_to(spot("slab")["at"]) > 1.1:
			await travel(spot("slab")["at"])
			await turn_to(spot("slab")["at"])
		await tap("action")
		await wait(0.2)
	await _settle()
	_build_nav("podziemia")


## Czeka, aż gracz znów może chodzić, i zagląda po drodze za drzwi.
func _settle() -> void:
	while main._busy or main._fade < 0.99:
		await wait(0.05)
	await wait(0.2)


## Bezpieczny pokój: każde miejsce, skrzynia w obie strony, zapis, wyjście i wczytanie tego zapisu.
func _refuge(room: String) -> void:
	await wait(0.5)
	await _settle()
	_build_nav(room)
	await shot("pokoj")
	await check(not World.room_at(main.world.player.position).is_empty(), "wejście do pokoju")
	for id: String in [] if not tour.is_empty() else ["suitcases"] if quick else ["suitcases", "books", "stove", "armchair", "radio", "shelf", "bed"]:
		await visit(id)
	if quick and Game.poison > 0.0:  # pierwszy pająk siedzi tuż przed tym pokojem, więc zatruty bot sięga po fiolkę
		await visit("shelf")
		_heal()
	# skrzynia: przekłada pierwszą rzecz tam i z powrotem
	if Game.fits("bandage"):
		Game.give("bandage", 1)
	var before_box := Game.box.duplicate()
	await _open_trunk()
	var first: String = Game.items[0]
	var amount: int = Game.counts[first]
	await tap("action")
	await check(Game.box.get(first, 0) == amount and not Game.has(first), "schowano do skrzyni: " + first)
	for i in 2 + Game.box.keys().find(first) % 3:  # trzecia kolumna kieszeni jest zaślepiona
		await tap("right")
	for i in Game.box.keys().find(first) / 3:
		await tap("back")
	await wait(0.2)
	await shot("skrzynia_otwarta")
	await tap("action")
	await check(Game.box == before_box and Game.counts[first] == amount, "zabrano ze skrzyni: " + first)
	while not Game.box.size() > before_box.size():  # z powrotem do kieszeni i pierwsza lepsza rzecz do skrzyni
		await tap("left")
		if main.ui.find_children("*", "Label", true, false).any(func(l: Label) -> bool: return l.text == Game.keys("{act}: schowaj")):
			await tap("action")
	await tap("cancel")
	await _settle()
	var stored := Game.box.duplicate()
	await check(stored.size() == before_box.size() + 1, "jedna rzecz zostaje w skrzyni: %s" % stored)
	# bez pióra zeszyt nie zapisuje, a oba pióra leżą na stoliku obok
	var had: int = Game.counts.get("pen", 0)
	Game.counts.erase("pen")
	await travel(spot("desk")["at"])
	await use(spot("desk")["at"])
	await wait(0.3)
	while main._busy:
		await tap("action")
		await wait(0.1)
	await _settle()
	await check(Game.read_save(1).is_empty(), "bez pióra nie ma zapisu")
	await visit("refuge_pens")
	await check(Game.counts.get("pen", 0) == 2 and "pen" not in Game.items, "dwa pióra ze stolika, bez zajmowania miejsca")
	await travel(spot("desk")["at"])
	await shot("zeszyt")
	await use(spot("desk")["at"])
	await wait(1.2)
	await shot("zeszyt_pytanie")
	await tap("action")
	await wait(0.4)
	await shot("zapis")
	await tap("action")
	while main.world.camera_name != "schron_zeszyt" or main._fade < 0.99:
		await wait(0.05)
	await wait(1.0)
	await shot("pisanie")
	await _settle()
	await check(Game.counts["pen"] == 1, "zapis zużywa jedno pióro")
	var d := Game.read_save(1)
	await check(not d.is_empty() and d["state"]["box"] == stored and d["state"]["hp"] == Game.hp, "zapis na dysku")
	var before := [Game.hp, Game.weapon, Game.loaded.duplicate(), Game.items.duplicate(), Game.counts.duplicate(), Game.docs.duplicate(), Game.flags.duplicate()]
	Game.reset()
	await check(Game.load_game(1) and [Game.hp, Game.weapon, Game.loaded, Game.items, Game.counts, Game.docs, Game.flags] == before and Game.box == stored, "wczytanie oddaje ten sam stan")
	for item: String in stored:
		if not before_box.has(item):
			Game.retrieve(item)
	if had:
		Game.give("pen", had)
	# wyjście
	await travel(spot("room_door")["at"])
	await use(spot("room_door")["at"])
	await wait(1.3)
	await shot("drzwi")
	await wait(0.8)
	await _settle()
	_build_nav()
	await shot("po_wyjsciu")
	await check(World.room_at(main.world.player.position).is_empty() and main.world.closest_enemy(main.world.player.position, 6.0) == null, "wyjście na schody")


## Scenka przybycia: ogląda każde ujęcie, a potem zamyka okno tekstu.
func _arrive() -> void:
	for i in 3:
		await wait(1.4)
		await shot("przybycie_%d" % i)
		var now: String = main.world.camera_name
		while main.world.camera_name == now and main._busy:
			await tap("action")
			await wait(0.1)
	while main._busy:
		await tap("action")
		await wait(0.1)
	await shot("start")


func _script() -> void:
	_build_nav()
	await wait(2.0)
	await shot("tytul")
	if menus:
		await _menus()
		return
	await tap("action")
	await wait(2.6)
	await shot("wstep")
	while main.world == null:
		await tap("action")
		await wait(0.1)
	await _arrive()
	if night:
		await _nightfall()
	else:
		await check(Game.items.is_empty() and main.world.enemies.is_empty(), "puste ręce i puste miasto")
	if reach:
		_reach()
		return
	if not tour.is_empty():
		for z: Enemy in main.world.enemies.duplicate():
			if not z.id.begins_with("kosciol_"):  # bez wiernych nie byłoby scenki w kościele
				main.world.enemies.erase(z)
				z.queue_free()
		for item in gifts:
			Game.give(item.get_slice(":", 0), maxi(1, item.get_slice(":", 1).to_int()))
		for id in tour:
			await visit(id)
		print("OK, wycieczka")
		get_tree().quit(0)
		return
	if not night:
		for id in ROUTE_DAY:
			await visit(id)
		# naboje mogły się skończyć w pierwszej walce
		await check(["knife", "revolver", "crowbar", "bottle", "bandage"].all(Game.has) and Game.items.size() == 5 + int(Game.has("ammo")), "zebrane rzeczy: %s" % [Game.items])
		await check(Game.places_found() == 17, "wszystkie 17 miejsc")
		print("kamery użyte: %d z %d" % [seen_cameras.size(), World.data()["cameras"].size()])
		print("OK, cały wstęp zajął %.0f s" % Game.played)
		get_tree().quit(0)
		return
	for id: String in ["villa"] if from_stage == "willa" else VILLA if from_stage != "" else (QUICK if quick else ROUTE) + VILLA:
		await visit(id)
		if id == "cart":
			await tap("map")
			await wait(0.5)
			await shot("mapa_z_celem")
			await tap("right")
			await wait(0.1)
			await shot("mapa")
			await tap("cancel")
			await wait(0.3)
			await tap("inventory")
			await wait(0.3)
			await tap("forward")
			await shot("ekwipunek")
			await tap("action")
			await wait(0.3)
			await shot("dokumenty")
			await tap("cancel")
			await wait(0.3)
			await tap("cancel")
			await _settle()
	if not quick and from_stage == "":
		await check(Game.places_found() == 17 and Game.flags.get("all_found", false), "wszystkie 17 miejsc")
		await check(Game.docs.size() == Story.DOCS.size() - 1, "wszystkie dokumenty")  # notatki brata leżą na biurku tylko przed zmrokiem
	print("kamery użyte: %d z %d" % [seen_cameras.size(), World.data()["cameras"].size()])
	print("OK, przejście zajęło %.0f s, HP %d, zużyte naboje %d, ciosy w leżących %d, zamachy %d, zostało %d + %d, bandaże %d, pokonane zombie %d" % [Game.played, Game.hp, shots_fired, stabs, swings, ammo_left("revolver"), ammo_left("shotgun"), Game.counts.get("bandage", 0), Game.kills()])
	get_tree().quit(0)


## Do każdego miejsca trzeba móc podejść z zapasem, bo gracz nie staje co do centymetra.
func _reach() -> void:
	var bad := 0
	for room: String in [""] + Story.ROOMS.keys():
		_build_nav(room)
		for s: Dictionary in main.world.spots:
			if s.get("room", "") != room:
				continue
			var n := 0
			for x in range(nav.region.position.x, nav.region.end.x):
				for y in range(nav.region.position.y, nav.region.end.y):
					var d: float = (Vector2(x, y) * CELL).distance_to(s["at"])
					if d < s.get("r", 1.2) - 0.1 and not nav.is_point_solid(Vector2i(x, y)):
						n += 1
			if n < 3:
				bad += 1
				print("trudno dostępne: %s %s, pól %d, najbliżej %.2f, promień %.2f" % [room, s["id"], n, (Vector2(_nearest(s["at"])) * CELL).distance_to(s["at"]), s.get("r", 1.2)])
	print("OK, dostęp" if bad == 0 else "do poprawy: %d" % bad)
	get_tree().quit(mini(bad, 1))


func check(ok: bool, what: String) -> void:
	print("ok  " if ok else "ŹLE ", what)
	if not ok:
		await fail(what)


## Znaki na mapie: drzwi zamknięte, potem otwarte, i zagadki, w tym jedna już rozwiązana.
func _marks() -> void:
	for id: String in Story.marks:
		if id in ["ladder", "cross", "boat_back", "barn11", "priest"]:  # tych bohater nie zaznacza
			continue
		Game.flags["mark_" + id] = "puzzle" if Story.PUZZLES.has(id) else ("open" if id in ["hut", "house5", "shop", "mayor", "stairs"] else "locked")
	Game.flags["shop_crate"] = true
	for n in Story.PLACES:
		Game.flags["place_%d" % n] = n % 5 != 0
	await tap("map")
	await wait(1.2)
	await shot("mapa_rysowanie")
	await wait(6.0)
	await shot("mapa_znaki")
	await tap("cancel")
	await wait(0.3)
	for id: String in Story.marks:
		Game.flags.erase("mark_" + id)
	Game.flags.erase("shop_crate")
	for n in Story.PLACES:
		Game.flags.erase("place_%d" % n)


## Menu, dziennik, bandaż, śmierć z powrotem do punktu kontrolnego i wyjście do tytułu.
func _menus() -> void:
	await tap("back")
	await tap("action")
	await wait(0.3)
	await tap("action")
	await check(Game.modern_controls, "przełączenie sterowania w opcjach")
	await shot("opcje")
	await tap("cancel")
	await tap("back")
	await tap("action")
	await wait(0.3)
	await shot("sterowanie")
	await tap("cancel")
	await tap("forward")
	await tap("forward")
	await tap("action")
	await wait(1.0)
	while main.world == null:
		await tap("action")
		await wait(0.1)
	await _arrive()
	await _nightfall()
	var pl: Player = main.world.player
	var before := pl.position
	press("left", true)
	await wait(1.0)
	press("left", false)
	var moved := pl.position - before
	await check(moved.dot(-main.world.camera.global_basis.x) > 0.15, "ruch względem kamery: %s" % moved)
	Game.modern_controls = false
	Game.docs.append("journal")
	Game.give("bandage")
	Game.hp = 25
	await wait(0.4)
	await shot("ranny")
	Game.give("revolver")
	Game.give("ammo", 8)
	Game.give("shotgun")
	Game.give("shells", 4)
	await tap("inventory")
	await wait(0.3)
	await tap("action")
	await shot("menu_przedmiotu")
	await tap("cancel")
	await tap("forward")
	await tap("action")
	await wait(0.3)
	await shot("teczka")
	await tap("action")
	await wait(0.3)
	await shot("dziennik_z_teczki")
	await tap("cancel")
	await tap("cancel")
	await wait(0.3)
	for id in ["noz", "bandaz", "rewolwer", "naboje", "dwururka", "naboje_do_strzelby"]:
		await tap("action")
		await tap("back")
		if id == "noz":
			await shot("menu_obejrzyj")
		await tap("action")
		await wait(1.4)
		await shot("ogladanie_" + id)
		await tap("cancel")
		await tap("right")
	await tap("cancel")
	await wait(0.3)
	await tap("inventory")
	await wait(0.3)
	await shot("ekwipunek_ranny")
	await tap("right")
	await tap("action")
	await tap("action")
	await check(Game.hp == 65 and not Game.has("bandage"), "bandaż leczy")
	await tap("action")
	await tap("action")
	await check(Game.weapon == "revolver" and Game.rounds() == 0, "użycie rewolweru bierze go do ręki")
	await tap("action")
	await tap("action")
	await check(Game.rounds() == 6 and Game.counts["ammo"] == 2, "użycie rewolweru ładuje bęben")
	await tap("action")
	await tap("action")
	await shot("pelny_beben")
	await tap("action")
	await tap("right")
	await tap("right")
	await tap("action")
	await tap("action")
	await check(Game.weapon == "shotgun", "użycie dwururki bierze ją do ręki")
	await tap("right")
	await tap("action")
	await tap("action")
	await check(Game.rounds("shotgun") == 2 and Game.counts["shells"] == 2, "naboje do strzelby trafiają do obu luf")
	await shot("dwururka_w_reku")
	await tap("cancel")
	await wait(0.3)
	await check(not main._busy, "powrót z ekwipunku")
	await tap("knife")
	await check(Game.weapon == "knife", "klawisz 1 to nóż")
	await tap("next_weapon")
	await check(Game.weapon == "revolver", "klawisz F bierze następną broń")
	await _marks()
	await tap("map")
	await wait(0.3)
	await shot("mapa")
	await tap("cancel")
	await wait(0.3)
	pl.position = Night.spot(Vector2(763, 533))  # przed altanką, w której żeruje zombie
	Game.save_checkpoint(pl.position, 0.0)
	Game.hp = 12
	while pl.state != Player.State.DEAD:
		await wait(0.1)
	await wait(1.9)
	await shot("smierc")
	while main.world != null:
		await wait(0.1)
	await wait(1.5)
	await shot("nie_zyjesz")
	while main.world == null:
		await tap("action")
		await wait(0.1)
	await wait(1.2)
	await check(Game.hp == 65 and main.world.player.position.distance_to(Game.checkpoint["at"]) < 1.0, "powrót do punktu kontrolnego")
	await wait(1.0)
	await tap("pause")
	await wait(0.4)
	await shot("pauza")
	await tap("forward")
	await tap("action")
	while main.world != null:
		await wait(0.1)
	await wait(2.0)
	await shot("znowu_tytul")
	await check(main.world == null and main.ui.get_child_count() > 3, "powrót do ekranu tytułowego")
	# wczytanie z ekranu tytułowego
	Game.reset()
	Game.give("bandage", 3)
	var room: Array = World.data()["rooms"]["schronienie"]["start"]
	await check(Game.save_game(2, "Dom przy kościele", Vector3(room[0], 0, room[1]), PI), "zapis próbny")
	Game.reset()
	await tap("action")
	while main.world == null:
		await tap("cancel")
		await wait(0.1)
	await wait(0.5)
	while main._busy:
		await tap("cancel")
		await tap("action")
		await wait(0.1)
	main._leave = "title"
	while main.world != null:
		await wait(0.1)
	await wait(2.0)
	await shot("tytul_z_zapisem")
	await tap("action")
	await wait(0.4)
	await shot("wczytywanie")
	await tap("action")
	while main.world == null or main._fade < 0.99:
		await wait(0.1)
	await wait(0.5)
	await shot("wczytana_gra")
	await check(Game.counts.get("bandage", 0) == 3 and not World.room_at(main.world.player.position).is_empty(), "gra wczytana w bezpiecznym pokoju")
	print("OK, menu")
	get_tree().quit(0)
