class_name Story
## Wszystkie teksty i rozmieszczenie miejsc do zbadania.
## Pozycje "px" to piksele mapy z Minecrafta, przelicza je World.px().
## Tekst i położenia łatwo tu zmienić bez dotykania reszty kodu.

const INTRO := [
	"Październik 1987.",
	"Salt Town. Kościół, ratusz, port\ni kopalnia soli, z której żyją tu wszyscy.",
	"Od trzech tygodni nie przyszedł stamtąd żaden list.\nTelefony milczą. Statki z solą przestały kursować.",
	"Na posterunku usłyszałem, że nikt niczego nie zgłaszał.\nKazali mi wracać do domu i czekać.",
	"Mój brat pracuje w tej kopalni.\nWięc nie czekałem.",
]

## Film na początek: przewoźnik wiezie Marka do portu. Każdy napis: od której sekundy, do której, kto mówi i co.
## Bez mówiącego to myśli Marka. Długości ujęć są w tools/blender/arrival.py, a dźwięk pod nie układa film() w tools/audio/synth.py.
const CROSSING := [
	[1.2, 5.2, "", "Trzech przewoźników odmówiło,\nzanim skończyłem zdanie."],
	[5.7, 9.6, "", "Czwarty nie zapytał ani o drogę, ani o pieniądze."],
	[10.6, 13.0, "man", "Po co panu Salt Town?"],
	[13.4, 16.2, "mark", "Prosiłem o kurs,\na nie o rozmowę."],
	[16.6, 19.2, "mark", "Więc wiosłuj. I to szybciej."],
	[20.3, 23.2, "", "W ostatnim liście brata\nbyło tylko jedno zdanie:"],
	[23.6, 27.3, "", "„Dokopaliśmy się do czegoś, co było pod solą.”"],
	[28.4, 31.4, "man", "Każdy, kogo tam wożę, kogoś szuka."],
	[31.8, 33.8, "mark", "Nie twoja sprawa."],
	[35.4, 37.8, "mark", "Co to jest, do cholery?"],
	[38.2, 42.2, "man", "Krzyż. Kiedyś był mniejszy.\nLepiej na niego nie patrzeć."],
	[44.0, 47.2, "mark", "Palą się światła. Czyli ktoś tam jest."],
	[47.8, 50.8, "man", "Światła, tak."],
	[52.4, 55.6, "man", "Dalej nie płynę.\nI niech pan tam nie hałasuje. Oni słyszą."],
	[56.0, 59.0, "mark", "Masz tu być o świcie.\nI nie każ mi czekać."],
	[60.6, 63.6, "man", "Powodzenia, panie Modrzycky."],
	[69.0, 71.3, "mark", "Nie mówiłem mu, jak się nazywam."],
]

## Przybycie: ujęcia po kolei, każde z podpisem i czasem w sekundach.
const ARRIVAL_SHOTS := [
	["nabrzeze", "Salt Town.", 3.0],
	["ratusz", "W oknach światła, a na ulicach nikogo.", 4.2],
	["dziewiatka", "Drzwi zabite deskami. Od zewnątrz.", 4.4],
]
const ARRIVAL := [
	"Deski są białe od soli. Do świtu nikt mnie stąd nie zabierze.",
	"Brat pisał, że wynajmuje pokój w domu przy placu, zaraz za portem. Od tego zacznę.",
	"W teczce mam jego list i wycinek z gazety o miasteczku.\nPapiery są w ekwipunku: {bag}.",
	"Do tego latarka i mapa. Broni nie mam żadnej.\nMapa podpowie, dokąd iść: {map}.",
]

## Co dalej: flaga, po której cel jest załatwiony, numer miejsca na mapie i podpowiedź.
const GOALS := [
	["met_zombie", 5, "Wyjdź z domu i zobacz, co się stało."],
	["letter", 5, "Znajdź pokój brata w domu przy placu."],
	["suitcases", 14, "Znajdź walizkę brata w domu przy zboczu."],
	["hand", 6, "Znajdź wskazówkę zegara w sklepie."],
	["church_key", 9, "Uruchom zegar w domu burmistrza."],
	["slab", 10, "Wejdź do kościoła i zajrzyj za ołtarz."],
	["medal", 10, "Sprawdź, co jest pod kościołem."],
]
## To samo przed zmrokiem.
const GOALS_DAY := [
	["notes", 5, "Znajdź pokój brata na piętrze domu przy placu."],
	["cold", 5, "Zejdź na parter domu przy placu."],
	["hole", 5, "Sprawdź dziurę w kominku."],
	["chase", 5, "Idź w głąb jaskini."],
	["woke", 5, "Uciekaj do dziury, którą tu wszedłeś!"],
]
const START := Vector2(488, 640)
const PIER := Vector2(520, 678)
const LANDING := Vector2(402, 748)

## Papiery, które bohater ma w teczce od początku.
const BROUGHT := ["pass", "last_letter", "clipping"]
## Dokumenty, które zostają w teczce.
const DOCS := {
	"pass": {"title": "PRZEPUSTKA", "pages": [
		"Kopalnia węgla.\n\nModrzycky, Mark.\n\nPrzepustka straciła ważność.",
	]},
	"last_letter": {"title": "OSTATNI LIST", "pages": [
		"Salt Town, 29 września\n\nMarku,\n\ndokopaliśmy się do czegoś, co było pod solą.\n\n\n\n(Reszta kartki jest pusta. W zagięciach zostały białe ziarenka.)",
	]},
	"clipping": {"title": "WYCINEK Z GAZETY", "pages": [
		"SALT TOWN: MIASTO NA SOLI\n\nwrzesień 1987\n\nKościół, ratusz, sklep, kilkanaście domów i kopalnia. W Salt Town każdy pracuje pod ziemią albo ma tam kogoś bliskiego.",
		"Jeszcze w tym miesiącu górnicy otworzą komorę numer 307, najgłębszą w historii zakładu.\n\n„Sól z tej głębokości jest wyjątkowo czysta” - zapewnia burmistrz. - „Wystarczy jej dla wszystkich.”",
		"Proboszcz jest innego zdania.\n\n„Są rzeczy, które ktoś kiedyś przysypał nie bez powodu” - powiedział nam przed kościołem i poprosił, żeby tego nie drukować.",
		"Do miasteczka dopływa się tylko łodzią. Goście zatrzymują się w domu przy placu, tuż za portem.\n\n(Na marginesie ktoś dopisał ołówkiem: tu mieszkam. Przyjedź, zanim otworzą.)",
	]},
	"notice": {"title": "OGŁOSZENIE", "pages": [
		"Z ROZKAZU BURMISTRZA\n\n12 października 1987\n\nPort zamknięty do odwołania. Żaden statek nie wypływa i żaden nie przybija.\n\nKto przypłynął, niech wraca tą samą łodzią.",
		"Po zmroku nie wychodzić z domów. Drzwi zamykać na klucz, próg wysypać solą.\n\nZnajomych spotkanych na ulicy nie wołać po imieniu.\n\nNie biegać. Nie krzyczeć. Nie strzelać bez potrzeby.",
		"Światła w oknach zostawić zapalone.\n\nNiech myślą, że wszyscy jesteśmy w domach.",
	]},
	"journal": {"title": "DZIENNIK KAPITANA PORTU", "pages": [
		"3 października\n\nZ kopalni znów wywieźli ludzi na noszach. Doktor mówi, że to zatrucie. Przykryli ich płótnem, ale widziałem, że jeden poruszał ręką.",
		"7 października\n\nBurmistrz kazał zamknąć domy na klucz. Ludzie sypią sól pod drzwiami. Pytam po co. Nie odpowiadają.",
		"8 października\n\nStatek zabrał dziś jedenaście kilogramów.\n\nKto wysyła statek po jedenaście kilogramów soli?",
		"9 października\n\nW nocy bił dzwon w kościele. Nikt nie przyznał się, że dzwonił. Rano ktoś widział łódkę płynącą na wyspę.",
		"11 października\n\nOni nie śpią. Stoją w altance i patrzą w stronę kościoła. Jeśli to czytasz, zostaw łódkę tam, gdzie stoi.",
	]},
	"note": {"title": "KARTKA Z CHATY", "pages": [
		"Józef,\n\nłom wisi nad warsztatem. Weź go, jeśli będziesz musiał otworzyć skrzynię w sklepie. Schowałem w niej naboje, zanim zabili ją gwoździami.\n\nNie strzelaj, kiedy nie musisz. Hałas ich budzi. A jak upadną, poczekaj, aż przestaną się ruszać.\n\nNie zawsze przestają.",
	]},
	"notes": {"title": "NOTATKI BRATA", "pages": [
		"2 października\n\nGospodarz pali w kominku dzień i noc. Śpi przy nim na krześle, z pogrzebaczem na kolanach.\n\nZapytałem, po co. Powiedział, że ogień nie może zgasnąć.",
		"5 października\n\nDo komory 307 weszło nas czternastu. Wyszło dziewięciu. Nikt o tym nie mówi, nawet ci, którzy mieli tam braci.\n\nSól z tej ściany jest ciepła.",
		"9 października\n\nGospodarza nie ma. Zostawił otwartą szafę i nieposłane łóżko. Teraz ja dokładam do ognia.\n\nW nocy coś oddycha za cegłami. Powoli, jak ktoś, kto tylko udaje, że śpi.",
		"12 października\n\nZabijają deskami kolejne domy. Od zewnątrz. Pytałem, kto jest w środku. Nikt nie odpowiedział.\n\nPiję, żeby nie słuchać.",
		"Marku, jeśli to czytasz, nie czekaj tu na mnie.\n\nI pilnuj ognia.",
	]},
	"letter": {"title": "LIST BRATA", "pages": [
		"Marku,\n\njeśli to czytasz, to znaczy, że nie posłuchałeś i przypłynąłeś.\n\nOd komory 307 idzie chodnik, którego nie ma na planach. Kończy się pod kościołem. Ksiądz zamknął wejście płytą za ołtarzem.",
		"Klucz do kościoła burmistrz trzyma w zegarze w swoim salonie. Zegar otwiera się o jednej jedynej godzinie. O tej, o której wszystko stanęło. Ratusz ci ją pokaże.\n\nWyjąłem z zegara dużą wskazówkę, żeby nikt nie zszedł tam po mnie. Leży w sklepie, w kasie.",
		"Klucz do sklepu mam w walizce. Przeniosłem się do domu przy zboczu, na samą górę. Schody są z tyłu, od strony zbocza.\n\nTutaj już nie śpię. W nocy coś chodzi po ścianach.",
		"Zejdę pod kościół jeszcze raz. Słyszę, jak ktoś woła mnie po imieniu. Poznaję ten głos.\n\nTo twój głos.",
	]},
	"suitcase": {"title": "ZAPISKI BRATA", "pages": [
		"14 października\n\nTu jest spokojnie. Nie wchodzą po tych schodach. Może przez sól na progu. A może dlatego, że ktoś wciąż pali w piecyku.\n\nTo nie ja palę.",
		"15 października\n\nRzeczy trzymam w kufrze. Wieczorem zapisuję w zeszycie na biurku, co robiłem w ciągu dnia. Inaczej rano nie pamiętam.\n\nWczoraj znalazłem tam wpis, którego nie pisałem.",
		"16 października\n\nSchowałem wskazówkę w kasie i zamknąłem sklep na klucz.\n\nNie po to, żeby nikt nie wszedł. Po to, żeby to z zaplecza nie wyszło.",
	]},
	"villa_note": {"title": "ZAKRWAWIONA KARTKA", "blood": true, "pages": [
		"NIE BIEGAJ.\n\nNigdy. Przenigdy nie biegaj po tej posiadłości. Idź najwolniej, jak się da.\n\nOn stoi i zasłania twarz. Dopóki jest cicho, tylko chodzi za człowiekiem.",
		"Janek pobiegł do drzwi. Zdążył zrobić cztery kroki.\n\nTamten otworzył usta i wtedy zaczęli wstawać ci, których sami ułożyliśmy na podłodze.\n\nNIE BIEGAJ. NIE BIEGAJ. NIE",
	]},
	"servant": {"title": "ZESZYT GOSPODYNI", "pages": [
		"3 września\n\nPani zeszła na śniadanie w szalu, choć było gorąco. Nie zapytałam.",
		"19 września\n\nMała spadła ze schodów. Trzeci raz w tym miesiącu. Pan prosił, żeby nie wzywać doktora.",
		"2 października\n\nW nocy słyszałam wszystko. Wszyscy słyszeliśmy. Rano nikt nie podniósł oczu znad talerza.",
		"9 października\n\nPan zapłacił mi za dwa miesiące z góry i zapytał, czy dobrze sypiam.\n\nPowiedziałam, że dobrze.",
		"12 października\n\nKtoś stoi w bibliotece i zakrywa twarz. Rąk ma więcej, niż powinien.\n\nNie rusza się, póki na niego patrzę. Chodzę przy nim powoli i jestem cicho. To akurat umiem.",
	]},
	"ledger": {"title": "ZESZYT SKLEPOWY", "pages": [
		"8 października\n\nMięso z wtorku. Świeże, a pachnie jak z zeszłego miesiąca. Wieszam, bo nic innego nie przywieźli.",
		"10 października\n\nMięso rośnie. Zważyłem ten sam połeć rano i wieczorem. Cztery kilo więcej.\n\nNikomu nie mówię. Ludzie i tak kupują.",
		"12 października\n\nW nocy coś chodziło po zapleczu. Wyniosłem dwa połcie do większej stodoły, tej na polach. Wrota zamknąłem na kłódkę.\n\nKlucz wisi na haku, między mięsem.",
	]},
	"mayor": {"title": "LIST BURMISTRZA", "pages": [
		"Do Rady Miejskiej\n\nW noc otwarcia komory wszystkie zegary w mieście stanęły w tej samej chwili. Proszę ich nie nakręcać. Ratusz ma zostać tak, jak jest, żebyśmy pamiętali.",
		"Mój własny zegar przerobiłem na skrytkę. Kto zna tamtą godzinę, ten był tam z nami i wie, po co jest klucz.\n\nReszcie wystarczy wiedzieć, że sól je trzymała. A myśmy ją wywozili statkami, tona po tonie.",
	]},
	"prayer": {"title": "KSIĘGA PARAFIALNA", "pages": [
		"Msza za górników. Obecnych 41.\n\nMsza za górników. Obecnych 60.\n\nMsza za górników. Obecnych 60. Dziewiętnastu z nich pochowałem w zeszłym tygodniu.",
		"Klęczą przodem do krzyża i nie wychodzą na noc. Pod płytą za ołtarzem coś oddycha w tym samym rytmie co oni.\n\nPłyty nie ruszy nikt gołymi rękami. Tyle mogłem zrobić.",
	]},
}

