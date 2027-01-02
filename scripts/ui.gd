class_name Ui
extends Control
## Interfejs w 320x240: okno tekstu, dokumenty, ekwipunek, menu i napisy. Metody czeka się przez await.

const SIZE := Vector2(320, 240)
const TEXT_SPEED := 42.0
const CREAM := Color(0.86, 0.84, 0.76)
const DIM := Color(0.52, 0.52, 0.50)
const RED := Color(0.78, 0.13, 0.10)
const GOLD := Color(0.86, 0.72, 0.47)
const MAN := Color(0.88, 0.76, 0.52)  # mnożnik koloru kwestii przewoźnika w filmie
const FAINT := Color(0.60, 0.61, 0.63)  # mnożnik koloru wierszy, które nie są wybrane
const STATE := [Color(0.36, 0.86, 0.44), Color(0.92, 0.70, 0.22), Color(0.95, 0.22, 0.16)]  # dobry, uwaga, zagrożenie
const POISONED := Color(0.72, 0.36, 0.98)  # a przy zatruciu fioletowy, bez względu na zdrowie
const HEAD := preload("res://assets/fonts/rekt_naglowek.ttf")
const TEXT := preload("res://assets/fonts/rekt_tekst.ttf")
const TYPE := preload("res://assets/fonts/rekt_maszyna.ttf")
const HAND := preload("res://assets/fonts/rekt_odreczne.ttf")  # pismo Marka na mapie
## about: krótki opis w ekwipunku, look: strony tekstu przy oglądaniu z bliska.
const ITEMS := {
	"revolver": {"name": "Rewolwer", "about": "Sześciostrzałowy. Pachnie solą i prochem.",
		"look": ["Stary rewolwer kalibru .38. Zamek chodzi lekko, ktoś go niedawno oliwił.", "Na kolbie wyryto rząd krótkich kresek. Ostatnia jest świeża."]},
	"ammo": {"name": "Naboje .38", "about": "Pasują do rewolweru.",
		"look": ["Tekturowe pudełko. Wieczko nasiąkło wilgocią, ale naboje w środku są suche."]},
	"knife": {"name": "Nóż", "about": "Do ryb. Słaby, ale nie potrzebuje nabojów.",
		"look": ["Stary nóż rybacki. Brat dostał taki sam od ojca.", "Na stojącego nie wystarczy. Ale jak już któryś leży..."]},
	"pipe": {"name": "Metalowa rura", "short": "Rura", "about": "Szeroki zamach. Przytrzymaj cios, aby uderzyć znad głowy.",
		"look": ["Kawał stalowej rury ze złączką na końcu. Leży w rękach lepiej, niż powinna.", "Sięga dalej niż nóż i zatrzyma nawet dwóch naraz. Ale po kilku zamachach brakuje tchu."]},
	"axe": {"name": "Siekiera", "about": "Szybsza i mocniejsza od rury, ale krótsza.",
		"look": ["Siekiera na jesionowym trzonku. Ostrze ktoś naostrzył do gołej stali.", "Trzeba podejść bliżej niż z rurą. Za to drugiego ciosu zwykle już nie trzeba."]},
	"rifle": {"name": "Strzelba myśliwska", "short": "Myśliwska", "about": "Jeden cel, wielka siła. Mieści trzy naboje.",
		"look": ["Długa stalowa lufa, orzechowe łoże i mosiężne okucia. Na blasze zamka wyryto liście dębu.", "Ładuje się ją po jednym naboju. Po każdym strzale trzeba odciągnąć kurek."]},
	"slugs": {"name": "Naboje myśliwskie", "about": "Pasują do strzelby myśliwskiej.",
		"look": ["Ciężkie mosiężne naboje z ołowianą kulą. Na grubego zwierza.", "Na pudełku ktoś dopisał ołówkiem: „celować w łeb”."]},
	"shotgun": {"name": "Dwururka", "about": "Z bliska zmiata z nóg. Strzela z obu luf naraz.",
		"look": ["Strzelba z dwiema lufami i kurkami na wierzchu. Kolba wytarta od lat noszenia.", "Mieści dwa naboje i oba wypala naraz. Kto stoi obok, też dostanie swoją część."]},
	"shells": {"name": "Naboje do dwururki", "about": "Czerwone, śrutowe. Jeden strzał to dwa.",
		"look": ["Tekturowe łuski z mosiężną spłonką. Suche, mimo że wszystko dookoła chłonie wilgoć."]},
	"bandage": {"name": "Bandaż", "about": "Mała apteczka. Opatruje, ale nie leczy do końca.",
		"look": ["Zwinięty opatrunek z czerwonym krzyżem. Taki sam widziałem na kocach przy kopalni."]},
	"medicine": {"name": "Lekarstwo", "about": "Duża apteczka. Leczy każdą ranę i zatrucie.",
		"look": ["Granatowa butelka z apteki. Na etykiecie jest krzyż i jedno słowo: „LEKARSTWO”.", "Pachnie solą i miętą. Jeden łyk rozgrzewa aż do kości.", "Drobnym drukiem: „na rany, gorączkę i jad”."]},
	"antidote": {"name": "Antidotum", "about": "Leczy zatrucie. Na rany nie pomaga.",
		"look": ["Wąska fiolka z zielonym płynem. Na etykiecie ktoś narysował pająka.", "Ktoś w tym miasteczku wiedział, czego się spodziewać."]},
	"satchel": {"name": "Torba na ramię", "about": "Dwa dodatkowe miejsca w ekwipunku.", "look": ["Płócienna torba na długim pasku. Pachnie mydłem."]},
	"backpack": {"name": "Plecak", "about": "Dwa dodatkowe miejsca w ekwipunku.", "look": ["Płócienny plecak ze skórzaną klapą."]},
	"bottle": {"name": "Butelka whisky", "about": "Krzepi i rozgrzewa, ale potem szumi w głowie.",
		"look": ["Ciemne szkło i pożółkła etykieta. Pod korkiem chlupocze jeszcze sporo.", "Brat nigdy nie pił. Reszta miasteczka chyba nadrabiała za niego."]},
	"molotov": {"name": "Koktajl Mołotowa", "short": "Koktajl", "about": "Butelka z bandażem w szyjce. Rzuć i odejdź.",
		"look": ["Bandaż wciśnięty w szyjkę nasiąkł alkoholem. Wystarczy iskra.", "Rozbije się o pierwszą rzecz, której dotknie. Lepiej, żebym nie stał obok."]},
	"pen": {"name": "Pióro", "about": "Zapis w zeszycie zużywa jedno pióro.",
		"look": ["Gęsie pióro z zaostrzoną stalówką. Wystarczy na jeden wpis."]},
	"crowbar": {"name": "Łom", "about": "Otworzy to, czego nie otworzy klucz.",
		"look": ["Stary łom z odpryskami czerwonej farby.", "Na zagiętym końcu zaschło coś ciemnego. To nie rdza."]},
	"shop_key": {"name": "Klucz do sklepu", "about": "Na sznurku wisi kartonik z napisem.",
		"look": ["Zwykły żelazny klucz. Na kartoniku ktoś napisał: „SKLEP”.", "Pismo brata. Poznałbym je wszędzie."]},
	"barn_key": {"name": "Klucz do stodoły", "about": "Kuty klucz od kłódki, ze słomą w kółku.",
		"look": ["Ciężki, kowalska robota. W kółko wplątało się kilka źdźbeł słomy.", "Pachnie mięsem. Długo musiał wisieć między połciami."]},
	"clock_hand": {"name": "Wskazówka zegara", "about": "Duża wskazówka od zegara szafkowego.",
		"look": ["Czarna stalowa wskazówka z mosiężną tulejką.", "Pokazywała minuty. Zegar bez niej nie zna całej prawdy."]},
	"medal": {"name": "Medalion", "about": "Jeden z trzech. Krzyż jest odwrócony.", "look": ["Ciężki krążek z brązu. Pośrodku krzyż, głową w dół.", "Na odwrocie wyryto trzy koła, takie same jak na klapie pod wieżą."]},
	"church_key": {"name": "Klucz do kościoła", "about": "Mosiężny, z uchwytem w kształcie krzyża.",
		"look": ["Ciężki mosiężny klucz. Uchwyt tworzą trzy kółka ułożone w krzyż.", "Jest ciepły, chociaż leżał w zimnym pokoju."]},
	"town_hall_key": {"name": "Klucz do ratusza", "short": "Kl. ratusza", "about": "Ciężki, z herbem miasteczka na uchwycie.",
		"look": ["Na uchwycie jest herb Salt Town: kilof i trzy koła.", "W zębach klucza siedzi sól, jakby zamek dawno nie był używany."]},
	"foreman_key": {"name": "Klucz z numerem 16", "short": "Klucz 16", "about": "Do domu za mostkiem.",
		"look": ["Prosty żelazny klucz z mosiężną blaszką. Na blaszce wybito „16”.", "Dom za mostkiem. Mieszkał tam sztygar Gawron."]},
	"mayor_key": {"name": "Klucz do kraty", "short": "Klucz kraty", "about": "Mały mosiężny kluczyk. Krata w domu burmistrza.",
		"look": ["Kluczyk z papierową zawieszką. Jest na niej jedno słowo: „krata”.", "Burmistrz zamknął schody w swoim domu, a klucz zostawił tutaj."]},
	"cutters": {"name": "Nożyce do łańcuchów", "short": "Nożyce", "about": "Przetną łańcuch, ale nie grubą kłódkę.",
		"look": ["Długie ramiona z czerwonymi rączkami i krótkie, stępione szczęki.", "Wystarczą na jeden porządny łańcuch. Więcej nie wytrzymają."]},
	"gear": {"name": "Koło zegara", "short": "Koło", "about": "Mosiężne koło z wieży. Brakuje mu osi.",
		"look": ["Duże mosiężne koło zębate. Leżało w soli, a nie zaśniedziało.", "Pośrodku jest okrągły otwór. Coś musi go trzymać."]},
	"axle": {"name": "Oś", "about": "Stalowa oś z zegara na wieży.",
		"look": ["Gładki stalowy wałek, na końcach zwężony. Pachnie oliwą.", "W połowie ma rowek. Tu siedziało koło."]},
	"rope": {"name": "Kłębek liny", "short": "Lina", "about": "Mocna konopna lina z większej stodoły.",
		"look": ["Kilkanaście metrów konopnej liny, przewiązanej w połowie.", "Pachnie smołą i sianem. Utrzyma dorosłego człowieka."]},
	"hay_hook": {"name": "Hak do bel", "short": "Hak", "about": "Stalowy hak z drewnianym uchwytem.",
		"look": ["Hak do przerzucania bel siana. Kolec wchodzi we wszystko.", "Uchwyt kończy się żelaznym uchem."]},
	"rope_hook": {"name": "Lina z hakiem", "about": "Zaczepi się o poręcz albo o kratę.",
		"look": ["Hak siedzi na końcu liny, zawiązany na pięć zwojów.", "Wystarczy dobrze rzucić."]},
	"guest_key": {"name": "Klucz z krzyżykiem", "short": "Kl. krzyżyk", "about": "Mały, od zwykłych drzwi. Leżał na ołtarzu.",
		"look": ["Mały żelazny klucz, a na sznurku drewniany krzyżyk.", "Ksiądz musiał nosić go razem z różańcem. Pasuje raczej do pokoju niż do kościoła."]},
	"crank": {"name": "Korba", "about": "Z czworokątnym gniazdem. Pasuje do trzpienia zaworu.",
		"look": ["Ciężkie żelazne ramię z drewnianym uchwytem. Gniazdo jest czworokątne.", "Uchwyt jest wytarty z jednej strony. Ktoś kręcił nią często."]},
	"maid_key": {"name": "Klucz do pokoju służby", "short": "Kl. służby", "about": "Mały, z haftowaną tasiemką.",
		"look": ["Mały klucz na czerwonej tasiemce. Ktoś wyhaftował na niej jedno słowo: „służba”.", "Pokój służby w willi. Gospodyni wróciła do domu, a klucza nie oddała."]},
	"villa_key": {"name": "Klucz do willi", "about": "Długi, z czarnego żelaza. Jest zimny i mokry.",
		"look": ["Długi klucz z czarnego żelaza. Na uchwycie osiadł zielony nalot.", "Doktor miał go w kieszeni. Ojciec z willi nie zdążył go sobie odebrać."]},
	"study_key": {"name": "Klucz do gabinetu", "short": "Kl. gabinetu", "about": "Mosiężny, z uchwytem jak poroże. Owinięty czarną nicią.",
		"look": ["Ciężki mosiężny klucz, a uchwyt odlano w kształt poroża.", "Nić jest ta sama co na maszynie. Ktoś schował go tam, gdzie ojciec nigdy nie zaglądał."]},
	"hatch_pole": {"name": "Drążek", "about": "Długi, z mosiężnym hakiem. Do klapy w suficie.",
		"look": ["Kij prawie dwumetrowy, a na końcu hak zagięty do środka.", "Drewno wytarło się w dwóch miejscach. Ktoś wchodził na górę często."]},
	"case_key": {"name": "Mały kluczyk", "about": "Mosiężny, na niebieskiej wstążce do włosów.",
		"look": ["Malutki kluczyk, mniejszy od palca. Do drzwi jest za mały.", "Wstążka jest dziecięca. Ktoś zabrał go ojcu i schował tam, gdzie on nie wchodzi."]},
	"cellar_key": {"name": "Klucz do piwnicy", "short": "Kl. piwnicy", "about": "Żelazny i ciężki. Zęby są wytarte od używania.",
		"look": ["Żelazny klucz bez ozdób. Jest wytarty do blasku, jakby używano go co noc.", "W zębach zostały białe ziarenka. To sól."]},
	"father_doll": {"name": "Lalka ojca", "about": "Drewniana, w czarnym surduciku, z prawdziwym paskiem.",
		"look": ["Lalka z drewna, ubrana w czarny surducik. Pasek jest z prawdziwej skóry.", "Nie ma twarzy. Nikt jej nie starł, po prostu nigdy jej nie narysowano."]},
	"bell_heart": {"name": "Serce dzwonka", "short": "Serce dzw.", "about": "Metalowy bijak, owinięty szmatką, żeby nie brzęknął.",
		"look": ["Mały żelazny bijak z uchem do zawieszenia.", "Szmatka jest zawiązana starannie. Komuś zależało, żeby ten dzwonek już nigdy nie zadzwonił."]},
	"clockwork": {"name": "Koło na osi", "about": "Pasuje do mechanizmu na wieży ratusza.",
		"look": ["Koło siedzi na osi i nie ma prawa się ruszyć.", "Tego brakuje zegarowi na wieży ratusza."]},
}
const AMMO := {"ammo": "revolver", "shells": "shotgun", "slugs": "rifle"}  # naboje: broń
const REEL := 24          # tyle klatek mają drzwi_*.png i zegar_skrytka.png
const CLOCK_START := 600  # dziesiąta zero zero
const CLOCK_ANSWER := 187 # trzecia siedem
## Środki znaczków i pieców na obrazkach z tools/blender/boards.py, które wypisuje te liczby.
static var TAG_CELLS: Array = range(14).map(func(i: int) -> Vector2: return Vector2(40 + i % 7 * 40, 97.7 if i < 7 else 159.2))
static var FURNACE_CELLS: Array = range(12).map(func(i: int) -> Vector2: return Vector2(43.1 + i % 6 * 46.76, 112.6 if i < 6 else 172.9))
const CASKET_CELLS := [Vector2(69, 121), Vector2(160, 121), Vector2(251, 121)]
const RED_PENCIL := Color(0.76, 0.03, 0.09)
const SIZE_OF_SIGNS := 10
const WRITING := 0.05  # sekundy na jedną literę podpisu na mapie
const PLAN_SCALE := 4.3              # piksele na metr na planie willi i miejsce jej progu, tak jak w tools/ui/plan_willi.py
const PLAN_ZERO := Vector2(119, 199)
const MAP_VIEW := Rect2(170, 38, 1380, 1035)  # wycinek mapy z Minecrafta widoczny na assets/ui/mapa.png

