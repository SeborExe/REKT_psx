class_name Console
extends CanvasLayer
## Konsola developera pod klawiszem ~ (tym nad Tabem) albo F1. Zatrzymuje grę i przyjmuje polecenia po polsku lub po angielsku.

const FONT_SIZE := 18
const LINES := 400
const KINDS := {"zombie": "zombie", "z": "zombie", "wieprz": "pig", "swinia": "pig", "pig": "pig", "rzeznik": "butcher", "butcher": "butcher", "scierwo": "meat", "mieso": "meat", "latajacy": "meat", "meat": "meat", "pajak": "spider", "spider": "spider", "niemy": "mute", "mute": "mute", "doktor": "doctor", "doctor": "doctor"}
## Nazwy rzeczy po polsku, żeby nie trzeba było znać tych z kodu.
const THINGS := {"noz": "knife", "rura": "pipe", "siekiera": "axe", "mysliwska": "rifle", "rewolwer": "revolver", "strzelba": "shotgun", "dwururka": "shotgun", "naboje": "ammo", "srut": "shells", "kule": "slugs", "bandaz": "bandage", "lekarstwo": "medicine", "lek": "medicine", "antidotum": "antidote", "plecak": "backpack", "torba": "satchel", "butelka": "bottle", "whisky": "bottle", "alkohol": "bottle", "koktajl": "molotov", "molotow": "molotov", "pioro": "pen", "lom": "crowbar",
	"klucz_sklep": "shop_key", "klucz_stodola": "barn_key", "wskazowka": "clock_hand", "klucz_ratusz": "town_hall_key", "klucz_16": "foreman_key", "klucz_krata": "mayor_key", "nozyce": "cutters", "kolo": "gear", "os": "axle", "kolo_na_osi": "clockwork", "klucz_kosciol": "church_key", "lina": "rope", "hak": "hay_hook", "lina_z_hakiem": "rope_hook", "klucz_krzyzyk": "guest_key", "klucz_sluzba": "maid_key", "klucz_willa": "villa_key", "korba": "crank", "klucz_gabinet": "study_key", "drazek": "hatch_pole", "lalka": "father_doll", "kluczyk": "case_key", "klucz_piwnica": "cellar_key", "serce": "bell_heart", "medalion": "medal"}