## Siedemnaście lokacji z mapy: numer, nazwa, środek na mapie i co już o nich wiadomo.
const PLACES := {
	1: {"name": "Port i chata rybacka", "map": Vector2(563, 626), "state": "otwarta"},
	2: {"name": "Wyspa", "map": Vector2(338, 748), "state": "grobowiec na kłódkę"},
	3: {"name": "Wieża rybacka", "map": Vector2(545, 742), "state": "klapa obok wieży otwarta"},
	4: {"name": "Większy dom", "map": Vector2(598, 905), "state": "drzwi zastawione"},
	5: {"name": "Dom przy placu", "map": Vector2(638, 742), "state": "otwarty"},
	6: {"name": "Sklep", "map": Vector2(747, 786), "state": "zamknięty na klucz"},
	7: {"name": "Ratusz", "map": Vector2(742, 645), "state": "zamknięty"},
	8: {"name": "Dom przy parku", "map": Vector2(640, 555), "state": "zamknięty"},
	9: {"name": "Dom burmistrza", "map": Vector2(495, 455), "state": "parter otwarty"},
	10: {"name": "Kościół", "map": Vector2(855, 520), "state": "zamknięty"},
	11: {"name": "Mała stodoła", "map": Vector2(490, 354), "state": "tylko słoma"},
	12: {"name": "Kopalnia soli", "map": Vector2(535, 184), "state": "zamknięta"},
	13: {"name": "Większa stodoła", "map": Vector2(630, 312), "state": "zamknięta na kłódkę"},
	14: {"name": "Dom przy zboczu", "map": Vector2(760, 432), "state": "góra otwarta"},
	15: {"name": "Dom księdza", "map": Vector2(746, 322), "state": "zamknięty"},
	16: {"name": "Dom za mostkiem", "map": Vector2(745, 115), "state": "zamknięty"},
	17: {"name": "Wielka willa", "map": Vector2(1110, 255), "state": "parter otwarty"},
}

## Co widać na mapie przed zmrokiem, gdy jest inaczej niż w nocy.
const DAY_STATES := {
	3: "klapa zabita deskami", 4: "zabity deskami", 6: "zamknięty", 9: "zabity deskami", 11: "zamknięta", 13: "zamknięta", 14: "zabity deskami", 17: "zabita deskami",
}
## Przed zmrokiem wejść można tylko tu, a reszta domów jest zamknięta. BOARDED to te zabite deskami.
const OPEN_BY_DAY := ["hut", "house5"]
const SCARCE := ["attic_bed", "attic_window", "attic_wardrobe"]  # tu coś leży dopiero w nocy
const BOARDED := ["hatch", "house4", "mayor", "stairs", "villa"]

## when: miejsce istnieje tylko przed zmrokiem ("day") albo tylko w nocy ("night").
## place: numer lokacji (odkrywa się z bliska), look: klucz tekstu, sound: dźwięk klamki,
## item i amount: rzecz do zabrania, spark: błysk na przedmiocie.
const SPOTS := [
	{"id": "hut", "px": Vector2(541, 628), "r": 1.3, "place": 1, "door": "chata"},
	{"id": "notice", "px": Vector2(540, 634.9), "r": 1.15, "spark": true, "height": 1.56, "doc": true},
	{"id": "ladder", "px": Vector2(549, 648), "r": 1.2, "sound": true, "place": 1, "mark": false},
	{"id": "boat", "px": Vector2(513, 681), "r": 1.7, "boat": true},
	{"id": "boat_back", "px": Vector2(412, 748), "r": 1.9, "boat": true, "place": 2},
	{"id": "cross", "px": Vector2(326, 748), "r": 3.1, "place": 2},
	{"id": "tomb", "px": Vector2(349, 748), "r": 2.4, "sound": true, "place": 2},
	{"id": "tower", "px": Vector2(561, 730), "r": 1.6, "sound": true, "place": 3},
	{"id": "hatch", "px": Vector2(569, 748), "r": 1.75, "place": 3, "door": "pod_wieza", "stairs": true, "mark": false},
	{"id": "house4", "px": Vector2(587, 846), "r": 1.9, "sound": true, "place": 4},
	{"id": "pool", "px": Vector2(547, 929), "r": 3.4, "place": 4},
	{"id": "house5", "px": Vector2(636, 701), "r": 1.5, "place": 5, "door": "dom"},
	{"id": "shop", "px": Vector2(711, 785), "r": 1.4, "place": 6, "door": "sklep", "needs": "shop_key"},
	{"id": "town_hall", "px": Vector2(718, 643), "r": 2.4, "sound": true, "place": 7},
	{"id": "woodshed", "when": "day", "px": Vector2(678, 572), "r": 1.5},
	{"id": "dog", "when": "night", "px": Vector2(683.5, 566), "r": 1.6},
	{"id": "house8", "px": Vector2(640, 588), "r": 1.5, "sound": true, "place": 8},
	{"id": "mayor", "px": Vector2(555, 477), "r": 1.6, "place": 9, "door": "burmistrz"},
	{"id": "church", "px": Vector2(808, 524), "r": 1.6, "place": 10, "door": "kosciol", "needs": "church_key"},
	{"id": "barn11", "px": Vector2(510, 353), "r": 1.6, "place": 11},
	{"id": "mine", "px": Vector2(535, 226), "r": 1.6, "sound": true, "place": 12},
	{"id": "barn13", "px": Vector2(630, 342), "r": 1.6, "place": 13, "door": "stodola", "needs": "barn_key"},
	{"id": "chained", "px": Vector2(724, 416), "r": 1.6, "sound": true, "place": 14},
	{"id": "stairs", "px": Vector2(774, 474), "r": 1.9, "place": 14, "door": "schronienie"},
	{"id": "priest", "px": Vector2(745, 361), "r": 1.6, "sound": true, "place": 15},
	{"id": "house16", "px": Vector2(740, 188), "r": 1.6, "sound": true, "place": 16},
	{"id": "villa_note", "when": "night", "px": Vector2(1093.5, 367.5), "r": 1.35, "spark": true, "height": 1.5, "doc": true},
	{"id": "villa", "px": Vector2(1107, 352), "r": 1.6, "place": 17, "door": "willa"},

	{"id": "sailor", "px": Vector2(566, 648), "r": 1.6, "spark": true, "height": 0.35, "item": "revolver"},
	{"id": "journal", "px": Vector2(511, 631), "r": 1.5, "spark": true, "height": 1.0, "doc": true},
	{"id": "townsman", "when": "night", "px": Vector2(757.75, 538), "r": 1.4, "spark": true, "height": 0.35, "item": "ammo", "amount": 4},
	{"id": "stall", "px": Vector2(697, 610), "r": 1.9, "spark": true, "height": 1.1, "item": "bandage", "amount": 2},
	{"id": "cart", "px": Vector2(597, 691), "r": 2.0, "spark": true, "height": 0.9, "item": "ammo", "amount": 4},
	{"id": "shrine", "px": Vector2(642, 459), "r": 2.8, "spark": true, "height": 0.9, "item": "ammo", "amount": 5},
	{"id": "salt", "px": Vector2(526, 233), "r": 1.6, "spark": true, "height": 0.6, "item": "ammo", "amount": 6},
	{"id": "hay", "px": Vector2(604, 366), "r": 2.3, "spark": true, "height": 0.9, "item": "bandage", "amount": 2},
	{"id": "grave", "px": Vector2(860, 636), "r": 1.3, "spark": true, "height": 0.7, "item": "ammo", "amount": 5},

	{"id": "fountain", "px": Vector2(644, 639), "r": 6.6},
	{"id": "well", "px": Vector2(655, 409), "r": 1.8, "spark": true, "height": 1.0, "item": "pen"},
	{"id": "gazebo", "px": Vector2(744, 519), "r": 1.6},
	{"id": "bridge", "px": Vector2(750.5, 238), "r": 1.7},
	{"id": "field", "px": Vector2(634, 236), "r": 1.6, "spark": true, "height": 0.3, "item": "slugs", "amount": 3},
]

