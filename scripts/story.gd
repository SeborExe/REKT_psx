class_name Story
## Wszystkie teksty i rozmieszczenie miejsc do zbadania.
## Pozycje "px" to piksele mapy z Minecrafta, przelicza je World.px().
## Tekst i położenia łatwo tu zmienić bez dotykania reszty kodu.

const INTRO := [
	"Październik 1987.",
	"Od trzech tygodni z Salt Town nie przyszedł żaden list.\nTelefony milczą. Statki z solą przestały kursować.",
	"Mój brat pracował tam w kopalni.\nW ostatnim liście napisał tylko jedno zdanie:",
	"„Dokopaliśmy się do czegoś, co było pod solą.”",
]

const ARRIVAL := ["Salt Town. Nareszcie.", "W oknach palą się światła, a na nabrzeżu ani żywej duszy."]
const START := Vector2(488, 640)
const PIER := Vector2(520, 678)
const LANDING := Vector2(402, 748)

const JOURNAL_TITLE := "DZIENNIK KAPITANA PORTU"
const JOURNAL := [
	"3 października\n\nZ kopalni znów wywieźli ludzi na noszach. Doktor mówi, że to zatrucie. Przykryli ich płótnem, ale widziałem, że jeden poruszał ręką.",
	"7 października\n\nBurmistrz kazał zamknąć domy na klucz. Ludzie sypią sól pod drzwiami. Pytam po co. Nie odpowiadają.",
	"9 października\n\nW nocy bił dzwon w kościele. Nikt nie przyznał się, że dzwonił. Rano ktoś widział łódkę płynącą na wyspę.",
	"11 października\n\nOni nie śpią. Stoją w altance i patrzą w stronę kopalni. Jeśli to czytasz, zostaw łódkę tam, gdzie stoi.",
]

const NEXT_STAGE := "[Wnętrze powstanie w następnym etapie.]"

## Siedemnaście lokacji z mapy: numer, nazwa, środek na mapie i co już o nich wiadomo.
const PLACES := {
	1: {"name": "Port i chata rybacka", "map": Vector2(563, 626), "state": "otwarta"},
	2: {"name": "Wyspa", "map": Vector2(338, 748), "state": "grobowiec na kłódkę"},
	3: {"name": "Wieża rybacka", "map": Vector2(545, 742), "state": "otwarta"},
	4: {"name": "Większy dom", "map": Vector2(598, 905), "state": "otwarty"},
	5: {"name": "Dom mieszkalny", "map": Vector2(638, 742), "state": "otwarty"},
	6: {"name": "Sklep", "map": Vector2(747, 786), "state": "zamknięty na klucz"},
	7: {"name": "Ratusz", "map": Vector2(742, 645), "state": "zamknięty"},
	8: {"name": "Dom mieszkalny przy parku", "map": Vector2(640, 555), "state": "zamknięty"},
	9: {"name": "Dom burmistrza", "map": Vector2(495, 455), "state": "parter otwarty"},
	10: {"name": "Kościół", "map": Vector2(855, 520), "state": "zamknięty"},
	11: {"name": "Mała stodoła", "map": Vector2(490, 354), "state": "otwarta"},
	12: {"name": "Kopalnia soli", "map": Vector2(535, 184), "state": "zamknięta"},
	13: {"name": "Większa stodoła", "map": Vector2(630, 312), "state": "zamknięta"},
	14: {"name": "Dom przy zboczu", "map": Vector2(760, 432), "state": "góra otwarta, dół na łańcuchach"},
	15: {"name": "Dom księdza", "map": Vector2(746, 322), "state": "zamknięty"},
	16: {"name": "Dom za mostkiem", "map": Vector2(745, 115), "state": "zamknięty"},
	17: {"name": "Wielka willa", "map": Vector2(1110, 255), "state": "zamknięta"},
}