const AMOUNTS := {"ammo": 24, "shells": 12, "slugs": 9, "bandage": 3, "medicine": 2, "antidote": 2, "bottle": 2, "molotov": 3, "pen": 3}
## Etapy: miejsce startu, co już załatwione i co jest w kieszeniach. Te z flagą "day" dzieją się przed zmrokiem, "noc" i "pies" to początek pierwszej nocy, a reszta jest po walce przy psie.
const BEFORE_HOLE := ["day", "crowbar", "hut_knife", "hut_bed", "sailor", "house5", "notes"]
const BEFORE_ITEMS := {"knife": 1, "revolver": 1, "ammo": 6, "crowbar": 1, "bottle": 2}
const WOKEN := ["woke", "crowbar", "hut_knife", "hut_bed", "sailor", "house5", "notes", "cold", "hole", "cave_bottle", "chase", "met_pig"]
const AT_NIGHT := ["woke", "met_zombie", "dead_pies", "alone"]
const AFTER_CLOCK := AT_NIGHT + ["letter", "notebook", "suitcases", "pipe", "open_shop", "shotgun", "hand", "mayor_letter", "backroom", "met_butcher", "dead_rzeznik", "shop_crate", "shop_meat", "open_barn13", "axe", "clock_hand_in", "clock_open", "town_hall_key", "window"]
const AFTER_BOARD := AFTER_CLOCK + ["open_town_hall", "mark_tag_board", "register", "payroll", "widow", "tag_board"]
const AFTER_TAGS := AFTER_BOARD + ["foreman_key", "tower_ammo"]
const AFTER_CUTTERS := AFTER_TAGS + ["wheel_note", "open_house16", "foreman_diary", "cutters", "axle"]
const AFTER_TOWER := AFTER_CUTTERS + ["open_chained", "hydra", "mark_furnaces", "furnaces", "gear", "clock_runs", "tower_window", "met_meat", "dead_tower_window_0", "medal_ratusz", "medal_1"]
## Droga do kościoła: zapiski księdza, lina z hakiem, balkon z pająkiem i kasetka.
const AFTER_NOTES := AFTER_TOWER + ["mark_church", "priest_notes"]
const AFTER_HOOK := AFTER_NOTES + ["barn_spider", "met_spider", "dead_stodola_0", "rope", "hay_hook"]
const AFTER_SPIDER := AFTER_HOOK + ["climbed", "balcony", "priest_spider", "met_spider", "dead_priest_spider_0", "seen_casket"]
const AFTER_CASKET := AFTER_SPIDER + ["open_priest_stairs", "casket_open", "casket"]
## Droga do willi: list gospodyni, karta pacjentki, korba z szopy, basen i doktor w jaskini pod nim.
const AFTER_CHURCH := AFTER_CASKET + ["open_church", "congregation", "slab_moved", "slab", "medal", "medal_2"]
const AFTER_MAID := AFTER_CHURCH + ["maid_letter", "maid_suitcase", "satchel", "maid_bar", "maid_apron", "maid_cabinet"]
const AFTER_SURGERY := AFTER_MAID + ["patient", "doc_case", "doc_drawer", "doc_night"]
const AFTER_POOL := AFTER_SURGERY + ["crank", "mark_pool", "pool_dry", "grate_open"]
const AFTER_CAVE := AFTER_POOL + ["cave_down", "pool_rope", "cave_crate", "cave_bag", "met_doctor", "dead_jaskinia_basen_0", "doctor_key"]
const IN_VILLA := AFTER_CAVE + ["dead_medal_ratusz_4", "open_villa", "met_haunt"]
const IN_ATTIC := IN_VILLA + ["villa_plan", "open_villa_maids", "sew_machine", "hatch_pole", "open_villa_study", "gab_desk", "gab_drawer", "gab_drawing", "open_up_hatch"]
const BEHIND_MEAT := IN_ATTIC + ["father_doll_put", "att_house", "dolls_done"]
const IN_CELLAR := BEHIND_MEAT + ["par_night", "barricade_fell", "open_villa_cellar"]
const LATER_ITEMS := {"revolver": 1, "ammo": 10, "crowbar": 1, "bandage": 2, "shotgun": 1, "shells": 4, "axe": 1, "backpack": 1}
const STAGES := {
	"start": {"room": "", "at": Story.START, "yaw": PI / 2.0, "flags": ["day"], "items": {}},
	"dom5": {"room": "dom", "flags": ["day", "crowbar", "hut_knife", "hut_bed", "sailor", "house5"], "items": {"knife": 1, "revolver": 1, "ammo": 6, "crowbar": 1, "bottle": 1}},
	"kominek": {"room": "pietro", "flags": BEFORE_HOLE, "items": BEFORE_ITEMS},
	"dziura": {"room": "dom", "at": Vector2(-0.9, -0.9), "yaw": 0.0, "flags": BEFORE_HOLE + ["cold"], "items": BEFORE_ITEMS},
	"jaskinia": {"room": "jaskinia", "flags": BEFORE_HOLE + ["cold", "hole"], "items": BEFORE_ITEMS},
	"butelka": {"room": "jaskinia", "at": Vector2(7.4, -4.6), "yaw": PI / 2.0, "flags": BEFORE_HOLE + ["cold", "hole"], "items": BEFORE_ITEMS},
	"ucieczka": {"room": "jaskinia", "at": Hole.ESCAPE, "yaw": -PI / 2.0, "flags": BEFORE_HOLE + ["cold", "hole", "cave_bottle", "chase", "met_pig"], "items": BEFORE_ITEMS},
	"noc": {"room": "dom", "at": Vector2(0.15, -1.5), "yaw": 0.0, "flags": WOKEN, "items": BEFORE_ITEMS},
	"pies": {"room": "", "at": Vector2(637, 693.5), "yaw": PI, "flags": WOKEN, "items": BEFORE_ITEMS},
	"port": {"room": "", "at": Story.START, "yaw": PI / 2.0, "flags": AT_NIGHT, "items": {}},
	"dom": {"room": "", "at": Vector2(636, 688), "yaw": 0.0, "flags": AT_NIGHT, "items": {"revolver": 1, "ammo": 10, "crowbar": 1}},
	"sklep": {"room": "sklep", "flags": AT_NIGHT + ["letter", "suitcases", "pipe", "open_shop"], "items": {"revolver": 1, "ammo": 10, "pipe": 1, "crowbar": 1, "bandage": 1}},
	"burmistrz": {"room": "burmistrz", "flags": AT_NIGHT + ["letter", "notebook", "suitcases", "pipe", "open_shop", "shotgun", "hand", "shop_crate", "shop_meat", "open_barn13", "axe"], "items": {"revolver": 1, "ammo": 10, "pipe": 1, "crowbar": 1, "bandage": 2, "shotgun": 1, "shells": 4, "axe": 1, "clock_hand": 1}},
	"ratusz": {"room": "", "at": Vector2(703, 643), "yaw": PI / 2.0, "flags": AFTER_CLOCK, "items": LATER_ITEMS, "gives": {"town_hall_key": 1}},
	"tablica": {"room": "ratusz", "at": Vector2(-1.2, 2.7), "yaw": PI, "flags": AFTER_CLOCK + ["open_town_hall", "register", "payroll", "widow"], "items": LATER_ITEMS},
	"wieza": {"room": "wieza", "flags": AFTER_BOARD, "items": LATER_ITEMS},
	"sztygar": {"room": "sztygar", "flags": AFTER_TAGS + ["wheel_note", "open_house16"], "items": LATER_ITEMS},
	"kopalnia": {"room": "kopalnia14", "flags": AFTER_CUTTERS + ["open_chained"], "items": LATER_ITEMS, "gives": {"axle": 1}},
	"piece": {"room": "kopalnia14", "at": Vector2(5.95, 1.7), "yaw": PI, "flags": AFTER_CUTTERS + ["open_chained", "hydra"], "items": LATER_ITEMS, "gives": {"axle": 1}},
	"wylom": {"room": "ratusz", "at": Vector2(-1.2, 2.7), "yaw": PI, "flags": AFTER_TOWER, "items": LATER_ITEMS},
	"mechanizm": {"room": "wieza", "flags": AFTER_CUTTERS + ["open_chained", "hydra", "mark_furnaces", "furnaces", "gear"], "items": LATER_ITEMS, "gives": {"clockwork": 1}},
	"pietro9": {"room": "pietro9", "flags": AFTER_TAGS + ["mayor_key", "open_mayor_gate"], "items": LATER_ITEMS},
	"ksiadz": {"room": "", "at": Vector2(745, 372), "yaw": PI, "flags": AFTER_TOWER + ["mark_church"], "items": LATER_ITEMS, "gives": {"medal": 1}},
	"lina": {"room": "stodola", "flags": AFTER_NOTES, "items": LATER_ITEMS, "gives": {"medal": 1}},
	"hak": {"room": "stodola11", "flags": AFTER_NOTES + ["barn_spider", "met_spider", "dead_stodola_0", "rope"], "items": LATER_ITEMS, "gives": {"medal": 1, "rope": 1}},
	"balkon": {"room": "", "at": Vector2(732, 378), "yaw": PI, "flags": AFTER_HOOK, "items": LATER_ITEMS, "gives": {"medal": 1, "rope_hook": 1}},
	"groby": {"room": "", "at": Vector2(821, 622), "yaw": PI / 2.0, "flags": AFTER_SPIDER + ["open_priest_stairs"], "items": LATER_ITEMS, "gives": {"medal": 1, "rope_hook": 1}},
	"kasetka": {"room": "ksiadz_gora", "at": Vector2(2.75, -1.35), "yaw": PI / 2.0, "flags": AFTER_SPIDER, "items": LATER_ITEMS, "gives": {"medal": 1, "rope_hook": 1}},
	"kosciol": {"room": "", "at": Vector2(800, 524), "yaw": PI / 2.0, "flags": AFTER_CASKET, "items": LATER_ITEMS, "gives": {"church_key": 1, "medal": 1, "rope_hook": 1}},
	"podziemia": {"room": "podziemia", "flags": AFTER_CASKET + ["open_church", "congregation", "slab_moved", "slab"], "items": LATER_ITEMS, "gives": {"medal": 1, "rope_hook": 1}},
	"gospodyni": {"room": "", "at": Vector2(640, 597.5), "yaw": 0.0, "flags": AFTER_CHURCH, "items": LATER_ITEMS, "gives": {"medal": 2, "rope_hook": 1}},
	"doktor": {"room": "", "at": Vector2(587, 836), "yaw": PI, "flags": AFTER_MAID, "items": LATER_ITEMS, "gives": {"medal": 2, "rope_hook": 1, "maid_key": 1}},
	"szopa": {"room": "", "at": Vector2(634, 366), "yaw": PI / 2.0, "flags": AFTER_SURGERY, "items": LATER_ITEMS, "gives": {"medal": 2, "rope_hook": 1, "maid_key": 1}},
	"korba": {"room": "", "at": Vector2(530, 921), "yaw": PI / 2.0, "flags": AFTER_SURGERY + ["crank"], "items": LATER_ITEMS, "gives": {"medal": 2, "rope_hook": 1, "maid_key": 1, "crank": 1}},
	"basen": {"room": "", "at": Vector2(530, 921), "yaw": PI / 2.0, "flags": AFTER_SURGERY + ["crank", "mark_pool", "pool_dry"], "items": LATER_ITEMS, "gives": {"medal": 2, "rope_hook": 1, "maid_key": 1}},
	"studnia": {"room": "jaskinia_basen", "flags": AFTER_POOL + ["pool_rope"], "items": LATER_ITEMS, "gives": {"medal": 2, "maid_key": 1}},
	"willa": {"room": "", "at": Vector2(1107, 360), "yaw": 0.0, "flags": AFTER_CAVE + ["dead_medal_ratusz_4"], "items": LATER_ITEMS, "gives": {"medal": 2, "maid_key": 1, "villa_key": 1}},
	"parter": {"room": "willa", "flags": IN_VILLA, "items": LATER_ITEMS, "gives": {"medal": 2, "maid_key": 1}},
	"kuchnia": {"room": "willa", "at": Vector2(6.3, 18.5), "yaw": PI / 2.0, "flags": IN_VILLA + ["villa_plan"], "items": LATER_ITEMS, "gives": {"medal": 2, "maid_key": 1}},
	"sluzba": {"room": "willa_sluzba", "flags": IN_VILLA + ["villa_plan", "open_villa_maids"], "items": LATER_ITEMS, "gives": {"medal": 2, "pen": 1}},
	"schody": {"room": "willa_galeria", "at": Vector2(-21.8, 24.6), "yaw": -PI / 2.0, "flags": IN_VILLA + ["villa_plan", "open_villa_maids"], "items": LATER_ITEMS, "gives": {"medal": 2}},
	"pietro": {"room": "willa_pietro", "at": Vector2(-22.4, 18.2), "yaw": 0.0, "flags": IN_VILLA + ["villa_plan", "open_villa_maids"], "items": LATER_ITEMS, "gives": {"medal": 2}},
	"gabinet": {"room": "willa", "at": Vector2(-14.2, 3.4), "yaw": -PI / 2.0, "flags": IN_VILLA + ["villa_plan", "open_villa_maids", "sew_machine", "hatch_pole", "tried_villa_study"], "items": LATER_ITEMS, "gives": {"medal": 2, "study_key": 1, "hatch_pole": 1}},
	"klapa": {"room": "willa_pietro", "at": Vector2(-10.6, 16.4), "yaw": PI / 2.0, "flags": IN_VILLA + ["villa_plan", "open_villa_maids", "sew_machine", "hatch_pole", "open_villa_study", "gab_desk", "gab_drawer", "gab_drawing"], "items": LATER_ITEMS, "gives": {"medal": 2, "hatch_pole": 1, "father_doll": 1, "bell_heart": 1}},
	"strych": {"room": "willa_strych", "at": Vector2(-9.1, 15.1), "yaw": 0.0, "flags": IN_ATTIC, "items": LATER_ITEMS, "gives": {"medal": 2, "father_doll": 1, "bell_heart": 1}},
	"domek": {"room": "willa_strych", "at": Vector2(13.2, 12.95), "yaw": PI / 2.0, "flags": IN_ATTIC, "items": LATER_ITEMS, "gives": {"medal": 2, "father_doll": 1, "bell_heart": 1}},
	"gablota": {"room": "willa_gabinet", "at": Vector2(-18.1, 5.0), "yaw": PI, "flags": IN_ATTIC + ["att_box"], "items": LATER_ITEMS, "gives": {"medal": 2, "case_key": 1, "bell_heart": 1}},
	"mieso": {"room": "willa_pietro", "at": Vector2(-10.6, 16.9), "yaw": PI / 2.0, "flags": BEHIND_MEAT, "items": LATER_ITEMS, "gives": {"medal": 2, "bell_heart": 1}},
	"corka": {"room": "willa_corki", "at": Vector2(3.4, 18.7), "yaw": PI, "flags": BEHIND_MEAT, "items": LATER_ITEMS, "gives": {"medal": 2, "bell_heart": 1}},
	"sypialnia": {"room": "willa_rodzice", "at": Vector2(12.0, 18.9), "yaw": PI, "flags": BEHIND_MEAT, "items": LATER_ITEMS, "gives": {"medal": 2, "bell_heart": 1}},
	"garderoba": {"room": "willa_garderoba", "at": Vector2(10.8, 13.8), "yaw": 0.0, "flags": BEHIND_MEAT, "items": LATER_ITEMS, "gives": {"medal": 2, "bell_heart": 1}},
	"barykada": {"room": "willa_wschod", "at": Vector2(6.6, 16.3), "yaw": -PI / 2.0, "flags": BEHIND_MEAT + ["par_night"], "items": LATER_ITEMS, "gives": {"medal": 2, "bell_heart": 1, "cellar_key": 1}},
	"piwnica": {"room": "willa", "at": Vector2(0.0, 4.7), "yaw": 0.0, "flags": BEHIND_MEAT + ["par_night", "barricade_fell"], "items": LATER_ITEMS, "gives": {"medal": 2, "bell_heart": 1, "cellar_key": 1}},
	"dzwonki": {"room": "willa_izba", "at": Vector2(10.7, 3.4), "yaw": 0.0, "flags": IN_CELLAR, "items": LATER_ITEMS, "gives": {"medal": 2, "bell_heart": 1}},
	"walka": {"room": "willa_izba", "at": Vector2(10.75, 1.6), "yaw": PI, "flags": IN_CELLAR + ["izb_board", "bell_heart_put", "bells_done"], "items": LATER_ITEMS, "gives": {"medal": 2}},
	"medalion": {"room": "willa_izba", "at": Vector2(13.4, 2.6), "yaw": 0.0, "flags": IN_CELLAR + ["izb_board", "bell_heart_put", "bells_done", "dead_niemy_willa"], "items": LATER_ITEMS, "gives": {"medal": 2}},
}