## Wnętrza. back i back_yaw: gdzie staje się po wyjściu na dwór, yaw: dokąd patrzy się po wejściu,
## spots: jak wyżej, ale "at" to metry od środka pokoju (wschód, północ), zombies: tak samo, mode opisuje World.add_zombie().
## door i enter: przejście do innego pokoju, w to samo miejsce co z dworu albo w podane. stairs: schody zamiast drzwi.
## walls: po których kawałkach ścian chodzi pająk: skąd, dokąd i jak wysoko, jeśli nie 1,7 m.
## notebook: zeszyt do zapisu gry, a camera to jego zbliżenie.
const ROOMS := {
	"schronienie": {"name": "Dom przy zboczu", "back": Vector2(778, 483), "back_yaw": 0.0, "yaw": PI, "ambience": "amb_room", "music": "music_safe", "spots": [
		{"id": "room_door", "at": Vector2(0.6, -2.6), "r": 1.3, "exit": true},
		{"id": "trunk", "at": Vector2(-2.9, -0.62), "r": 1.7},
		{"id": "bed", "at": Vector2(-2.1, 1.9), "r": 1.7},
		{"id": "books", "at": Vector2(2.15, 2.4), "r": 1.4},
		{"id": "desk", "at": Vector2(0.38, 2.25), "r": 1.6, "notebook": true, "camera": "schron_zeszyt"},
		{"id": "refuge_pens", "at": Vector2(-0.82, 2.28), "r": 1.35, "spark": true, "height": 0.72, "item": "pen", "amount": 2},
		{"id": "stove", "at": Vector2(2.75, 0.62), "r": 1.5},
		{"id": "washbasin", "at": Vector2(3.0, 1.70), "r": 1.35, "wash": true},
		{"id": "armchair", "at": Vector2(2.4, -1.5), "r": 1.65, "item": "bottle", "prop": [0.262, 30.0, -90.0, 0.0], "on": Vector2(1.72, -1.28)},
		{"id": "radio", "at": Vector2(1.55, -2.35), "r": 1.4},
		{"id": "shelf", "at": Vector2(2.85, -0.78), "r": 1.5, "spark": true, "height": 1.65, "item": "antidote", "prop": [1.528, 90.0, -90.0, 0.0], "on": Vector2(3.17, -0.845)},
		{"id": "suitcases", "at": Vector2(-2.7, -2.2), "r": 1.5, "spark": true, "height": 0.6, "doc": "suitcase", "gives": "shop_key"},
		{"id": "pipe", "at": Vector2(-0.75, -2.5), "r": 1.15, "spark": true, "height": 0.85, "item": "pipe", "prop": [0.19, 176.0, -72.0, 0.0]},
	]},
	"chata": {"name": "Chata rybacka", "back": Vector2(533, 628), "back_yaw": -PI / 2.0, "yaw": PI / 2.0,
		"walls": [[Vector2(-2.7, 2.26), Vector2(1.1, 2.26), 1.5], [Vector2(-2.98, -1.4), Vector2(-2.98, 1.0), 1.5]], "spots": [
		{"id": "hut_door", "at": Vector2(-3.0, -0.75), "r": 1.3, "exit": true},
		{"id": "crowbar", "at": Vector2(-0.95, -2.2), "r": 1.35, "spark": true, "height": 1.6, "item": "crowbar", "prop": [1.53, 180.0, 0.0, 90.0], "on": Vector2(-1.02, -2.225)},
		{"id": "hut_knife", "when": "day", "at": Vector2(1.95, 1.75), "r": 1.65, "spark": true, "height": 0.9, "item": "knife", "prop": [0.775, 28.0, -90.0, 0.0], "on": Vector2(1.78, 1.76)},
		{"id": "note", "when": "night", "at": Vector2(1.95, 1.75), "r": 1.65, "spark": true, "height": 0.85, "doc": true},
		{"id": "hut_crates", "when": "day", "at": Vector2(-2.65, -1.95), "r": 1.6},
		{"id": "hut_ammo", "when": "night", "at": Vector2(-2.65, -1.95), "r": 1.6, "spark": true, "height": 1.05, "item": "ammo", "amount": 6},
		{"id": "hut_ladder", "at": Vector2(2.6, 0.15), "r": 1.45},
		{"id": "hut_bed", "at": Vector2(-1.9, 1.75), "r": 1.6, "spark": true, "height": 0.65, "item": "bottle", "prop": [0.635, 65.0, 0.0, 200.0], "on": Vector2(-1.45, 1.6)},
		{"id": "hut_net", "at": Vector2(2.35, -0.95), "r": 1.45},
	]},
	"dom": {"name": "Dom przy placu", "back": Vector2(636, 693), "back_yaw": PI, "yaw": 0.0,
		"walls": [[Vector2(-3.4, 2.86), Vector2(1.2, 2.86)], [Vector2(-3.78, 0.1), Vector2(-3.78, 1.6)]], "spots": [
		{"id": "house_door", "at": Vector2(-1.6, 2.9), "r": 1.3, "exit": true},
		{"id": "house_stairs", "at": Vector2(3.3, -1.75), "r": 1.35, "door": "pietro", "stairs": true},
		{"id": "house_table", "at": Vector2(0.15, 0.35), "r": 1.65},
		{"id": "house_fire", "at": Vector2(-0.9, -2.0), "r": 1.5, "hearth": true},
		{"id": "house_books", "at": Vector2(-3.6, -1.15), "r": 1.4},
		{"id": "house_shelf", "at": Vector2(1.72, -2.6), "r": 1.3},
		{"id": "house_wine", "at": Vector2(0.18, -0.95), "r": 0.95},
		{"id": "house_photos", "at": Vector2(1.95, 2.6), "r": 1.3, "camera": "dom_zdjecie"},
		{"id": "house_dog", "at": Vector2(-0.45, 2.55), "r": 1.15},
	], "zombies": [
		{"at": Vector2(-1.15, -1.35), "yaw": 0.0, "mode": "still", "model": 2},
	]},
	"pietro": {"name": "Dom przy placu, piętro", "yaw": PI, "spots": [
		{"id": "landing_stairs", "at": Vector2(0.4, -1.85), "r": 1.0, "door": "dom", "enter": Vector2(3.25, -2.4), "enter_yaw": -PI / 2.0, "stairs": true},
		{"id": "landing_host", "at": Vector2(-0.95, -0.55), "r": 1.1, "door": "gospodarz"},
		{"id": "landing_brother", "at": Vector2(0.95, 1.05), "r": 1.1, "door": "pokoj"},
		{"id": "landing_window", "at": Vector2(0.0, 3.05), "r": 1.15},
		{"id": "landing_flowers", "at": Vector2(-0.85, 1.8), "r": 1.3},
	]},
	"jaskinia": {"name": "Jaskinia", "yaw": PI / 2.0, "flesh": true, "spots": [
		{"id": "cave_hole", "at": Vector2(-8.55, 7.5), "r": 1.3, "camera": "jaskinia_dziura"},
		{"id": "cave_helmet", "at": Vector2(0.75, 6.55), "r": 1.2},
		{"id": "cave_bottle", "at": Vector2(9.05, -5.0), "r": 1.25, "spark": true, "height": 0.25, "empty": true, "item": "bottle", "prop": [0.04, 65.0, 0.0, 0.0]},
	]},
	"gospodarz": {"name": "Pokój gospodarza", "yaw": -PI / 2.0, "spots": [
		{"id": "host_door", "at": Vector2(2.75, -1.15), "r": 1.25, "door": "pietro", "enter": Vector2(-0.45, -0.55), "enter_yaw": PI / 2.0},
		{"id": "host_bandage", "at": Vector2(0.62, -0.62), "r": 1.1, "spark": true, "height": 0.12, "item": "bandage", "prop": [0.004, 25.0, 0.0, 0.0], "on": Vector2(0.62, -0.62)},
		{"id": "host_bed", "at": Vector2(-0.35, 0.9), "r": 1.75},
		{"id": "host_stand", "at": Vector2(1.02, 2.0), "r": 1.3},
		{"id": "host_wardrobe", "at": Vector2(2.35, 0.95), "r": 1.45},
		{"id": "host_drawers", "at": Vector2(-1.05, -2.05), "r": 1.25},
		{"id": "host_window", "at": Vector2(-2.7, -0.55), "r": 1.15},
	]},
	"pokoj": {"name": "Pokój brata", "yaw": PI / 2.0,
		"walls": [[Vector2(-2.2, 1.96), Vector2(2.2, 1.96), 1.4], [Vector2(-2.58, -1.6), Vector2(-2.58, 1.1), 1.4]], "spots": [
		{"id": "attic_door", "at": Vector2(-2.6, -1.0), "r": 1.3, "door": "pietro", "enter": Vector2(0.45, 1.05), "enter_yaw": -PI / 2.0},
		{"id": "notes", "when": "day", "at": Vector2(-1.5, 1.55), "r": 1.7, "spark": true, "height": 0.85, "doc": true},
		{"id": "attic_bottle", "when": "day", "at": Vector2(-0.35, 1.1), "r": 1.0, "spark": true, "height": 0.3, "item": "bottle", "prop": [0.082, 40.0, -90.0, 0.0], "on": Vector2(-0.35, 1.15)},
		{"id": "letter", "when": "night", "at": Vector2(-1.5, 1.55), "r": 1.7, "spark": true, "height": 0.85, "doc": true},
		{"id": "attic_plan", "at": Vector2(-0.75, 1.95), "r": 1.4},
		{"id": "attic_bed", "at": Vector2(1.45, 1.5), "r": 1.6, "spark": true, "height": 0.65, "item": "bandage", "amount": 2},
		{"id": "attic_helmet", "at": Vector2(1.05, -1.75), "r": 1.2},
		{"id": "attic_window", "at": Vector2(2.3, 0.1), "r": 1.25, "spark": true, "height": 1.0, "item": "antidote", "prop": [0.845, 90.0, -90.0, 0.0], "on": Vector2(2.47, 0.12)},
		{"id": "attic_wardrobe", "at": Vector2(-0.35, -1.7), "r": 1.45, "spark": true, "height": 1.2, "item": "pen"},
	]},
	"sklep": {"name": "Sklep", "back": Vector2(702, 785), "back_yaw": -PI / 2.0, "yaw": PI / 2.0,
		"walls": [[Vector2(-3.98, -1.7), Vector2(-3.98, 2.6)], [Vector2(-3.6, -2.96), Vector2(0.5, -2.96)]], "spots": [
		{"id": "shop_door", "at": Vector2(-4.0, 0.0), "r": 1.3, "exit": true},
		{"id": "shop_crate", "at": Vector2(-3.25, -2.35), "r": 1.5, "pry": true, "item": "shells", "amount": 4},
		{"id": "hand", "at": Vector2(1.75, 0.35), "r": 1.05, "spark": true, "height": 1.35, "item": "clock_hand"},
		{"id": "shotgun", "at": Vector2(1.44, 0.95), "r": 1.15, "spark": true, "height": 1.2, "item": "shotgun", "prop": [1.055, 177.0, 0.0, 90.0]},
		{"id": "ledger", "at": Vector2(1.45, 1.95), "r": 1.4, "spark": true, "height": 1.15, "doc": true},
		{"id": "shop_meat", "at": Vector2(-0.7, 1.95), "r": 1.3, "spark": true, "height": 1.7, "item": "barn_key"},
		{"id": "shop_scales", "at": Vector2(1.1, -0.75), "r": 1.1, "spark": true, "height": 1.2, "item": "bottle", "prop": [1.105, 160.0, -90.0, 0.0], "on": Vector2(1.18, -1.12)},
		{"id": "shop_back", "at": Vector2(4.0, -2.4), "r": 1.2, "sound": true},
	], "zombies": [
		{"at": Vector2(-1.55, 1.0), "yaw": 170.0, "mode": "feed", "model": 1},
		{"at": Vector2(2.45, 2.0), "yaw": 175.0, "mode": "lurk", "model": 3},
	]},
	"burmistrz": {"name": "Dom burmistrza", "back": Vector2(564, 477), "back_yaw": PI / 2.0, "yaw": -PI / 2.0,
		"walls": [[Vector2(0.2, -3.36), Vector2(4.6, -3.36), 1.9], [Vector2(-4.6, -3.36), Vector2(-1.2, -3.36), 1.9], [Vector2(4.98, -3.0), Vector2(4.98, 2.2), 1.9]], "spots": [
		{"id": "mayor_door", "at": Vector2(5.0, 0.35), "r": 1.35, "exit": true},
		{"id": "clock", "at": Vector2(-0.55, -3.1), "r": 1.4, "clock": true},
		{"id": "mayor_letter", "at": Vector2(-3.05, -2.1), "r": 1.5, "spark": true, "height": 0.85, "doc": "mayor"},
		{"id": "mayor_ammo", "at": Vector2(1.0, -3.15), "r": 1.3, "spark": true, "height": 1.0, "item": "ammo", "amount": 8},
		{"id": "rifle", "at": Vector2(2.12, 3.10), "r": 1.35, "spark": true, "height": 0.9, "item": "rifle", "prop": [0.36, 180.0, -80.0, 0.0]},
		{"id": "mayor_portrait", "at": Vector2(0.4, 2.5), "r": 2.4},
		{"id": "mayor_gate", "at": Vector2(-2.85, 2.8), "r": 1.6, "sound": true},
		{"id": "backpack", "at": Vector2(-3.55, 1.85), "r": 1.35, "spark": true, "height": 0.62, "item": "backpack", "prop": [0.0, 20.0, 0.0, 0.0], "on": Vector2(-3.55, 2.09)},
		{"id": "mayor_books", "at": Vector2(-4.7, -0.1), "r": 1.4, "spark": true, "height": 1.1, "item": "slugs", "amount": 2},
	], "zombies": [
		{"at": Vector2(-3.7, 0.9), "yaw": -80.0, "mode": "still", "model": 0},
		{"at": Vector2(-1.7, -1.5), "yaw": 200.0, "mode": "wander", "model": 1},
	]},
	"willa": {"name": "Wielka willa", "back": Vector2(1107, 361), "back_yaw": 0.0, "yaw": PI, "tiles": Rect2(-4.75, -9.2, 9.5, 11.5), "spots": [
		{"id": "villa_door", "at": Vector2(0.0, -8.8), "r": 1.25, "exit": true},
		{"id": "servant", "at": Vector2(1.72, -8.6), "r": 1.25, "spark": true, "height": 0.9, "doc": true},
		{"id": "villa_stairs", "at": Vector2(0.0, -3.4), "r": 1.6},
		{"id": "villa_cellar", "at": Vector2(0.0, 2.1), "r": 1.3, "sound": true},
		{"id": "villa_pram", "at": Vector2(-3.9, 1.6), "r": 1.3},
		{"id": "villa_study", "at": Vector2(-10.15, -4.9), "r": 1.2, "sound": true},
		{"id": "villa_reading", "at": Vector2(-7.6, -2.35), "r": 1.35, "spark": true, "height": 0.84, "item": "ammo", "amount": 6},
		{"id": "villa_shelves", "at": Vector2(-8.05, 0.5), "r": 1.0},
		{"id": "villa_shut", "at": Vector2(7.3, -3.25), "r": 1.0, "sound": true},
		{"id": "villa_hearth", "at": Vector2(5.8, 1.45), "r": 1.35},
		{"id": "villa_portrait", "at": Vector2(10.35, 3.9), "r": 1.25},
		{"id": "villa_belt", "at": Vector2(9.75, 1.35), "r": 1.0},
		{"id": "villa_table", "at": Vector2(-5.9, 7.2), "r": 1.1, "spark": true, "height": 0.85, "item": "medicine"},
		{"id": "villa_maids", "at": Vector2(-9.4, 6.9), "r": 1.2, "sound": true},
		{"id": "villa_kitchen", "at": Vector2(9.4, 5.5), "r": 1.2, "sound": true},
		{"id": "villa_sideboard", "at": Vector2(9.15, 8.2), "r": 1.35, "spark": true, "height": 1.0, "item": "shells", "amount": 2},
	], "zombies": [
		{"kind": "mute", "at": Vector2(-7.3, 2.75), "yaw": -10.0, "mode": "still"},
		{"at": Vector2(0.4, 9.0), "yaw": -70.0, "mode": "wander", "model": 1},
		{"at": Vector2(-6.35, -0.35), "yaw": 130.0, "mode": "corpse", "model": 4},
		{"at": Vector2(10.5, 2.35), "yaw": 200.0, "mode": "corpse", "model": 2},
	]},
	"kosciol": {"name": "Kościół", "back": Vector2(799, 524), "back_yaw": -PI / 2.0, "yaw": PI / 2.0, "stone": true, "ambience": "amb_church",
		"walls": [[Vector2(-7.4, 4.36), Vector2(3.4, 4.36), 2.6], [Vector2(-5.8, -4.36), Vector2(5.2, -4.36), 2.6]], "spots": [
		{"id": "church_door", "at": Vector2(-8.0, 0.0), "r": 1.5, "exit": true},
		{"id": "prayer", "at": Vector2(-7.0, 2.35), "r": 1.3, "spark": true, "height": 0.95, "doc": true},
		{"id": "church_ammo", "at": Vector2(-3.0, 3.75), "r": 1.7, "spark": true, "height": 0.6, "item": "shells", "amount": 3},
		{"id": "church_bandage", "at": Vector2(0.5, -3.75), "r": 1.6, "spark": true, "height": 0.6, "item": "medicine", "prop": [0.545, 20.0, -90.0, 0.0], "on": Vector2(0.35, -4.12)},
		{"id": "font", "at": Vector2(-6.45, -2.2), "r": 1.3, "spark": true, "height": 1.3, "item": "antidote", "prop": [1.10, 60.0, -84.0, 0.0], "on": Vector2(-6.42, -2.14)},
		{"id": "altar", "at": Vector2(5.3, 0.0), "r": 1.6},
		{"id": "flesh_cross", "at": Vector2(7.6, 1.2), "r": 1.2},
		{"id": "slab", "at": Vector2(6.6, 0.0), "r": 1.3, "slab": true},
	], "zombies": [
		{"at": Vector2(4.05, -0.62), "yaw": 90.0, "mode": "feed", "model": 4},
		{"at": Vector2(4.05, 0.62), "yaw": 90.0, "mode": "feed", "model": 3},
		{"at": Vector2(3.05, -1.75), "yaw": 82.0, "mode": "still", "model": 0},
		{"at": Vector2(3.15, 1.55), "yaw": 100.0, "mode": "still", "model": 2},
		{"kind": "spider", "at": Vector2(-1.9, -4.36), "yaw": 0.0, "mode": "wall"},
	]},
	"stodola": {"name": "Większa stodoła", "back": Vector2(630, 351), "back_yaw": 0.0, "yaw": PI,
		"walls": [[Vector2(-1.7, 3.36), Vector2(1.5, 3.36), 1.95], [Vector2(4.46, -2.3), Vector2(4.46, 1.6), 1.95]], "spots": [
		{"id": "barn_door", "at": Vector2(0.0, -3.4), "r": 1.4, "exit": true},
		{"id": "axe", "at": Vector2(0.55, 1.55), "r": 1.35, "spark": true, "height": 0.85, "item": "axe", "prop": [0.735, 120.0, 30.0, 180.0], "on": Vector2(0.34, 1.43)},
		{"id": "barn_medicine", "at": Vector2(-3.95, 0.5), "r": 1.35, "spark": true, "height": 1.05, "item": "medicine", "prop": [0.945, 80.0, -90.0, 0.0], "on": Vector2(-4.12, 0.5)},
		{"id": "barn_tools", "at": Vector2(-4.2, -1.95), "r": 1.25},
		{"id": "barn_ladder", "at": Vector2(-1.55, 0.25), "r": 1.1},
		{"id": "barn_cocoon", "at": Vector2(2.28, 2.7), "r": 1.35},
		{"id": "barn_meat", "at": Vector2(3.05, 0.8), "r": 1.3},
	], "zombies": [
		{"kind": "spider", "at": Vector2(0.9, 3.36), "yaw": 0.0, "mode": "wall"},
	]},
	"podziemia": {"name": "Pod kościołem", "yaw": PI / 2.0, "stone": true, "ambience": "amb_mine", "spots": [
		{"id": "crypt_ladder", "at": Vector2(-4.6, -0.55), "r": 1.15, "door": "kosciol", "enter": Vector2(6.5, 1.35), "enter_yaw": PI, "stairs": true},
		{"id": "crypt_rubble", "at": Vector2(-6.4, 0.0), "r": 1.25},
		{"id": "crypt_brine", "at": Vector2(-2.85, 3.15), "r": 1.35},
		{"id": "crypt_table", "at": Vector2(1.5, 2.7), "r": 1.4, "spark": true, "height": 0.95, "item": "shells", "amount": 2},
		{"id": "crypt_signs", "at": Vector2(5.45, 2.7), "r": 1.4},
		{"id": "medal", "at": Vector2(7.9, 0.0), "r": 1.35, "spark": true, "height": 1.15, "item": "medal", "camera": "pod_medalion"},
	], "zombies": [
		{"at": Vector2(0.75, 3.55), "yaw": 200.0, "mode": "still", "model": 1},
	]},
	"pod_wieza": {"name": "Pod wieżą", "back": Vector2(577.5, 748), "back_yaw": PI / 2.0, "yaw": PI / 2.0, "stone": true, "ambience": "amb_house", "spots": [
		{"id": "den_ladder", "at": Vector2(-2.05, -0.95), "r": 1.2, "exit": true, "stairs": true},
		{"id": "board", "at": Vector2(2.6, 0.15), "r": 1.35, "camera": "nora_tablica"},
		{"id": "den_claws", "at": Vector2(2.6, 1.35), "r": 1.0},
		{"id": "den_bed", "at": Vector2(-1.3, 1.5), "r": 1.35},
		{"id": "den_crates", "at": Vector2(1.75, -1.5), "r": 1.25, "spark": true, "height": 0.75, "item": "ammo", "amount": 4},
	]},
}