var console: Console  # gdy jest otwarta, klawisze należą do niej
var modal := false
var puzzle := false  # zagadka na ekranie czeka na ruch gracza

var _ecg: Control
var _ecg_box := Rect2()


func _init() -> void:
	size = SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE


const FORWARD := 16.0  # tyle razy szybciej mija pomijana scenka
var _curtain: ColorRect
var _pace := [1.0, 8]
var _remind := 0.0


func pressed(action: String) -> bool:
	return (Input.is_action_just_pressed(action) or action == "cancel" and Input.is_action_just_pressed("pause")) and not (console and console.is_open)


func frame() -> void:
	await get_tree().process_frame


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


## Zwykły tekst. Do nagłówków, nazw i menu służy title().
func label(parent: Node, text: String, rect: Rect2, color := CREAM, align := HORIZONTAL_ALIGNMENT_LEFT, height := 12) -> Label:
	var l := _write(parent, text, rect, TEXT, height, color, align)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_constant_override("line_spacing", -2)
	l.size = rect.size  # długi tekst rozepchnął pole, zanim zaczął się łamać, i wyśrodkowany uciekał w prawo
	return l


## Długi opis zmniejsza się tak, żeby cały zmieścił się w polu.
func fit(l: Label, room: Vector2, height := 12) -> void:
	for size in range(height, 7, -1):
		l.add_theme_font_size_override("font_size", size)
		l.size = Vector2(room.x, 0)
		if l.get_line_count() * (l.get_line_height() - 2) <= room.y:
			break
	l.size = room