## Pierwsze spotkania: like to etap, z którego bierze się reszta, plus: co jeszcze już się stało, gives: co jeszcze jest w kieszeniach.
const MEETINGS := {
	"zombie": {"like": "pies"},
	"spider": {"like": "balkon", "room": "ksiadz_gora", "plus": ["climbed", "balcony"], "gives": {"antidote": 1}},  # spuszcza się na nici, gdy podejdzie się do ciała
	"butcher": {"like": "sklep", "room": "sklep", "at": Vector2(-1.4, -0.2), "yaw": -PI / 2.0, "plus": ["shotgun", "hand"], "gives": {"shotgun": 1, "shells": 4, "clock_hand": 1}},
	"meat": {"like": "mechanizm"},  # wlatuje przez okno, gdy zegar ruszy
	"pig": {"like": "ksiadz", "at": Vector2(700, 552), "yaw": PI / 2.0, "plus": ["medal_2"]},
	"mute": {"like": "willa", "at": Vector2(1107, 353.5), "yaw": 0.0},  # przechodzi za łukiem, gdy Marek wejdzie do willi
	"doctor": {"like": "studnia", "at": Vector2(5.9, 0.7), "yaw": PI / 2.0},
}
const ENEMIES := "zombie|wieprz|rzeznik|scierwo|pajak|niemy|doktor"
## Inne nazwy pokojów, pod którymi można ich szukać w poleceniu „pokoj”.
const ROOM_NAMES := {"brat": "pokoj", "pokoj_brata": "pokoj", "bezpieczny": "schronienie", "zapis": "schronienie", "krypta": "podziemia", "nora": "pod_wieza", "villa": "willa", "parter": "willa", "hol": "willa", "kuchnia": "willa_kuchnia", "jadalnia": "willa", "gabinet": "willa_gabinet", "muzyczny": "willa_muzyczny", "balowa": "willa_balowa", "powozownia": "willa_powozownia", "sluzba": "willa_sluzba", "galeria": "willa_galeria", "oranzeria": "willa_galeria", "studnia": "jaskinia_basen", "port": "chata"}