## Zasada całej gry: naboi jest zawsze mniej, niż potrzeba na wszystkich. Kto chce przejść dalej, musi omijać, uciekać i bić z bliska.
## Pilnuje tego tests/ammo.tscn. Kto dokłada tu naboje albo zabiera przeciwników, niech go uruchomi.
## Naboje, które leżą razem z bronią: miejsce: [co, ile].
const SPARE := {"sailor": ["ammo", 6], "shotgun": ["shells", 2], "rifle": ["slugs", 2]}

## Zombie w miasteczku. Pierwszy żeruje w altance. Ten od psa jest osobno, w Night.
const ZOMBIES := [
	Vector2(762.1, 544.2), Vector2(845, 612), Vector2(643, 246), Vector2(664, 790), Vector2(1015, 445), Vector2(602, 835), Vector2(738, 200),
	Vector2(572, 545), Vector2(568, 420), Vector2(566, 272), Vector2(648, 384), Vector2(648, 472), Vector2(836, 463), Vector2(925, 445), Vector2(580, 772),
]
## Ci pojawiają się dopiero po danym zdarzeniu: flaga i miejsca, na ulicach (px) albo w pokoju (room i at).
const LATE := {
	"letter": [{"kind": "spider", "room": "dom", "at": Vector2(-0.9, 2.86), "mode": "wall", "camera": "dom_wejscie"}],
	"hand": [{"kind": "zombie", "px": Vector2(676, 748)}, {"kind": "meat", "px": Vector2(648, 662), "mode": "feed", "yaw": 90.0}],
	"church_key": [
		{"kind": "meat", "px": Vector2(596, 505)},
		{"kind": "zombie", "px": Vector2(706, 560)}, {"kind": "zombie", "px": Vector2(705, 554)},  # stoją obok siebie, w sam raz na dwururkę
		{"kind": "pig", "px": Vector2(756.6, 548.3), "mode": "feed", "yaw": -89.0, "camera": "altanka_zblizenie"},
	],
}
## Potwory z dala od głównej drogi, dla tych, którzy zwiedzają całe miasteczko. Rzeźnika tu nie ma, bo pierwszy raz wychodzi dopiero z zaplecza sklepu.
const MONSTERS := [
	{"id": "basen_1", "kind": "meat", "px": Vector2(556, 918), "yaw": 0.0, "mode": "wander"},
	{"id": "basen_2", "kind": "meat", "px": Vector2(540, 912), "yaw": 90.0, "mode": "wander"},
	{"id": "kopalnia", "kind": "meat", "px": Vector2(545, 236), "yaw": 180.0, "mode": "feed"},
	{"id": "kopalnia_2", "kind": "spider", "px": Vector2(562, 222), "yaw": 200.0, "mode": "wander"},
	{"id": "willa_2", "kind": "meat", "px": Vector2(1118, 376), "yaw": 0.0, "mode": "wander"},
]

