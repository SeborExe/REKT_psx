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
	"Brat pisał, że zatrzymał się w domu przy ratuszu. Nie napisał, w którym.\nObok ratusza stoją dwa.",
	"W teczce mam jego list i wycinek z gazety o miasteczku.\nPapiery są w ekwipunku: {bag}.",
	"Do tego latarka i mapa. Broni nie mam żadnej.\nOba domy zakreśliłem na mapie: {map}.",
]

## Czerwone kółka na mapie. Nie prowadzą za rękę: Marek zakreśla tylko to, o czym gdzieś przeczytał.
## Każde: numer miejsca, flaga, po której się o nim dowiaduje ("" to od początku), i flaga, po której jest tam po sprawie, więc kółko blednie.
const CIRCLES := [
	[5, "", "hole"], [8, "", "notes"],
	[14, "notes", "suitcases"], [3, "notes", "notebook"],
	[9, "notebook", "town_hall_key"], [7, "notebook", "medal_ratusz"], [10, "notebook", "medal"], [17, "notebook", "medal_willa"],
	[6, "mayor_letter", "hand"],
	[16, "wheel_note", "axle"],
	[14, "foreman_diary", "gear"],
	[15, "mark_church", "casket"],
	[4, "maid_letter", "doctor_key"],
]
## Miejsca, których Marek nie jest pewien: obok kółka stoi znak zapytania, aż do tej flagi.
const UNSURE := {5: "notes", 8: "notes"}
## Kółko stoi na środku budynku, chyba że chodzi o wejście obok: klapa przy wieży. Trzecia liczba to wielkość kółka.
const CIRCLE_AT := {3: Vector3(556, 747, 0.72)}

## Te budynki widać z całego miasteczka, więc są podpisane od początku.
const LANDMARKS := [7, 10]
## Tych Marek nie zakreśli, dopóki nie wie, gdzie stoją, czyli dopóki ich nie podpisał. Kółko dochodzi razem z podpisem.
const UNKNOWN := [6, 15]