func title(parent: Node, text: String, rect: Rect2, height := 14, color := CREAM, align := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	return _write(parent, text, rect, HEAD, height, color, align)


func _write(parent: Node, text: String, rect: Rect2, font: Font, height: int, color: Color, align: HorizontalAlignment) -> Label:
	var l := Label.new()
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", height)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	l.text = Game.keys(text)
	if l.text != text:
		var renew := func() -> void: l.text = Game.keys(text)
		Game.device_changed.connect(renew)
		l.tree_exiting.connect(func() -> void: Game.device_changed.disconnect(renew))
	l.horizontal_alignment = align
	l.position = rect.position
	l.size = rect.size
	parent.add_child(l)
	return l


## Okno w żelaznej ramce.
func panel(rect: Rect2, parent: Node = self) -> Control:
	var p := Control.new()
	p.position = rect.position
	p.size = rect.size
	parent.add_child(p)
	_nine(p, "res://assets/ui/ramka.png", rect.size, 16)
	return p


## Grafika rozciągana jak dziewięć pól, narysowana w dwukrotnej rozdzielczości.
func _nine(parent: Node, path: String, area: Vector2, margin: int) -> NinePatchRect:
	var n := NinePatchRect.new()
	n.texture = load(path)
	n.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	n.patch_margin_left = margin
	n.patch_margin_right = margin
	n.patch_margin_top = margin
	n.patch_margin_bottom = margin
	n.scale = Vector2(0.5, 0.5)
	n.size = area * 2.0
	parent.add_child(n)
	return n


## Gładki ciemny pasek, na przykład na mapie.
func strip(rect: Rect2, color := Color(0.05, 0.035, 0.025, 0.92)) -> ColorRect:
	var r := ColorRect.new()
	r.color = color
	r.position = rect.position
	r.size = rect.size
	add_child(r)
	return r


## Obrazek na zadanym polu, wygładzony. Bez pola zajmuje cały ekran.
func art(parent: Node, path: String, rect := Rect2(Vector2.ZERO, SIZE)) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load(path)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	t.position = rect.position
	t.size = rect.size
	parent.add_child(t)
	return t


## Przyciemniony ekran z oknem i nagłówkiem. Zwalnia się go w całości.
func window(heading: String, rect: Rect2, shade := 0.62) -> ColorRect:
	var root := black()
	root.color = Color(0, 0, 0, shade)
	panel(rect, root)
	title(root, heading, Rect2(rect.position + Vector2(0, 7), Vector2(rect.size.x, 22)), 17, RED, HORIZONTAL_ALIGNMENT_CENTER)
	_rule(root, Vector2(rect.get_center().x, rect.position.y + 31), rect.size.x - 60)
	return root


## Cienka linia pod nagłówkiem, zanikająca na końcach.
func _rule(parent: Node, middle: Vector2, width: float) -> void:
	var line := Control.new()
	parent.add_child(line)
	line.draw.connect(func() -> void:
		for side: float in [-1.0, 1.0]:
			line.draw_polyline_colors(PackedVector2Array([middle, middle + Vector2(side * width / 2.0, 0)]), PackedColorArray([Color(0.62, 0.55, 0.42, 0.7), Color(0.62, 0.55, 0.42, 0.0)]), 0.7)
		line.draw_colored_polygon(PackedVector2Array([middle + Vector2(-2.5, 0), middle + Vector2(0, -2.5), middle + Vector2(2.5, 0), middle + Vector2(0, 2.5)]), Color(0.55, 0.10, 0.08)))


## Mały trójkąt: dalszy ciąg tekstu albo listy.
func _tip(parent: Node, at: Vector2, way := Vector2.DOWN, color := RED) -> Control:
	var tip := Control.new()
	tip.position = at
	parent.add_child(tip)
	var side := way.orthogonal() * 3.5
	tip.draw.connect(func() -> void: tip.draw_colored_polygon(PackedVector2Array([side - way * 2.0, way * 3.0, -side - way * 2.0]), color))
	return tip


## Czerwona obwódka, która płynnie przechodzi na wybrane pole.
func _marker(parent: Node, rect: Rect2) -> Control:
	var m := Control.new()
	m.position = rect.position
	m.size = rect.size
	parent.add_child(m)
	_nine(m, "res://assets/ui/wybor.png", rect.size + Vector2(8, 8), 24).position = Vector2(-4, -4)
	return m


func _aim(marker: Control, rect: Rect2, color := Color(1.0, 0.16, 0.11)) -> void:
	var k := 1.0 - exp(-get_process_delta_time() * 32.0)
	marker.position = marker.position.lerp(rect.position, k)
	marker.size = marker.size.lerp(rect.size, k)
	(marker.get_child(0) as Control).size = (marker.size + Vector2(8, 8)) * 2.0
	marker.modulate = color * (0.86 + 0.14 * sin(Time.get_ticks_msec() / 170.0))
	marker.modulate.a = 1.0


func picture(parent: Node, path: String, at: Vector2) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load(path)
	t.position = at
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	parent.add_child(t)
	return t


func black() -> ColorRect:
	var r := ColorRect.new()
	r.color = Color.BLACK
	r.size = SIZE
	add_child(r)
	return r


func _type(l: Label) -> void:
	var total := l.text.length()
	var shown := 0.0
	var last := 0
	l.visible_characters = 0
	while l.visible_characters < total:
		await frame()
		shown += get_process_delta_time() * TEXT_SPEED
		if pressed("action") or pressed("cancel"):
			shown = total
		l.visible_characters = mini(int(shown), total)
		if l.visible_characters >= last + 3:
			last = l.visible_characters
			Sfx.play("text")


## Okno tekstu na dole ekranu, strona po stronie.
func say(pages: Array) -> void:
	if skipping():
		return
	modal = true
	await frame()
	var p := panel(Rect2(10, 178, 300, 56))
	var l := label(p, "", Rect2(12, 5, 276, 46))
	var arrow := _tip(p, Vector2(286, 45))
	for page: String in pages:
		l.text = Game.keys(page)
		arrow.visible = false
		await _type(l)
		var t := 0.0
		await frame()
		while not (pressed("action") or pressed("cancel")):
			t += get_process_delta_time()
			arrow.visible = fmod(t, 0.7) < 0.4
			await frame()
	p.queue_free()
	await frame()
	modal = false


## Pytanie Tak / Nie w oknie tekstu.
## yes: która odpowiedź jest zaznaczona na początku.
func ask(question: String, yes := true) -> bool:
	modal = true
	await frame()
	var p := panel(Rect2(10, 178, 300, 56))
	var l := label(p, question, Rect2(12, 5, 276, 32))
	await _type(l)
	var a := title(p, "TAK", Rect2(66, 34, 70, 16), 13, CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	var b := title(p, "NIE", Rect2(164, 34, 70, 16), 13, CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	var arrow := _tip(p, Vector2(76, 44), Vector2.RIGHT)
	while true:
		arrow.position.x = 76 if yes else 174
		a.modulate = Color.WHITE if yes else FAINT
		b.modulate = FAINT if yes else Color.WHITE
		await frame()
		if pressed("left") or pressed("right"):
			yes = not yes
			Sfx.play("ui_move")
		elif pressed("cancel"):
			yes = false
			break
		elif pressed("action"):
			break
	Sfx.play("ui_ok" if yes else "ui_back")
	p.queue_free()
	await frame()
	modal = false
	return yes


## Dokument na papierze, strzałki przewracają strony.
## drawn: obrazek z assets/ui, który leży na pierwszej stronie zamiast tekstu.
func read(heading: String, pages: Array, bloody := false, drawn := "") -> void:
	modal = true
	await frame()
	var shade := black()
	shade.color = Color(0, 0, 0, 0.8)
	var sheet := art(shade, "res://assets/ui/papier.png", Rect2(26, 2, 268, 236))
	sheet.stretch_mode = TextureRect.STRETCH_SCALE
	sheet.pivot_offset = sheet.size / 2.0
	sheet.rotation = 0.03
	sheet.modulate.a = 0.0
	var slide := sheet.create_tween().set_parallel().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	slide.tween_property(sheet, "modulate:a", 1.0, 0.18)
	slide.tween_property(sheet, "rotation", 0.0, 0.25)
	if bloody:
		_bleed_on(sheet)
	_on_paper(title(sheet, heading, Rect2(16, 15, 226, 18), 13, Color(0.42, 0.05, 0.03), HORIZONTAL_ALIGNMENT_CENTER))
	var l := typed(sheet, "", Rect2(24, 38, 214, 164))
	var sketch := picture(sheet, "res://assets/ui/%s.png" % drawn, Vector2(27, 40)) if drawn else null
	var n := _on_paper(title(sheet, "", Rect2(16, 204, 226, 16), 11, Color(0.32, 0.22, 0.12), HORIZONTAL_ALIGNMENT_CENTER))
	var i := 0
	while true:
		l.text = pages[i]
		if sketch:
			sketch.visible = i == 0
		n.text = "‹  %d / %d  ›" % [i + 1, pages.size()] if pages.size() > 1 else ""
		await frame()
		if pressed("cancel") or pressed("inventory"):
			break
		if pressed("left") and i > 0:
			i -= 1
			Sfx.play("page")
		elif pressed("right") or pressed("action"):
			if i + 1 < pages.size():
				i += 1
				Sfx.play("page")
			elif pressed("action"):
				break
	Sfx.play("ui_back")
	shade.queue_free()
	await frame()
	modal = false


## Plamy krwi na kartce, zawsze w tych samych miejscach. Pismo zostaje czytelne.
func _bleed_on(sheet: Control) -> void:
	var over := Control.new()
	over.size = sheet.size
	sheet.add_child(over)
	for b: Array in [[206, 196, 92, 0.3, 0.82], [180, 200, 40, 1.9, 0.7], [30, 204, 58, 2.6, 0.75], [234, 34, 50, 4.0, 0.7], [18, 40, 26, 5.1, 0.6], [92, 222, 22, 0.9, 0.6], [240, 128, 20, 2.2, 0.55]]:
		var t := art(over, "res://assets/ui/blood.png", Rect2(b[0] - b[2] / 2.0, b[1] - b[2] / 2.0, b[2], b[2]))
		t.pivot_offset = t.size / 2.0
		t.rotation = b[3]
		t.modulate = Color(0.62, 0.05, 0.04, b[4])
	var drag := art(over, "res://assets/ui/smuga.png", Rect2(104, 158, 140, 28))
	drag.rotation = 0.42
	drag.modulate = Color(0.50, 0.04, 0.03, 0.38)


## Zmniejsza napis, aż zmieści się w podanej szerokości.
func _shrink(l: Label, height: int, width: float) -> void:
	while height > 6 and l.get_theme_font("font").get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, height).x > width:
		height -= 1
	l.add_theme_font_size_override("font_size", height)


## Pismo maszynowe na papierze.
func typed(parent: Node, text: String, rect: Rect2, height := 10) -> Label:
	var l := _on_paper(_write(parent, text, rect, TYPE, height, Color(0.11, 0.075, 0.05), HORIZONTAL_ALIGNMENT_LEFT))
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_constant_override("line_spacing", 0)
	return l


func _on_paper(l: Label) -> Label:
	l.add_theme_color_override("font_shadow_color", Color.TRANSPARENT)
	return l


## Podniesienie przedmiotu: obraca się w ramce, a pod nim pytanie jak w Resident Evil.
func offer(item: String, amount: int) -> bool:
	if not Game.fits(item):
		await no_room(item)
		return false
	var box := panel(Rect2(84, 48, 152, 116))
	var glow := art(box, "res://assets/ui/poswiata.png", Rect2(4, 4, 144, 108))
	glow.modulate = Color(0.55, 0.62, 0.70, 0.5)
	_turntable(box, item, Rect2(8, 7, 136, 102))
	box.modulate.a = 0.0
	box.create_tween().tween_property(box, "modulate:a", 1.0, 0.2)
	var what: String = ITEMS[item]["name"] + (" x%d" % amount if amount > 1 else "")
	var yes := await ask("%s.\nWziąć?" % what)
	box.queue_free()
	if yes:
		Sfx.play("pickup")
	return yes


## Pełny ekwipunek: mówi, czego nie da się zabrać i co z tym zrobić.
func no_room(item: String) -> void:
	await say(["%s. Nie mam gdzie tego schować." % ITEMS[item]["name"],
		("Mogę coś zużyć albo zostawić w kufrze, w pokoju służby." if Game.flags.get("maids_trunk", false) else "Mogę coś zużyć albo zostawić w kufrze, w domu przy kościele.") if Game.flags.get("trunk", false) else "Najpierw muszę coś zużyć, z czymś połączyć albo gdzieś zostawić."])


## Gdzie leży k-te miejsce ekwipunku: osiem pierwszych w dwóch kolumnach, a dokładane po kolei w trzeciej, więc nic się wtedy nie przesuwa.
static func cell_of(k: int) -> Vector2i:
	return Vector2i(k % 2, floori(k / 2.0)) if k < Game.POCKETS else Vector2i(2, k - Game.POCKETS)


## Odwrotnie: numer miejsca w danej kratce albo -1, gdy jest zaślepiona.
static func pocket_at(c: Vector2i) -> int:
	var k := c.y * 2 + c.x if c.x < 2 else Game.POCKETS + c.y
	return k if k < Game.pockets else -1


## Przynitowane blachy na miejscach, których ekwipunek jeszcze nie ma.
func _sealed(parent: Node, path: String, spot: Callable) -> void:
	for y in 4:
		if pocket_at(Vector2i(2, y)) < 0:
			var r: Rect2 = spot.call(Vector2i(2, y))
			art(parent, path, r.grow(1.0))


## Przedmiot, który sam się obraca. turn["at"] to numer klatki, turn["speed"] ile klatek na sekundę.
func _turntable(parent: Node, item: String, rect: Rect2) -> Dictionary:
	const TURNS := 24
	const FRAME := Vector2(320, 240)
	var turn := {"at": 0.0, "speed": 9.0}
	var sheet := AtlasTexture.new()
	sheet.atlas = load("res://assets/items/%s_obrot.png" % item)
	sheet.region = Rect2(Vector2.ZERO, FRAME)
	var view := art(parent, "res://assets/ui/poswiata.png", rect)
	view.texture = sheet
	var step := func() -> void:
		turn["at"] += view.get_process_delta_time() * turn["speed"]
		var k := posmod(int(turn["at"]), TURNS)
		sheet.region = Rect2(Vector2(k % 6, k / 6) * FRAME, FRAME)
	get_tree().process_frame.connect(step)
	view.tree_exiting.connect(func() -> void: get_tree().process_frame.disconnect(step))
	return turn


## Pionowe menu na podanym polu. Zwraca indeks albo -1 po anulowaniu. entries zwraca aktualne napisy:
## "NAZWA" albo "NAZWA|wartość", a przy "NAZWA|=7" wartość rysuje się jako pasek od 0 do 10.
func menu(entries: Callable, area: Rect2, start := 0, cancellable := true, on_side := Callable(), centered := true, height := 15) -> int:
	modal = true
	var box := Control.new()
	add_child(box)
	var smear := art(box, "res://assets/ui/smuga.png", Rect2(area.position, Vector2(area.size.x, height * 1.35)))
	smear.stretch_mode = TextureRect.STRETCH_SCALE
	var rows: Array[Dictionary] = []
	var i := start
	var pitch := height + 4.0
	var side_by := HORIZONTAL_ALIGNMENT_CENTER if centered else HORIZONTAL_ALIGNMENT_LEFT
	await frame()
	var first := true
	while true:
		var names: Array = entries.call()
		while rows.size() < names.size():
			var at := Rect2(area.position.x + (0.0 if centered else 12.0), area.position.y + rows.size() * pitch, area.size.x - (0.0 if centered else 12.0), pitch)
			var gauge := Control.new()
			gauge.position = Vector2(area.end.x - 92.0, at.position.y + pitch * 0.32)
			box.add_child(gauge)
			var row := {"name": title(box, "", at, height, CREAM, side_by), "value": title(box, "", Rect2(at.position, at.size - Vector2(8, 0)), height, GOLD, HORIZONTAL_ALIGNMENT_RIGHT), "gauge": gauge, "level": 0}
			gauge.draw.connect(func() -> void:
				for k in 10:
					gauge.draw_rect(Rect2(k * 8.5, 0, 6.5, pitch * 0.42), GOLD if k < row["level"] else Color(0.25, 0.24, 0.22)))
			rows.append(row)
		var target := area.position.y + i * pitch + height * 0.10
		smear.position.y = target if first else lerpf(smear.position.y, target, 1.0 - exp(-get_process_delta_time() * 30.0))
		smear.modulate.a = 0.88 + 0.12 * sin(Time.get_ticks_msec() / 260.0)
		for k in names.size():
			var parts: PackedStringArray = String(names[k]).split("|")
			var value := parts[1] if parts.size() > 1 else ""
			rows[k]["name"].text = parts[0]
			rows[k]["value"].text = "" if value.begins_with("=") or value == "" else "‹ %s ›" % value
			rows[k]["gauge"].visible = value.begins_with("=")
			rows[k]["level"] = value.trim_prefix("=").to_int()
			rows[k]["gauge"].queue_redraw()
			for part: String in ["name", "value", "gauge"]:
				rows[k][part].modulate = Color(1.12, 1.10, 1.04) if k == i else FAINT
		first = false
		await frame()
		var step := int(pressed("back")) - int(pressed("forward"))
		var side := int(pressed("right")) - int(pressed("left"))
		if step != 0:
			i = posmod(i + step, names.size())
			Sfx.play("ui_move")
		elif side != 0 and on_side.is_valid():
			on_side.call(i, side)
			Sfx.play("ui_move")
		elif cancellable and pressed("cancel"):
			Sfx.play("ui_back")
			i = -1
			break
		elif pressed("action"):
			Sfx.play("ui_ok")
			break
	box.queue_free()
	await frame()
	modal = false
	return i


## Krótki napis u góry ekranu, nie zatrzymuje gry.
func toast(text: String) -> void:
	for old in get_tree().get_nodes_in_group("toast"):
		old.queue_free()
	var lines := text.split("\n")
	var band := art(self, "res://assets/ui/poswiata.png", Rect2(30, 2, 260, 20 + lines.size() * 13))
	band.stretch_mode = TextureRect.STRETCH_SCALE
	band.add_to_group("toast")
	band.self_modulate = Color(0, 0, 0, 0.75)
	title(band, lines[0], Rect2(0, 6, 260, 18), 14, CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	if lines.size() > 1:
		label(band, lines[1], Rect2(0, 22, 260, 16), DIM, HORIZONTAL_ALIGNMENT_CENTER)
	band.modulate.a = 0.0
	var t := band.create_tween()
	t.tween_property(band, "modulate:a", 1.0, 0.4)
	t.tween_interval(2.8)
	t.tween_property(band, "modulate:a", 0.0, 0.8)
	t.tween_callback(band.queue_free)


## Mapa miasteczka. Podpis budynku Marek dopisuje dopiero wtedy, gdy do niego podejdzie.
func town_map(player_at: Vector2, player_yaw: float) -> void:
	modal = true
	Sfx.play("ui_ok")
	var sheet := picture(self, "res://assets/ui/mapa.png", Vector2.ZERO)
	var k := SIZE.x / MAP_VIEW.size.x
	var known: Array = Story.PLACES.keys().filter(func(n: int) -> bool: return Game.flags.get("place_%d" % n, false))
	_draw_marks(sheet, k)
	var me := Control.new()
	me.position = (player_at - MAP_VIEW.position) * k
	me.draw.connect(func() -> void: _arrow(me, player_yaw))
	sheet.add_child(me)
	var pin := Control.new()  # podkreślenie podpisu, którego opis gracz właśnie czyta na dole
	pin.draw.connect(func() -> void: pin.draw_polyline([Vector2(-9, 0.4), Vector2(-2, -0.4), Vector2(9, 0.2)], RED_PENCIL, 1.4))
	pin.visible = false
	sheet.add_child(pin)
	var bar := strip(Rect2(0, 220, 320, 20))
	var text := label(bar, "", Rect2(6, 1, 230, 16))
	label(bar, "%d/%d" % [known.size(), Story.PLACES.size()], Rect2(240, 1, 74, 16), DIM, HORIZONTAL_ALIGNMENT_RIGHT)
	var at := -1
	var t := 0.0
	await frame()
	while not (pressed("cancel") or pressed("map") or pressed("action") or pressed("inventory")):
		var step := int(pressed("right") or pressed("back")) - int(pressed("left") or pressed("forward"))
		if step != 0 and not known.is_empty():
			at = posmod(at + step, known.size()) if at >= 0 else (0 if step > 0 else known.size() - 1)
			Sfx.play("ui_move")
		text.text = "SALT TOWN" if at < 0 else "%s: %s" % [Story.PLACES[known[at]]["name"], Story.place_state(known[at])]
		text.size.x = 250
		t += get_process_delta_time()
		me.visible = fmod(t, 0.8) < 0.55
		pin.visible = at >= 0 and fmod(t, 0.5) < 0.36
		if at >= 0:
			pin.position = (Story.PLACES[known[at]]["map"] - MAP_VIEW.position) * k + Vector2(0, 4.0 + 3.0 * Story.sign_of(known[at]).count("\n"))
		await frame()
	Sfx.play("ui_back")
	sheet.queue_free()
	bar.queue_free()
	await frame()
	modal = false


## Plan willi znaleziony na parterze. Strzałki zmieniają piętro. Pokoje, w których Marek był, są jaśniejsze, a zamknięte drzwi skreślone na czerwono.
## Zaczyna się na piętrze, na którym stoi Marek. at to jego miejsce w metrach od progu willi, na wschód i na północ.
func villa_plan(floor_id: String, at: Vector2, yaw: float) -> void:
	modal = true
	Sfx.play("ui_ok")
	var floors: Array = Villa.plan()["floors"]
	var home := 0
	for i in floors.size():
		if floors[i]["id"] == floor_id:
			home = i
	var view := [home]  # które piętro widać; w tablicy, żeby rysująca funkcja widziała zmiany
	var spot := func(x: float, y: float) -> Vector2: return PLAN_ZERO + Vector2(x, -y) * PLAN_SCALE
	var sheet := picture(self, "res://assets/ui/plan_%s.png" % floor_id, Vector2.ZERO)
	var page := Control.new()
	sheet.add_child(page)
	page.draw.connect(func() -> void:
		var f: Dictionary = floors[view[0]]
		for r: Dictionary in f["rooms"]:
			if Game.flags.get(Villa.been(f["id"], r), false):
				var a: Vector2 = spot.call(r["rect"][0], r["rect"][3])
				var b: Vector2 = spot.call(r["rect"][2], r["rect"][1])
				page.draw_rect(Rect2(a, b - a).grow(-1.2), Color(0.98, 0.86, 0.52, 0.34))
		for r: Dictionary in f["rooms"]:
			if r.has("name"):
				var middle: Array = r.get("at", [(r["rect"][0] + r["rect"][2]) / 2.0, (r["rect"][1] + r["rect"][3]) / 2.0])
				_handwriting(page, r["name"], spot.call(middle[0], middle[1]), 99, Color(0.08, 0.07, 0.16) if Game.flags.get(Villa.been(f["id"], r), false) else Color(0.30, 0.23, 0.18))
		for d: Array in f["doors"]:
			if d.size() > 3 and Game.flags.get("tried_" + d[3], false) and not Game.flags.get(d[4], false):
				var c: Vector2 = spot.call(d[0], d[1])
				for k: Array in [[Vector2(-3.4, -3.0), Vector2(3.2, 3.2)], [Vector2(3.4, -3.2), Vector2(-3.0, 3.0)]]:
					page.draw_line(c + k[0], c + k[1], Color(0.78, 0.05, 0.03), 1.6)
		for i in floors.size():  # przekrój domu z boku: które piętro widać i na którym stoi Marek
			var level := Rect2(226, 12 + i * 8, 24 if i < 3 else 20, 7)
			page.draw_rect(level, Color(0.95, 0.75, 0.2, 0.75) if i == view[0] else Color(0.24, 0.17, 0.12, 0.25))
			page.draw_rect(level, Color(0.16, 0.11, 0.08), false, 1.0)
			if i == home:
				page.draw_circle(level.get_center(), 1.8, Color(0.62, 0.05, 0.03)))
	var heading := title(sheet, "", Rect2(14, 10, 190, 20), 16, Color(0.16, 0.11, 0.08))
	var me := Control.new()
	me.position = spot.call(at.x, at.y)
	me.draw.connect(func() -> void: _arrow(me, yaw))
	sheet.add_child(me)
	var bar := strip(Rect2(0, 220, 320, 20))
	var text := label(bar, "", Rect2(6, 1, 180, 16))
	label(bar, "Strzałki: zmiana piętra", Rect2(174, 2, 140, 16), DIM, HORIZONTAL_ALIGNMENT_RIGHT, 10)
	var t := 0.0
	await frame()
	while not (pressed("cancel") or pressed("map") or pressed("action") or pressed("inventory")):
		var step := int(pressed("back") or pressed("right")) - int(pressed("forward") or pressed("left"))
		if step != 0:
			var next := clampi(view[0] + step, 0, floors.size() - 1)
			if next != view[0]:
				view[0] = next
				Sfx.play("page", -6.0)
				sheet.texture = load("res://assets/ui/plan_%s.png" % floors[view[0]]["id"])
				page.queue_redraw()
		heading.text = floors[view[0]]["name"]
		text.text = "WIELKA WILLA" if view[0] != home else "WIELKA WILLA: jestem tutaj"
		t += get_process_delta_time()
		me.visible = view[0] == home and fmod(t, 0.8) < 0.55
		await frame()
	Sfx.play("ui_back")
	sheet.queue_free()
	bar.queue_free()
	await frame()
	modal = false


## Strzałka w miejscu, w którym stoi Marek, zwrócona tam, gdzie on.
func _arrow(me: Control, yaw: float) -> void:
	var f := Vector2(sin(yaw), cos(yaw))
	var side := f.orthogonal()
	me.draw_colored_polygon(PackedVector2Array([f * 6.0, -f * 4.0 + side * 4.0, -f * 4.0 - side * 4.0]), Color(0.08, 0.05, 0.03))
	me.draw_colored_polygon(PackedVector2Array([f * 4.0, -f * 2.8 + side * 2.6, -f * 2.8 - side * 2.6]), Color(0.95, 0.75, 0.2))


## Znaki, które bohater postawił ołówkiem. Te, których jeszcze nie widać było na mapie, rysują się na oczach gracza.
func _draw_marks(sheet: Control, k: float) -> void:
	var page := Control.new()
	sheet.add_child(page)
	var strokes: Array = []  # [punkty, kolor, kiedy zacząć rysować]
	var clock := 0.35
	var news := 0.0  # im więcej nowości naraz, tym szybciej Marek pisze, żeby nie trzeba było czekać
	for n: int in Story.PLACES:
		if Story.signed(n) and n not in Story.LANDMARKS and Game.flags.get("signed_%d" % n, "") != Story.sign_of(n):
			news += Story.sign_of(n).length() * WRITING + 0.1
	for n: int in Story.circles():
		news += 0.0 if Game.flags.get("circled_%d" % n, false) else 0.63
	var pace := minf(1.0, 3.0 / maxf(news, 0.1))
	var rings: Array = []  # [środek pociągnięcia, kolor, kiedy, jak długo, grubość]
	var circles := Story.circles()
	for n: int in circles:  # gruba czerwona kredka: miejsca, o których Marek gdzieś przeczytał
		var fresh: bool = not Game.flags.get("circled_%d" % n, false)
		Game.flags["circled_%d" % n] = true
		var spot: Vector2 = Story.PLACES[n]["map"]
		var size := 1.0
		if Story.CIRCLE_AT.has(n):
			spot = Vector2(Story.CIRCLE_AT[n].x, Story.CIRCLE_AT[n].y)
			size = Story.CIRCLE_AT[n].z
		spot = (spot - MAP_VIEW.position) * k
		var lines := [_circle(spot, n, size)]
		if Story.UNSURE.has(n) and not Game.flags.get(Story.UNSURE[n], false):
			lines.append_array(_question(spot + Vector2(17.5, -9.5)))
		for line: PackedVector2Array in lines:
			var time := (0.55 if line == lines[0] else 0.2) * pace
			if fresh:
				get_tree().create_timer(clock).timeout.connect(func() -> void: Sfx.play("pencil", -4.0, 0.85))
			rings.append([line, Color(RED_PENCIL, 1.0 if circles[n] else 0.34), clock if fresh else -9.0, time, 3.4 * sqrt(size) if line == lines[0] else 2.9])
			clock += time + 0.08 * pace if fresh else 0.0
	var signs: Array = []  # [wiersze, środek, kiedy zacząć pisać, czas jednej litery]
	for n: int in Story.PLACES:
		if not Story.signed(n):
			continue
		var words := Story.sign_of(n)
		var fresh: bool = n not in Story.LANDMARKS and Game.flags.get("signed_%d" % n, "") != words
		Game.flags["signed_%d" % n] = words
		signs.append([words, (Story.PLACES[n]["map"] - MAP_VIEW.position) * k, clock if fresh else -9.0, WRITING * pace])
		if fresh:
			get_tree().create_timer(clock).timeout.connect(func() -> void: Sfx.play("pencil", -5.0, 1.05))
			clock += (words.length() * WRITING + 0.1) * pace
	for id: String in Story.marks:
		var sign: String = Game.flags.get("mark_" + id, "")
		if sign == "":
			continue
		var fresh: bool = Game.flags.get("drawn_" + id, "") != sign
		Game.flags["drawn_" + id] = sign
		var lines: Array
		var ink := Color(0.10, 0.12, 0.30)
		if sign == "puzzle":
			var p: Array = Story.PUZZLES[id]
			lines = _pictogram(p[1], (Story.PLACES[p[0]]["map"] - MAP_VIEW.position) * k + p[3])
			if Game.flags.get(p[2], false):  # po sprawie, więc przekreślone
				ink.a = 0.5
				lines.append([lines[0][0] + Vector2(-2, 9), lines[0][0] + Vector2(12, -3)])
		else:
			var spot: Dictionary = Story.SPOTS.filter(func(s: Dictionary) -> bool: return s["id"] == id)[0]
			var middle: Vector2 = (Story.PLACES[spot["place"]]["map"] - MAP_VIEW.position) * k
			var door: Vector2 = (spot["px"] - MAP_VIEW.position) * k
			var inward := (middle - door).normalized()
			door = middle - inward * maxf(18.0, middle.distance_to(door))  # za kółkiem, żeby podpis został czytelny
			var across := inward.orthogonal()
			if sign == "locked":
				ink = Color(0.78, 0.05, 0.03)
				lines = [[door - across * 6.0 + inward * 0.7, door + across * 1.0 - inward * 0.4, door + across * 6.0 + inward * 0.4], [door + across * 5.0 + inward * 1.3, door - across * 5.0 + inward * 1.0]]
			else:
				var tip := door + inward * 5.0
				lines = [[door - inward * 7.0 + across * 0.6, door - across * 0.5, tip], [tip - inward * 4.5 + across * 3.6, tip, tip - inward * 4.2 - across * 3.8]]
		if fresh:
			var pen := func() -> void: Sfx.play("pencil", -5.0, randf_range(0.95, 1.1))
			get_tree().create_timer(clock).timeout.connect(pen)
		for line: Array in lines:
			strokes.append([PackedVector2Array(line), ink, clock if fresh else -9.0, 0.16, 1.4])
			clock += 0.16 if fresh else 0.0
	var born := Time.get_ticks_msec()
	page.draw.connect(func() -> void:
		var now := (Time.get_ticks_msec() - born) / 1000.0
		for s: Array in rings:
			_crayon(page, _part_of(s[0], clampf((now - s[2]) / s[3], 0.0, 1.0)), s[4], s[1])
		for s: Array in signs:
			_handwriting(page, s[0], s[1], int((now - s[2]) / s[3]))
		for s: Array in strokes:
			var part := clampf((now - s[2]) / s[3], 0.0, 1.0)
			var line: PackedVector2Array = _part_of(s[0], part)
			if line.size() > 1:
				page.draw_polyline(line, Color(0.92, 0.84, 0.66, 0.55 * s[1].a), s[4] + 1.6)
				page.draw_polyline(line, s[1], s[4]))
	get_tree().process_frame.connect(page.queue_redraw)


## Kółko od ręki, jak na mapach w starych horrorach: niedomknięte, z końcem uciekającym na zewnątrz.
func _circle(at: Vector2, seed_: int, scale_ := 1.0) -> PackedVector2Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_ * 7919
	var size := Vector2(rng.randf_range(12.4, 13.4), rng.randf_range(11.6, 12.8)) * scale_
	var from := rng.randf_range(0.0, 0.5)
	var out := PackedVector2Array()
	for i in 49:
		var part := i / 48.0
		var a := from - part * TAU * 0.87
		var wide := 1.0 + 0.16 * smoothstep(0.86, 1.0, part) - 0.05 * sin(part * 7.0 + seed_)
		out.append(at + Vector2(cos(a), sin(a)) * size * wide)
	return out


## Znak zapytania od ręki: haczyk i kropka.
func _question(at: Vector2) -> Array:
	var hook := PackedVector2Array()
	for p: Vector2 in [Vector2(-3.1, -2.6), Vector2(-2.4, -4.6), Vector2(-0.3, -5.6), Vector2(2.1, -4.9), Vector2(3.0, -3.0), Vector2(2.1, -1.0), Vector2(0.5, 0.4), Vector2(0.0, 2.4)]:
		hook.append(at + p * 1.25)
	return [hook, PackedVector2Array([at + Vector2(-0.6, 5.6), at + Vector2(0.2, 6.6), at + Vector2(0.7, 7.6)])]


## Pociągnięcie grubą kredką: szerokość trochę faluje, a na końcach się zwęża.
func _crayon(page: Control, line: PackedVector2Array, width: float, color: Color) -> void:
	var edge: Array = []
	for i in line.size():
		var along := (line[mini(i + 1, line.size() - 1)] - line[maxi(i - 1, 0)]).normalized().orthogonal()
		var rough := 0.88 + 0.12 * sin(i * 1.9 + line[0].x) - (0.35 if i == 0 or i == line.size() - 1 else 0.0)
		edge.append([line[i] + along * width * 0.5 * rough, line[i] - along * width * 0.5 * rough])
	for i in range(1, edge.size()):
		page.draw_primitive([edge[i - 1][0], edge[i][0], edge[i][1], edge[i - 1][1]], [color, color, color, color], [])


## Podpis budynku pismem Marka, wyśrodkowany na budynku. shown to liczba liter, które już zdążył napisać.
func _handwriting(page: Control, words: String, at: Vector2, shown: int, ink := Color(0.08, 0.07, 0.16)) -> void:
	var lines := words.split("\n")
	var y := at.y + 2.4 - (lines.size() - 1) * 3.4
	for line in lines:
		var from := Vector2(at.x - HAND.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE_OF_SIGNS).x / 2.0, y)
		var part := line.left(maxi(shown, 0))
		page.draw_string_outline(HAND, from, part, HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE_OF_SIGNS, 3, Color(0.93, 0.85, 0.67, 0.85))
		page.draw_string(HAND, from, part, HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE_OF_SIGNS, ink)
		shown -= line.length()
		y += 6.8


## Początek łamanej, tak długi jak podana część całości.
func _part_of(line: PackedVector2Array, part: float) -> PackedVector2Array:
	var total := 0.0
	for i in range(1, line.size()):
		total += line[i].distance_to(line[i - 1])
	var left := total * part
	var out := PackedVector2Array()
	if left <= 0.0:
		return out
	out.append(line[0])
	for i in range(1, line.size()):
		var d := line[i].distance_to(line[i - 1])
		out.append(line[i - 1].lerp(line[i], minf(1.0, left / maxf(d, 0.001))))
		left -= d
		if left <= 0.0:
			break
	return out


## Mały rysunek zagadki, o środku w podanym punkcie. Pierwszy punkt pierwszej linii to jego lewy górny róg.
func _pictogram(what: String, at: Vector2) -> Array:
	var ring := func(c: Vector2, r: float, from := 0.0) -> Array:
		return range(9).map(func(i: int) -> Vector2: return at + c + Vector2.from_angle(from + i * TAU / 8.0) * r)
	var path := func(points: Array) -> Array: return points.map(func(p: Array) -> Vector2: return at + Vector2(p[0], p[1]))
	match what:
		"clock":
			return [ring.call(Vector2.ZERO, 5.5, PI * 1.25), path.call([[0, -3.6], [0, 0], [2.8, 1.2]])]
		"ring":  # płyta z kółkiem
			return [path.call([[-6, -3], [6, -3], [6, 4], [-6, 4], [-6, -3]]), ring.call(Vector2(0, 0.5), 2.0)]
		"crate":
			return [path.call([[-5, -4.5], [5, -4.5], [5, 4.5], [-5, 4.5], [-5, -4.5]]), path.call([[-5, -4.5], [5, 4.5]]), path.call([[5, -4.5], [-5, 4.5]])]
		"padlock":
			return [path.call([[-4.5, -0.5], [4.5, -0.5], [4.5, 5.5], [-4.5, 5.5], [-4.5, -0.5]]), path.call([[-2.8, -0.5], [-2.8, -4], [-1, -5.8], [1, -5.8], [2.8, -4], [2.8, -0.5]]), path.call([[0, 1.5], [0, 3.6]])]
		"tags":  # trzy znaczki na haczykach
			return [path.call([[-7, -4], [7, -4]]), ring.call(Vector2(-4.6, 0.6), 2.0), ring.call(Vector2(0, 0.6), 2.0), ring.call(Vector2(4.6, 0.6), 2.0)]
		"gear":
			return [ring.call(Vector2.ZERO, 4.0), ring.call(Vector2.ZERO, 1.4)] + range(8).map(func(i: int) -> Vector2: return Vector2.from_angle(i * TAU / 8.0)).map(func(d: Vector2) -> PackedVector2Array: return PackedVector2Array([at + d * 4.0, at + d * 6.2]))
		"circles":
			return [ring.call(Vector2(-3.2, -2.4), 2.6), ring.call(Vector2(3.2, -2.4), 2.6), ring.call(Vector2(0, 3.0), 2.6)]
	return [path.call([[-5, -4.5], [5, -4.5], [5, 4.5], [-5, 4.5], [-5, -4.5]]), path.call([[-1.7, -4.5], [-1.7, 4.5]]), path.call([[1.7, -4.5], [1.7, 4.5]]), path.call([[-5, 0], [5, 0]])]


# --------------------------------------------------------------- ekwipunek ---
## Zwraca "docs" albo "map", gdy gracz wybrał zakładkę u góry, albo "". Pola zgadzają się z tools/ui/panels.py.
func inventory() -> String:
	const WHITE := Color(0.80, 0.82, 0.84)
	const BLUE := Color(0.22, 0.58, 1.0)
	const BAD := Color(1.0, 0.16, 0.11)
	modal = true
	Sfx.play("ui_ok")
	await frame()
	var root := art(self, "res://assets/ui/ekwipunek.png")
	root.modulate = Color(0.0, 0.0, 0.0)
	root.create_tween().tween_property(root, "modulate", Color.WHITE, 0.16)
	title(root, "EKWIPUNEK", Rect2(8, 4, 102, 18), 14, RED, HORIZONTAL_ALIGNMENT_CENTER)
	var tab := func(k: int) -> Rect2: return Rect2(116 + k * 67, 6, 63, 16)
	var spot := func(c: Vector2i) -> Rect2: return Rect2(116 + c.x * 67, 27 + c.y * 40, 63, 37)
	_sealed(root, "res://assets/ui/zaslepka.png", spot)
	var pens: int = Game.counts.get("pen", 0)
	for t: Array in [[0, "Papiery", str(Game.docs.size()), not Game.docs.is_empty()], [1, "Mapa", "", true], [2, "Pióra", str(pens), pens > 0]]:
		var r: Rect2 = tab.call(t[0])
		title(root, t[1], Rect2(r.position + Vector2(5, -1), r.size), 11, CREAM if t[3] else DIM)
		title(root, t[2], Rect2(r.position + Vector2(0, -1), r.size - Vector2(5, 0)), 11, GOLD if t[3] else DIM, HORIZONTAL_ALIGNMENT_RIGHT)
	root.add_child(Portrait.new(Rect2(10, 29, 98, 94)))
	_ecg = Control.new()
	_ecg_box = Rect2(10, 132, 98, 26)
	_ecg.draw.connect(_draw_ecg)
	root.add_child(_ecg)
	var state := title(root, "", Rect2(12, 130, 94, 14), 10, CREAM, HORIZONTAL_ALIGNMENT_RIGHT)
	var held := title(root, "", Rect2(14, 166, 92, 16), 11)
	var ammo := title(root, "", Rect2(14, 166, 91, 16), 11, GOLD, HORIZONTAL_ALIGNMENT_RIGHT)
	var heading := title(root, "", Rect2(16, 192, 220, 18), 14, GOLD)
	var hint := label(root, "", Rect2(150, 194, 155, 14), DIM, HORIZONTAL_ALIGNMENT_RIGHT, 10)
	var text := label(root, "", Rect2(16, 206, 290, 25))
	var grid := Control.new()
	root.add_child(grid)
	var selected := 0
	var marker := _marker(root, spot.call(cell_of(0)))
	var result := ""
	var rebuild := true
	var joining := ""  # rzecz, do której gracz właśnie szuka pary
	var paired := _marker(root, spot.call(cell_of(0)))
	paired.modulate = WHITE
	var outcome := art(root, "res://assets/items/molotov.png", Rect2(252, 206, 50, 27))
	outcome.visible = false
	paired.visible = false
	while true:
		if rebuild:
			rebuild = false
			for n in grid.get_children():
				n.queue_free()
			for k in Game.items.size():
				_cell(grid, spot.call(cell_of(k)), Game.items[k], Game.counts.get(Game.items[k], 0))
		var c := Game.condition()
		state.text = "ZATRUTY" if Game.poison > 0.0 else "PIJANY" if Game.drunk > 0.0 and c == 0 else ["DOBRY", "UWAGA", "ZAGROŻENIE"][c]
		state.add_theme_color_override("font_color", POISONED if Game.poison > 0.0 else STATE[c])
		held.text = ITEMS[Game.weapon].get("short", ITEMS[Game.weapon]["name"]) if Game.weapon != "" else "Gołe ręce"
		ammo.text = _load_text(Game.weapon)
		var current: String = Game.items[selected] if selected >= 0 and selected < Game.items.size() else ""
		var about: Array = ["", ""]
		if selected >= 0:
			about = [ITEMS[current]["name"], ITEMS[current]["about"]] if current != "" else about
		else:
			about = [["Papiery", "Listy i notatki z miasteczka." if Game.docs else "Teczka jest pusta."], ["Mapa", "Salt Town i wszystko, co na niej zaznaczyłem."],
				["Pióra", ITEMS["pen"]["about"] if pens else "Nie mam czym pisać. Bez pióra nie zapiszę gry."]][-1 - selected]
		var made := Game.recipe(joining, current)
		var match_ok := Game.can_combine(joining, current)
		var color := BAD
		outcome.visible = made != ""
		if joining == "":
			heading.text = about[0]
			text.text = about[1]
		elif current in ["", joining]:
			color = WHITE
			heading.text = ITEMS[joining]["name"]
			text.text = "Z czym to połączyć?"
		else:  # niebieska ramka: da się, czerwona: nie
			color = BLUE if match_ok else BAD
			heading.text = "%s + %s" % [_short(joining), _short(current)]
			text.text = "Tego nie da się ze sobą połączyć."
			if made != "":
				outcome.texture = load("res://assets/items/%s.png" % made)
				text.text = "Powstanie: " + ITEMS[made]["name"] + ("" if match_ok else ", ale nie ma miejsca.")
		_shrink(heading, 14, 286.0 if hint.text == "" else 200.0)
		text.add_theme_color_override("font_color", Color(0.55, 0.78, 1.0) if match_ok else CREAM)
		fit(text, Vector2(290, 25))
		_aim(marker, tab.call(-1 - selected) if selected < 0 else spot.call(cell_of(selected)), color)
		if joining != "":
			hint.text = Game.keys("{act}: połącz") if match_ok else ""
		else:
			hint.text = "" if about[0] == "" or selected == -3 and pens == 0 else Game.keys("{act}: wybierz" if selected >= 0 else ("{act}: obejrzyj" if selected == -3 else "{act}: otwórz"))
		_ecg.queue_redraw()
		await frame()
		if joining != "" and (pressed("cancel") or pressed("inventory") or pressed("action") and current == joining):
			joining = ""
			paired.visible = false
			Sfx.play("ui_back")
			continue
		if pressed("cancel") or pressed("inventory"):
			break
		var move := Vector2i(int(pressed("right")) - int(pressed("left")), int(pressed("back")) - int(pressed("forward")))
		if move != Vector2i.ZERO:
			selected = _step(selected, move)
			Sfx.play("ui_move")
		elif pressed("action") and joining != "":
			if not Game.combine(joining, current):
				Sfx.play("ui_back")
				continue
			Sfx.play("tie")
			joining = ""
			paired.visible = false
			rebuild = true
			selected = Game.items.find(made)
		elif pressed("action") and selected < 0:
			if selected == -3 and pens > 0:
				Sfx.play("ui_ok")
				await examine("pen")
			elif selected == -2 or selected == -1 and Game.docs:
				Sfx.play("ui_ok")
				result = "map" if selected == -2 else "docs"
				break
			else:
				Sfx.play("ui_back")
		elif pressed("action") and current != "":
			Sfx.play("ui_ok")
			var choice := await _item_menu(current, spot.call(cell_of(selected)))
			if choice == 0:
				if current in Player.DRINKS and Game.wants(current):  # pije dopiero po zamknięciu ekwipunku, na oczach gracza
					result = current
					break
				var answer := _use(current)
				rebuild = true
				if answer != "":
					text.text = answer
					await _read_answer(heading, hint)
			elif choice == 1:
				await examine(current)
			elif choice == 2:
				joining = current
				paired.position = (spot.call(cell_of(selected)) as Rect2).position
				paired.visible = true
			elif choice == 3:
				rebuild = await _discard(current)
	if result == "":
		Sfx.play("ui_back")
	for n: Node in get_children():
		n.queue_free()
	await frame()
	modal = false
	return result


## Ruch po ekwipunku: na boki po kolei przez wszystkie miejsca, a w górę i w dół kolumnami, przez zakładki (ujemne numery).
func _step(selected: int, move: Vector2i) -> int:
	if selected < 0 and move.y == 0:
		return -1 - posmod(-1 - selected + move.x, 3)
	if selected >= 0 and move.y == 0:
		var open := range(12).map(func(i: int) -> int: return pocket_at(Vector2i(i % 3, floori(i / 3.0)))).filter(func(k: int) -> bool: return k >= 0)
		return open[posmod(open.find(selected) + move.x, open.size())]
	if selected >= 0:
		var to := cell_of(selected) + Vector2i(0, move.y)
		var there := pocket_at(to) if to.y in range(4) else -1
		return there if there >= 0 else -1 - to.x
	var column := range(4).map(func(y: int) -> int: return pocket_at(Vector2i(-1 - selected, y))).filter(func(k: int) -> bool: return k >= 0)
	if column.is_empty():  # nad zaślepioną kolumną schodzi się do sąsiedniej
		column = range(4).map(func(y: int) -> int: return pocket_at(Vector2i(1, y)))
	return column[0] if move.y > 0 else column[-1]


func _short(item: String) -> String:
	return ITEMS[item].get("short", ITEMS[item]["name"])


## Teczka: po lewej lista znalezionych dokumentów, po prawej początek wybranego.
func documents() -> void:
	modal = true
	var bg := art(self, "res://assets/ui/blacha.png")
	title(bg, "DOKUMENTY", Rect2(20, 4, 200, 20), 14, RED)
	title(bg, "%d z %d" % [Game.docs.size(), Story.DOCS.size()], Rect2(194, 5, 106, 16), 11, DIM, HORIZONTAL_ALIGNMENT_RIGHT)
	var pitch := minf(20.0, 192.0 / Game.docs.size())
	var rows: Array[Label] = []
	for k in Game.docs.size():
		rows.append(title(bg, _named(Game.docs[k]), Rect2(22, 33 + k * pitch, 134, 18), 11))
		_shrink(rows[k], 11, 128.0)
	var sheet := art(bg, "res://assets/ui/papier.png", Rect2(160, 38, 146, 180))
	sheet.stretch_mode = TextureRect.STRETCH_SCALE
	sheet.pivot_offset = sheet.size / 2.0
	sheet.rotation = 0.035
	var top := _on_paper(title(sheet, "", Rect2(12, 13, 118, 14), 10, Color(0.42, 0.05, 0.03), HORIZONTAL_ALIGNMENT_CENTER))
	var start := typed(sheet, "", Rect2(15, 30, 114, 132), 8)
	start.clip_text = true
	var marker := _marker(bg, Rect2(18, 33, 136, 17))
	var sketch: TextureRect = null
	var at := 0
	while true:
		await frame()
		_aim(marker, Rect2(18, 33 + at * pitch, 136, 17))
		var doc: Dictionary = Story.DOCS[Game.docs[at]]
		top.text = doc["title"]
		_shrink(top, 10, 116.0)
		start.text = doc["pages"][0]
		if sketch:
			sketch.queue_free()
			sketch = null
		if doc.has("picture"):
			sketch = art(sheet, "res://assets/ui/%s.png" % doc["picture"], Rect2(13, 46, 120, 84))
			sketch.stretch_mode = TextureRect.STRETCH_SCALE
		for k in rows.size():
			rows[k].modulate = Color.WHITE if k == at else FAINT
		var step := int(pressed("back")) - int(pressed("forward"))
		if step != 0:
			at = posmod(at + step, rows.size())
			Sfx.play("page")
		elif pressed("cancel") or pressed("inventory"):
			Sfx.play("ui_back")
			break
		elif pressed("action"):
			Sfx.play("ui_ok")
			await read(doc["title"], doc["pages"], doc.get("blood", false), doc.get("picture", ""))
			modal = true
	bg.queue_free()
	await frame()
	modal = false


## Tytuł dokumentu na liście: tylko pierwsza litera jest wielka.
func _named(doc: String) -> String:
	var t: String = Story.DOCS[doc]["title"]
	return t.left(1) + t.substr(1).to_lower()


## Zawartość kratki: ikona i liczba sztuk. Sama kratka jest już na obrazie w tle.
func _cell(parent: Node, rect: Rect2, item: String, count: int) -> void:
	var cell := Control.new()
	cell.position = rect.position
	cell.size = rect.size
	parent.add_child(cell)
	if item == Game.weapon:  # broń w ręku leży na podświetlonym polu
		var glow := art(cell, "res://assets/ui/poswiata.png", Rect2(Vector2.ZERO, rect.size))
		glow.stretch_mode = TextureRect.STRETCH_SCALE
		glow.modulate = Color(0.75, 0.07, 0.04, 0.55)
	art(cell, "res://assets/items/%s.png" % item, Rect2(Vector2(2, 1), rect.size - Vector2(4, 2)))
	if _load_text(item) != "":
		count = Game.rounds(item)
	if _load_text(item) != "" or AMMO.has(item) or count > 1:
		var n := title(cell, str(count), Rect2(0, rect.size.y - 16, rect.size.x - 4, 16), 12, Color(0.75, 0.22, 0.15) if count == 0 else CREAM, HORIZONTAL_ALIGNMENT_RIGHT)
		n.add_theme_constant_override("outline_size", 4)
		n.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))