var is_open := false
var overlay := false       # podgląd położenia, kamery i liczby klatek

var _main: Node
var _panel: Panel
var _log: RichTextLabel
var _entry: LineEdit
var _hint: Label
var _status: Label
var _history: Array[String] = []
var _at := 0
var _flying := false
var _commands := {}        # nazwa: [skróty, użycie, opis, funkcja, podpowiedzi]


func _init(main: Node) -> void:
	_main = main
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS


func _ready() -> void:
	var font := SystemFont.new()
	font.font_names = PackedStringArray(["Consolas", "Cascadia Mono", "DejaVu Sans Mono", "monospace"])
	_panel = Panel.new()
	var box := StyleBoxFlat.new()
	box.bg_color = Color(0.01, 0.015, 0.02, 0.88)
	box.border_color = Color(0.55, 0.10, 0.08)
	box.border_width_bottom = 2
	_panel.add_theme_stylebox_override("panel", box)
	_panel.anchor_right = 1.0
	_panel.anchor_bottom = 0.52
	add_child(_panel)
	_log = RichTextLabel.new()
	_log.scroll_following = true
	_log.focus_mode = Control.FOCUS_NONE
	_log.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_log.offset_left = 14
	_log.offset_top = 8
	_log.offset_right = -14
	_log.offset_bottom = -58
	for f: String in ["normal_font", "bold_font"]:
		_log.add_theme_font_override(f, font)
		_log.add_theme_font_size_override(f + "_size", FONT_SIZE)
	_log.add_theme_color_override("default_color", Color(0.80, 0.80, 0.74))
	_panel.add_child(_log)
	_hint = _line(font, Color(0.50, 0.52, 0.50))
	_hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_hint.offset_left = 14
	_hint.offset_top = -58
	_hint.offset_bottom = -34
	_panel.add_child(_hint)
	_entry = LineEdit.new()
	_entry.add_theme_font_override("font", font)
	_entry.add_theme_font_size_override("font_size", FONT_SIZE)
	_entry.placeholder_text = "wpisz polecenie, na przykład: pomoc"
	_entry.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_entry.offset_left = 8
	_entry.offset_right = -8
	_entry.offset_top = -34
	_entry.offset_bottom = -4
	_entry.keep_editing_on_text_submit = true
	_entry.text_submitted.connect(_submit)
	_entry.text_changed.connect(func(_t: String) -> void: _suggest())
	_panel.add_child(_entry)
	_panel.visible = false
	_status = _line(font, Color(0.95, 0.80, 0.35))
	_status.position = Vector2(10, 6)
	_status.add_theme_color_override("font_shadow_color", Color.BLACK)
	add_child(_status)
	_register()
	say("Konsola REKT. Klawisz ~ zamyka, Tab dopowiada, strzałki w górę i w dół przywołują poprzednie polecenia.")
	say("Wpisz [b]pomoc[/b], żeby zobaczyć wszystkie polecenia.")