## Co Marek dopisuje na mapie, gdy podejdzie do budynku. Drugi podpis zastępuje pierwszy po fladze, bo wtedy już wie, czyj to dom.
const SIGNS := {
	1: ["Port"], 2: ["Wyspa"], 3: ["Wieża"], 4: ["Duży\ndom", "patient", "Dom\ndoktora"], 5: ["Dom przy\nplacu", "notes", "Dom\nbrata"], 6: ["Sklep"], 7: ["Ratusz"],
	8: ["Dom przy\nparku", "maid_letter", "Dom\ngospodyni"], 9: ["Dom\nburmistrza"], 10: ["Kościół"], 11: ["Mała\nstodoła"], 12: ["Kopalnia"], 13: ["Stodoła"],
	14: ["Dom przy\nkościele"], 15: ["Dom\nksiędza"], 16: ["Dom za\nmostkiem", "wheel_note", "Dom\nsztygara"], 17: ["Willa"],
}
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
		"Do miasteczka dopływa się tylko łodzią. Goście wynajmują pokoje przy ratuszu, tuż za portem.\n\n(Na marginesie ktoś dopisał ołówkiem: tu mieszkam. Przyjedź, zanim otworzą.)",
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
		"Marku,\n\njeśli to czytasz, nie czekaj tu na mnie. Przeniosłem się do domu przy kościele, na samą górę. Schody są z tyłu, od strony zbocza.\n\nZostawiłem tam walizkę. Zajrzyj do niej.",
		"Pod wieżą rybacką jest coś, czego nie powinno tam być. Klapa jest w ziemi, zaraz obok wieży.\n\nNie umiem tego opisać. Zejdź i zobacz sam.",
		"I pilnuj ognia.",
	]},
	"letter": {"title": "LIST BRATA", "pages": [
		"Marku,\n\njeśli to czytasz, to znaczy, że nie posłuchałeś i zostałeś.\n\nJa tutaj już nie śpię. W nocy coś chodzi po ścianach.",
		"Zejdę tam jeszcze raz. Słyszę, jak ktoś woła mnie po imieniu. Poznaję ten głos.\n\nTo twój głos.",
	]},
	"suitcase": {"title": "ZAPISKI BRATA", "pages": [
		"14 października\n\nTu jest spokojnie. Nie wchodzą po tych schodach. Może przez sól na progu. A może dlatego, że ktoś wciąż pali w piecyku.\n\nTo nie ja palę.",
		"15 października\n\nRzeczy trzymam w kufrze. Wieczorem zapisuję w zeszycie na biurku, co robiłem w ciągu dnia. Inaczej rano nie pamiętam.\n\nWczoraj znalazłem tam wpis, którego nie pisałem.",
		"16 października\n\nSklepikarz wcisnął mi dziś klucz od sklepu i uciekł w stronę pól. Fartucha nawet nie zdjął.\n\nPowiedział, że zamknął nie po to, żeby nikt nie wszedł. Po to, żeby to z zaplecza nie wyszło.",
	]},
	"notebook": {"title": "NOTATNIK BRATA", "pages": [
		"13 października\n\nZnalazłem to miejsce przypadkiem. Kamienna tablica w pękniętej ścianie, a w niej trzy okrągłe gniazda. Puste.\n\nNie wiem, co w nich było. Kamień jest ciepły.",
		"14 października\n\nPrzyłapałem tu burmistrza. Stał przed tablicą i przykładał do niej dłoń, jakby coś mierzył. Na mój widok zbladł.\n\nPowiedział tylko: „Pan tego nie widział”.",
		"16 października\n\nWrócił w nocy z proboszczem. Siedziałem za skrzyniami i słuchałem, jak się kłócą.\n\nChodzi o trzy medaliony z komory 307. Rozdzielili je. Jeden jest w ratuszu, drugi w kościele, trzeci w willi.",
		"17 października\n\nBurmistrz zamknął ratusz. Klucz ma u siebie, w dużym domu nad brzegiem, po zachodniej stronie parku.\n\nWszystko zapisuje, a papiery trzyma na biurku w salonie. Muszę się tam dostać.",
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
		"9 października\n\nPrzyszedł burmistrz. Położył na ladzie wskazówkę od zegara i kazał schować ją w kasie. „Nawet gdybym sam po nią przyszedł, proszę mi jej nie oddawać”.",
		"10 października\n\nMięso rośnie. Zważyłem ten sam połeć rano i wieczorem. Cztery kilo więcej.\n\nNikomu nie mówię. Ludzie i tak kupują.",
		"12 października\n\nW nocy coś chodziło po zapleczu. Wyniosłem dwa połcie do większej stodoły, tej na polach. Wrota zamknąłem na kłódkę.\n\nKlucz wisi na haku, między mięsem.",
	]},
	"mayor": {"title": "PAPIERY BURMISTRZA", "pages": [
		"8 października\n\nRatusz zamknąłem. Nikt tam nie wejdzie, dopóki ja żyję.\n\nLudziom powiedziałem, że to przez remont dachu. Nikt nie zapytał, dlaczego w środku palą się światła.",
		"Klucz do ratusza zamknąłem w zegarze w moim salonie. Otwiera się tylko o jednej godzinie. O tej, o której tamtej nocy stanęły wszystkie zegary w mieście.\n\nTen na wieży wciąż ją pokazuje.",
		"9 października\n\nDwa razy obudziłem się przy tym zegarze, z ręką na wskazówkach. Nie pamiętam, żebym wstawał.\n\nWyjąłem dużą wskazówkę i zaniosłem ją do sklepu. Leży w kasie. Sklepikarz ma mi jej nie oddawać, choćbym prosił.",
	]},
	"register": {"title": "KSIĘGA ZJAZDÓW", "pages": [
		"4 października 1987, zmiana nocna\nKomora 307. Zjeżdża czternastu.\n\n4   Bielik\n7   Czapla\n9   Dudek\n12  Gawron, sztygar\n15  Jastrząb\n18  Kania\n21  Kos",
		"23  Kruk\n26  Modrzycky\n29  Sikora\n31  Sowa\n34  Szpak\n37  Wilga\n40  Zięba\n\nKażdy powiesił swój znaczek na tablicy, jak zawsze przed zjazdem.",
		"Regulamin zakładu, punkt 7\n\nKto zjeżdża, wiesza znaczek. Kto wraca, zostawia go na haku do następnej zmiany.\n\nZnaczek tego, kto nie wyjechał, zdejmuje się z tablicy.\n\n(Ktoś podkreślił ostatnie zdanie. Dwa razy.)",
		"Wyjechało dziewięciu.\n\n(Przy nazwiskach nikt nie postawił kreski. Niżej sekretarz dopisał: „Proszę mnie nie pytać, którzy. Wypłatę zrobię dla tych, co przyjdą.”)",
	]},
	"payroll": {"title": "LISTA WYPŁAT", "pages": [
		"6 października 1987\nKomora 307, dodatek za głębokość\n\nBielik: odebrał\nCzapla: odebrał\nDudek: nie przyszedł\nGawron: odebrał\nJastrząb: odebrał\nKania: nie przyszedł\nKos: odebrał",
		"Kruk: nie przyszedł\nModrzycky: odebrał\nSikora: odebrał syn. Ojciec leży w gorączce i nikogo nie poznaje\nSowa: odebrała żona\nSzpak: nie przyszedł\nWilga: odebrał\nZięba: odebrał",
		"Razem dziesięć kopert.\n\n(Dopisek czerwonym atramentem: wyjechało dziewięciu. Komu zapłaciłem za dużo?)",
	]},
	"widow": {"title": "PODANIE", "pages": [
		"Do Urzędu Miejskiego\n\nProszę nie przysyłać mi więcej pieniędzy za męża. Wzięłam kopertę, bo urzędnik nie zapytał, a ja nie umiałam powiedzieć tego na głos.\n\nMój mąż nie wrócił.",
		"W nocy ktoś staje pod drzwiami i puka tak, jak on pukał. Trzy razy, a potem raz. Nie otwieram.\n\nProszę zdjąć z tablicy jego znaczek. Może wtedy przestanie.\n\nHelena Sowa",
	]},
	"wheel_note": {"title": "KARTKA NA ŚCIANIE WIEŻY", "pages": [
		"Zabrałem koło, żeby nikt go więcej nie uruchomił.\n\nTamtej nocy zegar uderzył pięć razy, chociaż wskazówki już stały. Po razie za każdego, który nie wyjechał.",
		"Burmistrz wrzucił coś do środka i zaśmiał się, że tam nikt nie sięgnie. Niech leży.\n\nKto musi, niech powie mi w oczy, po co mu ono. Dom za mostkiem. Klucz zostawiam na biurku pod tarczą. Ja i tak już tam nie śpię.\n\nGawron, sztygar",
	]},
	"foreman_diary": {"title": "ZESZYT SZTYGARA", "pages": [
		"7 października\n\nKoło wrzuciłem do szybu pod domem przy kościele. Do mojej kopalni, o której burmistrz niby nic nie wie. Oś zostawiłem w domu, bo to dobra stal.\n\nDrzwi opasałem łańcuchem, a kluczyk wrzuciłem do strumienia.",
		"9 października\n\nSpalamy tam to, co wyszło z 307. Dwanaście pieców. Mięso nie chce się palić. Skwierczy i rośnie.\n\nKratę przy szybie przerobiłem. Podniesie się, gdy mięso będzie w trzech właściwych piecach, i w żadnym innym.",
		"11 października\n\nWnuczka prosiła o bajkę na dobranoc. Opowiedziałem jej o hydrze. Spisałem ją w notesie, żeby samemu nie zapomnieć, które to były.\n\nNotes został na dole. Nożyce do łańcucha wiszą nad warsztatem. Ja się nie odważę.",
	]},
	"hydra": {"title": "NOTES SZTYGARA", "pages": [
		"Bajka na dobranoc\n\nHydra głów dwanaście miała,\nw dwóch szeregach je trzymała:\nsześć na górze, sześć na dole,\ni patrzyła nimi w pole.",
		"Trzy z nich zjadły owce w nocy,\nkażda sama, bez pomocy.\nSkrajne cztery spały smacznie,\nnic nie wiedząc, co się zacznie.",
		"Jedna w górze jadła skrycie,\ndwie na dole znakomicie.\nMiędzy tymi dwiema z dołu\ndwie nie tknęły nic ze stołu.",
		"Pod tą z góry, tuż pod brodą,\ninna obeszła się wodą.\nGdy dodajesz trzy numery,\nlicz uważnie, bądźże szczery:\nsuma, choćbyś liczył ładnie,\ndwóm po równo nie wypadnie.",
	]},
	"mayor_diary": {"title": "DZIENNIK BURMISTRZA", "pages": [
		"5 października\n\nMedaliony leżały w soli jak w futerale. Kiedy wzięliśmy je do rąk, sól zaczęła się sypać z sufitu. Każdy z nas trzech przysiągł, że swojego nikomu nie pokaże.",
		"7 października\n\nTych, którzy wyjechali, boli światło. Doktor mówi, że to zatrucie. Nie pytam czym.\n\nSztygar wyjął koło z zegara na wieży. I dobrze. Mój medalion wisi w środku i nikt go nie ruszy.",
		"10 października\n\nDoktor poszedł do willi, do chorej dziewczynki, i nie wrócił. Pan z willi mówi, że go nie widział.\n\nMiał mokre rękawy.",
		"13 października\n\nKazałem zamknąć kratę od dołu i odnieść klucz do ratusza. Żebym nie mógł zejść, kiedy przestanę być sobą.\n\nW nocy słyszę na schodach swoje kroki.",
	]},
	"priest_notes": {"title": "ZAPISKI KSIĘDZA", "pages": [
		"11 października\n\nTych trzech pochowałem sam, nocą. Każdemu dałem znak zamiast słów, bo słów mi już brakło.\n\nLeżą przy ścieżce, naprzeciwko krzyży z desek.",
		"17 października\n\nPokłóciłem się w nocy z burmistrzem. Nie oddam mu tego, co leży pod kościołem.\n\nZaryglowałem drzwi na schody, od środka. Klucz do kościoła mam w sypialni, w kasetce. Dopóki wrota są zamknięte, oni modlą się tam, a nie tutaj.",
		"18 października\n\nCoś chodzi nad moim łóżkiem.\n\nNie po strychu. Po suficie.",
	]},
	"maid_letter": {"title": "NIEWYSŁANY LIST", "pages": [
		"Salt Town, 16 października\n\nKochana Helu,\n\nprzyjadę, jak tylko otworzą port. Rzeczy mam spakowane i stoją przy drzwiach. Do willi nie wrócę, nawet po resztę wypłaty.",
		"Mała nie wstaje już z łóżka. Pan nie wpuszczał nikogo, kto mógłby na nią spojrzeć. Więc dziewiątego, kiedy wyjechał do kopalni, pani zdjęła klucz z jego haka, a ja zaniosłam go doktorowi. To jedyny klucz do willi.",
		"Doktor poszedł do niej następnego dnia. Pan wrócił wcześniej, niż mówił.\n\nWieczorem przyszedł do kuchni i zapytał, gdzie jest jego klucz. Miał mokre rękawy, aż po łokcie. Uśmiechał się.",
		"Powiedziałam, że nie wiem.\n\nOd tamtej pory nikt mnie o nic nie pyta, a ja nikomu nic nie mówię.\n\nW fartuchu został mi jeszcze klucz od mojego pokoju. Odeślę im go pocztą.",
	]},
	"patient": {"title": "KARTA PACJENTKI", "pages": [
		"9 października\n\nPrzyszła gospodyni z willi. Płakała. Zostawiła mi klucz, bo jej pan nie otworzy lekarzowi.\n\nPodobno mówi, że ta choroba to kara i że trzeba poczekać, aż się skończy.",
		"10 października\n\nByłem u dziewczynki. Gorączka, płytki oddech, sól pod paznokciami. Siniaki, jedne świeże, drugie sprzed miesięcy. Nie spadła z żadnych schodów.",
		"To się da wyleczyć. Leki mam w gabinecie. Dwa tygodnie w ciepłym łóżku, z dala od tamtego domu, i będzie biegać.\n\nPowiedziałem to jej matce. Rozpłakała się. Nie z radości.",
		"Klucz noszę w kieszeni i nie wyjmuję go nawet na noc. Jutro wracam po małą.\n\nKtoś puka od strony ogrodu. O tej porze to może być tylko",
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
	4: {"name": "Większy dom", "map": Vector2(598, 905), "state": "otwarty"},
	5: {"name": "Dom przy placu", "map": Vector2(638, 742), "state": "otwarty"},
	6: {"name": "Sklep", "map": Vector2(747, 786), "state": "zamknięty na klucz"},
	7: {"name": "Ratusz", "map": Vector2(742, 645), "state": "zamknięty na klucz"},
	8: {"name": "Dom przy parku", "map": Vector2(640, 555), "state": "otwarty"},
	9: {"name": "Dom burmistrza", "map": Vector2(495, 455), "state": "parter otwarty"},
	10: {"name": "Kościół", "map": Vector2(855, 520), "state": "zamknięty"},
	11: {"name": "Mała stodoła", "map": Vector2(490, 354), "state": "otwarta"},
	12: {"name": "Kopalnia soli", "map": Vector2(535, 184), "state": "zamknięta"},
	13: {"name": "Większa stodoła", "map": Vector2(630, 312), "state": "zamknięta na kłódkę"},
	14: {"name": "Dom przy kościele", "map": Vector2(760, 432), "state": "góra otwarta, dół w łańcuchach"},
	15: {"name": "Dom księdza", "map": Vector2(746, 322), "state": "parter otwarty"},
	16: {"name": "Dom za mostkiem", "map": Vector2(745, 115), "state": "zamknięty na klucz"},
	17: {"name": "Wielka willa", "map": Vector2(1110, 255), "state": "zamknięta na klucz"},
}

## Co widać na mapie przed zmrokiem, gdy jest inaczej niż w nocy.
const DAY_STATES := {
	3: "klapa zabita deskami", 4: "zabity deskami", 6: "zamknięty", 8: "zamknięty", 9: "zabity deskami", 11: "zamknięta", 13: "zamknięta", 14: "zabity deskami", 15: "zamknięty", 17: "zabita deskami",
}
## Przed zmrokiem wejść można tylko tu, a reszta domów jest zamknięta. BOARDED to te zabite deskami.
const OPEN_BY_DAY := ["hut", "house5"]
const SCARCE := ["attic_bed", "attic_window", "attic_wardrobe"]  # tu coś leży dopiero w nocy
const BOARDED := ["hatch", "house4", "mayor", "stairs", "villa"]

## when: miejsce istnieje tylko przed zmrokiem ("day") albo tylko w nocy ("night").
## place: numer lokacji (odkrywa się z bliska), look: klucz tekstu, sound: dźwięk klamki,
## item i amount: rzecz do zabrania, spark: błysk na przedmiocie.
## lit: błysk pojawia się dopiero po tej fladze i po oświetleniu miejsca latarką, a potem zostaje.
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
	{"id": "house4", "px": Vector2(587, 846), "r": 1.6, "place": 4, "door": "doktor"},
	{"id": "garden4", "px": Vector2(566, 935), "r": 0.95, "door": "doktor", "enter": Vector2(-3.75, -4.64), "enter_yaw": PI / 2.0},
	{"id": "valve", "px": Vector2(536.5, 921), "r": 1.3, "road": "valve"},
	{"id": "pool", "px": Vector2(546, 931), "r": 3.6, "place": 4, "road": "pool"},
	{"id": "house5", "px": Vector2(636, 701), "r": 1.5, "place": 5, "door": "dom"},
	{"id": "shop", "px": Vector2(711, 785), "r": 1.4, "place": 6, "door": "sklep", "needs": "shop_key"},
	{"id": "town_hall", "px": Vector2(718, 643), "r": 2.4, "place": 7, "door": "ratusz", "needs": "town_hall_key"},
	{"id": "woodshed", "when": "day", "px": Vector2(678, 572), "r": 1.5},
	{"id": "dog", "when": "night", "px": Vector2(683.5, 566), "r": 1.6},
	{"id": "pipe", "when": "night", "px": Vector2(676.0, 585.2), "r": 1.45, "spark": true, "height": 0.85, "item": "pipe", "prop": [0.19, -90.0, -72.0, 0.0]},
	{"id": "house8", "px": Vector2(640, 588), "r": 1.5, "place": 8, "door": "gospodyni"},
	{"id": "mayor", "px": Vector2(555, 477), "r": 1.6, "place": 9, "door": "burmistrz"},
	{"id": "church", "px": Vector2(808, 524), "r": 1.6, "place": 10, "door": "kosciol", "needs": "church_key"},
	{"id": "barn11", "px": Vector2(510, 353), "r": 1.6, "place": 11, "door": "stodola11"},
	{"id": "mine", "px": Vector2(535, 226), "r": 1.6, "sound": true, "place": 12},
	{"id": "barn13", "px": Vector2(630, 342), "r": 1.6, "place": 13, "door": "stodola", "needs": "barn_key"},
	{"id": "shed", "px": Vector2(643.5, 366), "r": 1.45, "door": "szopa"},
	{"id": "chained", "px": Vector2(724, 416), "r": 1.6, "place": 14, "door": "kopalnia14", "needs": "cutters"},
	{"id": "stairs", "px": Vector2(774, 474), "r": 1.9, "place": 14, "door": "schronienie"},
	{"id": "priest", "px": Vector2(745, 361), "r": 1.5, "place": 15, "door": "ksiadz"},
	{"id": "balcony", "when": "night", "px": Vector2(734, 372), "r": 1.6, "spark": true, "spark_at": Vector2(736.0, 372.6), "height": 3.45, "parish": "balcony"},
	{"id": "house16", "px": Vector2(740, 188), "r": 1.6, "place": 16, "door": "sztygar", "needs": "foreman_key"},
	{"id": "villa_note", "when": "night", "px": Vector2(1093.5, 367.5), "r": 1.35, "spark": true, "height": 1.5, "doc": true},
	{"id": "villa", "px": Vector2(1107, 352), "r": 1.6, "place": 17, "door": "willa", "needs": "villa_key"},

	{"id": "sailor", "px": Vector2(566, 648), "r": 1.6, "spark": true, "height": 0.35, "item": "revolver"},
	{"id": "journal", "px": Vector2(511, 631), "r": 1.5, "spark": true, "height": 1.0, "doc": true},
	{"id": "townsman", "when": "night", "px": Vector2(757.75, 538), "r": 1.4, "spark": true, "height": 0.35, "item": "ammo", "amount": 4},
	{"id": "stall", "px": Vector2(697, 610), "r": 1.9, "spark": true, "height": 1.1, "item": "bandage"},
	{"id": "cart", "px": Vector2(597, 691), "r": 2.0, "spark": true, "height": 0.9, "item": "ammo", "amount": 2},
	{"id": "shrine", "px": Vector2(642, 459), "r": 2.8, "spark": true, "height": 0.9, "item": "ammo", "amount": 3},
	{"id": "salt", "px": Vector2(526, 233), "r": 1.6, "spark": true, "height": 0.6, "item": "ammo", "amount": 3},
	{"id": "hay", "px": Vector2(604, 366), "r": 2.3, "spark": true, "height": 0.9, "item": "bandage"},
	{"id": "grave", "px": Vector2(860, 636), "r": 1.3, "spark": true, "height": 0.7, "item": "ammo", "amount": 3},

	# Cmentarz przy kościele, tak jak stoi w tools/blender/world.py: kamienne płyty, a w kolumnie 860 krzyże z desek dla tych z komory 307.
	{"id": "grave_1", "px": Vector2(806, 604), "r": 1.25},
	{"id": "grave_2", "px": Vector2(818, 604), "r": 1.25},
	{"id": "grave_kielich", "px": Vector2(830, 604), "r": 1.35, "sign": true, "camera": "grob_kielich"},
	{"id": "grave_4", "px": Vector2(872, 604), "r": 1.25},
	{"id": "grave_5", "px": Vector2(806, 620), "r": 1.25},
	{"id": "grave_6", "px": Vector2(818, 620), "r": 1.25},
	{"id": "grave_klos", "px": Vector2(830, 620), "r": 1.35, "sign": true, "camera": "grob_klos"},
	{"id": "grave_8", "px": Vector2(872, 620), "r": 1.25},
	{"id": "grave_9", "px": Vector2(806, 636), "r": 1.25},
	{"id": "grave_10", "px": Vector2(818, 636), "r": 1.25},
	{"id": "grave_ryba", "px": Vector2(830, 636), "r": 1.35, "sign": true, "camera": "grob_ryba"},
	{"id": "grave_12", "px": Vector2(872, 636), "r": 1.25},
	{"id": "grave_13", "px": Vector2(806, 652), "r": 1.25},
	{"id": "grave_14", "px": Vector2(818, 652), "r": 1.25},
	{"id": "grave_15", "px": Vector2(830, 652), "r": 1.25},
	{"id": "grave_gwiazda", "px": Vector2(872, 652), "r": 1.35, "sign": true, "camera": "grob_gwiazda"},
	{"id": "grave_dudek", "px": Vector2(860, 604), "r": 1.35},
	{"id": "grave_kruk", "px": Vector2(860, 620), "r": 1.35},
	{"id": "grave_sowa", "px": Vector2(860, 652), "r": 1.35},

	{"id": "fountain", "px": Vector2(644, 639), "r": 6.6},
	{"id": "well", "px": Vector2(655, 409), "r": 1.8, "spark": true, "height": 1.0, "item": "pen"},
	{"id": "gazebo", "px": Vector2(744, 519), "r": 1.6},
	{"id": "bridge", "px": Vector2(750.5, 238), "r": 1.7},
	{"id": "field", "px": Vector2(634, 236), "r": 1.6, "spark": true, "height": 0.3, "item": "ammo", "amount": 3},
]