## "3/6" dla broni palnej, a dla noża i zwykłych rzeczy nic.
func _load_text(item: String) -> String:
	var w: Dictionary = Game.WEAPONS.get(item, {})
	return "%d/%d" % [Game.rounds(item), w["holds"]] if w.has("ammo") else ""


## Skrzynia jak w Resident Evil: po lewej kieszenie, po prawej skrzynia, akcja przekłada całą kupkę.
func trunk() -> void:
	const ROWS := 4
	const COLS := 3
	modal = true
	Sfx.play("trunk_open", -4.0)
	await frame()
	var root := art(self, "res://assets/ui/skrzynia.png")
	var heads: Array[Label] = [title(root, "KIESZENIE", Rect2(16, 4, 100, 18), 14), title(root, "SKRZYNIA", Rect2(172, 4, 100, 18), 14)]
	var full := title(root, "", Rect2(84, 5, 64, 16), 11, DIM, HORIZONTAL_ALIGNMENT_RIGHT)
	var heading := title(root, "", Rect2(16, 192, 200, 18), 14, GOLD)
	var hint := label(root, "", Rect2(150, 194, 155, 14), DIM, HORIZONTAL_ALIGNMENT_RIGHT, 10)
	var text := label(root, "", Rect2(16, 206, 290, 25))
	var grid := Control.new()
	root.add_child(grid)
	var up := _tip(root, Vector2(302, 14), Vector2.UP)
	var down := _tip(root, Vector2(290, 14))
	var spot := func(c: Vector2i) -> Rect2: return Rect2((10 if c.x < COLS else 166) + c.x % COLS * 49, 27 + c.y * 39, 46, 36)
	_sealed(root, "res://assets/ui/zaslepka_skrzyni.png", spot)
	var at := Vector2i.ZERO  # kolumny od 0 do 2 to kieszenie, dalsze to skrzynia
	var marker := _marker(root, spot.call(at))
	var top := 0
	var note := ""
	var rebuild := true
	while true:
		var stored: Array = Game.box.keys()
		var rows := maxi(ROWS, ceili((stored.size() + 1) / float(COLS)))
		if rebuild:
			rebuild = false
			for c in grid.get_children():
				c.queue_free()
			for y in ROWS:
				for x in COLS * 2:
					var k := pocket_at(Vector2i(x, y)) if x < COLS else (y + top) * COLS + x - COLS
					var list: Array = Game.items if x < COLS else stored
					if k >= 0 and k < list.size():
						_cell(grid, spot.call(Vector2i(x, y)), list[k], Game.counts.get(list[k], 0) if x < COLS else Game.box[list[k]])
		_aim(marker, spot.call(at))
		var inside := at.x >= COLS
		for i in 2:
			heads[i].modulate = Color(1.0, 0.32, 0.24) if inside == (i == 1) else FAINT
		full.text = "%d / %d" % [Game.items.size(), Game.pockets]
		up.visible = top > 0
		down.visible = top + ROWS < rows
		var index := (at.y + top) * COLS + at.x - COLS if inside else pocket_at(at)
		var from: Array = stored if inside else Game.items
		var current: String = from[index] if index < from.size() else ""
		heading.text = ITEMS[current]["name"] if current != "" else ""
		hint.text = Game.keys("{act}: zabierz" if inside else "{act}: schowaj") if current != "" else ""
		text.text = note if note != "" else (ITEMS[current]["about"] if current != "" else "")
		fit(text, Vector2(290, 25))
		await frame()
		var move := Vector2i(int(pressed("right")) - int(pressed("left")), int(pressed("back")) - int(pressed("forward")))
		if pressed("cancel") or pressed("inventory"):
			break
		elif move != Vector2i.ZERO:
			note = ""
			Sfx.play("ui_move")
			at.x = posmod(at.x + move.x, COLS * 2)
			at.y += move.y
			if at.x >= COLS and at.y in [-1, ROWS]:  # skrzynia nie ma dna, więc jej lista się przewija
				top = clampi(top + move.y, 0, rows - ROWS)
				at.y = clampi(at.y, 0, ROWS - 1)
				rebuild = true
			at.y = posmod(at.y, ROWS)
			while at.x < COLS and pocket_at(at) < 0:  # przeskakuje zaślepione miejsca
				at = Vector2i(posmod(at.x + move.x, COLS * 2), posmod(at.y + move.y, ROWS))
		elif pressed("action") and current != "":
			if not inside:
				Game.store(current)
			elif not Game.retrieve(current):
				note = "Mam pełne kieszenie."
			Sfx.play("ui_ok" if note == "" else "ui_back")
			top = clampi(top, 0, maxi(0, ceili((Game.box.size() + 1) / float(COLS)) - ROWS))
			rebuild = true
	Sfx.play("trunk_shut", -4.0)
	for n: Node in get_children():
		n.queue_free()
	await frame()
	modal = false