func _line(font: Font, color: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", FONT_SIZE - 3)
	l.add_theme_color_override("font_color", color)
	return l


func _input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if key == null or not key.pressed or key.echo and not is_open:
		return
	if key.physical_keycode in [KEY_QUOTELEFT, KEY_F1]:
		if not key.echo:
			toggle()
		get_viewport().set_input_as_handled()
		return
	if not is_open:
		return
	match key.keycode:
		KEY_ESCAPE:
			toggle()
		KEY_TAB:
			_complete()
		KEY_UP:
			_recall(-1)
		KEY_DOWN:
			_recall(1)
		KEY_PAGEUP:
			_log.get_v_scroll_bar().value -= 200
		KEY_PAGEDOWN:
			_log.get_v_scroll_bar().value += 200
		_:
			return
	get_viewport().set_input_as_handled()


func toggle() -> void:
	if _panel.visible:
		_panel.visible = false
		_entry.release_focus()
		# klawisz, który zamknął konsolę, nie może od razu zadziałać w grze
		await get_tree().process_frame
		await get_tree().process_frame
		if not _panel.visible:
			is_open = false
			get_tree().paused = false
		return
	is_open = true
	get_tree().paused = true
	_panel.visible = true
	_entry.clear()
	_entry.grab_focus()
	_entry.edit()
	_suggest()


func _process(_delta: float) -> void:
	var on: Array[String] = []
	for f: Array in [[Game.god, "bóg"], [Game.endless, "amunicja bez końca"], [_unseen(), "duch"], [_flying, "noclip"], [Engine.time_scale != 1.0, "tempo %.2f" % Engine.time_scale]]:
		if f[0]:
			on.append(f[1])
	var text := "  ".join(on)
	if overlay:
		text = "%d kl./s  %s\n%s" % [Engine.get_frames_per_second(), _where(), text]
	_status.text = text
	_status.visible = not _panel.visible


func say(text: String) -> void:
	_log.append_text(text + "\n")
	if _log.get_paragraph_count() > LINES:
		_log.remove_paragraph(0)


func bad(text: String) -> void:
	say("[color=#d0604a]%s[/color]" % text)


# ---------------------------------------------------------------- wpisywanie ---
func _submit(line: String) -> void:
	_entry.clear()
	line = line.strip_edges()
	if line == "":
		return
	if _history.is_empty() or _history.back() != line:
		_history.append(line)
	_at = _history.size()
	run(line)
	_suggest()


## Wykonuje jedno polecenie albo kilka rozdzielonych średnikiem.
func run(line: String) -> void:
	for part in line.split(";", false):
		var words := part.strip_edges().split(" ", false)
		if words.is_empty():
			continue
		say("[color=#8a8a80]> %s[/color]" % part.strip_edges().replace("[", "[lb]"))
		var command := _find(plain(words[0]))
		if command == "":
			bad("Nie znam polecenia „%s”. Lista jest pod: pomoc" % words[0].replace("[", "[lb]"))
			continue
		var args: Array[String] = []
		for w in words.slice(1):
			args.append(plain(w))
		(_commands[command][3] as Callable).call(args)


## Małe litery bez polskich znaków, żeby „świnia” i „swinia” znaczyły to samo.
static func plain(text: String) -> String:
	text = text.to_lower()
	for i in 9:
		text = text.replace("ąćęłńóśźż"[i], "acelnoszz"[i])
	return text


func _find(word: String) -> String:
	if _commands.has(word):
		return word
	for c: String in _commands:
		if word in _commands[c][0]:
			return c
	return ""


func _recall(step: int) -> void:
	if _history.is_empty():
		return
	_at = clampi(_at + step, 0, _history.size())
	_entry.text = _history[_at] if _at < _history.size() else ""
	_entry.caret_column = _entry.text.length()
	_suggest()


## Co można dopisać w tym miejscu: nazwę polecenia albo jego pierwszy parametr.
func _options() -> Array:
	var words := plain(_entry.text).split(" ")
	if words.size() == 1:
		return _commands.keys().filter(func(c: String) -> bool: return c.begins_with(words[0]))
	var command := _find(words[0])
	if command == "" or words.size() > 2:
		return []
	return ((_commands[command][4] as Callable).call() as Array).filter(func(o: String) -> bool: return o.begins_with(words[1]))


func _suggest() -> void:
	var words := plain(_entry.text).split(" ", false)
	var command := _find(words[0]) if words else ""
	var options := _options() if _entry.text != "" else []
	var text := "  ".join(options.slice(0, 14)) + ("  ..." if options.size() > 14 else "")
	if command != "" and (options.is_empty() or options == [command]):
		text = "%s %s   %s" % [command, _commands[command][1], _commands[command][2]]
	_hint.text = text.replace("[lb]", "[")


func _complete() -> void:
	var options := _options()
	if options.is_empty():
		return
	var common: String = options[0]
	for o: String in options:
		while not o.begins_with(common):
			common = common.left(-1)
	var words := _entry.text.split(" ")
	words[-1] = common
	_entry.text = " ".join(words) + (" " if options.size() == 1 else "")
	_entry.caret_column = _entry.text.length()
	_suggest()


# ----------------------------------------------------------------- polecenia ---
func _register() -> void:
	var none := func() -> Array: return []
	var places := func() -> Array: return range(1, 18).map(func(n: int) -> String: return str(n)) + Story.ROOMS.keys() + _spot_names()
	var kinds := func() -> Array: return Array(ENEMIES.split("|"))
	var things := func() -> Array: return ["wszystko", "bron"] + THINGS.keys()
	_commands = {
		"pomoc": [["help", "?"], "", "lista poleceń", _help, none],
		"bog": [["god"], "", "nic nie rani bohatera", func(_a: Array) -> void: Game.god = _flip("Nieśmiertelność", Game.god), none],
		"amunicja": [["ammo"], "", "naboje się nie kończą", func(_a: Array) -> void: Game.endless = _flip("Amunicja bez końca", Game.endless), none],
		"duch": [["ghost", "notarget"], "", "przeciwnicy nie widzą bohatera", _ghost, none],
		"oczy": [["eyes", "fps"], "", "jaskinia pod basenem z oczu Marka albo ze zwykłych kamer", _eyes, none],
		"noclip": [["przenikanie"], "", "bohater przechodzi przez ściany", _noclip, none],
		"zdrowie": [["hp", "health"], "<1-100>", "ustawia zdrowie", _health, none],
		"kieszenie": [["pockets"], "<8 do 12>", "ustawia liczbę miejsc w ekwipunku", _pockets, []],
		"daj": [["give"], "<rzecz|bron|wszystko> [ile]", "dokłada rzecz do ekwipunku", _give, things],
		"zabierz": [["take"], "<rzecz|wszystko>", "zabiera rzecz z ekwipunku", _remove, things],
		"dodaj": [["spawn"], "<%s> [ile]" % ENEMIES, "stawia przeciwnika przed bohaterem", _spawn, kinds],
		"zabij": [["kill"], "[%s]" % ENEMIES, "zabija przeciwników w okolicy 25 m", _kill, kinds],
		"trucizna": [["poison", "jad"], "", "zatruwa bohatera albo go leczy", _poison, none],
		"krew": [["blood", "brud"], "[0-20]", "brudzi bohatera krwią, 0 czyści ubranie", _bloody, none],
		"czysto": [["clear"], "", "usuwa wszystkich przeciwników i ślady krwi", _clear, none],
		"wrogowie": [["enemies", "ai"], "", "lista przeciwników w pobliżu i co robią", _enemies, none],
		"idz": [["goto", "tp"], "<1-17|pokoj|miejsce>", "przenosi do miejsca z mapy, pokoju albo przedmiotu", _goto, places],
		"pokoj": [["room", "teleport"], "<nazwa>", "przenosi do dowolnego pokoju; bez nazwy pokazuje listę", _room, func() -> Array: return Story.ROOMS.keys()],
		"spotkanie": [["meet"], "<%s>" % ENEMIES, "zaczyna w miejscu, w którym gracz pierwszy raz spotyka tego przeciwnika", _first, func() -> Array: return Array(ENEMIES.split("|"))],
		"etap": [["stage"], "<%s>" % "|".join(STAGES.keys()), "zaczyna grę od wybranego momentu", _stage, func() -> Array: return STAGES.keys()],
		"scenka": [["scene"], "<wieprz|rzeznik|scierwo|pajak|niemy|zaplecze>", "powtarza pierwsze spotkanie z potworem albo wejście rzeźnika do sklepu", _meeting, func() -> Array: return ["wieprz", "rzeznik", "scierwo", "pajak", "niemy", "zaplecze"]],
		"anomalia": [["omen"], "<%s>" % "|".join(Villa.SEEN_FROM.keys()), "pokazuje wybraną anomalię w willi; bez nazwy mówi, które wylosowała ta gra", _omen, func() -> Array: return Villa.SEEN_FROM.keys()],
		"flagi": [["flags"], "[fragment nazwy]", "pokazuje, co gra już zapamiętała", _flags, none],
		"flaga": [["flag"], "<nazwa> [0|1]", "przełącza flagę; część zmian widać dopiero po: restart", _flag, func() -> Array: return Game.flags.keys()],
		"mapa": [["map"], "", "odkrywa wszystkie miejsca na mapie", _map, none],
		"tempo": [["speed", "timescale"], "<0.1-4>", "zwalnia albo przyspiesza grę, 1 to normalnie", _tempo, none],
		"info": [["fps", "pos", "pozycja", "kamera"], "", "podgląd położenia, kamery i liczby klatek", func(_a: Array) -> void: overlay = _flip("Podgląd", overlay), none],
		"dzwiek": [["sound", "play"], "<nazwa>", "odtwarza dźwięk z gry", _sound, _sounds],
		"punkt": [["checkpoint"], "", "zapamiętuje to miejsce jako punkt powrotu", _checkpoint, none],
		"restart": [["reload"], "", "wczytuje świat od nowa z ostatniego punktu", _restart, none],
		"wyczysc": [["cls"], "", "czyści okno konsoli", func(_a: Array) -> void: _log.clear(), none],
		"wyjdz": [["quit", "exit"], "", "zamyka grę", func(_a: Array) -> void: get_tree().quit(), none],
	}


func _help(_args: Array) -> void:
	for c: String in _commands:
		var names := c + (" (%s)" % ", ".join(_commands[c][0]) if _commands[c][0] else "")
		say("[b]%s[/b] %s  [color=#8a8a80]%s[/color]" % [names, (_commands[c][1] as String).replace("[", "[lb]"), _commands[c][2]])
	say("Kilka poleceń naraz oddziela się średnikiem, na przykład: bog; amunicja; daj wszystko; dodaj wieprz 2")


func _flip(what: String, now: bool) -> bool:
	say("%s: %s" % [what, "wyłączone" if now else "włączone"])
	return not now


## Świat i gracz albo null, gdy na ekranie jest tytuł.
func _world() -> World:
	var w: World = _main.world
	if w == null or w.player == null:
		bad("To działa dopiero w trakcie gry.")
		return null
	return w


func _unseen() -> bool:
	return _main.world != null and _main.world.unseen


func _where() -> String:
	var w: World = _main.world
	if w == null or w.player == null:
		return ""
	var p := World.map_px(w.player.position)
	return "mapa %d, %d  metry %.1f, %.1f  kamera %s  %s  HP %d" % [p.x, p.y, w.player.position.x, w.player.position.z, w.camera_name, World.room_name(w.player.position), Game.hp]


func _number(args: Array, i: int, otherwise: float) -> float:
	return (args[i] as String).to_float() if args.size() > i and (args[i] as String).is_valid_float() else otherwise


func _ghost(_args: Array) -> void:
	var w := _world()
	if w:
		w.unseen = _flip("Duch", w.unseen)


func _eyes(_args: Array) -> void:
	Game.eyes = _flip("Widok z oczu w jaskini", Game.eyes)
	if _main.world and _main.world.eyes.active and not Game.eyes:
		_main.world.eyes.leave()
		_main.world.camera_name = ""


func _noclip(_args: Array) -> void:
	var w := _world()
	if w:
		_flying = _flip("Przechodzenie przez ściany", _flying)
		w.player.collision_layer = 0 if _flying else 4
		w.player.collision_mask = 0 if _flying else 5


func _health(args: Array) -> void:
	var w := _world()
	if w:
		Game.hp = clampi(int(_number(args, 0, 100)), 1, Game.MAX_HP)
		say("Zdrowie: %d" % Game.hp)


func _thing(word: String) -> String:
	return THINGS.get(word, word)


func _give(args: Array) -> void:
	var w := _world()
	if w == null:
		return
	if args.is_empty():
		bad("Co dać? Na przykład: daj strzelba, daj naboje 30, daj wszystko")
		return
	var list: Array = [_thing(args[0])]
	if args[0] in ["wszystko", "all"]:
		list = Game.WEAPONS.keys().filter(func(w: String) -> bool: return w != "molotov") + ["ammo", "shells", "slugs", "bandage", "medicine", "bottle", "pen"]
		if Game.pockets < Game.MOST_POCKETS:
			Game.add_pockets(Game.MOST_POCKETS)
			say("Żeby się zmieściło, ekwipunek ma teraz %d miejsc" % Game.pockets)
	elif args[0] in ["bron", "weapons"]:
		list = Game.WEAPONS.keys() + ["ammo", "shells", "slugs"]
	for item: String in list:
		if not Ui.ITEMS.has(item):
			bad("Nie ma takiej rzeczy. Do wyboru: " + ", ".join(THINGS.keys()))
			return
		if not Game.fits(item):
			bad("Ekwipunek jest pełny, nie mieści się: " + Ui.ITEMS[item]["name"])
			continue
		var stacks: bool = AMOUNTS.has(item)
		if not stacks and Game.has(item):
			continue
		Game.give(item, clampi(int(_number(args, 1, AMOUNTS.get(item, 1))), 1, 999) if stacks else 1)
		if Game.WEAPONS.has(item):
			Game.loaded[item] = Game.WEAPONS[item]["holds"]
		say("+ %s%s" % [Ui.ITEMS[item]["name"], ", razem %d" % Game.counts[item] if stacks else ""])
	if Game.weapon == "" or Game.WEAPONS.has(list[0]) and list.size() == 1:
		Game.weapon = list[0] if Game.WEAPONS.has(list[0]) else Game.weapon
	w.player.hold(Game.weapon)


func _pockets(args: Array) -> void:
	if _world() == null:
		return
	Game.pockets = clampi(int(_number(args, 0, Game.pockets)), maxi(Game.POCKETS, Game.items.size()), Game.MOST_POCKETS)
	say("Miejsca w ekwipunku: %d" % Game.pockets)


func _poison(_args: Array) -> void:
	var w := _world()
	if w:
		Game.poison = Game.POISON if _flip("Zatrucie", Game.poison > 0.0) else 0.0


func _bloody(args: Array) -> void:
	var w := _world()
	if w == null:
		return
	var n := clampi(int(_number(args, 0, 5)), 0, 20)
	for i in n:
		w.player.grime.splash(w.player.position + Vector3(randf_range(-1, 1), randf_range(0.6, 1.6), randf_range(-1, 1)).normalized() * 0.8 + Vector3.UP * 0.8, 16)
	if n == 0:
		w.player.grime.wash()
	say("Ubranie jest czyste" if n == 0 else "Plamy na ubraniu: %d" % Game.grime.size())


func _remove(args: Array) -> void:
	var w := _world()
	if w == null or args.is_empty():
		return
	for item: String in (Game.items.duplicate() if args[0] in ["wszystko", "all"] else [_thing(args[0])]):
		if Game.has(item):
			Game.take(item, Game.counts[item])
	w.player.hold(Game.weapon)
	say("Zostało: " + (", ".join(Game.items.map(func(i: String) -> String: return Ui.ITEMS[i]["name"])) if Game.items else "nic"))


## Wolne miejsce w stronę wish od bohatera, ale przed pierwszą ścianą.
func _before(w: World, wish: Vector3) -> Vector3:
	var from := w.player.position + Vector3.UP
	var wall := w.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + wish, 1))
	return w.free_spot((wall["position"] - wish.normalized() * 0.6 if wall else from + wish) - Vector3.UP)