## Wnętrza. back i back_yaw: gdzie staje się po wyjściu na dwór, yaw: dokąd patrzy się po wejściu,
## spots: jak wyżej, ale "at" to metry od środka pokoju (wschód, północ), zombies: tak samo, mode opisuje World.add_zombie().
## door i enter: przejście do innego pokoju, w to samo miejsce co z dworu albo w podane. stairs: schody zamiast drzwi.
## walls: po których kawałkach ścian chodzi pająk: skąd, dokąd i jak wysoko, jeśli nie 1,7 m.
## notebook: zeszyt do zapisu gry, a camera to jego zbliżenie.
## Czyje drzwi otwierają się w przejściu: obrazek assets/ui/drzwi_NAZWA.png z tools/blender/door.py. Reszta ma zwykłe drzwi pokojowe.
const DOORS := ["chata", "schronienie", "dom", "sklep", "ratusz", "burmistrz", "kosciol", "stodola11", "stodola", "kopalnia14", "ksiadz", "sztygar", "willa", "gospodyni", "doktor", "szopa"]
const ROOMS := {
	"schronienie": {"name": "Dom przy kościele", "back": Vector2(778, 483), "back_yaw": 0.0, "yaw": PI, "ambience": "amb_room", "music": "music_safe", "spots": [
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
		{"id": "notes", "when": "day", "at": Vector2(-1.35, 1.4), "r": 2.0, "eager": true, "spark": true, "height": 0.85, "doc": true},
		{"id": "attic_bottle", "when": "day", "at": Vector2(-0.35, 1.1), "r": 1.0, "spark": true, "height": 0.3, "item": "bottle", "prop": [0.082, 40.0, -90.0, 0.0], "on": Vector2(-0.35, 1.15)},
		{"id": "letter", "when": "night", "at": Vector2(-1.35, 1.4), "r": 2.0, "eager": true, "spark": true, "height": 0.85, "doc": true},
		{"id": "attic_plan", "at": Vector2(-0.75, 1.95), "r": 1.4},
		{"id": "attic_bed", "at": Vector2(1.45, 1.5), "r": 1.6, "spark": true, "height": 0.65, "item": "bandage"},
		{"id": "attic_helmet", "at": Vector2(1.05, -1.75), "r": 1.2},
		{"id": "attic_window", "at": Vector2(2.3, 0.1), "r": 1.25, "spark": true, "height": 1.0, "item": "antidote", "prop": [0.845, 90.0, -90.0, 0.0], "on": Vector2(2.47, 0.12)},
		{"id": "attic_wardrobe", "at": Vector2(-0.35, -1.7), "r": 1.45, "spark": true, "height": 1.2, "item": "pen"},
	]},
	"sklep": {"name": "Sklep", "back": Vector2(702, 785), "back_yaw": -PI / 2.0, "yaw": PI / 2.0,
		"walls": [[Vector2(-3.98, -1.7), Vector2(-3.98, 2.6)], [Vector2(-3.6, -2.96), Vector2(0.5, -2.96)]], "spots": [
		{"id": "shop_door", "at": Vector2(-4.0, 0.0), "r": 1.3, "exit": true},
		{"id": "shop_crate", "at": Vector2(-3.25, -2.35), "r": 1.5, "pry": true, "item": "shells", "amount": 4},
		{"id": "hand", "at": Vector2(1.75, 0.35), "r": 1.7, "eager": true, "spark": true, "height": 1.35, "item": "clock_hand"},
		{"id": "shotgun", "at": Vector2(1.44, 0.95), "r": 1.15, "spark": true, "height": 1.2, "item": "shotgun", "prop": [1.055, 177.0, 0.0, 90.0]},
		{"id": "ledger", "at": Vector2(1.45, 1.95), "r": 1.4, "spark": true, "height": 1.15, "doc": true},
		{"id": "shop_meat", "at": Vector2(-0.33, 1.95), "r": 1.35, "spark": true, "lit": "ledger", "height": 2.16, "item": "barn_key", "prop": [2.06, 60.0, 0.0, -90.0]},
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
		{"id": "mayor_fire", "at": Vector2(2.12, 3.10), "r": 1.2},
		{"id": "mayor_portrait", "at": Vector2(0.4, 2.5), "r": 2.4},
		{"id": "mayor_gate", "at": Vector2(-4.45, 1.62), "r": 1.35, "door": "pietro9", "needs": "mayor_key", "stairs": true},
		{"id": "backpack", "at": Vector2(-3.0, 1.95), "r": 1.35, "spark": true, "height": 0.62, "item": "backpack", "prop": [0.0, 20.0, 0.0, 0.0], "on": Vector2(-3.0, 2.08)},
		{"id": "mayor_books", "at": Vector2(-4.7, -0.1), "r": 1.4},
	], "zombies": [
		{"at": Vector2(-2.75, 0.55), "yaw": -80.0, "mode": "still", "model": 0},
		{"at": Vector2(-1.7, -1.5), "yaw": 200.0, "mode": "wander", "model": 1},
	]},
	"ratusz": {"name": "Ratusz", "back": Vector2(707, 643), "back_yaw": -PI / 2.0, "yaw": PI / 2.0, "tiles": Rect2(-6.6, -3.9, 8.95, 7.8), "spots": [
		{"id": "hall_door", "at": Vector2(-6.6, 0.0), "r": 1.4, "exit": true},
		{"id": "tag_board", "at": Vector2(-1.2, 3.8), "r": 1.6, "door": "wieza", "stairs": true, "puzzle": "tags"},
		{"id": "hall_table", "at": Vector2(-0.35, -1.35), "r": 1.5, "spark": true, "height": 0.95, "item": "bandage"},
		{"id": "hall_banner", "at": Vector2(2.3, 0.0), "r": 1.2},
		{"id": "hall_portraits", "at": Vector2(-0.9, -3.8), "r": 1.5},
		{"id": "register", "at": Vector2(3.98, -0.8), "r": 1.25, "spark": true, "height": 0.95, "doc": true},
		{"id": "payroll", "at": Vector2(4.95, -0.8), "r": 1.25, "spark": true, "height": 0.95, "doc": true},
		{"id": "archive_shelves", "at": Vector2(4.5, -3.6), "r": 1.25, "spark": true, "height": 1.1, "item": "ammo", "amount": 4},
		{"id": "archive_slate", "at": Vector2(6.0, -2.35), "r": 1.2},
		{"id": "widow", "at": Vector2(4.59, 1.90), "r": 1.25, "spark": true, "height": 0.95, "doc": true},
		{"id": "mayor_key", "at": Vector2(4.80, 0.2), "r": 0.95, "spark": true, "height": 1.5, "item": "mayor_key"},
		{"id": "key_rack", "at": Vector2(5.12, 0.2), "r": 0.95},
		{"id": "office_safe", "at": Vector2(6.0, 2.9), "r": 1.3},
		{"id": "office_cabinet", "at": Vector2(2.95, 0.5), "r": 1.2, "spark": true, "height": 1.05, "item": "pen"},
	], "zombies": [
		{"at": Vector2(1.15, -2.55), "yaw": 100.0, "mode": "feed", "model": 0},
		{"at": Vector2(-3.1, 2.2), "yaw": 160.0, "mode": "wander", "model": 1},
		{"at": Vector2(5.1, -2.3), "yaw": -70.0, "mode": "still", "model": 2},
	]},
	"wieza": {"name": "Wieża ratusza", "yaw": PI, "spots": [
		{"id": "tower_stairs", "at": Vector2(2.1, -1.85), "r": 1.4, "door": "ratusz", "enter": Vector2(-1.2, 2.75), "enter_yaw": 0.0, "stairs": true},
		{"id": "wheel_note", "at": Vector2(-0.65, -2.65), "r": 1.25, "spark": true, "height": 1.6, "doc": true},
		{"id": "mechanism", "at": Vector2(0.5, 0.15), "r": 1.25, "machine": true},
		{"id": "medal_ratusz", "after": "clock_runs", "at": Vector2(-0.25, -0.45), "r": 1.35, "spark": true, "height": 0.2, "item": "medal", "eager": true, "prop": [0.012, 25.0, 0.0, 0.0]},
		{"id": "foreman_key", "at": Vector2(-2.55, -0.70), "r": 1.65, "spark": true, "height": 0.95, "item": "foreman_key", "eager": true, "prop": [0.784, -60.0, 0.0, 0.0], "on": Vector2(-2.40, -0.72)},
		{"id": "tower_ammo", "at": Vector2(-2.55, -1.25), "r": 1.65, "spark": true, "height": 0.95, "item": "ammo", "amount": 6, "prop": [0.784, 70.0, 0.0, 0.0], "on": Vector2(-2.40, -1.27)},
		{"id": "tower_dial", "at": Vector2(-2.85, 0.65), "r": 1.2},
		{"id": "tower_bench", "at": Vector2(1.55, 2.2), "r": 1.6, "spark": true, "height": 1.0, "item": "shells", "amount": 2},
	]},
	"sztygar": {"name": "Dom za mostkiem", "back": Vector2(740, 198), "back_yaw": 0.0, "yaw": PI, "spots": [
		{"id": "foreman_door", "at": Vector2(-2.3, -4.05), "r": 1.5, "exit": true},
		{"id": "foreman_stairs", "at": Vector2(-4.6, -3.6), "r": 1.6, "door": "sztygar_gora", "enter": Vector2(-4.05, 1.05), "enter_yaw": PI / 2.0, "stairs": true},
		{"id": "foreman_table", "at": Vector2(-2.35, 2.3), "r": 1.6},
		{"id": "foreman_stove", "at": Vector2(-4.5, 3.2), "r": 1.5},
		{"id": "foreman_cabinet", "at": Vector2(-0.35, 3.85), "r": 1.4, "spark": true, "height": 1.05, "item": "bandage"},
		{"id": "foreman_coat", "at": Vector2(0.9, -3.95), "r": 1.35, "spark": true, "height": 1.2, "item": "ammo", "amount": 4},
		{"id": "cutters", "at": Vector2(4.75, -1.5), "r": 1.45, "spark": true, "height": 1.6, "item": "cutters"},
		{"id": "axle", "at": Vector2(4.75, -2.6), "r": 1.45, "spark": true, "height": 1.1, "item": "axle"},
		{"id": "foreman_store", "at": Vector2(5.0, 1.75), "r": 1.4},
	], "zombies": [
		{"at": Vector2(-0.6, 1.5), "yaw": 200.0, "mode": "feed", "model": 3},
	]},
	"sztygar_gora": {"name": "Dom za mostkiem, piętro", "yaw": PI / 2.0, "spots": [
		{"id": "foreman_down", "at": Vector2(-4.05, 0.75), "r": 1.1, "door": "sztygar", "enter": Vector2(-3.75, -3.5), "enter_yaw": PI / 2.0, "stairs": true},
		{"id": "foreman_diary", "at": Vector2(1.25, -3.15), "r": 1.45, "spark": true, "height": 0.9, "doc": true},
		{"id": "foreman_bed", "at": Vector2(3.6, -0.5), "r": 1.6},
		{"id": "foreman_shoes", "at": Vector2(-1.85, 0.62), "r": 0.9},
		{"id": "girl_drawing", "at": Vector2(1.15, 3.5), "r": 1.5},
		{"id": "girl_bed", "at": Vector2(4.0, 3.1), "r": 1.45},
		{"id": "girl_blocks", "at": Vector2(2.45, 1.35), "r": 0.9},
	], "zombies": [
		{"at": Vector2(2.4, -1.7), "yaw": -90.0, "mode": "still", "model": 1},
	]},
	"kopalnia14": {"name": "Kopalnia pod domem", "back": Vector2(714, 416), "back_yaw": -PI / 2.0, "yaw": PI / 2.0, "stone": true, "ambience": "amb_mine", "spots": [
		{"id": "mine14_door", "at": Vector2(-10.6, 0.0), "r": 1.35, "exit": true},
		{"id": "hydra", "at": Vector2(-7.2, 2.75), "r": 1.4, "spark": true, "height": 1.0, "doc": true},
		{"id": "mine14_fall", "at": Vector2(-6.4, 3.3), "r": 1.3},
		{"id": "mine14_crates", "at": Vector2(-1.85, -5.4), "r": 1.3, "spark": true, "height": 1.0, "item": "ammo", "amount": 4},
		{"id": "mine14_sacks", "at": Vector2(-2.4, -3.4), "r": 1.2, "spark": true, "height": 0.6, "item": "medicine"},
		{"id": "mine14_hooks", "at": Vector2(3.05, 1.6), "r": 1.2},
		{"id": "furnaces", "at": Vector2(5.95, 3.3), "r": 1.9, "puzzle": "furnaces"},
		{"id": "furnace_lever", "at": Vector2(9.45, 2.35), "r": 1.25, "puzzle": "furnaces"},
		{"id": "gear", "at": Vector2(9.75, -1.45), "r": 1.35, "spark": true, "height": 0.75, "item": "gear", "gate": "furnaces", "camera": "k14_za_krata"},
	], "zombies": [
		{"at": Vector2(-3.6, 0.2), "yaw": -90.0, "mode": "wander", "model": 0},
		{"at": Vector2(-1.5, -4.2), "yaw": 0.0, "mode": "still", "model": 4},
		{"at": Vector2(7.6, -2.2), "yaw": -60.0, "mode": "lurk", "model": 2},
	]},
	"pietro9": {"name": "Dom burmistrza, piętro", "yaw": PI / 2.0, "spots": [
		{"id": "mayor_stairs", "at": Vector2(-1.0, 2.38), "r": 1.15, "door": "burmistrz", "enter": Vector2(-4.4, 1.05), "enter_yaw": 0.0, "stairs": true},
		{"id": "mayor_diary", "at": Vector2(1.3, -2.35), "r": 1.3, "spark": true, "height": 0.95, "doc": true},
		{"id": "mayor_dresser", "at": Vector2(3.35, -1.55), "r": 1.3, "spark": true, "height": 1.05, "item": "bandage"},
		{"id": "mayor_wardrobe", "at": Vector2(-3.2, -0.25), "r": 1.4, "spark": true, "height": 0.9, "item": "medicine"},
		{"id": "mayor_bed", "at": Vector2(1.75, 1.1), "r": 1.5, "spark": true, "height": 0.65, "item": "shells", "amount": 6},
	], "zombies": [
		{"at": Vector2(0.4, 0.2), "yaw": 0.0, "mode": "still", "model": 3},
	]},
	"willa": {"name": "Wielka willa", "back": Vector2(1107, 361), "back_yaw": 0.0, "yaw": PI, "tiles": Rect2(-4.75, -9.2, 9.5, 11.5), "spots": [
		{"id": "villa_door", "at": Vector2(0.0, -8.8), "r": 1.25, "exit": true},
		{"id": "servant", "at": Vector2(1.72, -8.6), "r": 1.25, "spark": true, "height": 0.9, "doc": true},
		{"id": "villa_stairs", "at": Vector2(0.0, -3.4), "r": 1.6},
		{"id": "villa_cellar", "at": Vector2(0.0, 2.1), "r": 1.3, "sound": true},
		{"id": "villa_pram", "at": Vector2(-3.9, 1.6), "r": 1.3},
		{"id": "villa_study", "at": Vector2(-10.15, -4.9), "r": 1.2, "sound": true},
		{"id": "villa_reading", "at": Vector2(-7.6, -2.35), "r": 1.35, "spark": true, "height": 0.84, "item": "ammo", "amount": 3},
		{"id": "villa_shelves", "at": Vector2(-8.05, 0.5), "r": 1.0},
		{"id": "villa_shut", "at": Vector2(7.3, -3.25), "r": 1.0, "sound": true},
		{"id": "villa_hearth", "at": Vector2(5.8, 1.45), "r": 1.35},
		{"id": "villa_portrait", "at": Vector2(10.35, 3.9), "r": 1.25},
		{"id": "villa_belt", "at": Vector2(9.75, 1.35), "r": 1.0},
		{"id": "villa_table", "at": Vector2(-5.9, 7.2), "r": 1.35, "spark": true, "height": 0.85, "item": "medicine"},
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
		{"id": "altar", "at": Vector2(5.3, 0.0), "r": 1.6, "spark": true, "height": 1.2, "item": "guest_key"},
		{"id": "flesh_cross", "at": Vector2(7.6, 1.2), "r": 1.2},
		{"id": "slab", "at": Vector2(6.6, 0.0), "r": 1.3, "slab": true},
	], "zombies": [
		{"at": Vector2(4.05, -0.62), "yaw": 90.0, "mode": "pray", "model": 4},
		{"at": Vector2(4.05, 0.62), "yaw": 90.0, "mode": "pray", "model": 3},
		{"at": Vector2(3.05, -1.75), "yaw": 82.0, "mode": "still", "model": 0},
		{"at": Vector2(3.15, 1.55), "yaw": 100.0, "mode": "still", "model": 2},
		{"kind": "spider", "at": Vector2(-1.9, -4.36), "yaw": 0.0, "mode": "wall"},
	]},
	"stodola": {"name": "Większa stodoła", "back": Vector2(630, 351), "back_yaw": 0.0, "yaw": PI,
		"walls": [[Vector2(-1.7, 3.36), Vector2(1.5, 3.36), 1.95], [Vector2(4.46, -2.3), Vector2(4.46, 1.6), 1.95]], "spots": [
		{"id": "barn_door", "at": Vector2(0.0, -3.4), "r": 1.4, "exit": true},
		{"id": "axe", "at": Vector2(0.55, 1.55), "r": 1.35, "spark": true, "height": 0.85, "item": "axe", "prop": [0.735, 120.0, 30.0, 180.0], "on": Vector2(0.34, 1.43)},
		{"id": "rope", "at": Vector2(-0.72, 2.75), "r": 1.35, "spark": true, "height": 1.3, "item": "rope"},
		{"id": "barn_medicine", "at": Vector2(-3.95, 0.5), "r": 1.35, "spark": true, "height": 1.05, "item": "medicine", "prop": [0.945, 80.0, -90.0, 0.0], "on": Vector2(-4.12, 0.5)},
		{"id": "barn_tools", "at": Vector2(-4.2, -1.95), "r": 1.25},
		{"id": "barn_ladder", "at": Vector2(-1.55, 0.25), "r": 1.1},
		{"id": "barn_cocoon", "at": Vector2(2.28, 2.7), "r": 1.35},
		{"id": "barn_meat", "at": Vector2(3.05, 0.8), "r": 1.3},
	], "zombies": [
		{"kind": "spider", "at": Vector2(0.9, 3.36), "yaw": 0.0, "mode": "wall", "camera": "stod_pajak", "scene": "barn_spider"},  # łazi po ścianie i stuka, zanim zejdzie
	]},
	"stodola11": {"name": "Mała stodoła", "back": Vector2(520, 353), "back_yaw": PI / 2.0, "yaw": -PI / 2.0, "spots": [
		{"id": "barn11_door", "at": Vector2(3.3, 0.0), "r": 1.4, "exit": true},
		{"id": "hay_hook", "at": Vector2(-1.9, 0.12), "r": 1.4, "spark": true, "height": 1.2, "item": "hay_hook"},
		{"id": "barn11_bandage", "at": Vector2(1.17, 2.24), "r": 1.35, "spark": true, "height": 1.0, "item": "bandage"},
		{"id": "barn11_rope", "at": Vector2(-0.15, -0.35), "r": 0.9},
		{"id": "barn11_ladder", "at": Vector2(-1.5, 1.55), "r": 1.1},
		{"id": "barn11_wheel", "at": Vector2(0.35, -2.34), "r": 1.25},
	]},
	"ksiadz": {"name": "Dom księdza", "back": Vector2(745, 370), "back_yaw": 0.0, "yaw": PI, "spots": [
		{"id": "priest_door", "at": Vector2(-1.15, -3.3), "r": 1.35, "exit": true},
		{"id": "priest_table", "at": Vector2(-2.45, -0.15), "r": 1.8},
		{"id": "priest_cupboard", "at": Vector2(-2.35, 3.0), "r": 1.35, "spark": true, "height": 1.05, "item": "bandage"},
		{"id": "priest_sink", "at": Vector2(-4.5, -1.95), "r": 1.35, "spark": true, "height": 0.95, "item": "ammo", "amount": 4},
		{"id": "priest_coat", "at": Vector2(0.32, -3.15), "r": 1.15},
		{"id": "priest_notes", "at": Vector2(2.97, -1.77), "r": 1.6, "spark": true, "height": 0.85, "doc": true},
		{"id": "priest_paint", "at": Vector2(1.25, 2.05), "r": 1.25},
		{"id": "priest_files", "at": Vector2(1.95, 3.05), "r": 1.1},
		{"id": "priest_cross", "at": Vector2(4.6, -1.75), "r": 1.7},
		{"id": "priest_stairs", "at": Vector2(3.55, 3.3), "r": 1.35, "door": "ksiadz_gora", "needs": "bolt", "mark": false, "stairs": true, "enter": Vector2(-3.15, -1.85), "enter_yaw": 0.0},
	], "zombies": [
		{"at": Vector2(-0.6, 2.1), "yaw": 215.0, "mode": "wander", "model": 1},
	]},
	"ksiadz_gora": {"name": "Dom księdza, piętro", "yaw": PI, "ambience": "amb_room",
		"walls": [[Vector2(-1.5, -2.97), Vector2(-0.05, -2.97)], [Vector2(1.25, 2.57), Vector2(2.2, 2.57)], [Vector2(3.77, -0.5), Vector2(3.77, 0.9)]], "spots": [
		{"id": "balcony_door", "at": Vector2(0.95, -3.0), "r": 1.5},
		{"id": "priest_body", "at": Vector2(2.75, 1.55), "r": 1.4},
		{"id": "priest_night", "at": Vector2(0.88, 2.4), "r": 1.3, "spark": true, "height": 0.8, "item": "antidote", "prop": [0.665, 60.0, -84.0, 0.0], "on": Vector2(0.80, 2.32)},
		{"id": "casket", "at": Vector2(3.5, -1.35), "r": 1.35, "spark": true, "height": 1.05, "parish": "casket"},
		{"id": "priest_bed", "at": Vector2(-0.45, 1.4), "r": 1.6},
		{"id": "priest_down", "at": Vector2(-4.08, -1.35), "r": 1.1, "door": "ksiadz", "stairs": true, "enter": Vector2(3.5, 2.45), "enter_yaw": 0.0},
		{"id": "guest_door", "at": Vector2(-2.62, 2.6), "r": 1.25, "door": "ksiadz_gosc", "needs": "guest_key", "mark": false},
	]},
	"ksiadz_gosc": {"name": "Druga sypialnia", "yaw": PI, "ambience": "amb_room", "spots": [
		{"id": "guest_out", "at": Vector2(-0.95, -1.8), "r": 1.25, "door": "ksiadz_gora", "enter": Vector2(-2.62, 1.75), "enter_yaw": 0.0},
		{"id": "guest_drawer", "at": Vector2(1.75, -1.0), "r": 1.35, "spark": true, "height": 1.0, "item": "medicine", "prop": [0.855, 20.0, -90.0, 0.0], "on": Vector2(1.74, -1.0)},
		{"id": "guest_trunk", "at": Vector2(0.25, -1.4), "r": 1.3, "spark": true, "height": 0.6, "item": "shells", "amount": 6},
		{"id": "guest_chair", "at": Vector2(-1.55, 1.3), "r": 1.25},
	]},
	"gospodyni": {"name": "Dom gospodyni", "back": Vector2(640, 596), "back_yaw": 0.0, "yaw": PI, "tiles": Rect2(2.17, 0.67, 2.7, 2.8), "spots": [
		{"id": "maid_door", "at": Vector2(-0.08, -3.4), "r": 1.3, "exit": true},
		{"id": "maid_letter", "at": Vector2(-4.4, -1.35), "r": 1.5, "spark": true, "height": 0.86, "doc": true},
		{"id": "maid_bar", "at": Vector2(1.45, -2.15), "r": 1.35, "spark": true, "height": 1.35, "item": "bottle", "prop": [1.342, 30.0, -90.0, 0.0], "on": Vector2(1.42, -2.2)},
		{"id": "maid_sofa", "at": Vector2(-2.75, 2.75), "r": 1.35},
		{"id": "maid_suitcase", "at": Vector2(-1.45, -2.95), "r": 1.2, "spark": true, "height": 0.75, "item": "satchel"},
		{"id": "maid_clock", "at": Vector2(-0.35, 3.15), "r": 1.1},
		{"id": "maid_kitchen", "at": Vector2(4.45, -1.0), "r": 1.35},
		{"id": "maid_shelf", "at": Vector2(3.05, 0.25), "r": 1.2},
		{"id": "maid_apron", "at": Vector2(3.05, 0.78), "r": 1.05, "item": "maid_key"},
		{"id": "maid_cabinet", "at": Vector2(2.55, 0.85), "r": 1.0, "spark": true, "height": 0.85, "item": "bandage"},
		{"id": "maid_basin", "at": Vector2(4.5, 1.45), "r": 1.2, "wash": true},
		{"id": "maid_tub", "at": Vector2(3.6, 2.9), "r": 1.2},
	], "zombies": [
		{"at": Vector2(3.0, -1.9), "yaw": 20.0, "mode": "still", "model": 3},
	]},
	"doktor": {"name": "Dom doktora", "back": Vector2(587, 838), "back_yaw": PI, "yaw": 0.0, "spots": [
		{"id": "doc_door", "at": Vector2(-2.08, 5.8), "r": 1.3, "exit": true},
		{"id": "doc_garden", "at": Vector2(-4.6, -4.64), "r": 1.25, "exit": true, "back": Vector2(563.4, 935), "back_yaw": -PI / 2.0},
		{"id": "doc_stairs", "at": Vector2(4.0, 4.6), "r": 1.35, "door": "doktor_gora", "stairs": true, "enter": Vector2(3.75, -0.85), "enter_yaw": 0.0},
		{"id": "doc_desk", "at": Vector2(0.9, 4.5), "r": 1.3},
		{"id": "doc_papers", "at": Vector2(-3.05, 2.35), "r": 1.2},
		{"id": "patient", "at": Vector2(2.5, -1.0), "r": 1.55, "spark": true, "height": 0.95, "doc": true},
		{"id": "doc_case", "at": Vector2(0.1, 0.15), "r": 1.3, "spark": true, "height": 1.1, "item": "medicine"},
		{"id": "doc_couch", "at": Vector2(-1.05, -3.35), "r": 1.35},
		{"id": "doc_chart", "at": Vector2(1.35, 0.3), "r": 1.15},
		{"id": "doc_basin", "at": Vector2(4.3, -3.35), "r": 1.25, "wash": true},
		{"id": "doc_drawer", "at": Vector2(4.3, -4.85), "r": 1.3, "spark": true, "height": 1.0, "item": "pen"},
	], "zombies": [
		{"at": Vector2(0.3, 2.3), "yaw": 160.0, "mode": "wander", "model": 1},
		{"at": Vector2(2.6, -3.3), "yaw": 70.0, "mode": "corpse", "model": 4},
	]},
	"doktor_gora": {"name": "Dom doktora, piętro", "yaw": 0.0, "ambience": "amb_room", "spots": [
		{"id": "doc_down", "at": Vector2(3.86, -0.05), "r": 1.0, "door": "doktor", "stairs": true, "enter": Vector2(3.6, 5.15), "enter_yaw": -PI / 2.0},
		{"id": "doc_balcony", "at": Vector2(-4.3, 0.62), "r": 1.35, "camera": "ogrod4"},
		{"id": "doc_night", "at": Vector2(-1.7, 3.3), "r": 1.3, "spark": true, "height": 0.8, "item": "antidote", "prop": [0.665, 60.0, -84.0, 0.0], "on": Vector2(-1.60, 3.28)},
		{"id": "doc_bed", "at": Vector2(0.45, 2.2), "r": 1.6},
		{"id": "doc_wardrobe", "at": Vector2(-1.55, -3.0), "r": 1.3},
		{"id": "doc_mirror", "at": Vector2(1.3, 1.55), "r": 1.15},
	], "zombies": [
		{"at": Vector2(-0.3, -1.6), "yaw": 100.0, "mode": "still", "model": 2},
	]},
	"szopa": {"name": "Szopa", "back": Vector2(637.5, 366), "back_yaw": -PI / 2.0, "yaw": PI / 2.0, "spots": [
		{"id": "shed_door", "at": Vector2(-2.7, 0.24), "r": 1.25, "exit": true},
		{"id": "crank", "at": Vector2(2.3, -0.3), "r": 1.35, "spark": true, "height": 1.0, "item": "crank"},
		{"id": "shed_plan", "at": Vector2(2.3, 0.85), "r": 1.15},
		{"id": "shed_sacks", "at": Vector2(0.0, -1.4), "r": 1.1},
	]},
	"jaskinia_basen": {"name": "Jaskinia pod basenem", "yaw": PI / 2.0, "stone": true, "water": true, "ambience": "amb_drip", "spots": [
		{"id": "cave_rope", "at": Vector2(-7.5, -1.45), "r": 1.35, "spark": true, "height": 1.3, "road": "rope"},
		{"id": "cave_crate", "at": Vector2(-3.85, 6.05), "r": 1.6, "spark": true, "height": 0.8, "item": "ammo", "amount": 6},
		{"id": "cave_bag", "at": Vector2(3.3, -5.92), "r": 1.6, "spark": true, "height": 1.0, "item": "bandage"},
		{"id": "doctor", "at": Vector2(8.75, -0.70), "r": 1.4, "spark": true, "height": 0.75, "road": "doctor"},
		{"id": "doctor_key", "at": Vector2(8.75, -0.70), "r": 1.45, "after": "dead_jaskinia_basen_0", "spark": true, "height": 0.75, "item": "villa_key"},
	], "zombies": [
		{"kind": "doctor", "at": Vector2(7.85, -0.70), "yaw": -90.0, "mode": "corpse", "met": "met_doctor"},
	]},
	"podziemia": {"name": "Pod kościołem", "yaw": PI / 2.0, "stone": true, "ambience": "amb_mine", "spots": [
		{"id": "crypt_ladder", "at": Vector2(-4.6, -0.55), "r": 1.15, "door": "kosciol", "enter": Vector2(6.5, 1.35), "enter_yaw": PI, "stairs": true},
		{"id": "crypt_rubble", "at": Vector2(-6.4, 0.0), "r": 1.25},
		{"id": "crypt_brine", "at": Vector2(-2.85, 3.15), "r": 1.35},
		{"id": "crypt_table", "at": Vector2(1.5, 2.7), "r": 1.4, "spark": true, "height": 0.95, "item": "shells", "amount": 2},
		{"id": "crypt_signs", "at": Vector2(6.45, 0.0), "r": 1.5},
		{"id": "medal", "at": Vector2(9.45, 0.0), "r": 1.35, "spark": true, "height": 1.15, "item": "medal", "camera": "pod_medalion", "dim": 0.08},
	], "zombies": [
		{"at": Vector2(0.75, 3.55), "yaw": 200.0, "mode": "still", "model": 1},
	]},
	"pod_wieza": {"name": "Pod wieżą", "back": Vector2(577.5, 748), "back_yaw": PI / 2.0, "yaw": PI / 2.0, "stone": true, "ambience": "amb_house", "spots": [
		{"id": "den_ladder", "at": Vector2(-2.05, -0.95), "r": 1.2, "exit": true, "stairs": true},
		{"id": "board", "at": Vector2(2.6, 0.15), "r": 1.35, "camera": "nora_tablica"},
		{"id": "notebook", "at": Vector2(-0.52, -1.55), "r": 1.5, "eager": true, "spark": true, "height": 0.75, "doc": true},
		{"id": "den_claws", "at": Vector2(2.6, 1.35), "r": 1.0},
		{"id": "den_bed", "at": Vector2(-1.3, 1.5), "r": 1.35},
		{"id": "den_crates", "at": Vector2(1.75, -1.5), "r": 1.25, "spark": true, "height": 0.75, "item": "ammo", "amount": 2},
	]},
}