## Lista zapisów. Przy zapisie można wybrać każde miejsce, przy wczytywaniu tylko zajęte. Zwraca numer albo 0.
func slots(heading: String, saving: bool) -> int:
	modal = true
	await frame()
	var bg := art(self, "res://assets/ui/blacha.png")
	title(bg, heading, Rect2(20, 4, 200, 20), 14, RED)
	var saves: Array[Dictionary] = []
	var spot := func(i: int) -> Rect2: return Rect2(18, 31 + i * 48.5, 284, 46)
	for i in Game.SLOTS:
		var d := Game.read_save(i + 1)
		saves.append(d)
		var p := panel(spot.call(i), bg)
		title(p, str(i + 1), Rect2(8, 11, 16, 24), 17, DIM, HORIZONTAL_ALIGNMENT_CENTER)
		if d.is_empty():
			title(p, "Pusty", Rect2(94, 14, 150, 18), 13, DIM)
			continue
		var photo := art(p, "res://assets/backgrounds/%s.png" % d.get("camera", "schron_zeszyt"), Rect2(30, 6, 45.3, 34))
		photo.modulate = Color(1.5, 1.45, 1.35)
		var t := int(d["state"]["played"])
		title(p, d["place"], Rect2(86, 4, 186, 18), 13)
		label(p, d["date"], Rect2(86, 23, 120, 16), DIM, HORIZONTAL_ALIGNMENT_LEFT, 11)
		title(p, "%d:%02d:%02d" % [t / 3600, t / 60 % 60, t % 60], Rect2(200, 4, 73, 18), 13, GOLD, HORIZONTAL_ALIGNMENT_RIGHT)
		label(p, "%d/%d miejsc" % [d["found"], Story.PLACES.size()], Rect2(180, 23, 93, 16), DIM, HORIZONTAL_ALIGNMENT_RIGHT, 11)
	var at := 0
	if not saving:  # od razu najnowszy zapis
		for i in saves.size():
			if not saves[i].is_empty() and (saves[at].is_empty() or saves[i]["date"] > saves[at]["date"]):
				at = i
	var marker := _marker(bg, spot.call(at))
	var result := 0
	while true:
		_aim(marker, spot.call(at))
		await frame()
		var step := int(pressed("back")) - int(pressed("forward"))
		if step != 0:
			at = posmod(at + step, saves.size())
			Sfx.play("ui_move")
		elif pressed("cancel") or pressed("inventory"):
			Sfx.play("ui_back")
			break
		elif pressed("action"):
			if saves[at].is_empty() and not saving:
				Sfx.play("ui_back")
			elif saves[at].is_empty() or not saving or await ask("Zastąpić zapis %d?" % (at + 1)):
				Sfx.play("ui_ok")
				result = at + 1
				break
	bg.queue_free()
	await frame()
	modal = false
	return result


