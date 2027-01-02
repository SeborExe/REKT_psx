extends Node
## Zasada całej gry: naboi zawsze jest mniej, niż potrzeba, żeby zabić wszystkich. Liczy to wprost z tego, co leży w Story.
##   godot --headless --path . --fixed-fps 30 res://tests/ammo.tscn
## Liczone jest tak, jak byłoby najlepiej dla gracza: nic nie chybia, każdy strzał ma pełną siłę, a przeciwnicy trafili się najsłabsi z możliwych i nie wstają.
## Niemy z willi liczy się dopiero po rozwiązaniu zagadki z dzwonkami, bo wcześniej nie starczy na niego żadna liczba naboi.

const MOST := 0.80                    # i nawet wtedy wystarczyłoby najwyżej na tyle z nich
const LIFE := {"zombie": 5.0, "pig": 12.0, "butcher": 18.0, "meat": 2.0, "spider": 6.0, "mute": 17.0, "doctor": 14.0, "haunt": Haunt.LAST_LIFE}
const WORTH := {"ammo": 1.15, "slugs": World.RIFLE, "shells": 4.0}  # rewolwer co siódmy raz trafia podwójnie, a dwa naboje dwururki z bliska to 8 strzałów
const NEEDS := {"ammo": "revolver", "slugs": "rifle", "shells": "shotgun"}
const LOCKED := {"sklep": "shop_key", "stodola": "barn_key", "ratusz": "town_hall_key", "wieza": "town_hall_key", "pietro9": "mayor_key", "sztygar": "foreman_key", "sztygar_gora": "foreman_key", "kopalnia14": "cutters", "ksiadz_gora": "rope_hook", "kosciol": "church_key", "podziemia": "church_key", "ksiadz_gosc": "guest_key", "jaskinia_basen": "rope_hook", "willa": "villa_key", "willa_muzyczny": "villa_key", "willa_balowa": "villa_key", "willa_powozownia": "villa_key", "willa_kuchnia": "villa_key", "willa_sluzba": "villa_key", "willa_galeria": "villa_key", "willa_gabinet": "study_key", "willa_pietro": "villa_key", "willa_dziadkowie": "villa_key", "willa_szwalnia": "villa_key", "willa_goscinne": "villa_key", "willa_zabaw": "villa_key", "willa_strych": "villa_key", "willa_wschod": "villa_key", "willa_corki": "villa_key", "willa_rodzice": "villa_key", "willa_garderoba": "villa_key", "willa_podziemie": "cellar_key", "willa_winiarnia": "cellar_key", "willa_kotlownia": "cellar_key", "willa_pralnia": "cellar_key", "willa_spizarnia": "cellar_key", "willa_izba": "cellar_key"}
## Chwile w grze: co jest już otwarte i jakie zdarzenia są za graczem.
const MOMENTS := [
	["po pierwszym spotkaniu", [], []],
	["po walizce brata", [], ["suitcases"]],
	["ze wskazówką zegara", ["shop_key", "barn_key"], ["suitcases", "hand"]],
	["w ratuszu", ["shop_key", "barn_key", "town_hall_key", "mayor_key"], ["suitcases", "hand", "town_hall_key"]],
	["w domu sztygara", ["shop_key", "barn_key", "town_hall_key", "mayor_key", "foreman_key"], ["suitcases", "hand", "town_hall_key"]],
	["w kopalni pod domem", ["shop_key", "barn_key", "town_hall_key", "mayor_key", "foreman_key", "cutters"], ["suitcases", "hand", "town_hall_key"]],
	["w domu księdza", ["shop_key", "barn_key", "town_hall_key", "mayor_key", "foreman_key", "cutters", "rope_hook"], ["suitcases", "hand", "town_hall_key", "clock_runs", "tower_window", "medal_ratusz", "medal_1", "priest_spider"]],
	["w kościele i pod nim", ["shop_key", "barn_key", "town_hall_key", "mayor_key", "foreman_key", "cutters", "rope_hook", "church_key", "guest_key"], ["suitcases", "hand", "town_hall_key", "clock_runs", "tower_window", "medal_ratusz", "medal_1", "priest_spider"]],
	["w willi", ["shop_key", "barn_key", "town_hall_key", "mayor_key", "foreman_key", "cutters", "rope_hook", "church_key", "guest_key", "villa_key", "study_key"], ["suitcases", "hand", "town_hall_key", "clock_runs", "tower_window", "medal_ratusz", "medal_1", "priest_spider", "medal_2"]],
	["w piwnicy willi", ["shop_key", "barn_key", "town_hall_key", "mayor_key", "foreman_key", "cutters", "rope_hook", "church_key", "guest_key", "villa_key", "study_key", "cellar_key"], ["suitcases", "hand", "town_hall_key", "clock_runs", "tower_window", "medal_ratusz", "medal_1", "priest_spider", "medal_2", "bells"]],
]