## Strona, w której jest dość miejsca, najchętniej przed bohaterem.
func _roomiest(w: World) -> Vector3:
	var best := w.player.facing()
	var far := 0.0
	for turn: float in [0.0, 0.8, -0.8, 1.6, -1.6, 2.4, -2.4, PI]:
		var way := w.player.facing().rotated(Vector3.UP, turn)
		var p := _before(w, way * 3.6)
		if p != Vector3.INF and p.distance_to(w.player.position) > far + 0.5:
			far = p.distance_to(w.player.position)
			best = way
	return best


func _spawn(args: Array) -> void:
	var w := _world()
	if w == null:
		return
	var kind: String = KINDS.get(args[0] if args else "zombie", "")
	if kind == "":
		bad("Do wyboru: " + ENEMIES.replace("|", ", "))
		return
	var p := w.player
	var n := clampi(int(_number(args, 1, 1)), 1, 12)
	var done := 0
	var way := _roomiest(w)
	var mode := "wall" if kind == "spider" and World.walls_of(World.room_name(p.position)) else "wander"  # w domu pająk zaczyna na ścianie
	for i in n:
		var side := (i - (n - 1) / 2.0) * 1.2
		var at := _before(w, way * (4.0 if World.room_name(p.position) == "" else 3.0) + way.rotated(Vector3.UP, PI / 2.0) * side)
		if at == Vector3.INF:
			continue
		w.show_now(w.add_enemy(kind, "konsola_%d" % Time.get_ticks_usec(), Vector2(at.x, at.z), rad_to_deg(atan2(-way.x, -way.z)), mode, randi() % 5))
		done += 1
	if done < n:
		bad("Zabrakło miejsca, stoi ich: %d" % done)
	else:
		say("Dodane: %d" % done)