## Drzwi otwierają się w ciemności, a gra w tym czasie przestawia świat. Akcja skraca scenę.
## kind: czyje to drzwi, patrz Story.DOORS.
func door(kind := "pokoj") -> void:
	var view := _reel("res://assets/ui/drzwi_%s.png" % kind)
	Sfx.play("door_open", -3.0)
	var t := 0.0
	await frame()
	while t < 1.9 and not pressed("action"):
		_turn(view, 3 + int(t / 2.0 * (REEL - 3)))
		view.modulate = Color.WHITE * minf(1.0, t / 0.25)
		await frame()
		t += get_process_delta_time()
	view.queue_free()


## Animacja z klatek ułożonych na jednym obrazku, po sześć w rzędzie.
func _reel(path: String) -> TextureRect:
	var sheet := AtlasTexture.new()
	sheet.atlas = load(path)
	var view := TextureRect.new()
	view.texture = sheet
	view.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(view)
	_turn(view, 0)
	return view


func _turn(view: TextureRect, k: int) -> void:
	k = clampi(k, 0, REEL - 1)
	(view.texture as AtlasTexture).region = Rect2(k % 6 * 320, floorf(k / 6.0) * 240, 320, 240)


# ----------------------------------------------------------------- zagadka ---
## Zegar w salonie burmistrza. Lewo i prawo przesuwa minuty, góra i dół godziny, akcja puszcza wahadło.
## Zwraca true, gdy skrytka się otworzyła.
func clock() -> bool:
	const CENTER := Vector2(160, 85.7)
	modal = true
	var view := picture(self, "res://assets/ui/zegar.png", Vector2.ZERO)
	var time := CLOCK_START
	var shown := [float(time)]
	var hands := Control.new()
	hands.draw.connect(func() -> void:
		var t: float = shown[0]
		_hand(hands, CENTER, t / 720.0 * TAU, 29.0, 3.4)
		_hand(hands, CENTER, t / 60.0 * TAU, 46.0, 2.4)
		hands.draw_circle(CENTER, 3.0, Color(0.30, 0.21, 0.07)))
	view.add_child(hands)
	var hint := panel(Rect2(4, 218, 312, 19))
	label(hint, "Strzałki: minuty i godziny     {act}: puść wahadło", Rect2(0, 1, 312, 16), CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	var held := 0.0
	var solved := false
	await frame()
	puzzle = true
	while true:
		await frame()
		var side := int(Input.is_action_pressed("right")) - int(Input.is_action_pressed("left"))
		var step := int(pressed("forward")) - int(pressed("back"))
		held = held + get_process_delta_time() if side != 0 else 0.0
		if side != 0 and (pressed("left") or pressed("right") or held > 0.35):
			if held > 0.35:
				held -= 0.045  # przytrzymany klawisz kręci dalej
			time = posmod(time + side, 720)
			Sfx.play("tick", -12.0, 1.25)
		elif step != 0:
			time = posmod(time + step * 60, 720)
			Sfx.play("tick", -5.0, 0.8)
		shown[0] += wrapf(time - shown[0], -360.0, 360.0) * minf(1.0, get_process_delta_time() * 18.0)
		hands.queue_redraw()
		if pressed("cancel"):
			Sfx.play("ui_back")
			break
		if pressed("action"):
			shown[0] = float(time)
			hands.queue_redraw()
			for i in 4:
				Sfx.play("tick", 0.0, 1.0 if i % 2 else 0.88)
				await wait(0.55)
			if time == CLOCK_ANSWER:
				hint.visible = false
				Sfx.play("chime")
				await wait(3.6)
				await _stash(view)
				solved = true
				break
			Sfx.play("empty", -4.0, 0.6)
			await say(Story.LINES["clock_wrong"])
			modal = true
	puzzle = false
	view.queue_free()
	hint.queue_free()
	await frame()
	modal = false
	return solved


## Skrytka pod tarczą: drzwiczki odchylają się na bok, a z dna zegara wysuwa się szufladka z kluczem.
func _stash(face: Control) -> void:
	const SWING := 11  # do tej klatki otwierają się drzwiczki, a potem rusza szufladka
	var out := create_tween()
	out.tween_property(face, "modulate", Color.BLACK, 0.3)
	await wait(0.35)
	var view := _reel("res://assets/ui/zegar_skrytka.png")
	view.modulate = Color.BLACK
	create_tween().tween_property(view, "modulate", Color.WHITE, 0.4)
	await wait(0.7)
	Sfx.play("unlock")
	await wait(0.35)
	Sfx.play("door_open", -9.0, 1.35)
	for k in range(1, SWING + 1):
		_turn(view, k)
		await wait(0.085)
	await wait(0.3)
	Sfx.play("slab", -10.0, 1.7)
	for k in range(SWING + 1, REEL):
		_turn(view, k)
		await wait(0.10)
	Sfx.play("clink", -5.0, 1.2)
	await wait(0.5)
	await say(Story.LINES["clock_right"])
	view.queue_free()


## Wycinek z obrazka zagadki w innym stanie, położony dokładnie tam, skąd pochodzi.
func _patch(parent: Node, path: String, cut: Rect2) -> TextureRect:
	var part := AtlasTexture.new()
	part.atlas = load(path)
	part.region = cut
	var t := TextureRect.new()
	t.texture = part
	t.position = cut.position
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	parent.add_child(t)
	return t


## Tablica ze znaczkami górników w ratuszu. Akcja zdejmuje albo wiesza znaczek, a w najniższym rzędzie przesuwa całą tablicę.
## Zwraca true, gdy zostały na niej tylko znaczki tych, którzy wyjechali.
func tags() -> bool:
	modal = true
	var view := picture(self, "res://assets/ui/tablica.png", Vector2.ZERO)
	var bare: Array[TextureRect] = []
	for i in Story.TAGS.size():
		bare.append(_patch(view, "res://assets/ui/tablica_pusta.png", Rect2(TAG_CELLS[i] - Vector2(20, 20), Vector2(40, 36))))
		bare[i].visible = false
	var push := panel(Rect2(82, 187, 156, 20), view)
	title(push, "PRZESUŃ TABLICĘ", Rect2(0, 2, 156, 16), 12, CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	var hint := panel(Rect2(4, 218, 312, 19))
	label(hint, "Strzałki: wybór     {act}: zdejmij albo powieś", Rect2(0, 1, 312, 16), CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	var at := 0
	var row := 0  # 2 to tablica
	var solved := false
	# row i at idą jako argumenty, bo lambda zapamiętałaby ich wartość z chwili, w której powstała
	var frame_of := func(r: int, i: int) -> Rect2: return Rect2(82, 187, 156, 20) if r == 2 else Rect2(TAG_CELLS[r * 7 + i] - Vector2(17, 18), Vector2(35, 34))
	var marker := _marker(view, frame_of.call(row, at))
	await frame()
	puzzle = true
	while true:
		await frame()
		_aim(marker, frame_of.call(row, at))
		var side := int(pressed("right")) - int(pressed("left"))
		var down := int(pressed("back")) - int(pressed("forward"))
		if side != 0 and row < 2 or down != 0:
			at = posmod(at + (side if row < 2 else 0), 7)
			row = posmod(row + down, 3)
			Sfx.play("ui_move")
		if pressed("cancel"):
			Sfx.play("ui_back")
			break
		if not pressed("action"):
			continue
		if row < 2:
			var tag := bare[row * 7 + at]
			tag.visible = not tag.visible
			Sfx.play("clink", -6.0, 1.15 if tag.visible else 0.95)
			continue
		var gone := range(Story.TAGS.size()).filter(func(i: int) -> bool: return bare[i].visible).map(func(i: int) -> int: return Story.TAGS[i])
		solved = gone == Story.LOST
		Sfx.play("thud", -5.0, 1.1)
		var home := view.position
		var t := create_tween()
		for x: float in [5.0, 0.0] if not solved else [6.0]:
			t.tween_property(view, "position", home + Vector2(x, 0), 0.14)
		await wait(0.6)
		if solved:
			await say(Story.LINES["tags_right"])
			break
		puzzle = false
		await say(Story.LINES["tags_wrong"])
		modal = true
		puzzle = true
		for tag in bare:
			tag.visible = false
		Sfx.play("clink", -6.0)
	puzzle = false
	view.queue_free()
	hint.queue_free()
	await frame()
	modal = false
	return solved


## Kasetka z domu księdza: trzy bębny po cztery znaki. Zwraca true, gdy stoją w kolejności, w jakiej odeszli ci trzej z cmentarza.
func casket() -> bool:
	modal = true
	var view := picture(self, "res://assets/ui/kasetka_0.png", Vector2.ZERO)
	var faces: Array = range(3).map(func(i: int) -> Array: return range(4).map(func(k: int) -> TextureRect: return _patch(view, "res://assets/ui/kasetka_%d.png" % k, _window(i))))
	var turned := [0, 0, 0]
	var show_now := func() -> void:
		for i in 3:
			for k in 4:
				faces[i][k].visible = k == turned[i]
	show_now.call()
	var hint := panel(Rect2(4, 218, 312, 19))
	label(hint, "Lewo, prawo: wybór   Góra, dół: obróć   {act}: otwórz", Rect2(0, 1, 312, 16), CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	var at := 0
	var solved := false
	var marker := _marker(view, _window(at).grow(5.0))
	await frame()
	puzzle = true
	while true:
		await frame()
		_aim(marker, _window(at).grow(5.0))
		var side := int(pressed("right")) - int(pressed("left"))
		var turn := int(pressed("back")) - int(pressed("forward"))
		if side != 0:
			at = posmod(at + side, 3)
			Sfx.play("ui_move")
		if turn != 0:
			turned[at] = posmod(turned[at] + turn, 4)
			Sfx.play("tick", -2.0, 0.8)
			show_now.call()
		if pressed("cancel"):
			Sfx.play("ui_back")
			break
		if not pressed("action"):
			continue
		solved = turned.map(func(k: int) -> String: return Story.EMBLEMS[k]) == Story.DEPARTED
		Sfx.play("clink", -4.0, 0.7)
		await wait(0.35)
		if solved:
			for i in 3:
				Sfx.play("tick", 0.0, 0.7)
				await wait(0.22)
			marker.visible = false
			var open := picture(view, "res://assets/ui/kasetka_otwarta.png", Vector2.ZERO)
			Sfx.play("trunk_open", -5.0, 1.4)
			open.modulate.a = 0.0
			create_tween().tween_property(open, "modulate:a", 1.0, 0.25)
			await wait(0.8)
			await say(Story.LINES["casket_right"])
			break
		puzzle = false
		await say(Story.LINES["casket_wrong"])
		modal = true
		puzzle = true
	puzzle = false
	view.queue_free()
	hint.queue_free()
	await frame()
	modal = false
	return solved


## Okienko i-tego bębna na obrazku z kasetką.
static func _window(i: int) -> Rect2:
	return Rect2(CASKET_CELLS[i] - Vector2(28, 32), Vector2(56, 64))


## Dwanaście pieców i trzy kawałki mięsa. Akcja wkłada mięso albo je wyjmuje, a przy dźwigni pod górną krawędzią rozpala ogień.
## Zwraca "right", "wrong" albo "", gdy gracz odszedł.
func furnaces() -> String:
	const LEVER := Rect2(255, 4, 26, 58)
	const HOOKS := [Rect2(84, 20, 30, 34), Rect2(114, 20, 26, 34), Rect2(140, 20, 46, 34)]
	modal = true
	var view := picture(self, "res://assets/ui/piece.png", Vector2.ZERO)
	var bare: Array = HOOKS.map(func(r: Rect2) -> TextureRect: return _patch(view, "res://assets/ui/piece_puste.png", r))
	var meat: Array[TextureRect] = []
	var fire: Array[TextureRect] = []
	for i in 12:
		for state: String in ["mieso", "ogien"]:
			(meat if state == "mieso" else fire).append(_patch(view, "res://assets/ui/piece_%s_%d.png" % [state, (i + 1) % 2], Rect2(FURNACE_CELLS[i] - Vector2(34, 27), Vector2(54, 49))))
	_flames(fire)
	var pulled := _patch(view, "res://assets/ui/piece_ogien_1.png", LEVER)
	var chosen: Array[int] = []
	var show_now := func(lit: bool) -> void:
		for i in 12:
			meat[i].visible = i + 1 in chosen
			fire[i].visible = lit and i + 1 in chosen
		for i in 3:
			bare[i].visible = i >= 3 - chosen.size()
		pulled.visible = lit
	show_now.call(false)
	var hint := panel(Rect2(4, 218, 312, 19))
	label(hint, "Strzałki: wybór     {act}: włóż, wyjmij, pociągnij", Rect2(0, 1, 312, 16), CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	var at := 0
	var row := 1  # 0 to dźwignia
	var answer := ""
	var frame_of := func(r: int, i: int) -> Rect2: return LEVER if r == 0 else Rect2(FURNACE_CELLS[(r - 1) * 6 + i] - Vector2(21, 21), Vector2(42, 42))
	var marker := _marker(view, frame_of.call(row, at))
	await frame()
	puzzle = true
	while true:
		await frame()
		_aim(marker, frame_of.call(row, at))
		var side := int(pressed("right")) - int(pressed("left"))
		var down := int(pressed("back")) - int(pressed("forward"))
		if side != 0 and row > 0 or down != 0:
			at = posmod(at + (side if row > 0 else 0), 6)
			row = posmod(row + down, 3)
			Sfx.play("ui_move")
		if pressed("cancel"):
			Sfx.play("ui_back")
			break
		if not pressed("action"):
			continue
		if row > 0:
			var number := (row - 1) * 6 + at + 1
			if number in chosen:
				chosen.erase(number)
				Sfx.play("squelch", -4.0, 1.1)
			elif chosen.size() < 3:
				chosen.append(number)
				Sfx.play("squelch", -2.0, 0.9)
				Sfx.play("clang", -14.0, 0.8)
			else:
				Sfx.play("empty", -4.0, 0.6)
			show_now.call(false)
			continue
		if chosen.size() < 3:
			Sfx.play("locked", -4.0)
			puzzle = false
			await say(Story.LINES["furnace_hooks"])
			modal = true
			puzzle = true
			continue
		Sfx.play("clang", -3.0, 0.7)
		marker.visible = false
		hint.visible = false
		show_now.call(true)
		Sfx.play("burst", -12.0, 0.7)
		await wait(2.4)
		chosen.sort()
		answer = "right" if chosen == Story.HEADS else "wrong"
		if answer == "right":
			await say(Story.LINES["furnace_right"])
		else:
			Sfx.play("gasna", -2.0)
			chosen.clear()
			show_now.call(false)
			await wait(0.5)
			Sfx.play("squelch", -2.0, 0.7)
			await say(Story.LINES["furnace_wrong"])
		break
	puzzle = false
	view.queue_free()
	hint.queue_free()
	await frame()
	modal = false
	return answer


## Żywy ogień na paleniskach: szesnaście klatek w kółko, w każdym piecu od innego miejsca. Klatki liczy tools/blender/flame.py.
func _flames(fires: Array[TextureRect]) -> void:
	const EDGE := 34.0
	var cuts: Array[AtlasTexture] = []
	for i in fires.size():
		var t := _patch(fires[i], "res://assets/ui/ogien.png", Rect2(0, 0, EDGE, EDGE))
		t.position = Vector2(17, 11)
		t.modulate.a = 0.85
		cuts.append(t.texture)
	var clock := Timer.new()
	clock.wait_time = 0.07
	clock.autostart = true
	var step := [0]
	clock.timeout.connect(func() -> void:
		step[0] += 1
		for i in cuts.size():
			cuts[i].region.position.x = EDGE * ((step[0] + i * 5) % 16))
	fires[0].get_parent().add_child(clock)


func _hand(on: Control, from: Vector2, angle: float, length: float, width: float) -> void:
	var d := Vector2(sin(angle), -cos(angle))
	var n := d.orthogonal()
	for shade: Array in [[Vector2(1.5, 2.0), Color(0.12, 0.07, 0.03, 0.45)], [Vector2.ZERO, Color(0.035, 0.03, 0.04)]]:
		var o: Vector2 = from + shade[0]
		on.draw_colored_polygon(PackedVector2Array([o - d * 9.0 + n * width * 0.5, o + d * length * 0.55 + n * width * 0.9, o + d * length * 0.68 + n * width * 0.4, o + d * length,
			o + d * length * 0.68 - n * width * 0.4, o + d * length * 0.55 - n * width * 0.9, o - d * 9.0 - n * width * 0.5]), shade[1])


# ----------------------------------------------------------------- scenki ---
## Czarne pasy u góry i u dołu na czas scenki.
## Dopóki istnieją, trwa scenka i można ją pominąć. open: scenka bez pasów, bo jest krótka i dzieje się w środku gry.
func bars(open := false) -> Control:
	var box := Control.new()
	box.add_to_group("scenka")
	box.tree_exiting.connect(func() -> void:
		if _scene_left().is_empty():
			_stop_skipping())
	add_child(box)
	for y: float in [] if open else [-26.0, 240.0]:
		var r := ColorRect.new()
		r.color = Color.BLACK
		r.size = Vector2(320, 26 if y < 0.0 else 34)
		r.position.y = y
		box.add_child(r)
		r.create_tween().tween_property(r, "position:y", 0.0 if y < 0.0 else 206.0, 0.35)
	var hint := label(box, "{skip}: pomiń", Rect2(200, 5, 110, 14), DIM, HORIZONTAL_ALIGNMENT_RIGHT, 10)
	hint.add_to_group("scenka_podpis")
	_remind = 2.6
	return box


func _scene_left() -> Array:
	return get_tree().get_nodes_in_group("scenka").filter(func(n: Node) -> bool: return not n.is_queued_for_deletion()) if is_inside_tree() else []


## Czy gracz właśnie pomija scenkę.
func skipping() -> bool:
	if _curtain and _scene_left().is_empty():
		_stop_skipping()
	return _curtain != null


## Scenka przewija się za czarną zasłoną, więc wszystko, co w niej się dzieje, i tak się wydarzy.
func _start_skipping() -> void:
	_curtain = black()
	_curtain.z_index = 100
	_pace = [Engine.time_scale, Engine.max_physics_steps_per_frame]
	Engine.time_scale = FORWARD
	Engine.max_physics_steps_per_frame = int(FORWARD) * 3
	Sfx.hush(true)


func _stop_skipping() -> void:
	if _curtain == null:
		return
	var c := _curtain
	_curtain = null
	Engine.time_scale = _pace[0]
	Engine.max_physics_steps_per_frame = _pace[1]
	Sfx.hush(false)
	if is_instance_valid(c) and c.is_inside_tree():
		var t := c.create_tween()
		t.tween_interval(0.1)
		t.tween_property(c, "color:a", 0.0, 0.35)
		t.tween_callback(c.queue_free)


func _process(delta: float) -> void:
	if _scene_left().is_empty():
		return
	if modal and _curtain:  # pytanie do gracza: na nie musi odpowiedzieć sam
		_stop_skipping()
	elif not modal and not _curtain:
		if pressed("cancel"):
			_start_skipping()
		elif pressed("action") or pressed("inventory") or pressed("map"):
			_remind = 2.6
	_remind -= delta
	for l: Node in get_tree().get_nodes_in_group("scenka_podpis"):
		(l as Label).modulate.a = clampf(_remind, 0.0, 1.0)


## Podpis w scenkach. Znika sam albo po wciśnięciu akcji. Zwraca true, gdy gracz przerwał całą scenkę.
func caption(text: String, seconds: float) -> bool:
	var l := label(self, text, Rect2(10, 208, 300, 30), CREAM, HORIZONTAL_ALIGNMENT_CENTER, 13)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var t := 0.0
	var skipped := false
	await frame()
	while t < seconds:
		t += get_process_delta_time()
		if pressed("cancel") or skipping():
			skipped = true
			break
		if pressed("action") and t > 0.3:
			break
		await frame()
	l.queue_free()
	return skipped


## Film między czarnymi pasami, z napisami: [od której sekundy, do której, kto mówi, co]. Anuluj go przerywa,
## a każdy inny przycisk przypomina, jak to zrobić. Zwraca true, gdy gracz przerwał.
func film(path: String, lines: Array) -> bool:
	black()
	var v := VideoStreamPlayer.new()
	v.stream = load(path)
	v.expand = true
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.position = Vector2(0, 18)
	v.size = Vector2(320, 180)
	add_child(v)
	var l := label(self, "", Rect2(10, 199, 300, 38), CREAM, HORIZONTAL_ALIGNMENT_CENTER, 13)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var hint := label(self, Game.keys("{skip}: pomiń"), Rect2(200, 2, 110, 14), DIM, HORIZONTAL_ALIGNMENT_RIGHT, 10)
	var remind := 5.0
	v.play()
	await frame()
	var skipped := false
	while v.is_playing():
		var t := v.stream_position
		var now: Array = lines.filter(func(q: Array) -> bool: return q[0] <= t and t < q[1])
		l.text = now[0][3] if now else ""
		l.modulate = MAN if now and now[0][2] == "man" else Color.WHITE
		remind -= get_process_delta_time()
		if pressed("action") or pressed("inventory") or pressed("map"):
			remind = 3.0
			hint.text = Game.keys("{skip}: pomiń")
		hint.modulate.a = clampf(remind, 0.0, 1.0)
		if pressed("cancel"):
			skipped = true
			break
		await frame()
	l.text = ""
	hint.text = ""
	v.paused = true  # ostatnia klatka zostaje na czas wygaszenia
	return skipped


## Podsumowanie po zakończeniu dema.
func ending() -> void:
	modal = true
	var bay := Harbour.new()
	bay.calm = true
	add_child(bay)
	black().color = Color(0, 0, 0, 0.55)
	art(self, "res://assets/ui/logo.png", Rect2(70, 2, 180, 81))
	title(self, "KONIEC DEMA", Rect2(0, 84, 320, 24), 20, RED, HORIZONTAL_ALIGNMENT_CENTER)
	label(self, Story.THE_END, Rect2(0, 109, 320, 16), CREAM, HORIZONTAL_ALIGNMENT_CENTER, 13)
	var box := panel(Rect2(62, 132, 196, 88))
	var t := int(Game.played)
	for row: Array in [[0, "Czas", "%d:%02d:%02d" % [t / 3600, t / 60 % 60, t % 60]], [1, "Odkryte miejsca", "%d z %d" % [Game.places_found(), Story.PLACES.size()]],
			[2, "Pokonane zombie", str(Game.kills())], [3, "Dokumenty", "%d z %d" % [Game.docs.size(), Story.DOCS.size()]]]:
		title(box, row[1], Rect2(16, 8 + row[0] * 17, 120, 18), 13, CREAM)
		title(box, row[2], Rect2(80, 8 + row[0] * 17, 100, 18), 13, GOLD, HORIZONTAL_ALIGNMENT_RIGHT)
	await wait(1.5)
	while not (pressed("action") or pressed("cancel")):
		await frame()
	modal = false


## Odpowiedź bohatera stoi pod ekwipunkiem, dopóki gracz jej nie zamknie.
func _read_answer(heading: Label, hint: Label) -> void:
	hint.text = ""
	Sfx.play("ui_back")
	await frame()
	while not (pressed("action") or pressed("cancel")):
		_ecg.queue_redraw()
		await frame()


## Małe menu przy wybranym przedmiocie. Zwraca 0 (użyj), 1 (obejrzyj), 2 (połącz), 3 (wyrzuć, tylko przy rzeczach, które można stracić) albo -1.
func _item_menu(item: String, cell: Rect2) -> int:
	var verb := "Użyj"
	if Game.WEAPONS.has(item):
		verb = "Załaduj" if Game.weapon == item and not Game.melee() and not Game.thrown() else "Do ręki"
	elif AMMO.has(item):
		verb = "Załaduj"
	var x := cell.position.x - 78 if cell.position.x > 220 else minf(cell.end.x + 3, SIZE.x - 78)
	var rows: Array[Label] = []
	var names := [verb, "Obejrzyj", "Połącz"]
	if Game.disposable(item):
		names.append("Wyrzuć")
	var tall := 12.0 + 16.0 * names.size()
	var box := panel(Rect2(x, clampf(cell.position.y - 2, 27, 184 - tall), 76, tall))
	var smear := art(box, "res://assets/ui/smuga.png", Rect2(6, 6, 66, 17))
	smear.stretch_mode = TextureRect.STRETCH_SCALE
	for k in names.size():
		rows.append(title(box, names[k], Rect2(13, 5 + k * 16, 60, 16), 13))
	var at := 0
	while true:
		smear.position.y = 7 + at * 16
		for k in rows.size():
			rows[k].modulate = Color.WHITE if k == at else FAINT
		_ecg.queue_redraw()
		await frame()
		if pressed("forward") or pressed("back"):
			at = posmod(at + int(pressed("back")) - int(pressed("forward")), rows.size())
			Sfx.play("ui_move")
		elif pressed("cancel") or pressed("inventory"):
			at = -1
			Sfx.play("ui_back")
			break
		elif pressed("action"):
			break
	box.queue_free()
	return at


## Wyrzuca całą kupkę, ale najpierw pyta. Zaznaczone jest NIE, bo tego nie da się cofnąć. Zwraca, czy coś zniknęło.
func _discard(item: String) -> bool:
	var amount: int = Game.counts[item]
	var sure := await ask("Wyrzucić: %s%s?\nTen przedmiot przepadnie na zawsze." % [ITEMS[item]["name"], "" if amount == 1 else " (%d szt.)" % amount], false)
	modal = true
	if sure:
		Game.take(item, amount)
		Sfx.play("thud", -8.0, 1.3)
	return sure


## Używa przedmiotu. Zwraca "" albo powód, dla którego się nie da.
func _use(item: String) -> String:
	match item:
		"bandage":
			if Game.hp >= Game.MAX_HP:
				return "Nic mi nie jest. Szkoda bandaża."
			Game.hp = mini(Game.MAX_HP, Game.hp + Game.HEALS["bandage"])
			Game.take("bandage")
			Sfx.play("pickup")
		"medicine":
			return "Nic mi nie jest. Szkoda lekarstwa."
		"antidote":
			return "Nie jestem zatruty. Lepiej zachować je na później."
		"bottle":
			return "Jeszcze jedna i nie ustoję na nogach."
		"knife", "pipe", "axe", "revolver", "shotgun", "rifle", "molotov":
			if Game.weapon != item:
				Game.weapon = item
				Sfx.play("draw", -4.0)
				return ""
			if not Game.melee() and not Game.thrown():
				return _load(item)
			return "Już trzymam go w ręku." if item in ["knife", "molotov"] else "Już trzymam ją w ręku."
		"ammo", "shells", "slugs":
			return _load(AMMO[item])
		_:
			return "Nie wiem, do czego miałbym tego tutaj użyć."
	return ""


func _load(gun: String) -> String:
	if not Game.has(gun):
		return "Nie mam broni, do której pasują."
	if Game.rounds(gun) == Game.WEAPONS[gun]["holds"]:
		return {"revolver": "Bęben jest pełny.", "shotgun": "Obie lufy są załadowane.", "rifle": "Mieści tylko trzy naboje i wszystkie już w niej są."}[gun]
	if Game.reload(gun) == 0:
		return "Nie mam więcej nabojów."
	Sfx.play("reload" if gun == "revolver" else "shells_in")
	return ""


## Oglądanie z bliska: przedmiot obraca się w świetle lampy, strzałki obracają go ręcznie.
func examine(item: String) -> void:
	var shade := black()
	var glow := art(shade, "res://assets/ui/poswiata.png", Rect2(10, 8, 300, 180))
	glow.stretch_mode = TextureRect.STRETCH_SCALE
	glow.modulate = Color(0.34, 0.38, 0.44, 0.75)
	var turn := _turntable(shade, item, Rect2(52, 20, 216, 162))
	title(shade, ITEMS[item]["name"], Rect2(0, 6, 320, 22), 17, RED, HORIZONTAL_ALIGNMENT_CENTER)
	label(shade, "‹ › obrót", Rect2(230, 160, 78, 14), DIM, HORIZONTAL_ALIGNMENT_RIGHT, 10)
	var box := panel(Rect2(10, 178, 300, 56), shade)
	var l := label(box, "", Rect2(12, 5, 276, 46))
	var pages: Array = ITEMS[item]["look"].duplicate()
	if _load_text(item) != "":
		pages.append("Załadowane naboje: %s." % _load_text(item).replace("/", " z "))
	var page := 0
	var shown := 0.0
	l.text = pages[0]
	l.visible_characters = 0
	await frame()
	while true:
		var side := Input.get_axis("left", "right")
		turn["speed"] = 16.0 * side if side != 0.0 else 5.0
		shown += get_process_delta_time() * TEXT_SPEED
		l.visible_characters = mini(int(shown), l.text.length())
		await frame()
		if pressed("cancel") or pressed("inventory"):
			break
		if pressed("action"):
			if shown < l.text.length():
				shown = l.text.length()
			elif page + 1 < pages.size():
				page += 1
				l.text = pages[page]
				shown = 0.0
				Sfx.play("ui_move")
			else:
				break
	Sfx.play("ui_back")
	shade.queue_free()
	await frame()


## Kardiomonitor: siatka, gasnący ślad i kropka na jego początku.
func _draw_ecg() -> void:
	var c := Game.condition()
	var color: Color = POISONED if Game.poison > 0.0 else STATE[c]
	var amp: float = [9.0, 7.0, 4.5][c]
	var rate: float = [1.0, 1.35, 1.9][c]
	for x in range(1, 10):
		_ecg.draw_line(_ecg_box.position + Vector2(x * 9.8, 0), _ecg_box.position + Vector2(x * 9.8, _ecg_box.size.y), Color(color, 0.07), 0.5)
	for y in range(1, 3):
		_ecg.draw_line(_ecg_box.position + Vector2(0, y * 8.7), _ecg_box.position + Vector2(_ecg_box.size.x, y * 8.7), Color(color, 0.07), 0.5)
	var t := Time.get_ticks_msec() / 1000.0
	var w := _ecg_box.size.x
	var head := fposmod(t * 60.0, w)
	var last := Vector2.ZERO
	for i in int(w) * 2:
		var x := i * 0.5
		var age := fposmod(head - x, w)
		var beat := fposmod((t * 60.0 - age) / 60.0 * rate, 1.0)
		var y := 0.0
		if beat < 0.06: y = -beat / 0.06 * 0.2
		elif beat < 0.11: y = lerpf(-0.2, 1.0, (beat - 0.06) / 0.05)
		elif beat < 0.17: y = lerpf(1.0, -0.6, (beat - 0.11) / 0.06)
		elif beat < 0.21: y = lerpf(-0.6, 0.0, (beat - 0.17) / 0.04)
		elif beat < 0.42 and beat > 0.30: y = 0.25 * sin((beat - 0.30) / 0.12 * PI)
		var p := _ecg_box.position + Vector2(x, _ecg_box.size.y * 0.66 - y * amp)
		if i > 0 and age < w - 6.0:
			var k := clampf(1.0 - age / w, 0.0, 1.0)
			_ecg.draw_line(last, p, Color(color, k * 0.22), 2.6)
			_ecg.draw_line(last, p, Color(color.lightened(0.25 * k), k), 1.0)
		last = p