## Zagadki, które bohater szkicuje na mapie: numer miejsca, rysunek, flaga, po której jest po sprawie, i gdzie obok numeru stoi rysunek.
const PUZZLES := {
	"clock": [9, "clock", "church_key", Vector2(-16, 1)],
	"slab": [10, "ring", "slab_moved", Vector2(16, 1)],
	"shop_crate": [6, "crate", "shop_crate", Vector2(16, 1)],
	"tomb": [2, "padlock", "", Vector2(14, 1)],
	"hatch": [3, "circles", "", Vector2(0, 14)],
	"pool": [4, "grate", "", Vector2(-15, 2)],
}

## Wszystko, co może dostać znak na mapie.
static var marks: Array = PUZZLES.keys() + SPOTS.filter(func(s: Dictionary) -> bool: return s.has("place") and not PUZZLES.has(s["id"])).map(func(s: Dictionary) -> String: return s["id"])

## Pojedyncze kwestie w scenkach.
const LINES := {
	"wash": "Mam krew na twarzy i rękach.\nOpłukać się?",
	"washed": ["Woda spływa czerwona, potem różowa, a na końcu czysta.", "Ręce wyglądają jak dawniej. Tylko wyglądają."],
	"boards": ["Wbijam łom pod deskę i ciągnę. Ani drgnie.", "Gwoździe siedzą tak, jakby wrosły w drewno."],
	"hole": ["Ze środka bije ciepło. Nie takie jak od ognia.", "Jest ciasno, ale chyba się wcisnę."],
	"cave": ["Ściany są ciepłe i mokre.", "I ruszają się."],
	"knife": ["Broń zmienia się {swap_knife}.\nCelowanie: {aim}. Cios: {fire}."],
	"no_pen": ["Nie mam czym pisać. Kałamarz jest pełny, ale potrzebuję pióra."],
	"bell": ["Dzwon w kościele. A przecież wrota są zamknięte."],
	"unlocked": ["Klucz pasuje. Zamek puścił.", "Już mi się nie przyda, więc zostawiam go w drzwiach."],
	"too_close": ["Nie teraz. Są za blisko!"],
	"shotgun": ["Pod ladą stoi pudełko po nabojach. Zostały w nim dwa.", "Dwururka. Oba naboje idą naraz, więc po każdym strzale trzeba ładować.\nBroń zmienia się {swap}."],
	"rifle": ["Strzelba myśliwska. Jedna kula, ale nic nie ustoi po niej na nogach.\nMieści trzy naboje, wchodzą pojedynczo.", "W kieszeni na kolbie są jeszcze dwa naboje.\nBroń zmienia się {swap_rifle}."],
	"axe": ["Szybsza i mocniejsza od rury, ale trzeba podejść bliżej.\nPrzytrzymany cios idzie znad głowy.", "Broń zmienia się {swap_axe}."],
	"pipe": ["Celowanie: {aim}.\nZamach: {fire}.", "Przytrzymany cios idzie znad głowy: jest wolniejszy, ale zwala z nóg.\nBroń zmienia się {swap_pipe}."],
	"pry": ["Zabita gwoździami. Łom powinien wystarczyć."],
	"clock_blind": ["Zegar szafkowy. Ma tylko małą wskazówkę, dużą ktoś wyjął.", "Obudowa jest podwójna. Coś jest w środku, ale nie widzę zamka."],
	"clock_fits": ["Wskazówka ze sklepu pasuje na trzpień."],
	"clock_wrong": ["Wahadło kołysze się chwilę i staje. To nie ta godzina."],
	"clock_right": ["Coś szczęknęło. Obudowa się otwiera."],
	"clock_done": ["Zegar znów chodzi. Skrytka jest pusta."],
	"slab_stuck": ["Płyta z żelaznym kółkiem. Dookoła ktoś usypał krąg z soli.", "Drgnęła o włos. Gołymi rękami jej nie podniosę. Przydałby się łom."],
	"slab_open": ["Płyta z żelaznym kółkiem. Dookoła ktoś usypał krąg z soli.", "Łom wchodzi w szczelinę."],
	"slab_down": ["Drabina. Z dołu bije ciepło.", "Pachnie woskiem i czymś słodkim."],
	"medal_known": ["Pasuje do tablicy pod wieżą. Są tam trzy takie miejsca."],
	"medal_dark": ["Pierwszy.", "Nie wiem, skąd to wiem. Są jeszcze dwa."],
	"alone": ["Wołałem do niego jak do człowieka. A on klęczał i jadł.", "Słychać ich więcej, z każdej strony. Na wszystkich nabojów mi nie wystarczy.\nLepiej ich omijać.", "Deski z drzwi są zerwane. Mogę teraz wejść tam, gdzie przed zmrokiem było zabite.\nMuszę znaleźć brata."],
	"unarmed": ["Nie mam nawet broni. Przewoźnik w porcie trzymał coś w dłoni."],
	"rot": ["Nie było mnie tu najwyżej godzinę.", "Ściany zgniły, jakby minęły lata."],
}

## Dokumenty, przy których leży pióro.
const PENS := ["note", "mayor_letter", "prayer"]