## place: numer lokacji (odkrywa się z bliska), look: klucz tekstu, sound: dźwięk klamki,
## item i amount: rzecz do zabrania, spark: błysk na przedmiocie.
const SPOTS := [
	{"id": "hut", "px": Vector2(541, 628), "r": 1.3, "place": 1},
	{"id": "ladder", "px": Vector2(549, 648), "r": 1.2, "place": 1},
	{"id": "boat", "px": Vector2(513, 681), "r": 1.7, "boat": true},
	{"id": "boat_back", "px": Vector2(412, 748), "r": 1.9, "boat": true, "place": 2},
	{"id": "cross", "px": Vector2(326, 748), "r": 3.1, "place": 2},
	{"id": "tomb", "px": Vector2(349, 748), "r": 2.4, "sound": true, "place": 2},
	{"id": "tower", "px": Vector2(561, 730), "r": 1.6, "place": 3},
	{"id": "hatch", "px": Vector2(569, 748), "r": 1.6, "place": 3},
	{"id": "house4", "px": Vector2(587, 846), "r": 1.6, "place": 4},
	{"id": "pool", "px": Vector2(547, 929), "r": 3.4, "place": 4},
	{"id": "house5", "px": Vector2(636, 701), "r": 1.5, "place": 5},
	{"id": "shop", "px": Vector2(711, 785), "r": 1.4, "sound": true, "place": 6},
	{"id": "town_hall", "px": Vector2(718, 643), "r": 2.4, "sound": true, "place": 7},
	{"id": "house8", "px": Vector2(640, 588), "r": 1.5, "sound": true, "place": 8},
	{"id": "mayor", "px": Vector2(555, 477), "r": 1.6, "place": 9},
	{"id": "church", "px": Vector2(808, 524), "r": 1.6, "sound": true, "place": 10},
	{"id": "barn11", "px": Vector2(510, 353), "r": 1.6, "place": 11},
	{"id": "mine", "px": Vector2(535, 226), "r": 1.6, "sound": true, "place": 12},
	{"id": "barn13", "px": Vector2(630, 342), "r": 1.6, "sound": true, "place": 13},
	{"id": "chained", "px": Vector2(724, 416), "r": 1.6, "sound": true, "place": 14},
	{"id": "stairs", "px": Vector2(774, 474), "r": 1.9, "place": 14, "door": "schronienie"},
	{"id": "priest", "px": Vector2(745, 361), "r": 1.6, "sound": true, "place": 15},
	{"id": "house16", "px": Vector2(740, 188), "r": 1.6, "sound": true, "place": 16},
	{"id": "villa", "px": Vector2(1107, 352), "r": 1.6, "sound": true, "place": 17},

	{"id": "sailor", "px": Vector2(566, 648), "r": 1.6, "spark": true, "height": 0.35, "item": "revolver"},
	{"id": "journal", "px": Vector2(511, 631), "r": 1.5, "spark": true, "height": 1.0},
	{"id": "townsman", "px": Vector2(757.75, 538), "r": 1.4, "spark": true, "height": 0.35, "item": "ammo", "amount": 10},
	{"id": "stall", "px": Vector2(697, 610), "r": 1.9, "spark": true, "height": 1.1, "item": "bandage"},
	{"id": "cart", "px": Vector2(597, 691), "r": 2.0, "spark": true, "height": 0.9, "item": "ammo", "amount": 10},
	{"id": "shrine", "px": Vector2(642, 459), "r": 2.8, "spark": true, "height": 0.9, "item": "ammo", "amount": 10},
	{"id": "salt", "px": Vector2(526, 233), "r": 1.6, "spark": true, "height": 0.6, "item": "ammo", "amount": 10},
	{"id": "hay", "px": Vector2(604, 366), "r": 2.3, "spark": true, "height": 0.9, "item": "bandage"},
	{"id": "grave", "px": Vector2(860, 636), "r": 1.3, "spark": true, "height": 0.7, "item": "ammo", "amount": 10},

	{"id": "fountain", "px": Vector2(644, 639), "r": 6.6},
	{"id": "well", "px": Vector2(655, 409), "r": 1.8},
	{"id": "gazebo", "px": Vector2(744, 519), "r": 1.6},
	{"id": "bridge", "px": Vector2(750.5, 238), "r": 1.7},
	{"id": "field", "px": Vector2(634, 236), "r": 1.6},
]