var failed := 0


func _ready() -> void:
	for m: Array in MOMENTS:
		var lives := foes(m[1], m[2])
		var power := fire(m[1])
		var share: float = power["all"] / lives["all"]
		print("%s: przeciwnicy %d, życie %.0f, naboje %s warte %.0f, czyli na %.0f%% z nich" % [m[0], lives["count"], lives["all"], power["rounds"], power["all"], share * 100.0])
		if share > MOST:
			failed += 1
			print("ŹLE za dużo naboi, wolno najwyżej %.0f%%" % (MOST * 100.0))
	weakest()
	print("OK, naboi jest zawsze za mało" if failed == 0 else "BŁĄD: naboje, niespełnione: %d" % failed)
	get_tree().quit(mini(failed, 1))


func foes(keys: Array, events: Array) -> Dictionary:
	var kinds: Array = ["zombie"]  # ten od psa
	for i in Story.ZOMBIES.size():
		kinds.append("zombie")
	for room: String in Story.ROOMS:
		if LOCKED.has(room) and LOCKED[room] not in keys:
			continue
		for z: Dictionary in Story.ROOMS[room].get("zombies", []):
			kinds.append(z.get("kind", "zombie"))
	if "hand" in events:
		kinds.append("butcher")
	if "bells" in events:
		kinds.append("haunt")
	if "town_hall_key" in events:
		kinds.append("zombie")  # wchodzi przez okno do domu burmistrza
	for e: String in Story.LATE:
		if e in events:
			kinds.append_array(Story.LATE[e].map(func(m: Dictionary) -> String: return m["kind"]))
	return {"count": kinds.size(), "all": kinds.reduce(func(sum: float, k: String) -> float: return sum + LIFE[k], 0.0)}


func fire(keys: Array) -> Dictionary:
	var rounds := {"ammo": 0, "slugs": 0, "shells": 0}
	var guns := {}
	var lists := [Story.SPOTS]
	for room: String in Story.ROOMS:
		if not LOCKED.has(room) or LOCKED[room] in keys:
			lists.append(Story.ROOMS[room]["spots"])
	for spots: Array in lists:
		for s: Dictionary in spots:
			var item: String = "rifle" if s["id"] == "gab_case" else s.get("item", "")  # strzelbę z gabloty daje kluczyk
			if rounds.has(item):
				rounds[item] += s.get("amount", 1)
			elif Game.WEAPONS.has(item) and Game.WEAPONS[item].has("ammo"):
				guns[item] = true
				rounds[Game.WEAPONS[item]["ammo"]] += Game.WEAPONS[item]["holds"]
				var spare: Array = Story.SPARE.get(item if item == "rifle" else s["id"], [])
				if spare:
					rounds[spare[0]] += spare[1]
	var all := 0.0
	for a: String in rounds:
		if guns.has(NEEDS[a]):
			all += rounds[a] * WORTH[a]
	return {"rounds": "%d + %d + %d" % [rounds["ammo"], rounds["slugs"], rounds["shells"]], "all": all}


## Czy LIFE nadal zgadza się z tym, ile życia losuje gra.
func weakest() -> void:
	var made := {"zombie": Zombie, "pig": Pig, "butcher": Butcher, "meat": Meat, "spider": Spider, "mute": Mute, "doctor": Doctor}
	for kind: String in made:
		var least := INF
		for i in 60:
			var e: Enemy = made[kind].new()
			least = minf(least, e._life)
			e.free()
		if least < LIFE[kind]:
			failed += 1
			print("ŹLE %s miewa %.0f życia, a test liczy %.0f" % [kind, least, LIFE[kind]])