const LOOK := {
	"hut": ["Chata rybacka. Drzwi są uchylone."],
	"notice": ["Obok drzwi ktoś przybił urzędowe ogłoszenie."],
	"notice_empty": ["Ogłoszenie burmistrza. Światła mają się palić, nawet gdy nikogo nie ma."],
	"ladder": ["Drabina oparta o ścianę. Nad nią nie ma okna ani drzwi, tylko deski.", "Zasłania boczne wejście do chaty. Zaryglowane od środka."],
	"cross": ["Krzyż wysoki jak dom. Nie jest z drewna.", "To mięso. Ciepłe.\nWydaje mi się, że oddycha."],
	"tomb": ["Kamienne płyty, a pod nimi zejście do grobowca.", "Zamknięte na mosiężną kłódkę. Klucza nigdzie nie widać."],
	"tower": ["Wieża rybacka. Na górze wciąż pali się lampa, ale drzwi zabito deskami."],
	"hatch": ["Klapa w ziemi, tuż obok wieży. Desek już nie ma.", "Ktoś wyrył na deskach trzy koła. Z dołu dochodzi cichy skowyt."],
	"house4": ["Duży dom z balkonem. Deski leżą na progu, wyłamane.", "Drzwi i tak nie puszczą. Od środka ktoś zastawił je meblami."],
	"pool": ["Basen w ogrodzie. Woda jest czarna i zimna.", "Na dnie majaczy krata. Najpierw trzeba by spuścić wodę."],
	"house5": ["Dom przy placu. Tu się ocknąłem."],
	"shop": ["Sklep. Zamknięty na klucz.", "Spod drzwi czuć zgniłe mięso."],
	"town_hall": ["Ratusz. Drzwi zamknięte od środka.", "Zegar stanął na 3:07."],
	"house8": ["Zamknięte. Przez szybę widać salon i pusty bar."],
	"mayor": ["Dom burmistrza. Po deskach zostały wygięte gwoździe.", "Drzwi ustępują bez oporu."],
	"church": ["Wrota kościoła. Zamknięte.", "Po drugiej stronie ktoś powoli przesuwa ławki."],
	"barn11": ["Mała stodoła. W środku tylko słoma i zapach kurzu."],
	"mine": ["Kopalnia soli. Wrota zabezpieczono łańcuchem.", "To tutaj pracował mój brat."],
	"barn13": ["Większa stodoła. Kłódka na wrotach trzyma mocno.", "Pachnie sianem i czymś jeszcze."],
	"chained": ["Parter opleciono łańcuchami. Bez narzędzia nie wejdę.", "Zza drzwi ciągnie chłodem, jak z szybu."],
	"stairs": ["Schody od strony zbocza. Ktoś przebił się przez deski.", "Drzwi nie są zamknięte."],
	"trunk": ["Stary kufer. Zmieści się w nim wszystko, czego nie chcę nosić."],
	"books": ["Książki o górnictwie, modlitewniki, kilka powieści.", "Połowa ma kartki sztywne od soli."],
	"desk": ["Otwarty zeszyt. Ktoś liczył w nim dni i worki soli.", "Ostatni wpis to kreska przez całą stronę. Dalej kartki są puste.", "Mógłbym zapisać tu, co mnie spotkało."],
	"bed": ["Czysta pościel. Dawno nie widziałem niczego równie kuszącego.", "Ale nie zasnę, dopóki nie znajdę brata."],
	"refuge_pens": ["Stolik nocny. Świeca wypaliła się dopiero do połowy."],
	"refuge_pens_take": ["Leżą na nim dwa gęsie pióra. Zaostrzone."],
	"stove": ["Piecyk jest gorący. Ktoś dołożył do ognia niedawno.", "Dziwne. Na schodach nie było żadnych śladów."],
	"washbasin": ["Umywalka. Z kranu leci zimna, czysta woda, jedyna w tym mieście bez soli.", "Lustro zmatowiało i niczego już nie odbija. Może to i lepiej."],
	"armchair": ["Wytarty fotel. Aż kusi, żeby usiąść.", "Zegar nad nim stanął na 3:07."],
	"armchair_take": ["Obok, na stosie książek, stoi butelka whisky.\nKtoś próbował tu zapomnieć."],
	"radio": ["Radio. Na każdej stacji ten sam szum.", "Kiedy podkręcam głośność, szum zaczyna oddychać."],
	"radio_letter": ["W szumie słychać czyjś głos. Równy, jakby czytał z kartki.", "„…sąsiedzi nic nie słyszeli…”"],
	"radio_hand": ["Ten sam głos. Teraz trochę wyraźniejszy.", "„…drzwi były zamknięte od środka…”"],
	"radio_church_key": ["Głos na chwilę milknie, jakby odwracał kartkę.", "„…wciąż nie chce otworzyć…”"],
	"shelf": ["Półka z puszkami. Etykiety dawno odpadły."],
	"shelf_take": ["Na brzegu stoi wąska fiolka z pająkiem na etykiecie. Antidotum."],
	"suitcases": ["Walizki. Na jednej są inicjały mojego brata."],
	"suitcases_take": ["Pod koszulami leży klucz z kartonikiem na sznurku."],
	"suitcases_empty": ["Walizka brata. Spakował się, ale nigdzie nie wyjechał."],
	"priest": ["Dom księdza. Zamknięty.", "Na balkonie leży porzucona sutanna."],
	"house16": ["Dom za mostkiem. Zamknięty na głucho."],
	"villa": ["Wielka willa. Deski z drzwi leżą na progu.", "Za drzwiami ktoś płacze. Cicho, żeby nikt nie usłyszał."],
	"villa_note": ["Do kolumny ktoś przybił kartkę. Jest mokra od krwi."],
	"villa_note_empty": ["Został gwóźdź i krew. Ślad prowadzi do drzwi, a od drzwi już nie."],
	"servant": ["Telefon z odłożoną słuchawką i plik nieotwartych listów.", "Pod nimi leży zeszyt gospodyni."],
	"servant_empty": ["Słuchawka zdjęta z widełek. Ktoś zaczął dzwonić po pomoc i się rozmyślił."],
	"villa_stairs": ["Szafa, stoły, worki z solą. Schody zastawiono i zabito deskami. Od dołu.", "Tędy na górę nie wejdę."],
	"villa_cellar": ["Drzwi do piwnicy. Zamknięte, a przez środek idzie łańcuch.", "Kłódka jest wytarta do blasku. Ktoś otwierał ją co noc."],
	"villa_pram": ["Wózek. W środku leży worek soli, starannie przykryty kocem."],
	"villa_study": ["Gabinet. Zamknięte na klucz.", "Na progu leży dziecięcy rysunek, wsunięty pod drzwi. Nikt go nie podniósł."],
	"villa_reading": ["Stół do czytania. Lampa jeszcze się pali."],
	"villa_reading_take": ["Między książkami leży pudełko naboi do rewolweru."],
	"villa_reading_empty": ["Stół do czytania. Lampa jeszcze się pali."],
	"villa_shelves": ["Prawo górnicze, ceny soli, poradniki o wychowaniu dzieci.", "Te ostatnie mają nierozcięte kartki."],
	"villa_shut": ["Zamknięte. Na drzwiach są ślady po pięściach.", "Od tej strony."],
	"villa_hearth": ["Ogień jest świeży. Ktoś dołożył drew nie dalej jak godzinę temu."],
	"villa_portrait": ["Portret rodziny. Ojcu ktoś wydłubał twarz, aż do ściany."],
	"villa_belt": ["Pas przewieszony przez krzesło. Tak, żeby był pod ręką."],
	"villa_table": ["Stół na dwadzieścia sześć osób. Na talerzach zamiast jedzenia leży sól.", "Krzesło u szczytu stoi trochę dalej od reszty."],
	"villa_table_take": ["Pod jedną z serwetek ktoś ukrył apteczkę."],
	"villa_maids": ["Pokój służby. Zamknięty od środka.", "Pukam. Za drzwiami ktoś przestaje oddychać."],
	"villa_kitchen": ["Drzwi do kuchni. Zabite gwoździami, jeden przy drugim."],
	"villa_sideboard": ["Kredens. Srebra nikt nie ruszył."],
	"villa_sideboard_take": ["W szufladzie, pod serwetkami, leżą naboje do dwururki."],
	"villa_sideboard_empty": ["Kredens. Srebra nikt nie ruszył."],
	"boat": ["Łódka. Wiosła leżą w środku."],
	"boat_back": ["Łódka. Mogę wrócić do miasteczka."],
	"pipe": ["O ścianę obok drzwi stoi oparta metalowa rura."],
	"pipe_take": ["Ciężka, ze złączką na końcu. Tym można kogoś zatrzymać."],
	"pipe_empty": ["Na podłodze została rysa. Rurą blokowano drzwi od środka."],
	"sailor": ["Człowiek w żółtym sztormiaku. Na szyi ma ślady zębów. Ludzkich zębów.", "Znam tę twarz. To on mnie tu przywiózł.", "Jest zimny i sztywny. Nie żyje od kilku dni."],
	"sailor_take": ["W zaciśniętej dłoni trzyma rewolwer.\nWystrzelił tylko raz."],
	"sailor_empty": ["Lepiej go nie ruszać."],
	"sailor_gone": ["Tu siedział przewoźnik. Została tylko krew.", "Ślady prowadzą w stronę kościoła."],
	"axe": ["Siekiera wbita w pieniek. Dookoła same drzazgi."],
	"axe_take": ["Ostrze jest świeżo naostrzone. Na trzonku zostały ślady palców."],
	"axe_empty": ["Pieniek. Nacięcia układają się w równe rzędy, jakby ktoś liczył dni."],
	"journal": ["Na skrzyni leży dziennik w skórzanej oprawie."],
	"journal_empty": ["Skrzynie po rybach. Nic więcej tu nie ma."],
	"sailor_left": ["Na deskach leży rewolwer."],
	"townsman_left": ["Na deskach zostało pudełko nabojów."],
	"townsman_gone": ["Leżał tu człowiek. Teraz jest tylko plama."],
	"townsman": ["Mieszkaniec Salt Town. A raczej to, co z niego zostało."],
	"townsman_take": ["W kieszeni kamizelki ma pudełko nabojów."],
	"stall": ["Stragan. Wśród zgniłych jabłek stoją miseczki z solą.", "Wygląda to jak ofiara. Albo zapora."],
	"stall_take": ["Pod ladą leżą dwa czyste opatrunki."],
	"cart": ["Porzucony wózek. Ktoś pakował się w pośpiechu."],
	"cart_take": ["Pod plandeką są naboje."],
	"shrine": ["Kapliczka. Świece palą się od niedawna."],
	"shrine_take": ["Zamiast kwiatów ktoś zostawił naboje."],
	"salt": ["Sól z kopalni. Biała i drobna.", "Za drobna jak na sól."],
	"salt_take": ["W soli zakopano pudełko nabojów."],
	"hay": ["Sterta siana."],
	"hay_take": ["Ktoś tu spał. Zostawił bandaże."],
	"grave": ["Świeży grób. Ziemia zapada się od środka."],
	"grave_take": ["Na płycie leżą naboje. Pewnie nie wystarczyły."],
	"crowbar": ["Tablica z narzędziami."],
	"crowbar_take": ["Łom. Ciężki, ale może się przydać."],
	"crowbar_empty": ["Młotek, hak i kłębek liny. Nic więcej mi się nie przyda."],
	"note": ["Na biurku leży kartka zapisana w pośpiechu."],
	"note_take": ["Obok leży pióro, którym ją pisano. Atrament na końcu jeszcze nie wysechł."],
	"note_empty": ["Butelki, kartki i mapa miasteczka."],
	"hut_ammo": ["Skrzynki po rybach."],
	"hut_ammo_take": ["Na wierzchu ktoś zostawił garść nabojów."],
	"hut_ladder": ["Drabina do wędzarni. Klapa na górze jest zastawiona.", "Coś ciężkiego przesuwa się po deskach nad moją głową."],
	"hut_bed": ["Pościel jest zimna i sztywna od soli."],
	"hut_bed_take": ["Między kocami leży butelka whisky. Prawie pełna."],
	"hut_net": ["Zwinięta sieć. Zaplątało się w nią kilka zębów."],
	"house_table": ["Kolacja na pięć osób. Nikt nie zdążył zjeść.", "Jedno krzesło leży na podłodze, jakby ktoś wstał w złości."],
	"house_table_hand": ["Jedzenie porosło pleśnią. Godzinę temu było jeszcze ciepłe.", "Krzesła nikt nie podniósł."],
	"house_fire": ["Kominek jest zimny. W środku tylko popiół i całe cegły.", "Nie ma żadnej dziury. Nie ma nawet szczeliny."],
	"house_fire_hand": ["Ogień się pali, ale nie grzeje."],
	"house_dog": ["Dwie miski i smycz na haku. Woda w misce jest świeża.", "Psa nigdzie nie ma."],
	"house_dog_dog": ["Dwie miski i smycz na haku. Karabińczyk jest pęknięty.", "Teraz wiem, gdzie jest pies."],
	"house_dog_hand": ["Dwie miski i smycz na haku. Woda zrobiła się czarna.", "Psa nigdzie nie ma."],
	"dog": ["Owczarek. Jest jeszcze ciepły.", "Na obroży zostało tylko pęknięte kółko."],
	"woodshed": ["Drewutnia. Ktoś narąbał drewna na całą zimę.", "I nie zabrał ani jednego polana."],
	"hut_knife": ["Biurko. Butelki, kartki i mapa miasteczka."],
	"hut_knife_take": ["W blacie leży nóż do ryb. Łuski na ostrzu jeszcze nie wyschły."],
	"hut_knife_empty": ["Butelki, kartki i mapa miasteczka."],
	"hut_crates": ["Skrzynki po rybach. Puste."],
	"house_shelf": ["Połowa książek leży na podłodze.", "Ktoś zrzucał je z półek po kolei, jakby czegoś za nimi szukał."],
	"house_wine": ["Rozbita butelka wina. Plama jeszcze nie wyschła."],
	"landing_window": ["Okno zabite od środka. Przez szpary widać tylko mgłę."],
	"landing_flowers": ["Zeschłe kwiaty i lampa. Ktoś dolał do niej nafty."],
	"host_bed": ["Łóżko gospodarza. Nieposłane, pościel zimna.", "Po drugiej stronie poduszka jest gładka. Spał sam."],
	"host_stand": ["Okulary i wypalona świeca. Bez okularów nie zaszedł daleko."],
	"host_wardrobe": ["Szafa otwarta na oścież. Połowa ubrań leży na podłodze.", "Pakował się w pośpiechu. Walizka została."],
	"host_drawers": ["Komoda z lustrem. Zdjęcie na blacie ktoś położył szkłem do dołu."],
	"host_window": ["Mgła podeszła pod samą szybę."],
	"host_bandage": ["Między ubraniami leży zwinięty bandaż."],
	"host_bandage_take": ["Czysty. Musiał wypaść z szafy."],
	"host_bandage_empty": ["Ubrania pachną naftaliną i dymem z kominka."],
	"notes": ["Biurko brata. Obok lampy leżą jego notatki."],
	"notes_empty": ["Biurko brata. Lampa wciąż ciepła."],
	"attic_bottle": ["Puste butelki. Brat nigdy tyle nie pił."],
	"attic_bottle_take": ["Jedna jest jeszcze pełna."],
	"attic_bottle_empty": ["Puste butelki. Brat nigdy tyle nie pił."],
	"house_books": ["Powieści, kalendarze, stare roczniki gazety.", "Wszystkie numery z października wyjęto."],
	"house_photos": ["Rodzina i pies. Twarz ojca ktoś zamazał."],
	"letter": ["Biurko brata. Na wierzchu leży koperta z moim imieniem.", "Przedtem jej tu nie było."],
	"letter_empty": ["Biurko brata. Lampa wciąż ciepła."],
	"letter_wait": ["Biurko brata. Jego notatki zniknęły.", "Miałem je w ręku kilka godzin temu."],
	"letter_take": ["Dom przy zboczu. To na górze miasteczka, zaraz za parkiem."],
	"attic_plan": ["Plan wyrobisk. Brat zakreślił na czerwono komorę 307.", "Od niej prowadzi linia, której nie ma na wydruku. Urywa się pod kościołem."],
	"attic_bed": ["Niepościelone łóżko."],
	"attic_bed_take": ["Pod poduszką leżą zwinięte bandaże."],
	"attic_bed_empty": ["Niepościelone łóżko. Pod poduszką nic już nie ma."],
	"attic_helmet": ["Zapasowy kask. Lampka nie działa.", "Swój musiał zabrać ze sobą."],
	"attic_window": ["Okno na plac. Parapet jest zasypany solą."],
	"attic_window_take": ["W soli stoi antidotum. Na etykiecie pismo brata: „na pająki”."],
	"attic_window_empty": ["Okno na plac. Parapet jest zasypany solą."],
	"attic_wardrobe": ["Robocze ubrania i jedna odprasowana koszula. Na powrót do domu."],
	"attic_wardrobe_take": ["Z kieszeni koszuli wystaje pióro. Obiecał, że będzie pisał."],
	"shop_crate": ["Skrzynia z napisem „SÓL”. Coś w niej grzechocze, ale to nie sól.", "Wieko zabito gwoździami. Bez łomu nie dam rady."],
	"shop_crate_take": ["Pod warstwą soli leżą naboje do dwururki."],
	"shop_crate_empty": ["Pusta skrzynia. Na dnie została tylko sól."],
	"shotgun": ["Na ladzie leży dwururka. Sklepikarz nie zdążył po nią sięgnąć."],
	"shotgun_take": ["Stara strzelba z kurkami na wierzchu. Załadowana."],
	"shotgun_empty": ["Lada. Drewno jest poplamione krwią."],
	"hand": ["Kasa jest uchylona."],
	"hand_take": ["Zamiast pieniędzy leży w niej czarna wskazówka zegara."],
	"hand_empty": ["Kasa. Kilka monet, których nikt już nie potrzebuje."],
	"ledger": ["Zeszyt z rachunkami."],
	"ledger_empty": ["Słoje i zaschnięta krew. Wolę nie wiedzieć czyja."],
	"shop_meat": ["Mięso wisi tu od tygodni.", "Nie widzę ani jednej muchy."],
	"shop_meat_take": ["Na ostatnim haku zamiast mięsa wisi klucz.\nW kółko wplątało się kilka źdźbeł słomy."],
	"barn_medicine": ["Warsztat. Lampa pali się jeszcze, choć nafty zostało na dnie."],
	"barn_medicine_take": ["Między puszkami stoi butelka lekarstwa. Pełna."],
	"barn_medicine_empty": ["Warsztat. Imadło, puszki z gwoździami i dogasająca lampa."],
	"barn_tools": ["Widły i kosa.", "Na zębach wideł zaschło coś zielonego."],
	"barn_ladder": ["Drabina na poddasze. Na górze jest tylko siano.", "Coś przed chwilą przestało w nim szeleścić."],
	"barn_cocoon": ["Ktoś tu wisi. Owinięty od stóp do głów.", "Spod nici wystaje róg fartucha. Teraz wiem, dlaczego sklep był zamknięty."],
	"barn_meat": ["Dwa połcie na hakach. Tu też nie ma much.", "Coś obgryzło je do połowy. Od góry."],
	"shop_scales": ["Waga. Na szalce zamiast odważnika leży sól."],
	"shop_scales_take": ["Obok stoi butelka whisky.\nSprzedawca nie zdążył jej schować."],
	"shop_back": ["Zaplecze zabite deskami. Coś ociera się o nie z drugiej strony."],
	"shop_back_open": ["Haki, pień do rąbania i wiadra z solą.", "To on wieszał tu mięso. Wolę nie sprawdzać czyje."],
	"rifle": ["Przy kominku stoi strzelba myśliwska. Długa lufa, orzechowa kolba, mosiężne okucia."],
	"rifle_take": ["Burmistrz trzymał ją pod ręką. Kurek jest odciągnięty, ale nie zdążył wystrzelić."],
	"rifle_empty": ["Kominek grzeje. Na ścianie został jaśniejszy ślad po strzelbie."],
	"mayor_letter": ["Na biurku leży list bez znaczka."],
	"mayor_letter_take": ["Przy kałamarzu zostało pióro. Burmistrzowi już się nie przyda."],
	"mayor_letter_empty": ["Biurko burmistrza. Atrament dawno zasechł."],
	"mayor_ammo": ["Barek burmistrza."],
	"mayor_ammo_take": ["Za butelkami stoi pudełko nabojów."],
	"mayor_ammo_empty": ["Barek. Butelki są pełne wody. Słonej."],
	"mayor_portrait": ["Portret burmistrza. Ktoś wydrapał mu oczy, od środka ramy."],
	"mayor_gate": ["Na piętro prowadzi krata z mosiężnym zamkiem. Bez klucza nic z tego."],
	"backpack": ["Pod schodami stoi spakowany plecak. Ktoś chciał stąd uciec.", "W środku jest tylko koc i mokra sól."],
	"backpack_take": ["Szelki są całe. Weźmie więcej niż moje kieszenie."],
	"backpack_empty": ["Na deskach został prostokąt bez kurzu."],
	"mayor_books": ["Prawo górnicze, kroniki miasta i trzy półki książek o snach."],
	"mayor_books_take": ["Za kronikami ktoś schował pudełko naboi myśliwskich."],
	"mayor_books_empty": ["Prawo górnicze, kroniki miasta i trzy półki książek o snach."],
	"prayer": ["Otwarta księga. Świece wokół niej ktoś zapalił niedawno."],
	"prayer_take": ["Zamiast zakładki między kartami tkwi pióro."],
	"prayer_empty": ["Księga parafialna. Dalsze strony są puste."],
	"church_ammo": ["Przesunięta ławka. Pod nią dogasają świece."],
	"church_ammo_take": ["Między świecami stoją naboje do dwururki, ustawione równo jak ofiara."],
	"church_ammo_empty": ["Dogasające świece."],
	"church_bandage": ["Ktoś przesiedział tu noc, z plecami przy ścianie."],
	"church_bandage_take": ["Na ławce zostawił butelkę lekarstwa. Nawet jej nie otworzył."],
	"church_bandage_empty": ["Dogasające świece i ślady butów. Urywają się w pół kroku."],
	"font": ["Chrzcielnica. Zamiast wody jest w niej sól."],
	"font_take": ["W soli tkwi fiolka antidotum. Wbita jak świeca."],
	"altar": ["Ołtarz jest mokry. To nie wino."],
	"flesh_cross": ["Taki sam krzyż jak ten na wyspie. Ciepły.", "Kiedy podchodzę, wszystkie świece pochylają się w jego stronę."],
	"crypt_rubble": ["Korytarz się zawalił. Tędy szło się do kopalni.", "Spod kamieni wysypała się sól. Ktoś próbował się przekopać. Od tamtej strony."],
	"crypt_brine": ["Beczki z mętną solanką. Z trzech ktoś zdjął wieka.", "Dłonie. Ktoś zakonserwował je starannie, jak zapasy na zimę."],
	"crypt_table": ["Piła, nóż i słoje. Wszystko ułożone równo, jak w porządnym domu."],
	"crypt_table_take": ["Pod szmatą leżą dwa naboje do dwururki."],
	"crypt_table_empty": ["Piła, nóż i słoje. Etykiety są puste."],
	"crypt_signs": ["Znaki namalowane krwią. Nie znam ich.", "A jednak ręka sama chce je dokończyć."],
	"medal": ["Na kamieniu, w misce z solą, stoi medalion z brązu.", "Pośrodku jest krzyż. Głową w dół, jak ten na ścianie."],
	"medal_take": ["Świece pochylają się w jego stronę."],
	"board": ["W pęknięciu tkwi kamienna tablica.", "„Trzy medaliony by zejść na dno”.", "Nad napisem są trzy okrągłe miejsca. Wszystkie puste."],
	"den_claws": ["Zadrapania. Nisko, na wysokości kolan.", "Coś bardzo chciało wejść w tę szczelinę. Albo z niej wyjść."],
	"den_bed": ["Materac i puste butelki. Ktoś sypiał tu częściej niż w domu."],
	"den_crates": ["Skrzynie po rybach. Drewno jest miękkie od wilgoci."],
	"den_crates_take": ["Między deskami leży pudełko nabojów."],
	"den_crates_empty": ["Skrzynie po rybach. Drewno jest miękkie od wilgoci."],
	"fountain": ["Pomnik górnika. Tabliczka: „Sól nas karmi, sól nas chroni”.", "Słowo „chroni” ktoś zadrapał do gołego kamienia."],
	"well": ["Studnia. Wiadro wisi suche.", "Z dołu słychać powolne kapanie."],
	"well_take": ["Na cembrowinie leży gęsie pióro. Suche, jakby ktoś odłożył je przed chwilą."],
	"gazebo": ["Ławki w altance. Deski są lepkie od krwi."],
	"bridge": ["Mostek nad strumieniem. Woda smakuje solą."],
	"field": ["Pszenica stoi nieskoszona. Coś wydeptało w niej ścieżkę."],
	"field_take": ["Na jej początku leży myśliwska torba. Zostały w niej naboje."],
	"field_empty": ["Ścieżka urywa się w połowie pola. Dalej nikt już nie szedł na własnych nogach."],
}