func _kill(args: Array) -> void:
	var w := _world()
	if w == null:
		return
	var n := 0
	for e in w.enemies:
		if not e.dead() and e.position.distance_to(w.player.position) < 25.0 and (args.is_empty() or e.kind == KINDS.get(args[0], "")):
			e.perish()
			n += 1
	say("Zabici: %d" % n)


func _clear(_args: Array) -> void:
	var w := _world()
	if w:
		say("Usunięci: %d" % w.enemies.size())
		if w.player.state == Player.State.GRABBED:
			w.player.grab_end()
		for e in w.enemies:
			e.queue_free()
		w.enemies.clear()
		w.stains.clear()
		w.stains.paint(w._bg)
		w.footprints.clear()


func _enemies(_args: Array) -> void:
	var w := _world()
	if w == null:
		return
	var near := w.enemies.filter(func(e: Enemy) -> bool: return e.position.distance_to(w.player.position) < 40.0)
	near.sort_custom(func(a: Enemy, b: Enemy) -> bool: return a.position.distance_squared_to(w.player.position) < b.position.distance_squared_to(w.player.position))
	for e: Enemy in near.slice(0, 14):
		say("%s „%s”  %.1f m  %s  życie %.1f" % [e.kind, e.id, e.position.distance_to(w.player.position), e.state_name(), e._life])
	say("Razem w świecie: %d, w promieniu 40 m: %d" % [w.enemies.size(), near.size()])


func _spot_names() -> Array:
	return _main.world.spots.map(func(s: Dictionary) -> String: return s["id"]) if _main.world else []


func _goto(args: Array) -> void:
	var w := _world()
	if w == null:
		return
	if args.is_empty():
		for n: int in Story.PLACES:
			say("%d  %s" % [n, Story.PLACES[n]["name"]])
		say("Pokoje: " + ", ".join(Story.ROOMS.keys()))
		return
	var to: String = args[0]
	if Story.ROOMS.has(to):
		var start: Array = World.data()["rooms"][to]["start"]
		w.move_player(Vector2(start[0], start[1]), Story.ROOMS[to]["yaw"])
		say(Story.ROOMS[to]["name"])
		return
	for s in w.spots:
		if s["id"] == to or to.is_valid_int() and s.get("place", 0) == to.to_int():
			var at := w.free_spot(Vector3(s["at"].x, 0, s["at"].y))
			if at == Vector3.INF:
				bad("Nie ma tam gdzie stanąć.")
				return
			w.move_player(Vector2(at.x, at.z), atan2(s["at"].x - at.x, s["at"].y - at.z))
			say("Jesteś przy: " + (Story.PLACES[to.to_int()]["name"] if to.is_valid_int() else to))
			return
	bad("Nie znam tego miejsca. Samo „idz” pokaże listę.")


func _room(args: Array) -> void:
	if args.is_empty():
		for r: String in Story.ROOMS:
			say("%s  %s" % [r, Story.ROOMS[r]["name"]])
		return
	var to := "_".join(args)
	to = ROOM_NAMES.get(to, to)
	if Story.ROOMS.has(to):
		_goto([to])
	else:
		bad("Nie znam takiego pokoju. Do wyboru: " + ", ".join(Story.ROOMS.keys()))


## Miejsce, w którym demo pierwszy raz stawia tego przeciwnika na drodze gracza.
func _first(args: Array) -> void:
	var kind: String = KINDS.get(args[0] if args else "", "")
	if _world() == null:
		return
	if kind == "":
		bad("Do wyboru: " + ENEMIES.replace("|", ", "))
		return
	var m: Dictionary = MEETINGS[kind]
	var stage: Dictionary = STAGES[m["like"]].duplicate(true)
	for k: String in ["room", "at", "yaw"]:
		if m.has(k):
			stage[k] = m[k]
	if m.has("room") and not m.has("at"):
		stage.erase("at")
		stage.erase("yaw")
	stage["flags"] += m.get("plus", [])
	for other: String in MEETINGS:  # scenki pozostałych już były, więc żadna się nie wtrąci
		if other not in [kind, "doctor"]:  # doktor leży w wodzie, dopóki nikt go nie ruszy
			stage["flags"].append("met_" + other)
	stage["items"].merge(m.get("gives", {}), true)
	_begin(stage)