## Wnętrza. back i back_yaw: gdzie staje się po wyjściu na dwór, spots: jak wyżej, ale "at" to metry od środka pokoju (wschód, północ).
## pillow: gdzie leży śpiący bohater, już w układzie gry.
const ROOMS := {
	"schronienie": {"name": "Dom przy zboczu", "back": Vector2(778, 483), "back_yaw": 0.0, "bed_camera": "schron_sen", "pillow": Vector3(-2.40, 0.45, -2.05), "pillow_yaw": PI / 2.0, "spots": [
		{"id": "room_door", "at": Vector2(0.6, -2.6), "r": 1.3, "exit": true},
		{"id": "trunk", "at": Vector2(-2.9, -0.62), "r": 1.7},
		{"id": "bed", "at": Vector2(-2.1, 1.9), "r": 1.7},
		{"id": "books", "at": Vector2(2.15, 2.4), "r": 1.4},
		{"id": "desk", "at": Vector2(0.3, 2.3), "r": 1.6},
		{"id": "stove", "at": Vector2(2.75, 0.62), "r": 1.5},
		{"id": "armchair", "at": Vector2(2.4, -1.5), "r": 1.4},
		{"id": "radio", "at": Vector2(1.55, -2.35), "r": 1.2},
		{"id": "suitcases", "at": Vector2(-2.7, -2.2), "r": 1.2},
	]},
}

## Zombie w miasteczku. Pierwszy żeruje w altance i ma własną scenkę.
const ZOMBIES := [
	Vector2(762.1, 544.2), Vector2(845, 612), Vector2(643, 246), Vector2(664, 790), Vector2(1015, 445), Vector2(602, 835), Vector2(738, 200),
]