## To samo miejsce przed zmrokiem, gdy wygląda inaczej niż w nocy.
const LOOK_DAY := {
	"cave_hole": ["Tędy tu wpadłem. Jest wysoko i ślisko, ale dałbym radę się podciągnąć.", "Najpierw sprawdzę, dokąd to prowadzi."],
	"cave_helmet": ["Kask górniczy. Wrósł w ścianę.", "Ciągnę za pasek. Ściana nie puszcza."],
	"hatch": ["Klapa w ziemi, tuż obok wieży. Przybita trzema deskami.", "Na wieku ktoś wyrył trzy koła."],
	"house4": ["Duży dom z balkonem. Drzwi zabite deskami.", "Na framudze są świeże zadrapania. Od środka."],
	"house5": ["Dom przy placu. To tutaj brat wynajmował pokój.", "Jedyne drzwi przy placu, których nikt nie zabił. W środku pali się światło."],
	"shop": ["Sklep. Zamknięty na klucz.", "Spod drzwi czuć zgniłe mięso."],
	"mayor": ["Dom burmistrza. Drzwi zabito deskami, gwóźdź przy gwoździu.", "Ktoś bardzo nie chciał, żeby się otworzyły."],
	"church": ["Wrota kościoła. Zamknięte.", "Pukam. Echo odpowiada trochę za późno."],
	"barn11": ["Mała stodoła. Wrota zaparto od środka.", "Przez szparę widać tylko słomę."],
	"barn13": ["Większa stodoła. Kłódka na wrotach trzyma mocno."],
	"stairs": ["Schody do pokoju na górze. Zagrodzone deskami.", "W oknie nad nimi pali się ciepłe światło."],
	"villa": ["Wielka willa. Lampy przy drzwiach się palą, a drzwi zabito deskami.", "Na taki dom trzeba wielu gwoździ."],
	"gazebo": ["Altanka. Ławki są mokre od mgły."],
	"stall": ["Stragan. Jabłka zgniły w skrzynkach, a między nimi stoją miseczki z solą."],
	"cart": ["Porzucony wózek. Ktoś pakował się w pośpiechu i niczego nie zabrał."],
	"field": ["Pszenica stoi nieskoszona. Coś wydeptało w niej ścieżkę."],
	"hut_ladder": ["Drabina do wędzarni. Klapa na górze jest zastawiona."],
	"house_table": ["Kolacja na pięć osób. Nikt nie zdążył zjeść.", "Trzy krzesła leżą na podłodze, jakby ktoś zrywał się od stołu."],
	"house_fire": ["Ogień huczy, jakby ktoś przed chwilą dołożył.", "A w domu nie ma nikogo."],
	"attic_window": ["Okno na plac. Parapet jest zasypany solą.", "Nikt nie idzie. Od kiedy tu jestem, nikt nie przeszedł."],
}