## Zasada całej gry: naboi jest zawsze mniej, niż potrzeba na wszystkich. Kto chce przejść dalej, musi omijać, uciekać i bić z bliska.
## Pilnuje tego tests/ammo.tscn. Kto dokłada tu naboje albo zabiera przeciwników, niech go uruchomi.
## Naboje, które leżą razem z bronią: miejsce: [co, ile].
const SPARE := {"sailor": ["ammo", 6], "shotgun": ["shells", 2], "rifle": ["slugs", 1]}

## Zombie w miasteczku po scence z psem, w miejscach zaznaczonych przez autora na mapie (28 grudnia).
## Pierwszy żeruje w altance. Ten od psa jest osobno, w Night.
const ZOMBIES := [
	Vector2(762.1, 544.2), Vector2(641.4, 246.8), Vector2(768.4, 377.5), Vector2(1029.2, 445.1), Vector2(650.2, 481.2), Vector2(842.3, 627.2), Vector2(611.2, 834.2),
	Vector2(664, 790),  # pod sklepem, dołożony po testach 3.4
]
## Ci pojawiają się dopiero po danym zdarzeniu: flaga i miejsca, na ulicach (px) albo w pokoju (room i at).
const LATE := {
	"hand": [{"kind": "zombie", "px": Vector2(676, 748)}, {"kind": "zombie", "px": Vector2(655, 700)}],
	"town_hall_key": [
		{"kind": "zombie", "px": Vector2(596, 505)},
		{"kind": "zombie", "px": Vector2(706, 560)}, {"kind": "zombie", "px": Vector2(705, 554)},  # stoją obok siebie, w sam raz na dwururkę
	],
	"clock_runs": [{"kind": "zombie", "room": "ratusz", "at": Vector2(-4.4, -0.8)}, {"kind": "zombie", "room": "ratusz", "at": Vector2(-3.7, 1.0)}, {"kind": "zombie", "px": Vector2(610, 664)}, {"kind": "zombie", "px": Vector2(664, 600)}],  # przyszli za dzwonem, a dwóch pierwszych wyłamało drzwi ratusza
	# Nowe gatunki wychodzą na ulice z kolejnymi medalionami. Wieprze i pająki czekają na drugi i trzeci, wszystko jedno które to.
	"tower_window": [{"kind": "meat", "room": "wieza", "at": Vector2(-1.15, 0.35), "mode": "still", "yaw": 180.0}],  # pierwsze ścierwo, wlatuje przez okno zaraz po zegarze
	"medal_ratusz": [  # ścierwa wychodzą na miasto dopiero po tym z wieży, więc nigdy nie widać ich wcześniej
		{"kind": "meat", "px": Vector2(648, 662), "mode": "feed", "yaw": 90.0},
		{"kind": "meat", "px": Vector2(596, 505)}, {"kind": "meat", "px": Vector2(556, 918)}, {"kind": "meat", "px": Vector2(545, 236), "mode": "wander"}, {"kind": "meat", "px": Vector2(1118, 376)},
	],
	"priest_spider": [{"kind": "spider", "room": "ksiadz_gora", "at": Vector2(-0.75, -2.6), "yaw": 0.0, "mode": "wall"}],  # pierwszy pająk, spuszcza się na nici w sypialni księdza
	"medal_2": [{"kind": "pig", "px": Vector2(756.6, 548.3), "mode": "feed", "yaw": -89.0, "camera": "altanka_zblizenie"}, {"kind": "pig", "px": Vector2(655, 420)}],
	"medal_3": [{"kind": "spider", "px": Vector2(562, 222)}, {"kind": "spider", "px": Vector2(690, 300)}],
}