const LOOK := {
	"hut": ["Chata rybacka. Drzwi są uchylone.", "Widzę łóżko, biurko i stertę śmieci.\n" + NEXT_STAGE],
	"ladder": ["Drabina na piętro. Z góry czuć dymem i rybą.", "Pewnie stoją tam piece wędzarni.\n" + NEXT_STAGE],
	"cross": ["Krzyż wysoki jak dom. Nie jest z drewna.", "To mięso. Ciepłe.\nWydaje mi się, że oddycha."],
	"tomb": ["Kamienne płyty, a pod nimi zejście do grobowca.", "Zamknięte na mosiężną kłódkę. Klucza nigdzie nie widać."],
	"tower": ["Wieża rybacka. Na górze wciąż pali się lampa.\n" + NEXT_STAGE],
	"hatch": ["Drewniana klapa w ziemi. Prowadzi pod wieżę.", "Ktoś wyrył na deskach trzy koła.\n" + NEXT_STAGE],
	"house4": ["Duży dom z balkonem. Drzwi są otwarte.\n" + NEXT_STAGE],
	"pool": ["Basen w ogrodzie. Woda jest czarna i zimna.", "Na dnie majaczy krata. Najpierw trzeba by spuścić wodę."],
	"house5": ["Dom mieszkalny. Drzwi są otwarte, w środku ktoś zostawił światło.\n" + NEXT_STAGE],
	"shop": ["Sklep. Zamknięty na klucz.", "Spod drzwi czuć zgniłe mięso."],
	"town_hall": ["Ratusz. Drzwi zamknięte od środka.", "Zegar stanął na 3:07."],
	"house8": ["Zamknięte. Przez szybę widać salon i pusty bar."],
	"mayor": ["Dom burmistrza. Drzwi ustępują bez oporu.", "W środku kominek, fotele i półki pełne książek.\n" + NEXT_STAGE],
	"church": ["Wrota kościoła. Zamknięte.", "Po drugiej stronie ktoś powoli przesuwa ławki."],
	"barn11": ["Mała stodoła. W środku tylko słoma.\n" + NEXT_STAGE],
	"mine": ["Kopalnia soli. Wrota zabezpieczono łańcuchem.", "To tutaj pracował mój brat."],
	"barn13": ["Większa stodoła. Łańcuch trzyma mocno.", "Pachnie sianem i czymś jeszcze."],
	"chained": ["Parter opleciono łańcuchami. Bez narzędzia nie wejdę.", "Zza drzwi ciągnie chłodem, jak z szybu."],
	"stairs": ["Schody od strony zbocza. Na górze pali się ciepłe światło.", "Drzwi nie są zamknięte."],
	"trunk": ["Stary kufer. Zmieści się w nim wszystko, czego nie chcę nosić."],
	"books": ["Książki o górnictwie, modlitewniki, kilka powieści.", "Połowa ma kartki sztywne od soli."],
	"desk": ["Otwarty zeszyt. Ktoś liczył w nim dni i worki soli.", "Przy jedenastym października nie ma już liczby. Tylko kreska przez całą stronę."],
	"stove": ["Piecyk jest gorący. Ktoś dołożył do ognia niedawno.", "Dziwne. Na schodach nie było żadnych śladów."],
	"armchair": ["Wytarty fotel. Aż kusi, żeby usiąść.", "Zegar nad nim stanął na 3:07."],
	"radio": ["Radio. Na każdej stacji ten sam szum.", "Kiedy podkręcam głośność, szum zaczyna oddychać."],
	"suitcases": ["Spakowane walizki. Właściciel nie zdążył po nie wrócić."],
	"priest": ["Dom księdza. Zamknięty.", "Na balkonie leży porzucona sutanna."],
	"house16": ["Dom za mostkiem. Zamknięty na głucho."],
	"villa": ["Wielka willa. Okna ciemne, a przy drzwiach palą się lampy.", "Zamknięte. Ale ktoś je dla mnie zapalił."],
	"boat": ["Łódka. Wiosła leżą w środku."],
	"boat_back": ["Łódka. Mogę wrócić do miasteczka."],
	"sailor": ["Doker w sztormiaku. Nie żyje najwyżej od kilku dni.", "Na szyi ma ślady zębów. Ludzkich zębów."],
	"sailor_take": ["W zaciśniętej dłoni trzyma rewolwer.\nWystrzelił tylko raz."],
	"sailor_empty": ["Lepiej go nie ruszać."],
	"journal": ["Na skrzyni leży dziennik w skórzanej oprawie."],
	"journal_empty": ["Skrzynie po rybach. Nic więcej tu nie ma."],
	"townsman": ["Mieszkaniec Salt Town. A raczej to, co z niego zostało."],
	"townsman_take": ["W kieszeni kamizelki ma pudełko nabojów."],
	"stall": ["Stragan. Wśród zgniłych jabłek stoją miseczki z solą.", "Wygląda to jak ofiara. Albo zapora."],
	"stall_take": ["Pod ladą leży czysty opatrunek."],
	"cart": ["Porzucony wózek. Ktoś pakował się w pośpiechu."],
	"cart_take": ["Pod plandeką są naboje."],
	"shrine": ["Kapliczka. Świece palą się od niedawna."],
	"shrine_take": ["Zamiast kwiatów ktoś zostawił naboje."],
	"salt": ["Sól z kopalni. Biała, czysta."],
	"salt_take": ["W soli zakopano pudełko nabojów."],
	"hay": ["Sterta siana."],
	"hay_take": ["Ktoś tu spał. Zostawił bandaż."],
	"grave": ["Świeży grób. Ziemia zapada się od środka."],
	"grave_take": ["Na płycie leżą naboje. Pewnie nie wystarczyły."],
	"fountain": ["Pomnik górnika. Tabliczka: „Sól nas karmi, sól nas chroni”.", "Słowo „chroni” ktoś zadrapał do gołego kamienia."],
	"well": ["Studnia. Wiadro wisi suche.", "Z dołu słychać powolne kapanie."],
	"gazebo": ["Ławki w altance. Deski są lepkie od krwi."],
	"bridge": ["Mostek nad strumieniem. Woda smakuje solą."],
	"field": ["Pszenica stoi nieskoszona. Coś wydeptało w niej ścieżkę."],
}

const ALL_FOUND := ["Obszedłem całe Salt Town. Siedemnaście miejsc.", "Teraz trzeba wejść do środka.", "[Koniec tego etapu. Możesz dalej zwiedzać, a następne będą wnętrza.]"]

const CONTROLS_TANK := "W/S  do przodu / do tyłu\nA/D  obrót\nShift  bieg     Q  zwrot w tył\nE lub Spacja  akcja / strzał\nCtrl lub prawy przycisk myszy  celowanie\nR  przeładowanie     M  mapa\nTab  ekwipunek     Esc  pauza"
const CONTROLS_MODERN := "WSAD  ruch względem kamery\nShift  bieg     Q  zwrot w tył\nE lub Spacja  akcja / strzał\nCtrl lub prawy przycisk myszy  celowanie\nR  przeładowanie     M  mapa\nTab  ekwipunek     Esc  pauza"