func _stage(args: Array) -> void:
	if _world() == null:
		return
	var stage: Dictionary = STAGES.get(args[0] if args else "", {})
	if stage.is_empty():
		bad("Do wyboru: " + ", ".join(STAGES.keys()))
		return
	_begin(stage)


## Zaczyna od podanego etapu, tak jakby wszystko przed nim już się wydarzyło.
func _begin(stage: Dictionary) -> void:
	Game.reset()
	for bag: String in Game.BAGS:  # torby znalezione po drodze: najpierw miejsce, potem rzeczy
		if bag in stage["flags"]:
			Game.add_pockets(Game.BAGS[bag])
	if "day" in stage["flags"]:
		Game.begin()
	for f: String in stage["flags"]:
		Game.flags[f] = true if not f.begins_with("mark_") else "puzzle" if f.trim_prefix("mark_") in Story.PUZZLES else "locked"
	for list: String in ["items", "gives"]:
		for item: String in stage.get(list, {}):
			Game.give(item, stage[list][item])
			if Game.WEAPONS.has(item):
				Game.loaded[item] = Game.WEAPONS[item]["holds"]
				Game.weapon = item
	var at := Vector2.ZERO
	var yaw: float = stage.get("yaw", 0.0)
	if stage["room"] != "":
		var start: Array = World.data()["rooms"][stage["room"]]["start"]
		at = World.in_room(stage["room"], stage["at"]) if stage.has("at") else Vector2(start[0], start[1])
		yaw = stage.get("yaw", Story.ROOMS[stage["room"]]["yaw"])
	else:
		at = World.px(stage["at"])
	Game.save_checkpoint(Vector3(at.x, 0, at.y), yaw)
	_jump()


func _jump() -> void:
	if _main._busy:
		bad("Najpierw zamknij okno albo poczekaj na koniec scenki.")
		return
	_flying = false
	_main._leave = "jump"
	if _panel.visible:
		toggle()


func _restart(_args: Array) -> void:
	if _world():
		Game.restore_checkpoint()
		_jump()


func _checkpoint(_args: Array) -> void:
	var w := _world()
	if w:
		Game.save_checkpoint(w.player.position, w.player.yaw, 1)
		say("Zapamiętane. Wróci tu polecenie: restart")


func _meeting(args: Array) -> void:
	var w := _world()
	if w and args and args[0] == "zaplecze":
		_backroom(w)
		return
	var kind: String = KINDS.get(args[0] if args else "", "")
	if w == null or kind in ["", "zombie", "doctor"]:
		bad("Do wyboru: wieprz, rzeznik, scierwo, pajak, niemy, zaplecze")
		return
	if kind == "mute":
		_first(["niemy"])
		return
	Game.flags.erase("met_" + kind)
	if kind == "spider":  # schodzi ze ściany, więc w większej stodole, zamiast tego, który tam siedzi
		for old in w.enemies.filter(func(o: Enemy) -> bool: return o.id == "stodola_0"):
			w.enemies.erase(old)
			old.queue_free()
		var there: Dictionary = Story.ROOMS["stodola"]["zombies"][0]
		Game.flags.erase(there["scene"])
		w.move_player(World.in_room("stodola", Vector2(0.4, -0.6)), 0.0)
		var e := w.add_enemy(kind, "konsola_%d" % Time.get_ticks_usec(), World.in_room("stodola", there["at"]), there["yaw"], there["mode"])
		e.wakes = 0.0
		e.set_meta("camera", there["camera"])
		e.set_meta("scene", there["scene"])
		if _panel.visible:
			toggle()
		return
	var at := _before(w, _roomiest(w) * 3.6)
	if at == Vector3.INF:
		bad("Za mało miejsca wokół bohatera.")
		return
	w.add_enemy(kind, "konsola_%d" % Time.get_ticks_usec(), Vector2(at.x, at.z), rad_to_deg(w.player.yaw) + 60.0, "feed").wakes = 0.0
	if _panel.visible:
		toggle()


## Anomalie w willi: lista wylosowanych albo jedna z nich na życzenie.
func _omen(args: Array) -> void:
	var w := _world()
	if w == null:
		return
	if args.is_empty():
		for n: String in Villa.SEEN_FROM:
			say("%s: %s" % [n, {"drawn": "wylosowana, jeszcze się nie zdarzyła", "done": "już była"}.get(str(Game.flags.get("omen_" + n, "")), "w tej grze jej nie będzie")])
		return
	if not Villa.SEEN_FROM.has(args[0]):
		bad("Do wyboru: " + ", ".join(Villa.SEEN_FROM.keys()))
	elif Game.day():
		bad("To działa dopiero w nocy.")
	elif _main._busy:
		bad("Najpierw zamknij okno albo poczekaj na koniec scenki.")
	else:
		say(_main.villa.conjure(args[0]))
		if _panel.visible:
			toggle()


## Sklep w chwili, gdy bohater ma już wskazówkę zegara i rusza do drzwi.
func _backroom(w: World) -> void:
	for e in w.enemies.filter(func(o: Enemy) -> bool: return o.id == "rzeznik"):
		w.enemies.erase(e)
		e.queue_free()
	for f: String in ["backroom", "dead_rzeznik"]:
		Game.flags.erase(f)
	Game.flags["hand"] = true
	_main._repaint()
	w.move_player(World.in_room("sklep", Vector2(-1.4, -0.2)), -PI / 2.0)
	if _panel.visible:
		toggle()


func _flags(args: Array) -> void:
	var names := Game.flags.keys().filter(func(f: String) -> bool: return args.is_empty() or args[0] in f)
	names.sort()
	say(", ".join(names.map(func(f: String) -> String: return f if Game.flags[f] is bool and Game.flags[f] else "%s=%s" % [f, Game.flags[f]])) if names else "Nic takiego nie ma.")


func _flag(args: Array) -> void:
	if args.is_empty():
		_flags(args)
		return
	Game.flags[args[0]] = args[1] == "1" if args.size() > 1 else not Game.flags.get(args[0], false)
	say("%s: %s" % [args[0], "tak" if Game.flags[args[0]] else "nie"])


func _map(_args: Array) -> void:
	for n: int in Story.PLACES:
		Game.flags["place_%d" % n] = true
	say("Mapa odkryta.")


func _tempo(args: Array) -> void:
	Engine.time_scale = clampf(_number(args, 0, 1.0), 0.1, 4.0)
	say("Tempo: %.2f" % Engine.time_scale)


func _sounds() -> Array:
	var out := []
	for f in ResourceLoader.list_directory("res://assets/audio"):
		if f.ends_with(".ogg"):
			out.append(f.trim_suffix(".ogg"))
	return out


func _sound(args: Array) -> void:
	if args and args[0] in _sounds():
		Sfx.play(args[0])
	else:
		say(", ".join(_sounds()))