## Znaczki na tablicy w ratuszu, od lewej, górny rząd i dolny, tak jak na obrazku z boards.py. LOST: ci, którzy nie wyjechali.
const TAGS := [4, 7, 9, 12, 15, 18, 21, 23, 26, 29, 31, 34, 37, 40]
const LOST := [9, 18, 23, 31, 34]
## Znaki na pokrętłach kasetki, w kolejności z tools/blender/signs.py, i ta, w jakiej umarli ci z cmentarza: 6, 9 i 11 października.
const EMBLEMS := ["ryba", "klos", "kielich", "gwiazda"]
const DEPARTED := ["klos", "ryba", "kielich"]
## Piece pod domem przy kościele: numery trzech, które zjadły owce.
const HEADS := [4, 8, 11]
const CRAWLERS := 2  # tylu najwyżej wypełznie z pieców po złej odpowiedzi

## Zagadki, które bohater szkicuje na mapie: numer miejsca, rysunek, flaga, po której jest po sprawie, i gdzie obok podpisu stoi rysunek.
const PUZZLES := {
	"clock": [9, "clock", "town_hall_key", Vector2(-23, 1)],
	"tag_board": [7, "tags", "tag_board", Vector2(-22, 1)],
	"mechanism": [7, "gear", "clock_runs", Vector2(21, 1)],
	"furnaces": [14, "grate", "furnaces", Vector2(-22, 2)],
	"slab": [10, "ring", "slab_moved", Vector2(22, 1)],
	"shop_crate": [6, "crate", "shop_crate", Vector2(21, 1)],
	"tomb": [2, "padlock", "", Vector2(0, 12)],
	"hatch": [3, "circles", "", Vector2(0, 18)],
	"pool": [4, "grate", "grate_open", Vector2(-15, 2)],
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
	"balcony_blind": ["Słupy są śliskie od soli, więc się nie wespnę. Muszę dostać się tam inaczej."],
	"balcony_half": ["Sama lina nie wystarczy. Potrzebuję czegoś, co zahaczy się o barierkę."],
	"balcony_hook": ["Hak trzymałby się poręczy. Tylko że sam tam nie dosięgnę."],
	"balcony_parts": ["Sama lina zsuwa się z poręczy, a hakiem nie dosięgnę. Osobno na nic się nie zdadzą."],
	"balcony_up": ["Linę wciągam za sobą. Jeszcze się przyda."],
	"balcony_done": ["Już tam byłem. Teraz mogę wejść schodami."],
	"collar": ["Koloratka."],
	"valve_fits": ["Korba wchodzi na trzpień. Zawór stęka, ale się poddaje."],
	"valve_done": ["Korba siedzi na zaworze. Basen jest pusty."],
	"pool_drained": ["Na dnie leży krata. Pod nią jest ciemno i słychać, jak kapie woda."],
	"pool_grate": ["Suche dno, muł i krata. Wrosła w beton, ale brzeg jest wyszczerbiony."],
	"pool_no_crowbar": ["Gołymi rękami jej nie ruszę. Potrzebuję czegoś, czym ją podważę."],
	"pool_open": ["Pod kratą jest studnia. Światło latarki kończy się na wodzie, kilka metrów niżej."],
	"pool_deep": ["Za głęboko, żeby skakać. I nie miałbym jak wrócić."],
	"pool_half": ["Sama lina albo sam hak to za mało. Muszę mieć coś, co zaczepi się o brzeg i mnie utrzyma."],
	"pool_parts": ["Mam linę i mam hak. Osobno nic mi po nich."],
	"cave_down": ["Woda sięga kolan i jest lodowata.", "To nie jest zwykła studnia. Ktoś wiedział, co ma pod domem."],
	"doctor_pocket": "Sięgnąć do kieszeni?",
	"maids_bolt": ["Klucz gospodyni pasuje i się obraca. Ale zasuwa jest po drugiej stronie.", "Za drzwiami ktoś przestaje oddychać."],
	"cellar_end": ["Łańcuch jest gruby jak nadgarstek. Z dołu słychać dzwonek.", "Jeden raz. I cisza."],
	"bolt": ["Schody na parter. Na dole drzwi trzyma rygiel, zasunięty od tej strony.", "Odsuwam go."],
	"casket_wrong": ["Coś przeskoczyło w środku i pokrętła znowu są luźne. To nie ta kolejność."],
	"casket_right": ["Trzy ciche szczęknięcia. Wieko odskakuje."],
	"too_close": ["Nie teraz. Są za blisko!"],
	"shotgun": ["Pod ladą stoi pudełko po nabojach. Zostały w nim dwa.", "Dwururka. Oba naboje idą naraz, więc po każdym strzale trzeba ładować.\nBroń zmienia się {swap}."],
	"rifle": ["Strzelba myśliwska. Jedna kula, ale nic nie ustoi po niej na nogach.\nMieści trzy naboje, wchodzą pojedynczo.", "W kieszeni na kolbie został jeszcze jeden nabój.\nBroń zmienia się {swap_rifle}."],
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
	"medal_1": ["Pierwszy.", "Nie wiem, skąd to wiem. Są jeszcze dwa."],
	"medal_2": ["Drugi."],
	"medal_3": ["Trzeci."],
	"tags_blind": ["Tablica wisi na szynie, a pod nią ciągnie chłodem. Coś jest z tyłu."],
	"tags_wrong": ["Tablica drgnęła i zaraz stanęła. To nie te znaczki.", "Odwieszam je. Ktoś w tym budynku musiał prowadzić zapiski."],
	"tags_right": ["Pięć znaczków. Pięciu, którzy nie wyjechali.", "Tablica jedzie w bok po szynie. Za nią są schody na wieżę."],
	"cut": ["Szczęki nożyc zamykają się na ogniwie. Jeszcze raz. I jeszcze.", "Łańcuch spada na próg. Ostrza są wyszczerbione, więc nożyce zostawiam."],
	"furnace_blind": ["Dwanaście pieców, w dwóch rzędach. Na drzwiczkach są numery.", "Na hakach wiszą trzy kawałki mięsa. Obok jest dźwignia."],
	"furnace_hooks": ["Dźwignia nawet nie drgnie. Na hakach zostało jeszcze mięso."],
	"furnace_wrong": ["Ogień zdusił się, zanim się zaczął. Mięso wypadło z pieców.", "Jest ciepłe. Wieszam je z powrotem na hakach."],
	"furnace_crawl": ["W którymś piecu coś się przesuwa. Od środka."],
	"furnace_right": ["Mięso skwierczy, a ogień nie gaśnie.", "Krata przy szybie idzie w górę."],
	"furnace_done": ["Trzy piece palą się równo. Mięso w nich nie robi się mniejsze."],
	"machine_blind": ["Mechanizm zegara. Dwa duże koła, a między nimi pusto.", "Brakuje jednego koła i osi, na której siedziało. Bez niego to tylko złom.", "Na piaście największego koła wisi medalion z brązu. Ani drgnie, dopóki mechanizm stoi."],
	"machine_parts": ["Koło pasuje, ale samo spada z łożyska. Oś też sama nic nie da.", "Najpierw muszę je połączyć. W ekwipunku: „Połącz”."],
	"machine_half": ["Mam dopiero połowę tego, czego tu brakuje."],
	"machine_fits": ["Czopy wchodzą w łożyska. Zęby trafiają na zęby."],
	"machine_runs": ["Zegar idzie. Od trzeciej siedem nic tu nie szło."],
	"lift_falls": ["Kurwa! O mały włos..."],
	"square": ["Dzwon słychać w całym mieście. Teraz wszyscy wiedzą, gdzie jestem."],
	"alone": ["Wołałem do niego jak do człowieka. A on klęczał i jadł."],
	"unarmed": ["Nie mam nawet broni. Przewoźnik w porcie trzymał coś w dłoni."],
	"rot": ["Nie było mnie tu najwyżej godzinę.", "Ściany zgniły, jakby minęły lata."],
}