const ALL_FOUND := ["Obszedłem całe Salt Town. Siedemnaście miejsc.", "Większość drzwi wciąż jest zamknięta. Na razie."]
## Kwestie w scenkach, bez okna z tekstem.
const SCENES := {
	"hole": "„Co to, kurwa, jest...?”",
	"empty": "„Pusta...?”",
	"pigs": "„Kurwa, co do diabła!”",
	"awake": "„Co się tutaj, kurwa, dzieje...”",
	"hello": "„Halo, przepraszam, halo! Słyszysz mnie?”",
	"dog": "„Co jest, kurwa...”",
}
const THE_END := "Pierwszy medalion z trzech. Ciąg dalszy nastąpi."

## Co bohater mówi sobie przy kolejnych butelkach. Dalej powtarza ostatnie.
const EXCUSES := ["Na rozgrzewkę.", "Ostatnia.", "Tym razem naprawdę ostatnia."]

## Głosy zza zamkniętych drzwi i spod ziemi: pokój ("" to miasteczko) i miejsce w nim, z jak daleka słychać, dźwięki i co ile sekund.
const VOICES := [
	{"room": "", "px": Vector2(1107, 352), "r": 9.0, "sounds": ["placz1", "placz2", "placz1", "zostaw_mnie"], "every": 7.0},
	{"room": "willa", "at": Vector2(0.0, 1.4), "r": 9.5, "sounds": ["placz1", "placz2", "zostaw_mnie"], "every": 9.0},
	{"room": "", "px": Vector2(569, 748), "r": 7.0, "sounds": ["skomlenie1", "skomlenie2"], "every": 8.0},
	{"room": "pod_wieza", "at": Vector2(3.0, 0.15), "r": 6.0, "sounds": ["skomlenie1", "skomlenie2"], "every": 11.0},
]

const CONTROLS_TANK := [["W / S", "do przodu i do tyłu"], ["A / D", "obrót"], ["Shift", "bieg"], ["Q", "zwrot w tył"], ["E, Spacja", "akcja, strzał, cios"], ["Ctrl, prawy przycisk", "celowanie"],
	["R", "przeładowanie"], ["F, 1-6", "wybór broni"], ["T", "latarka"], ["M", "mapa"], ["Tab", "ekwipunek"], ["Esc", "pauza, wstecz"]]
const CONTROLS_PAD := [["Strzałki, gałka", "ruch i obrót"], ["□", "bieg"], ["R2", "celowanie"], ["✕", "akcja, strzał, cios"], ["○", "wstecz"], ["△", "mapa"], ["Options, panel", "ekwipunek"],
	["Create", "pauza"], ["R1", "przeładowanie"], ["L1", "zmiana broni"], ["L2", "zwrot w tył"], ["R3", "latarka"]]
const CONTROLS_MODERN := [["WSAD", "ruch względem kamery"], ["Shift", "bieg"], ["Q", "zwrot w tył"], ["E, Spacja", "akcja, strzał, cios"], ["Ctrl, prawy przycisk", "celowanie"],
	["R", "przeładowanie"], ["F, 1-6", "wybór broni"], ["T", "latarka"], ["M", "mapa"], ["Tab", "ekwipunek"], ["Esc", "pauza, wstecz"]]


## Klucz tekstu, który pasuje do tego, co już się wydarzyło, na przykład "radio_hand". Liczy się ostatnie ze zdarzeń.
static func look_now(id: String) -> String:
	for event: String in ["church_key", "hand", "letter", "dog"]:
		if Game.flags.get(event, false) and LOOK.has("%s_%s" % [id, event]):
			return "%s_%s" % [id, event]
	return id


## Opis miejsca, taki jak teraz: przed zmrokiem, w nocy albo po którymś ze zdarzeń.
static func look(id: String) -> Array:
	return LOOK_DAY[id] if Game.day() and LOOK_DAY.has(id) else LOOK[look_now(id)]


## Miejsce w wersji na teraz albo pusty słownik, gdy o tej porze go nie ma. Przed zmrokiem domy są zamknięte, a na ulicach nie ma czego zbierać.
static func spot_now(spot: Dictionary, room: String) -> Dictionary:
	if spot.get("when", "") == ("night" if Game.day() else "day"):
		return {}
	var s := spot.duplicate()
	if not Game.day():
		if s["id"] == "letter" and not Game.flags.get("met_zombie", false):  # list pojawia się dopiero po pierwszym spotkaniu
			for key: String in ["doc", "spark"]:
				s.erase(key)
			s["id"] = "letter_wait"
		return s
	if s.has("door") and room == "" and s["id"] not in OPEN_BY_DAY:
		s.erase("door")
		s.erase("needs")
		s["sound"] = true
	if s.has("item") and s["id"] in SCARCE or s.has("item") and room == "" and s["id"] != "sailor":
		for key: String in ["item", "spark", "prop"]:
			s.erase(key)
	return s


## Pierwszy niezałatwiony cel z GOALS albo pusta tablica.
static func goal() -> Array:
	for g: Array in GOALS_DAY if Game.day() else GOALS:
		if not Game.flags.get(g[0], false):
			return g
	return []


## Co wiadomo o miejscu na mapie. Otwarte kluczem zmienia opis.
static func place_state(number: int) -> String:
	if Game.day():
		return DAY_STATES.get(number, PLACES[number]["state"])
	for s: Dictionary in SPOTS:
		if s.get("place", 0) == number and s.has("needs") and Game.flags.get("open_" + s["id"], false):
			return "otwarty"
	return PLACES[number]["state"]