## Dokumenty, przy których leży pióro.
const PENS := ["note", "mayor_letter", "prayer", "priest_notes"]

const LOOK := {
	"hut": ["Chata rybacka. Drzwi są uchylone."],
	"notice": ["Obok drzwi ktoś przybił urzędowe ogłoszenie."],
	"notice_empty": ["Ogłoszenie burmistrza. Światła mają się palić, nawet gdy nikogo nie ma."],
	"ladder": ["Drabina oparta o ścianę. Nad nią nie ma okna ani drzwi, tylko deski.", "Zasłania boczne wejście do chaty. Zaryglowane od środka."],
	"cross": ["Krzyż wysoki jak dom. Nie jest z drewna.", "To mięso. Ciepłe.\nWydaje mi się, że oddycha."],
	"tomb": ["Kamienne płyty, a pod nimi zejście do grobowca.", "Zamknięte na mosiężną kłódkę. Klucza nigdzie nie widać."],
	"tower": ["Wieża rybacka. Na górze wciąż pali się lampa, ale drzwi zabito deskami."],
	"hatch": ["Klapa w ziemi, tuż obok wieży. Desek już nie ma.", "Ktoś wyrył na deskach trzy koła. Z dołu dochodzi cichy skowyt."],
	"house4": ["Duży dom z balkonem. Deski leżą na progu, wyłamane.", "Na framudze jest mosiężna tabliczka: „LEKARZ”. Drzwi ustępują."],
	"pool": ["Basen w ogrodzie. Woda jest czarna i zimna.", "Na dnie majaczy krata. Najpierw trzeba by spuścić wodę."],
	"house5": ["Dom przy placu. Tu się ocknąłem."],
	"shop": ["Sklep. Zamknięty na klucz.", "Spod drzwi czuć zgniłe mięso."],
	"town_hall": ["Ratusz. Drzwi zamknięte na klucz.", "Zegar na wieży stanął na 3:07."],
	"house8": ["Dom przy parku. Pod drzwiami leży sól, wymieciona od środka.", "Klamka puszcza."],
	"mayor": ["Dom burmistrza. Po deskach zostały wygięte gwoździe.", "Drzwi ustępują bez oporu."],
	"valve": ["Zawór basenu. Rura schodzi pod ziemię, a na górze sterczy czworokątny trzpień.", "Pokrętła nie ma. Ktoś je zdjął, bo gwint jest świeżo zdarty."],
	"shed": ["Szopa przy stodole. Skobel jest wyłamany."],
	"garden4": ["Drzwi z ogrodu do domu. Są uchylone, a klamka lepi się od krwi."],
	"maid_letter": ["Na biurku leży list. Bez koperty i bez znaczka."],
	"maid_letter_empty": ["Kałamarz wysechł. Zaczęła jeszcze jeden list i przerwała po dwóch słowach."],
	"maid_bar": ["Barek. Dwie szklanki, jedna czysta."],
	"maid_bar_take": ["Zostało pół butelki whisky."],
	"maid_bar_empty": ["Barek. Dwie szklanki, jedna czysta."],
	"maid_sofa": ["Spała tu, w ubraniu, chociaż łóżko stoi pewnie gdzie indziej.", "Stąd widać drzwi."],
	"maid_suitcase": ["Dwie walizki. Spakowane i ustawione przy samych drzwiach."],
	"maid_suitcase_take": ["Na wierzchu leży pusta torba na ramię. Pasek jest mocny."],
	"maid_suitcase_empty": ["Dwie walizki. Dziecięce swetry, trzy rozmiary za małe na kogokolwiek z tego domu."],
	"maid_clock": ["Zegar stanął dwie minuty przed dziesiątą.", "W środku na wahadle ktoś powiesił ścierkę. Żeby nie bił."],
	"maid_kitchen": ["Umyte talerze i jeden garnek. Mieszkała sama."],
	"maid_shelf": ["Talerze stoją równo, od największego. W całym domu to jedyne, co wygląda na szczęśliwe."],
	"maid_apron": ["Fartuch na kołku. Biały, wyprasowany. Na rękawach zostały odciski małych palców."],
	"maid_apron_take": ["W kieszeni coś brzęczy. Klucz na haftowanej tasiemce."],
	"maid_apron_empty": ["Fartuch gospodyni. Kieszeń jest już pusta."],
	"maid_cabinet": ["Szafka z ręcznikami. Wszystkie w kratkę, złożone na trzy."],
	"maid_cabinet_take": ["Pod nimi leży świeży bandaż."],
	"maid_cabinet_empty": ["Szafka z ręcznikami. Wszystkie w kratkę, złożone na trzy."],
	"maid_basin": ["Umywalka. Z kranu kapie rdzawa woda."],
	"maid_tub": ["Wanna. Na dnie stoi woda w kolorze herbaty, a na brzegu leży gumowa kaczka.", "Dzieci tu nie było. Może tylko bywały."],
	"doc_garden": ["Drzwi do ogrodu. Klamka jest lepka."],
	"doc_desk": ["Zeszyt przyjęć. Ostatnia strona zapisana do połowy.", "Przy jedenastu nazwiskach z rzędu stoi to samo: „przysypany, oddycha”."],
	"doc_papers": ["Stare gazety dla pacjentów. Na jednej ktoś dopisał: „nie czekać, wracać do domu”."],
	"patient": ["Biurko doktora. Lampa się pali, a pióro leży obok otwartej karty.", "Atrament rozlał się po ostatnim słowie."],
	"patient_empty": ["Kartoteka całego miasteczka. Przy większości nazwisk ta sama diagnoza: „sól”."],
	"doc_case": ["Szafa z lekami. Połowę półek ktoś opróżnił jednym ruchem ręki."],
	"doc_case_take": ["Za przewróconymi fiolkami została granatowa butelka."],
	"doc_case_empty": ["Szafa z lekami. Reszta fiolek jest pusta."],
	"doc_couch": ["Prześcieradło przesiąkło na wylot. Tyle krwi nie traci się na leżance.", "Ślad ciągnie się po podłodze, aż do drzwi na ogród."],
	"doc_chart": ["Tablica do badania wzroku. Dolny rząd ktoś zakreślił ołówkiem."],
	"doc_basin": ["Umywalka doktora. Mydło jest pęknięte na pół."],
	"doc_drawer": ["Komoda z bandażami. Bandaży już nie ma."],
	"doc_drawer_take": ["W szufladzie, pod receptami, leży wieczne pióro. Pisze."],
	"doc_drawer_empty": ["Komoda z bandażami. Zostały same recepty."],
	"doc_balcony": ["Przez szybę widać ogród i basen.", "Krew idzie od drzwi prosto na brzeg. I nigdzie stamtąd nie wraca."],
	"doc_night": ["Stolik przy łóżku. Lampa się pali, a książka leży grzbietem do góry."],
	"doc_night_take": ["Obok lampy stoi fiolka antidotum."],
	"doc_night_empty": ["Stolik przy łóżku. Książka jest o hodowli róż."],
	"doc_bed": ["Łóżko doktora. Zdążył się tylko położyć."],
	"doc_wardrobe": ["Trzy takie same białe fartuchy. Czwarty wieszak jest pusty."],
	"doc_mirror": ["Lustro. Nie odbija niczego poza świecą."],
	"shed_plan": ["Rysunek basenu, zrobiony ręką kogoś, kto o niego dbał.", "Na brzegu jest zawór, a na dnie krata. Pod kratą zostawiono puste miejsce i znak zapytania."],
	"shed_sacks": ["Worki z chlorem. Zawiązane, nietknięte od lata."],
	"crank": ["Na warsztacie leży korba. Mokra, chociaż wszystko dookoła jest suche.", "Jest na niej ślad całej dłoni."],
	"crank_take": ["Ktoś wyniósł ją tak daleko, żeby nikt jej nie znalazł."],
	"crank_empty": ["Na blacie został tylko mokry odcisk."],
	"cave_crate": ["Na głazie, nad wodą, ktoś odłożył pudełko. Jest suche."],
	"cave_crate_take": ["Sześć naboi do rewolweru."],
	"cave_crate_empty": ["Głaz. Woda sięga coraz wyżej, wystarczy spojrzeć na ślady."],
	"cave_bag": ["Torba lekarska. Zahaczyła o skałę i nie popłynęła dalej."],
	"cave_bag_take": ["Większość rzeczy zamokła. Jeden bandaż jest zawinięty w ceratę."],
	"cave_bag_empty": ["Torba lekarska. W środku jest zdjęcie dziewczynki, już prawie białe."],
	"doctor": ["Mężczyzna w białym fartuchu. Unosi się na plecach, z rękami wzdłuż ciała.", "Gardło ma przecięte od ucha do ucha. W kieszeni fartucha coś błyszczy."],
	"doctor_key": ["Doktor. Tym razem naprawdę."],
	"doctor_key_take": ["Klucz jest tam, gdzie obiecał go nosić.", "Teraz z powrotem do liny."],
	"church": ["Wrota kościoła. Zamknięte na klucz, a po drugiej stronie ktoś powoli przesuwa ławki.", "Taki klucz ma zwykle ksiądz. Musi mieszkać gdzieś niedaleko."],
	"barn11": ["Mała stodoła. Wrota są tylko przymknięte."],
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
	"radio_suitcases": ["W szumie słychać czyjś głos. Równy, jakby czytał z kartki.", "„…sąsiedzi nic nie słyszeli…”"],
	"radio_hand": ["Ten sam głos. Teraz trochę wyraźniejszy.", "„…drzwi były zamknięte od środka…”"],
	"radio_town_hall_key": ["Głos na chwilę milknie, jakby odwracał kartkę.", "„…wciąż nie chce otworzyć…”"],
	"shelf": ["Półka z puszkami. Etykiety dawno odpadły."],
	"shelf_take": ["Na brzegu stoi wąska fiolka z pająkiem na etykiecie. Antidotum."],
	"suitcases": ["Walizki. Na jednej są inicjały mojego brata."],
	"suitcases_take": ["Pod koszulami leży klucz z kartonikiem na sznurku."],
	"suitcases_empty": ["Walizka brata. Spakował się, ale nigdzie nie wyjechał."],
	"priest": ["Drzwi nie są zamknięte. W kuchni pali się światło."],
	"balcony": ["Nad drzwiami jest balkon. Drzwi na górze są uchylone, a przez poręcz przewieszono sutannę.", "Na poręczy wisi pół drabiny, reszta leży na bruku. Ktoś już tędy wchodził."],
	"rope": ["Na kołku nad polanami wisi zwój konopnej liny."],
	"rope_take": ["Mocna i prawie nowa. Utrzyma mnie."],
	"rope_empty": ["Pusty kołek nad polanami."],
	"hay_hook": ["W beli siana tkwi hak. Takim przerzuca się bele."],
	"hay_hook_take": ["Wyciągam go obiema rękami. Kolec jest ostry, a uchwyt wytarty od dłoni."],
	"hay_hook_empty": ["Równo ułożone bele. W jednej została dziura po haku."],
	"barn11_bandage": ["Na ławie stoi blaszana apteczka."],
	"barn11_bandage_take": ["Został w niej jeden bandaż."],
	"barn11_bandage_empty": ["Pusta apteczka."],
	"barn11_rope": ["Z belki zwisa ucięta lina. Za krótka, żeby się przydała.", "Ktoś ją odciął. Mam nadzieję, że na czas."],
	"barn11_ladder": ["Drabina prowadzi na bele. Na górze nie ma nic poza kurzem."],
	"barn11_wheel": ["Koło od wozu. Reszty wozu nigdzie nie widać."],
	"priest_table": ["Stół nakryty dla jednej osoby. Jedzenie zaschło na talerzu, nikt go nie tknął.", "Przy talerzu leży mszalik otwarty na modlitwie za zmarłych."],
	"priest_cupboard": ["W kredensie stoją słoiki. W ostatnim zamiast przetworów jest coś białego."],
	"priest_cupboard_take": ["Zwinięty bandaż. Ktoś trzymał go razem z cukrem."],
	"priest_cupboard_empty": ["Słoiki. Reszta jest pełna soli."],
	"priest_sink": ["Szafka pod zlewem jest uchylona. Za ścierką stoi pudełko."],
	"priest_sink_take": ["Naboje do rewolweru, zawinięte w kartkę z kazaniem."],
	"priest_sink_empty": ["Zlew jest suchy. W odpływie siedzi sól."],
	"priest_coat": ["Czysta sutanna i para wypastowanych butów.", "Gdziekolwiek jest, wyszedł boso. Albo wcale nie wyszedł."],
	"priest_notes": ["Na biurku leży otwarty zeszyt, a obok pióro."],
	"priest_notes_take": ["Atrament jeszcze nie zasechł w kałamarzu. Zabieram pióro."],
	"priest_notes_empty": ["Biurko księdza. Zapiski mam w teczce."],
	"priest_paint": ["Puszka czarnej farby i dwie deski po próbach. Na jednej ryba, na drugiej gwiazda.", "Ksiądz sam malował znaki na groby."],
	"priest_files": ["Księgi zgonów. Ostatnia kończy się w połowie strony, na trzydziestym września."],
	"priest_cross": ["Krzyż wisi do góry nogami. Na ścianie został jaśniejszy ślad po tym, jak wisiał wcześniej.", "Gwóźdź jest ten sam. Nikt go nie przewieszał."],
	"priest_stairs": ["Drzwi na schody. Nie ma zamka, a i tak nie puszczają. Ktoś zasunął rygiel od środka.", "Na deskach są zadrapania. Od tej strony.", "Nad wejściem widziałem balkon. Może tamtędy jakoś dostanę się na górę."],
	"balcony_door": ["Pod balkonem jest ulica. Za wysoko, żeby skakać."],
	"priest_body": ["Wisi głową w dół, owinięty nicią jak mucha. Pod brodą bieli się koloratka.", "Klucza przy sobie nie ma. W zapiskach była mowa o kasetce."],
	"priest_night": ["Na stoliku nocnym stoi wąska fiolka. Tuż przy łóżku, żeby była pod ręką."],
	"priest_night_take": ["Antidotum. Nie zdążył."],
	"priest_night_empty": ["Stolik nocny. Świeca wypaliła się do końca."],
	"priest_bed": ["Pościel jest rozkopana i cała w lepkich nitkach."],
	"casket": ["Kasetka na klucz. W trzech okienkach są bębny, a na każdym cztery znaki.", "Obok leży kartka: „W kolejności, w jakiej odeszli”."],
	"casket_take": ["W środku, na czerwonym suknie, leży klucz z uchwytem w kształcie krzyża."],
	"casket_empty": ["Pusta kasetka. Kłos, ryba, kielich."],
	"priest_down": [],
	"guest_door": ["Druga sypialnia. Zamknięta na klucz.", "W dziurce wisi pajęczyna, więc od dawna nikt tu nie wchodził."],
	"guest_drawer": ["Komoda. Na blacie, przy świecy, stoi ciemna butelka."],
	"guest_drawer_take": ["Lekarstwo. Prawie pełne."],
	"guest_drawer_empty": ["Komoda. Świeca wciąż się pali."],
	"guest_trunk": ["Kufer podróżny z naklejkami z miast, w których ksiądz pewnie nigdy nie był."],
	"guest_trunk_take": ["Pod kocem leży sześć nabojów do dwururki. Na wszelki wypadek, jak widać."],
	"guest_trunk_empty": ["Same koce. Pachną naftaliną."],
	"guest_chair": ["Fotel pod prześcieradłem. Przez chwilę myślałem, że ktoś w nim siedzi."],
	"house16": ["Dom za mostkiem. Zamknięty na klucz.", "Nad drzwiami wisi tabliczka: „16. Gawron, sztygar”."],
	"villa": ["Wielka willa. Deski leżą na progu, ale drzwi są zamknięte na klucz.", "Za nimi ktoś płacze. Cicho, żeby nikt nie usłyszał."],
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
	"pipe": ["O ścianę pod zadaszeniem stoi oparta metalowa rura."],
	"pipe_take": ["Ciężka, ze złączką na końcu. Tym można kogoś zatrzymać."],
	"pipe_empty": ["Na tynku została rdzawa kreska. Tu stała rura."],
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
	"grave": ["Krzyż bez nazwiska, a pod nim świeży grób. Ziemia zapada się od środka."],
	"grave_1": ["„Maria Kos, 1902–1961”.", "Pod spodem ktoś dorysował węglem ptaka."],
	"grave_2": ["Rodzina Zięba. Pięć imion, a przy ostatnim nie ma daty."],
	"grave_kielich": ["Świeży grób. Zamiast krzyża kilka starych desek pod blachą, a na nich wypalony kielich.", "Z boku nożem: „Feliks Morawski, kościelny, 11 października 1987”."],
	"grave_4": ["„Tu śpi Antoni Wilga, górnik. Sól go wzięła, sól go trzyma”."],
	"grave_5": ["„Helenka, żyła 4 lata”.", "Przed płytą stoi miseczka z solą. Świeża."],
	"grave_6": ["Stary grób. Litery starł wiatr od morza."],
	"grave_klos": ["Świeży grób. Na deskach ktoś wypalił kłos.", "Z boku nożem: „Józef Walczak, młynarz, 6 października 1987”."],
	"grave_8": ["Płyta pękła na pół. Od spodu."],
	"grave_9": ["„Stanisław Kania, górnik, 1921–1970”.", "Obok zostawiono miejsce dla syna."],
	"grave_10": ["„Anna i Piotr Czapla. Razem do końca”.", "Druga data jest wykuta innym dłutem."],
	"grave_ryba": ["Świeży grób. Na deskach ktoś wypalił rybę.", "Z boku nożem: „Wincenty Zawada, rybak, 9 października 1987”."],
	"grave_12": ["„Ksiądz Walenty, proboszcz, 1874–1943”.", "Trawa rośnie wszędzie, tylko nie tu."],
	"grave_13": ["„Dobremu ojcu. Dzieci”.", "Słowo „dobremu” ktoś próbował zeskrobać."],
	"grave_14": ["Mech, a pod nim rok 1888. Najstarszy grób na tym cmentarzu."],
	"grave_15": ["„Teresa Jastrząb, 1930–1979”.", "W wazonie zamiast kwiatów stoją gwoździe."],
	"grave_gwiazda": ["Stary kamień z wykutą gwiazdą. Nazwisko jest zatarte, został tylko rok: 1962.", "Trawa zdążyła tu zarosnąć na dobre."],
	"grave_dudek": ["Krzyż zbity z dwóch desek. „Dudek. Komora 307, 4 października”.", "Ziemia jest świeża, ale to tylko kopiec. Nie mieli czego pochować."],
	"grave_kruk": ["Krzyż zbity z dwóch desek. „Kruk. Komora 307, 4 października”.", "Na kopcu leży kask. Nic więcej z niego nie zostało."],
	"grave_sowa": ["„Sowa. Komora 307, 4 października”.", "Niżej ktoś dopisał drobnym pismem: „Nie pukaj więcej. Helena”."],
	"grave_take": ["Na płycie leżą naboje. Pewnie nie wystarczyły."],
	"crowbar": ["Tablica z narzędziami."],
	"crowbar_take": ["Łom. Ciężki, ale może się przydać."],
	"crowbar_empty": ["Młotek i zardzewiałe obręcze. Nic więcej mi się nie przyda."],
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
	"letter_wait": ["Biurko brata. Lampa wciąż ciepła."],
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
	"shop_meat_take": ["Między połciami, na haku z drutu, wisi klucz.\nW kółko wplątało się kilka źdźbeł słomy."],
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
	"mayor_fire": ["Kominek grzeje. Nad nim są dwa puste haki po strzelbie.", "Obok kartka: „Pożyczyłem panu z willi. Mówi, że idzie na grubego zwierza.”"],
	"hall_table": ["Stół rady miejskiej. Sześć krzeseł, a jedno leży na podłodze.", "Protokół urywa się w pół zdania: „Rada jednogłośnie postanawia, że nic się nie”."],
	"hall_table_take": ["Między papierami leży czysty bandaż."],
	"hall_table_empty": ["Stół rady miejskiej. Protokół urywa się w pół zdania."],
	"hall_banner": ["„Sól nas karmi, sól nas chroni”.", "Tym razem nikt niczego nie zadrapał. Tu nikt nie śmiał."],
	"hall_portraits": ["Dawni burmistrzowie. Wszyscy patrzą w tę samą stronę.", "Na tablicę ze znaczkami."],
	"tag_board": ["Tablica górników. Każdy wieszał znaczek przed zjazdem do 307.", "Czternaście haków i czternaście znaczków. Nikt ich nie zdjął."],
	"register": ["Otwarta księga zjazdów. Ostatnia zapisana strona."],
	"register_empty": ["Dalej w księdze są same puste strony."],
	"payroll": ["Lista wypłat. Atrament miejscami rozmazany, jakby ktoś pocił się nad nią."],
	"payroll_empty": ["Koperty po wypłatach. Wszystkie puste."],
	"widow": ["Na biurku burmistrza leży list. Nieotwarty."],
	"widow_empty": ["Biurko burmistrza. Kalendarz zatrzymał się na czwartym października."],
	"archive_shelves": ["Akta zmarłych. Zajmują więcej miejsca niż akta żywych."],
	"archive_shelves_take": ["Za teczkami leży pudełko nabojów. Archiwista był przezorny."],
	"archive_shelves_empty": ["Akta zmarłych. Ostatnia teczka nie ma nazwiska, tylko numer: 307."],
	"archive_slate": ["„Komora 307. Zeszło 14. Wyszło”.", "Dalej nikt nic nie wpisał."],
	"mayor_key": ["Tabliczka z kluczami. Większość haków jest pusta."],
	"mayor_key_take": ["Został mały mosiężny kluczyk z napisem „krata”."],
	"mayor_key_empty": ["Tabliczka z kluczami. Puste haki."],
	"key_rack": ["Tabliczka z kluczami. Większość haków jest pusta.", "Pod jednym jest napis „kościół”, a niżej ołówkiem: „oddany księdzu, 5 października”."],
	"office_safe": ["Sejf otwarty na oścież. W środku leży tylko sól.", "I odcisk po czymś okrągłym."],
	"office_cabinet": ["Szafka burmistrza. Karafka i pieczęcie."],
	"office_cabinet_take": ["Obok leży pióro. Nim podpisywał wszystkie ogłoszenia."],
	"office_cabinet_empty": ["Szafka burmistrza. W karafce jest słona woda."],
	"wheel_note": ["Do ściany ktoś przybił kartkę."],
	"wheel_note_empty": ["Został gwóźdź. Wbity ze złością, jednym uderzeniem."],
	"medal_ratusz": ["Medalion burmistrza. Pośrodku jest krzyż, głową w dół."],
	"medal_ratusz_take": ["Jest ciepły, chociaż metal na wieży powinien być lodowaty."],
	"foreman_key": ["Na biurku pod tarczą leży klucz z papierową zawieszką."],
	"foreman_key_take": ["Na zawieszce jest numer 16. To dom za mostkiem."],
	"foreman_key_empty": ["Biurko zegarmistrza. Notatki o kołach, osiach i godzinie 3:07."],
	"tower_ammo": ["Pudełko naboi, a obok trzy ustawione w rządku."],
	"tower_ammo_take": ["Ktoś liczył je po kolei, jak znaczki na tablicy."],
	"tower_ammo_empty": ["W kurzu na blacie został ślad po pudełku."],
	"tower_dial": ["Tarcza od środka. Wskazówki chodzą tu w drugą stronę.", "Przez szybę widać plac. Na placu ktoś stoi i patrzy w górę."],
	"tower_bench": ["Warsztat zegarmistrza. Małe koła, sprężyny, oliwa."],
	"tower_bench_take": ["W szufladzie zamiast narzędzi leżą dwa naboje do dwururki."],
	"tower_bench_empty": ["Warsztat zegarmistrza. Żadne z tych kół nie jest dość duże."],
	"foreman_table": ["Talerz z solą zamiast kolacji i jedna szklanka.", "Naprzeciwko stoi drugie krzesło. Odsunięte, jakby ktoś właśnie wstał."],
	"foreman_stove": ["Piecyk jeszcze grzeje. Drewna starczyłoby do rana."],
	"foreman_cabinet": ["Kredens. Puszki i słoje, wszystkie z solą."],
	"foreman_cabinet_take": ["Za słojami leży bandaż."],
	"foreman_cabinet_empty": ["Kredens. Puszki i słoje, wszystkie z solą."],
	"foreman_coat": ["Kurtka i kask sztygara. Nie wziął ich ze sobą."],
	"foreman_coat_take": ["W kieszeni kurtki są naboje do rewolweru."],
	"foreman_coat_empty": ["Kurtka i kask sztygara. Nie wziął ich ze sobą."],
	"foreman_diary": ["Na biurku leży zeszyt. Pismo jest równe, dopiero dalej zaczyna drżeć."],
	"foreman_diary_empty": ["Biurko sztygara. Dwa zdjęcia nad nim przedstawiają tę samą dziewczynkę."],
	"foreman_store": ["Worki z solą, podpisane jego ręką. Każdy zważony dwa razy.", "Reszta miasta brała, ile się dało. On liczył."],
	"foreman_shoes": ["Małe buciki, ustawione równo pod ścianą.", "Podeszwy są czyste. Nikt w nich stąd nie wyszedł."],
	"girl_drawing": ["Rysunek kredkami. Zielony smok z wieloma głowami, wszystkie się uśmiechają.", "Obok starszy pan z dziewczynką. Trzymają się za ręce."],
	"girl_bed": ["Małe łóżko z misiem, zasłane równo, jak na jutro."],
	"girl_blocks": ["Klocki. Ktoś ustawiał z nich wieżę i przerwał w połowie."],
	"cutters": ["Nad warsztatem wiszą nożyce do łańcuchów."],
	"cutters_take": ["Ciężkie, z czerwonymi rączkami. Przetną wszystko oprócz kłódki."],
	"cutters_empty": ["Na desce został jaśniejszy ślad po nożycach."],
	"axle": ["Pudło na części. Leży w nim stalowa oś owinięta w szmatę."],
	"axle_take": ["Naoliwiona. Do domu takiej się nie bierze, chyba że z zegara."],
	"axle_empty": ["Pudło na części. Zostały same śruby."],
	"foreman_bed": ["Łóżko zasłane po wojskowemu. Nad nim dziewięć kresek.", "Tylu wyjechało. Ostatnia jest przekreślona."],
	"hydra": ["Na skrzyni leży gruby notes. Otwarty na bajce."],
	"hydra_empty": ["Skrzynia, lampa i ołówek zatemperowany nożem."],
	"mine14_fall": ["Chodnik zawalił się i zasypała go sól.", "Między kamieniami tkwi rękaw. Pusty."],
	"mine14_crates": ["Skrzynie z materiałem dla górników."],
	"mine14_crates_take": ["W jednej zamiast lontów są naboje do rewolweru."],
	"mine14_crates_empty": ["Skrzynie z materiałem dla górników. Lonty zawilgły."],
	"mine14_sacks": ["Worki z solą. Na nich ktoś urządził sobie posłanie."],
	"mine14_sacks_take": ["Pod zwiniętym kocem leży butelka lekarstwa."],
	"mine14_sacks_empty": ["Worki z solą i zwinięty koc."],
	"mine14_hooks": ["Trzy kawałki mięsa na hakach.", "Jeden się poruszył. Nie było przeciągu."],
	"mine14_hooks_furnaces": ["Puste haki. Bujają się jeszcze."],
	"gear": ["Za kratą jest szyb, a w nim winda na łańcuchu. W soli tkwi mosiężne koło."],
	"gear_shut": ["Krata nie ma zamka ani klamki. Łańcuch od niej idzie do pieców."],
	"gear_take": ["Koło z zegara na wieży. Ani śladu rdzy."],
	"gear_empty": ["Pusty szyb. Dna nie widać. Z góry sypie się sól, powoli, jak w klepsydrze."],
	"mayor_diary": ["Na biurku leży dziennik. Trzy koła na ścianie narysowano tym samym czerwonym atramentem."],
	"mayor_diary_empty": ["Trzy koła na ścianie. To samo wyryto na klapie pod wieżą."],
	"mayor_dresser": ["Komoda. Stoi tak, jakby ktoś chciał zastawić nią drzwi i nie zdążył."],
	"mayor_dresser_take": ["W górnej szufladzie, między koszulami, leży bandaż."],
	"mayor_dresser_empty": ["Komoda. W szufladach same czarne garnitury."],
	"mayor_wardrobe": ["Szafa burmistrza. Każdy surdut ma kieszenie pełne soli."],
	"mayor_wardrobe_take": ["Na dnie stoi butelka lekarstwa."],
	"mayor_wardrobe_empty": ["Szafa burmistrza. Każdy surdut ma kieszenie pełne soli."],
	"mayor_bed": ["Dookoła łóżka ktoś usypał półkole z soli.", "Jest przerwane. Od środka."],
	"mayor_bed_take": ["Pod poduszką leży sześć nabojów do dwururki. Spał na nich."],
	"mayor_bed_empty": ["Półkole z soli jest przerwane. Od środka."],
	"mayor_letter": ["Biurko burmistrza. Papiery leżą równo, jakby ktoś chciał, żeby je znaleziono."],
	"mayor_letter_take": ["Przy kałamarzu zostało pióro. Burmistrzowi już się nie przyda."],
	"mayor_letter_empty": ["Biurko burmistrza. Atrament dawno zasechł."],
	"mayor_ammo": ["Barek burmistrza."],
	"mayor_ammo_take": ["Za butelkami stoi pudełko nabojów."],
	"mayor_ammo_empty": ["Barek. Butelki są pełne wody. Słonej."],
	"mayor_portrait": ["Portret burmistrza. Ktoś wydrapał mu oczy, od środka ramy."],
	"mayor_gate": ["Na piętro prowadzi krata z mosiężnym zamkiem. Bez klucza nic z tego."],
	"backpack": ["Przy schodach stoi spakowany plecak. Ktoś chciał stąd uciec.", "W środku jest tylko koc i mokra sól."],
	"backpack_take": ["Szelki są całe. Weźmie więcej niż moje kieszenie."],
	"backpack_empty": ["Na deskach został prostokąt bez kurzu."],
	"mayor_books": ["Prawo górnicze, kroniki miasta i trzy półki książek o snach."],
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
	"altar": ["Ołtarz jest mokry. To nie wino.", "Na obrusie leży mały klucz na sznurku."],
	"altar_take": ["Na sznurku wisi drewniany krzyżyk. Klucz jest za mały do wrót, raczej od zwykłego pokoju."],
	"altar_empty": ["Ołtarz jest mokry. To nie wino."],
	"flesh_cross": ["Taki sam krzyż jak ten na wyspie. Ciepły.", "Kiedy podchodzę, wszystkie świece pochylają się w jego stronę."],
	"crypt_rubble": ["Korytarz się zawalił. Tędy szło się do kopalni.", "Spod kamieni wysypała się sól. Ktoś próbował się przekopać. Od tamtej strony."],
	"crypt_brine": ["Beczki z mętną solanką. Z trzech ktoś zdjął wieka.", "Dłonie. Ktoś zakonserwował je starannie, jak zapasy na zimę."],
	"crypt_table": ["Piła, nóż i słoje. Wszystko ułożone równo, jak w porządnym domu."],
	"crypt_table_take": ["Pod szmatą leżą dwa naboje do dwururki."],
	"crypt_table_empty": ["Piła, nóż i słoje. Etykiety są puste."],
	"crypt_signs": ["Ktoś wykuł w skale znak i zalał go krwią. Wzdłuż rowków usypał sól.", "Nie znam go. A jednak ręka sama chce go dokończyć."],
	"medal": ["Na kamieniu, w misce z solą, stoi medalion z brązu.", "Pośrodku jest krzyż. Głową w dół, jak ten na ścianie."],
	"medal_take": ["Świece pochylają się w jego stronę."],
	"board": ["W pęknięciu tkwi kamienna tablica.", "„Trzy medaliony by zejść na dno”.", "Nad napisem są trzy okrągłe miejsca. Wszystkie puste."],
	"notebook": ["Na skrzyni leży notatnik. Poznaję pismo brata."],
	"notebook_take": ["Ratusz, kościół i willa. A klucz do ratusza ma burmistrz.", "Zacznę od jego domu."],
	"notebook_empty": ["Skrzynia. Na wieku został ślad po świecy brata."],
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
	"shed": ["Szopa przy stodole. Zamknięta na skobel."],
	"garden4": ["Drzwi z ogrodu do dużego domu. Zamknięte."],
	"house5": ["Jeden z dwóch domów przy ratuszu. Drzwi nie są zabite deskami.", "W środku pali się światło."],
	"house8": ["Jeden z dwóch domów przy ratuszu. Zamknięty. Przez szybę widać salon i pusty bar.", "Pukam. Nikt nie otwiera."],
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
const THE_END := "Dwa medaliony z trzech. Ciąg dalszy nastąpi."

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
	for event: String in ["furnaces", "town_hall_key", "hand", "suitcases", "dog"]:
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
		if s["id"] == "letter" and not Game.flags.get("met_zombie", false):  # koperta pojawia się dopiero po pierwszym spotkaniu i nie jest do niczego potrzebna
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


## Miejsca zakreślone na mapie: numer i czy sprawa jest jeszcze otwarta.
static func circles() -> Dictionary:
	var out := {}
	for c: Array in CIRCLES:
		if c[0] in UNKNOWN and not Game.flags.get("place_%d" % c[0], false):
			continue
		if c[1] == "" or Game.flags.get(c[1], false):
			var open: bool = not Game.flags.get(c[2], false)
			if open or not Game.flags.get("moot_%d" % c[0], false):  # o tym, co już dawno załatwił, Marek nie musi sobie przypominać
				out[c[0]] = out.get(c[0], false) or open
	return out


## Czy miejsce jest już podpisane na mapie.
static func signed(number: int) -> bool:
	return number in LANDMARKS or Game.flags.get("place_%d" % number, false)


## Podpis miejsca na mapie, zależny od tego, co Marek już wie.
static func sign_of(number: int) -> String:
	var s: Array = SIGNS[number]
	return s[2] if s.size() > 1 and Game.flags.get(s[1], false) else s[0]


static func place_state(number: int) -> String:
	if Game.day():
		return DAY_STATES.get(number, PLACES[number]["state"])
	for s: Dictionary in SPOTS:
		if s.get("place", 0) == number and s.has("needs") and Game.flags.get("open_" + s["id"], false):
			return "otwarty"
	return PLACES[number]["state"]
