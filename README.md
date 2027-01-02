# REKT

Survival horror w stylu Resident Evil 2 (1998) i Silent Hill (1999). Gracz przypływa do Salt Town, małego miasteczka żyjącego z kopalni soli, i odkrywa, że nikogo tu nie ma. Prawie nikogo.

Gra obejmuje całe Salt Town z zewnątrz, odtworzone z mapy oryginalnego REKT z Minecrafta: 17 lokacji, plac z fontanną, park, altanka, pola, mostek i wyspa, na którą pływa się łódką. Do kilku budynków można wejść, reszta otworzy się w następnych etapach.

Wersja 3.13.2: Niemy po pierwszym spotkaniu śledzi Marka z tyłu, także przez drzwi i po schodach (`Haunt._stalks`), a gubi go, gdy ten przesiedzi 20 sekund tam, dokąd on nie wchodzi. Drzwi do pokoju córki mają nowe ujęcie, opisy przedmiotów mieszczą się w polu (`Ui.fit`), a kamery z `near` nie pokazują błysków nad wyciętą częścią pokoju.

Wersja 3.13.1 poprawia willę po testach. Niemy otwiera drzwi, wychodzi zza nich i zamyka je za sobą: skrzydło obraca się w samym obrazku tła, w shaderze (`World.open_door`, `door_at` w `shaders/background.gdshader`), a miejsca i wymiary drzwi zapisuje `rooms.py` w `data/rooms.json`. Strzały z miasteczka nikogo w willi nie budzą. Plan domu wisi w ramie nad kominkiem, klapę na strych widać z daleka, a na strychu jest więcej pajęczyn i pająk.

Wersja 3.13 otwiera piwnicę willi (`tools/blender/villa_cellar.py`, `scripts/cellar.gd`): korytarz, winiarnię, kotłownię, pralnię, spiżarnię i izbę służby z tablicą dzwonków. Gdy Marek założy serce dzwonka, do izby schodzi Niemy, po każdej pomyłce podchodzi bliżej, a czwarta pomyłka zabija. Rozwiązanie otwiera schowek z trzecim medalionem i kończy nieśmiertelność Niemego (`scripts/haunt.gd`, `mortal`). Po zawaleniu barykady Niemy chodzi też wielkimi schodami i przez szczelinę w mięsie. Dochodzi anomalia `dzwonek`. Demo kończy się na trzecim medalionie.

Wersja 3.12 otwiera pierwsze piętro za ścianą mięsa (`tools/blender/villa_far.py`, `scripts/far.gd`): szczyt wielkich schodów, pokój córki, sypialnię rodziców i garderobę. W sypialni leży klucz do piwnicy, a gdy Marek z nim wychodzi, puszcza barykada i do holu schodzi się wielkimi schodami. Lustro w garderobie to na tle dziura w ścianie z odwróconym pokojem za nią, a odbicie Marka jest drugą postacią po drugiej stronie (`scripts/mirror.gd`). Dochodzą anomalie `pas` i `lustro`.

Wersja 3.11 otwiera strych willi (`tools/blender/villa_attic.py`, `scripts/attic.gd`): skład mebli, suszarnię i kąt córki. Stoi tam domek dla lalek, kopia całego domu, w którym trzeba posadzić sześć lalek (`tools/blender/girl.py lalki`) tak, jak na rysunku córki. Kluczyk ze strychu otwiera gablotę ojca ze strzelbą myśliwską. Dochodzą dwie anomalie, `przescieradla` i `kroki`.

Wersja 3.10 otwiera pierwsze piętro willi i gabinet ojca (`tools/blender/villa_upper.py`, `scripts/upper.gd`): korytarz ze ścianą z mięsa i klapą na strych, pokój dziadków, szwalnię, pokoje gościnne i pokój zabaw. Niemy umie wejść po schodach za Markiem, więc ucieczka na inne piętro nie zawsze pomaga. Dochodzi pięć anomalii z piętra.

Wersja 3.9.1 poprawia parter willi po pierwszych testach. Gdy Marek wychodzi z kadru albo chowa się za ścianą, gra przechodzi na kamerę, która go widzi (`data/blind.json` z `tools/check_cameras.py --zapisz`). Niemy sam chodzi między pokojami, kufer w pokoju służby to ta sama skrzynia co w domu przy kościele, a w pokoju z kominkiem leży plan willi z czterema piętrami (`data/plan.json`, `tools/ui/plan_willi.py`).

Wersja 3.9 otwiera parter willi, zbudowany w skali 1:1 z bryłą z zewnątrz: osiem pokojów w dwóch skrzydłach, sala balowa z powozownią, galeria z oranżerią i kuchnia (`tools/blender/villa.py`, `villa_rooms.py`). Po domu krąży Niemy (`scripts/haunt.gd`): chodzi z zasłoniętą twarzą, budzi go strzał albo bieg w pobliżu, nie da się go zabić, a powalony zawsze wstaje. Drzwiami, pierwszym spotkaniem i anomaliami zajmuje się `scripts/villa.gd`. Nowa gra losuje dziesięć anomalii z dwudziestu i rozkłada je w czasie, więc nikt nie zobaczy wszystkich za jednym razem.

Od wersji 3.8 w jaskini pod basenem patrzy się z oczu Marka. Jaskinia jest tam prawdziwą bryłą (`tools/blender/cave_mesh.py`, `shaders/cave.gdshader`, `shaders/cave_water.gdshader`), a całym widokiem zajmuje się `scripts/eyes.gd`. Stare kamery i obrazki zostały: wraca do nich polecenie `oczy` w konsoli albo `Game.eyes = false`. Dno basenu po spuszczeniu wody jest suche: shader tła faluje w miasteczku wszystko poniżej `water_level`, więc basen ma w nim wyjątek (`BASIN`), a w domach fal nie ma wcale. Dokładniejszą teksturę siekiery robi `tools/blender/axe_skin.py`.

Wersja 3.7 zaczyna trzeci etap: drogę do willi. Willa jest zamknięta na klucz, a prowadzą do niego dom gospodyni (8), dom doktora (4) z ogrodem, szopa przy większej stodole (13) i jaskinia pod basenem. Wodę spuszcza się korbą, kratę podważa łomem, a na dół schodzi po linie z hakiem. Na dole czeka doktor, szybszy i wytrzymalszy od zwykłego zombie (`scripts/road.gd`, `scripts/doctor.gd`, wnętrza w `tools/blender/road.py`).

Wersja 3.6.1 poprawia kamery: w domu księdza widać zamknięte drzwi drugiej sypialni, a w niej lekarstwo na komodzie, w podziemiach kościoła widać przejście do pokoju z beczkami. Po medalionie Marek nie mówi już, gdzie jest następny.

Wersja 3.6 przebudowuje podziemia kościoła (`tools/blender/crypt_room.py`): korytarz i pokój z beczkami są z bardzo starych, popękanych kamiennych cegieł, a medalion leży w komorze w skale, z naciekami i kryształami soli. Na jej podłodze jest wykuty wielki znak kultu, oko w krysztale soli.

Wersja 3.5.5 to poprawki po testach etapów: każdy budynek ma w przejściu własne drzwi (`tools/blender/door.py`), pająk u księdza schodzi przez dziurę w suficie, a nie przez deski, pod balkonem wisi ułamana drabina i błyszczy miejsce na linę z hakiem, a trzy groby ze znakami mają stare, krzywe deski. Poprawiona jest też krew na podłogach.

Wersja 3.5.4 dodaje podpowiedź pod balkonem dla gracza, który ma już linę: potrzebne jest coś, co zahaczy się o barierkę.

Wersja 3.5.3 wiesza klucz do stodoły w sklepie na oczach gracza, między połciami mięsa. Błyszczy dopiero po przeczytaniu zeszytu sklepowego i oświetleniu mięsa latarką.

Wersja 3.5.2 usuwa podpowiedzi o linie i haku z zapisków księdza, z mapy i spod balkonu. Zostaje jedna: przy zaryglowanych schodach Marek przypomina sobie, że nad wejściem jest balkon.

Wersja 3.5.1 przenosi linę z chaty do większej stodoły, obok siekiery. Po ścianie tej stodoły chodzi pająk i ma tam własną scenkę: najpierw słychać stukot odnóży, potem schodzi i atakuje.

Wersja 3.5 dodaje drogę do drugiego medalionu, tego z kościoła. Kościół jest zamknięty, a klucz ma ksiądz. Parter jego domu stoi otworem, ale schody zaryglowano od środka, więc na piętro wchodzi się przez balkon, po linie z hakiem, którą gracz składa sam. W sypialni czeka ksiądz i pierwszy pająk: spuszcza się na nici za plecami Marka. Klucz leży w kasetce z trzema pokrętłami, a kolejność znaków podpowiadają świeże groby na cmentarzu. Dochodzą cztery wnętrza: mała stodoła, parter i piętro domu księdza i druga sypialnia, do której klucz leży na ołtarzu. Każdy krok można zacząć z konsoli.

Wersja 3.4.6 dodaje scenę z pierwszym ścierwem. Gdy zegar na wieży ruszy, coś wybija okno i wpada do środka, a na ulice ścierwa wychodzą dopiero po medalionie z ratusza. Kościół i ratusz są podpisane na mapie od początku, a sklep zakreśla się tylko wtedy, gdy Marek wie już, gdzie on stoi. Bandaże leżą po jednym, dzwon wygląda od nowa, a kamera w domu 16 pokazuje przejście do warsztatu.

Wersja 3.4.5 prostuje początek śledztwa. O walizce w domu przy kościele i o klapie pod wieżą rybacką Marek czyta w notatkach brata, zanim znajdzie dziurę w kominku, więc po przebudzeniu nie musi wracać do jego pokoju. Notatnik pod wieżą mówi, gdzie są trzy medaliony i dom burmistrza, a o sklepie Marek dowiaduje się dopiero z papierów burmistrza.

Wersja 3.4.4 zmienia mapę. Marek na początku wie tylko, że brat zatrzymał się w domu przy ratuszu, więc zakreśla dwa domy i stawia przy nich znaki zapytania. Zakreślenia są grube i niedomknięte, jak w starych horrorach. Gdy Marek podejdzie do budynku, dopisuje na mapie, co to jest, a niektóre podpisy zmienia, gdy dowie się więcej.

Wersja 3.4.3 zbiera trzecią turę uwag. List brata zdradza tylko walizkę i wieżę rybacką, a o medalionach i wskazówce zegara mówią dopiero papiery burmistrza. Mapa nie ma numerów i nie podpowiada, dokąd iść: Marek zakreśla na niej na czerwono miejsca, o których się dowiedział. W oknach widać to, co naprawdę jest za nimi. Dom sztygara ma parter i piętro, a piętro burmistrza i schody na nie zbudowano od nowa. Po scenie z dzwonem zombie wyłamują drzwi ratusza i od tej chwili przechodzi się przez próg bez ładowania, a goniący idą za graczem. Każdą scenkę pomija Esc.

Wersja 3.4.2 zbiera drugą turę uwag. Mechanizm zegara na wieży zbudowano od nowa: koła mają zęby, zazębiają się i po naprawie naprawdę się obracają. Medalion burmistrza od początku widać na piaście największego koła, a po naprawie zegar bije, zombie na placu ruszają w stronę wieży i medalion spada na podłogę, skąd gracz podnosi go sam. Klucz do domu numer 16 leży na biurku pod tarczą, razem z sześcioma nabojami. W kopalni kamera pokazuje najpierw, co czeka z przodu, a odnoga z podpowiedzią ma światło i szyld. Krata przy szybie podnosi się na oczach gracza, a gdy zabierze on koło, łańcuch pęka i winda spada. Ogień w piecach się rusza, przecięte łańcuchy leżą obok drzwi, a groby z komory 307 to świeże kopce ze zniczami.

Wersja 3.4.1 zbiera uwagi z pierwszych testów drogi do ratusza. Żywopłot nie zasłania już drzwi ratusza. Metalowa rura stoi pod zadaszeniem, w którym Marek spotyka pierwszego zombie, a przy sklepie znów ktoś chodzi. Wieprz i rzeźnik bici rurą, siekierą albo nożem wstają wolniej, ale nie da się ich już przytrzymać na ziemi: z powrotem kładzie ich dopiero kula. Po ustawieniu godziny drzwiczki zegara się otwierają i wysuwa się szufladka z kluczem. Ramka na tablicy znaczków i na piecach idzie za strzałkami. Zasada, że znaczki zmarłych się zdejmuje, jest w księdze zjazdów, a nie na tablicy. Groby przy kościele da się przeczytać, a trzy krzyże podpowiadają nazwiska z komory 307.

Wersja 3.4 zaczyna właściwą grę: szukanie trzech medalionów. Pierwszy ukrył burmistrz w zegarze na wieży ratusza. Droga do niego prowadzi przez zegar w jego salonie, ratusz z tablicą górniczych znaczków, dom sztygara za mostkiem i jego prywatną kopalnię, w której dwanaście pieców pilnuje brakującego koła. Dochodzi pięć nowych wnętrz, dwie zagadki, sześć dokumentów i łączenie przedmiotów, bez którego zegar nie ruszy. Nowe gatunki potworów wychodzą teraz na ulice z każdym zdobytym medalionem. Demo kończy się przy drugim, a klucz do kościoła wisi na razie w gabinecie burmistrza. Zapisy ze starszych wersji nie działają.

Wersja 3.3 dodaje trzeci etap i domyka wstęp. Marek wychodzi z domu przy placu we wczesną, mglistą noc. Ktoś zatacza się przed domem naprzeciwko, Marek woła za nim i znajduje go pod zadaszeniem, klęczącego nad martwym psem. Po tej scence jest pierwsza walka, a potem całe miasteczko stoi otworem: deski na drzwiach są zerwane, a w różnych częściach miasta krąży piętnaście zombie. Nabojów nigdy nie wystarczy na wszystkich, więc trzeba wybierać, z kim walczyć, a kogo minąć. Pozostałe potwory pojawiają się dopiero po przeczytaniu listu brata.

Wersja 3.3.2 rozstawia zombie na ulicach według mapy autora. Po pierwszej walce chodzi ich siedem: między polami, przed domem księdza, w parku, na drodze do willi, w altance, na cmentarzu i przed większym domem. Razem z nimi ubyło nabojów, więc nadal nie wystarczy ich na wszystkich. Zombie bez nogi czołga się teraz dookoła ławek, lady i fontanny, a nie prosto w nie.

Wersja 3.3.1 poprawia trzy animacje: Marek wczołguje się do dziury na rękach i kolanach, w jaskini zasłania twarz każdą dłonią po swojej stronie, a zombie przy psie gryzie i szarpie z twarzą w ranie.

Wersja 3.2 dodaje drugi etap. Gdy Marek schodzi z piętra, w kominku nie ma już ognia, tylko dziura, a mięso, które z niej wyszło, zarasta kawałek pokoju. Gracz sam decyduje, czy skoczyć. Dalej jest jaskinia z żywego mięsa: ściany oddychają, a światło pod skórą bije razem z sercem. Na końcu leży pusta butelka, ze ściany wychodzą dwa wieprze i zaczyna się ucieczka, którą steruje gracz. Etap kończy się przebudzeniem przy zimnym kominku, już po zmroku.

Wersja 3.1 poprawia pierwszy etap po uwagach z gry. W mieście i w domach jest ciemniej, molo ułożono z osobnych, starych desek, a pomost obok chaty stoi na palach. Kominek w domu przy placu jest mniejszy, a w tylnej ścianie paleniska zostało miejsce na dziurę z drugiego etapu. Marek nie mówi już przewoźnikowi o zapłacie, bo ten wiezie go za darmo.

Wersja 3.0 to pierwszy etap pełnej gry, od przeprawy łodzią do wygasłego kominka. Marek przypływa późnym popołudniem, bez broni, do miasteczka, w którym nikogo nie ma. Większość drzwi i okien zabito deskami od zewnątrz, reszta jest zamknięta, a na ulicach nie ma ani wrogów, ani niczego do zebrania. Otwarte są tylko chata rybacka i dom przy placu. W chacie leżą łom, nóż do ryb i whisky, a martwy rybak obok trzyma rewolwer. Dom przy placu ma nowy parter z kominkiem i bałaganem po przerwanej kolacji, korytarz na piętrze, pokój gospodarza i notatki brata. Dalszy ciąg (dziura w kominku, noc i pierwszy zombie) dojdzie w następnych etapach. Do tego czasu nocna część z demo 2.9 czeka pod poleceniem `etap port` w konsoli.

Wersja 2.9 zbiera uwagi testerów. Słoje drewna nie ślizgają się już po trzonku siekiery, kolbach, drzwiach i łodzi w filmie, bo wzór trzyma się teraz przedmiotu, a nie miejsca w świecie. Siekiera co dwa albo trzy uderzenia odcina leżącemu rękę lub nogę, także wieprzowi, rzeźnikowi i Niememu. Gdy przeciwnik padnie, broń zostaje przy nim, dopóki nie zostanie dobity, choćby obok stali następni. Obrót w lewo albo w prawo puszcza go od razu. Naboje, apteczki, antidotum, whisky i koktajle można wyrzucić z ekwipunku, po potwierdzeniu, że przepadną. Krew częściej trafia na twarz i ręce bohatera, a zmywa ją umywalka obok piecyka w save roomie. Nic to nie daje poza wyglądem, a ubranie zostaje brudne. Niemy ma nowy model.

Wersja 2.8 dopracowuje początek i zamyka to demo. Po planszach z tłem historii leci film: przewoźnik wiezie Marka łodzią przez mgłę, obok przesuwa się wyspa z krzyżem, a potem zapalają się światła miasteczka. Film trwa 70 sekund, ma napisy i własną ścieżkę dźwiękową, a pomija go Esc (na padzie ○). W teczce od początku leżą ostatni list brata i wycinek z gazety o Salt Town, a obok drzwi chaty w porcie wisi ogłoszenie burmistrza. Bohater mówi też na starcie, gdzie ma papiery i mapę.

Wersja 2.7 dodaje latarkę i mrok. Latarka jest przypięta na prawej piersi bohatera i świeci tam, gdzie on stoi przodem. Jej snop oświetla prerenderowane tła, meble i ściany rzucają w nim cienie, a potwory rzucają cienie na ściany. Klawisz T (na padzie R3) ją gasi i zapala. We wszystkich wnętrzach zgasła większość lamp i świec. Przed willą wisi zakrwawiona kartka z ostrzeżeniem.

Wersja 2.6 powiększa parter wielkiej willi (numer 17). Od wejścia widać duże schody pod witrażem, zastawione barykadą, a za nimi, pod galerią, są zamknięte drzwi do piwnicy. Na prawo prowadzi korytarz do pokoju z kominkiem, na lewo jest biblioteka, a z obu wychodzi się do długiej jadalni. Cały parter jest jednym wnętrzem i chodzi się po nim bez ekranu drzwi, a po bokach są drzwi zamknięte. Niemy stoi w bibliotece i może iść za bohaterem przez cały budynek. W jadalni chodzi jeden zombie. Zwłoki w bibliotece i przy kominku nie wstają same, budzi je dopiero wołanie Niemego.

Niemy zasłania sobie oczy i usta cudzymi rękami. Stoi bez ruchu, dopóki bohater patrzy w jego stronę, a gdy się odwróci, skrada się za nim i czai się jakieś trzy metry za plecami, ale nie wychodzi z budynku. Kiedy bohater się do niego cofa, sam ustępuje. Chodzi boso, w jednej obdartej wełnianej sukience. Zwykły marsz go nie drażni. Bieg, strzał albo cios sprawiają, że odrywa ręce od twarzy, zwołuje potwory i atakuje, a za drzwiami uspokaja się i wraca na miejsce. Kształt i kolor są z Meshy, a szkielet, animacje i dźwięki własne (`tools/blender/mute.py`).

Wersja 2.4 układa demo według fabuły. Bohater ma imię, a w teczce od początku leży jego stara przepustka. Klapa obok wieży rybackiej jest otwarta: na dole jest brudne pomieszczenie, a w pękniętej ścianie tablica i trzy puste miejsca na medaliony. Pod ołtarzem kościoła jest teraz korytarz, z jednej strony zawalony, i dwa pomieszczenia: z beczkami i ze znakami na ścianach. Tam leży pierwszy medalion, a po jego zdobyciu demo się kończy. Po liście, wskazówce i kluczu do kościoła w miasteczku wyrasta za każdym razem odwrócony krzyż z mięsa, a dom przy placu po wizycie w sklepie gnije od środka. Radio w save roomie mówi coraz więcej, za deskami w sklepie ktoś się kłóci, zza drzwi willi słychać płacz, a przy każdej butelce bohater ma nową wymówkę. Głosy są tymczasowe, robi je syntezator (`tools/audio/synth.py`), i zastąpią je nagrania. Piwnice powstają w `tools/blender/cellars.py`, a ujęcia z krzyżami po poleceniu `render.py --cross`.

Wersja 2.3.1 usuwa rzeźnika sprzed wielkiej willi. Pierwszy raz spotyka się go teraz w sklepie, gdy wychodzi z zaplecza. Przy willi zostało samo ścierwo.

Wersja 2.3 dodaje krwawe ślady butów i naprawia bicie leżących. Kto wdepnie w kałużę krwi albo w świeży bryzg na ziemi, temu brudzą się buty i przez kilkanaście kroków zostawia odciski, każdy słabszy od poprzedniego. Po krwi pająka są zielone. Każdy ślad jest wyraźny przez 22 sekundy, a potem przez 8 blednie. Naraz jest ich najwyżej 64 i wszystkie rysują się jednym poleceniem (`scripts/footprints.gd`, `shaders/footprint.gdshader`). Zombie, wieprz i rzeźnik trafieni w chwili, gdy dopiero podnoszą się z ziemi, opadają teraz z powrotem tą samą drogą. Wcześniej każdy cios zaczynał animację od pozycji stojącej, więc w jednej klatce znajdowali się na nogach. Uderzony na ziemi nie zaczyna też od razu wstawać, a kto żerował na klęczkach, ten pada z klęczek.

Wersja 2.2 dodaje truciznę, antidotum i plecak. Jad pająka często zatruwa: trafienie kwasem w 75 przypadkach na 100, ugryzienie w 60, a każde oparzenie w kałuży w 30. Zatruty traci punkt zdrowia co 5 sekund, idzie wolniej, brzegi ekranu fioletowieją, a w ekwipunku zdrowie jest fioletowe. Sama trucizna nie zabija i po dwóch i pół minuty mija. Leczy ją antidotum (fiolki stoją na półce z puszkami w save roomie i w chrzcielnicy w kościele) albo lekarstwo. Zatruty i ciężko ranny trzyma się lewą ręką za brzuch, gdy stoi, idzie i biegnie, a długą broń niesie wtedy w samej prawej ręce. Plecak stoi w domu burmistrza pod schodami za kratą. Dokłada dwa miejsca, sam żadnego nie zajmuje i od tej pory widać go na plecach.

Wersja 2.1 brudzi bohatera i otwiera większą stodołę. Krew trafionego z bliska przeciwnika zostaje na ubraniu, rękach i twarzy, tak samo własna. Przez 80 sekund ciemnieje i zasycha, ale już nie schodzi, więc po wielu walkach widać je wszystkie, także na postaci w ekwipunku i po wczytaniu zapisu. Pająki brudzą na zielono. Doszła duża apteczka: lekarstwo w granatowej butelce, które bohater wypija na oczach gracza i które leczy do końca. Bandaż jest teraz małą apteczką i oddaje 40 punktów zamiast 60. Klucza do sklepu nie ma już przy liście brata: leży w jego walizce w save roomie, razem z zapiskami, a obok drzwi stoi metalowa rura. Siekiera jest w większej stodole na polach, zamkniętej na kłódkę, razem z pająkiem i lekarstwem.

Wersja 2.0 zmniejsza ekwipunek do 8 miejsc i wzmacnia koktajl. Cztery kolejne miejsca są zaślepione blachą i czekają na powiększenie ekwipunku (`Game.add_pockets()`, a do prób komenda `kieszenie 12` w konsoli). Naboje znalezione razem z bronią, na które nie ma miejsca, czekają tam, gdzie leżały. Przy łączeniu niebieska ramka znaczy, że rzeczy do siebie pasują, a czerwona, że nie, i od razu widać, co powstanie. Trafiony koktajlem traci teraz 1,7 punktu życia na sekundę, więc zwykły wieprz pada, zanim ogień zgaśnie, a rzeźnik ledwo to przeżywa. Ogień na ziemi też jest mocniejszy, ale nadal zabiera mniej niż połowę tego. Pająk nie klinuje się już między ławkami a ścianą kościoła, tylko przez nie przeskakuje.

Wersja 1.9 dodaje łączenie przedmiotów i koktajl Mołotowa. W menu przedmiotu jest teraz „Połącz”: bandaż i whisky dają koktajl. Bierze się go do ręki jak broń (klawisz 7), a po naciśnięciu akcji leci łukiem do najbliższego celu i rozbija się o pierwszą rzecz, której dotknie. Trafiony przeciwnik płonie przez 8 sekund i traci po jednym punkcie życia na sekundę, czyli tyle, ile zabiera kula z rewolweru. Na ziemi przez 9 sekund zostaje ogień. Kto w niego wejdzie, płonie 3 sekundy i traci mniej niż połowę tego. Ogień parzy też bohatera. Kto spłonął, już nie wstaje.

Wersja 1.8 dodaje butelkę whisky i jeszcze raz poprawia chwyt strzelb. Lewa ręka trzyma łoże od spodu, z prostym nadgarstkiem i łokciem obok tułowia. Butelkę pije się z ekwipunku. Przywraca 15 punktów zdrowia i na 45 sekund upija bohatera: obraz faluje i się dwoi, dźwięki są stłumione, a krok znosi na boki. Pijany męczy się o 20% wolniej, a ciosy zabierają mu o 10% mniej zdrowia. Druga butelka wydłuża ten stan do półtorej minuty. Kto przerwie bohaterowi przed ostatnim łykiem, ten nie zmarnuje mu butelki. Trzy butelki leżą w save roomie, w chacie rybackiej i w sklepie.

Wersja 1.7 poprawia chwyt strzelb i dodaje pad z PlayStation 5. Lewa ręka bohatera idzie teraz obok tułowia, a nie przez niego: przy dwururce, strzelbie myśliwskiej, ich ładowaniu i przy rurze. Układ przycisków jest jak w starych Resident Evil, a podpowiedzi na ekranie same zmieniają się na przyciski pada, gdy gracz go dotknie. Odłączenie pada zatrzymuje grę.

Wersja 1.6 zamienia menu główne w ruchomą scenę burzy. Bohater stoi na spękanym, zakrwawionym pomoście, wiatr szarpie latarnią, łodzią, trawą i szmatami na krzyżu, a morze się przewala. Pada ulewa, pędzą chmury, a co kilka sekund uderza jeden z trzech piorunów. W pierwszym widać kogoś na wyspie, w drugim w wodzie, w trzecim tuż przy pomoście. Wyspa jest teraz ze skał i błota, z grobami i martwymi drzewami.

Wersja 1.5 dała grze nowe menu i ekwipunek. Ekran tytułowy to nocne molo: bohater patrzy na solny krzyż na wyspie, po wodzie płynie mgła, latarnia przygasa, a gdy uderza błyskawica, widać, kto stoi wokół krzyża i w wodzie. Logo jest z zardzewiałego żelaza, soli i krwi. Ekwipunek leży w starej stalowej płycie, ma większe ikony, zakładki z papierami, mapą i piórami oraz bohatera w 3D, który trzyma aktualną broń i słania się, gdy jest ranny. Podnoszone przedmioty obracają się w ramce. Skrzynia, zapisy, dokumenty, opcje, pauza, ekran śmierci i zakończenie wyglądają tak samo. Napisy i ekwipunek są zawsze w 640x480, także przy pikselowych postaciach.

Wersja 1.4 zmieniła zapis gry. Zapisuje się w zeszycie na stole w save roomie, a każdy wpis zużywa jedno pióro. Dwa pióra leżą na stoliku obok, pięć innych czeka w miasteczku i domach. Pióra trafiają do teczki, więc nie zajmują miejsca w ekwipunku. Broń biała zadaje około 15% mniej obrażeń, a przytrzymany cios od razu idzie znad głowy, bez kawałka zamachu w bok.

Wersja 1.3 poprawiła trzymanie dwururki i strzelby myśliwskiej: w spoczynku broń leży skośnie przed ciałem, a lewa dłoń obejmuje ją od spodu, przy celowaniu kolba opiera się o prawy bark. Krew zostaje teraz na otoczeniu. Po każdym trafieniu tryska z rany na to, co stoi za przeciwnikiem: na ściany, podłogę i meble, a ze ścian spływa zaciekami. Im mocniejsza broń, tym większy ślad. Pająki brudzą na zielono. Plamy nie znikają, dopóki nie wczyta się gry od nowa (świat pamięta 240 ostatnich).

Wersja 1.2 dodała wielkie pająki, takie jak w Resident Evil 2. We wnętrzach chodzą po ścianach, z bliska plują kwasem, zeskakują na gracza i wracają na górę. Trafiony na ścianie pająk spada na grzbiet i przez chwilę jest bezbronny. Krew ma zieloną, a kwas zostawia na podłodze kałużę, która parzy przez trzy sekundy. Bohater nosi teraz siekierę ostrzem od siebie, a przy obu strzelbach prawy łokieć odstaje na bok, zamiast wchodzić w tułów. Dźwięk sapania jest wyłączony, ale zmęczenie działa jak dotąd. Krew wszystkich przeciwników rozbryzguje się na boki, bo wcześniej przez błąd wszystkie krople leciały w jednym punkcie.

Wersja 1.1 dodała rzeźnika, strzelbę myśliwską i siekierę. Rzeźnik to większy wieprz w białym, zakrwawionym fartuchu, z tasakiem: znosi więcej, bije seriami do trzech ciosów i doskakuje z kilku kroków. Pierwszy raz wyłamuje zabite deskami drzwi na zapleczu sklepu, gdy gracz ma już wskazówkę zegara. Strzelba myśliwska trafia jednego, ale bardzo mocno, i mieści trzy naboje. Siekiera jest szybsza i mocniejsza od rury, za to krótsza. Ścierwo nie krąży już po równym łuku: miota się dookoła gracza, przelatuje mu nad głową, atakuje też zza pleców i czasem tylko straszy. Przeładowanie rewolweru ma nową animację: bęben wychyla się na bok, łuski wypadają, a naboje trafiają prosto w komory. Przeciwnicy znajdują drogę także we wnętrzach, na przykład dookoła lady. W ekwipunku jest dwanaście miejsc.

Wersja 1.0 dodała dwóch przeciwników i konsolę developera. Ścierwo to latający kawał gnijącego mięsa z zębami: krąży poza zasięgiem rąk, wrzeszczy i nurkuje w twarz. Wieprz to człowiek-świnia w rzeźnickim fartuchu: biega prawie tak szybko jak gracz, bije łapami, a z daleka szarżuje. Oba modele, ich animacje i głosy są własne. Pierwsze spotkanie z każdym ma krótką scenkę. Konsola otwiera się klawiszem `~` i jest opisana niżej.

Wersja 0.9 dodała metalową rurę. Stoi oparta o ścianę chaty w porcie. Zwykły cios to szeroki zamach, raz z prawej, raz z lewej, który trafia nawet dwóch zombie obok siebie. Przytrzymany cios idzie znad głowy i zwykle zwala z nóg. Od machania brakuje tchu, a zmęczony bohater bije wolniej. Rura odbija się z brzękiem od ścian. Oddech po biegu i przy ranach powstał od nowa: dźwięk przechodzi teraz przez policzony kształt gardła i ust, a na początku wydechu słychać trochę głosu. W ekwipunku jest dziesięć miejsc zamiast ośmiu.

Wersja 0.8 poprawiła odczucia z gry. Bohater dyszy po długim biegu, a ranny oddycha chrapliwie. Od początku ma nóż: na stojącego jest słaby, ale leżącego dobija bez marnowania nabojów. W sklepie na ladzie leży dwururka. Każdy strzał zużywa oba naboje, z bliska zombie odlatuje do tyłu, a gdy kilku stoi obok siebie, obrażenia i odrzut dzielą się między nich. Na mapie bohater sam zaznacza ołówkiem, co znalazł: czerwona kreska to zamknięte drzwi, strzałka to dom, do którego wszedł, a rysunek to zagadka. Rozwiązaną zagadkę skreśla. Zapisy z wersji 0.7 nie działają.

Wersja 0.7 to pierwsze demo z początkiem i końcem, na około kwadrans. Gracz idzie śladem brata: przez chatę rybacką, dom przy placu, zamknięty sklep i dom burmistrza aż pod kościół. Po drodze są klucze, zagadka z zegarem, dokumenty do czytania, scenki na silniku gry i zombie w środku budynków. Naboi i bandaży jest mniej niż dotąd. Fabuła jest robocza.

Wersja 0.6 ma nowe postacie: główny bohater, trzy odmiany zombie oraz ofiary w miasteczku to modele z Meshy, przerobione na siatkę i teksturę w stylu PlayStation. Save room dostał nową muzykę.

Wersja 0.5 dodała save room: łóżko do zapisu gry, skrzynię na przedmioty i przejście przez drzwi jak w Resident Evil. Celowanie jest poprawione, lufa patrzy teraz dokładnie na cel.

Wersja 0.4 poprawiła wygląd i walkę: nowe drzewa i altanka, chód i bieg z nagrań ruchu prawdziwych ludzi, strzały, które szarpią trafioną częścią ciała, oraz zombie, którym można odstrzelić rękę albo nogę. Bez nogi zombie się czołga.

<img src="docs/ratusz-tablica.png" width="24%" alt="Tablica ze znaczkami górników"> <img src="docs/piece.png" width="24%" alt="Dwanaście pieców i mięso na hakach"> <img src="docs/wieza-zegar.png" width="24%" alt="Mechanizm zegara na wieży ratusza"> <img src="docs/ratusz-sala.png" width="24%" alt="Sala ratusza"> <img src="docs/pierwsza-noc.png" width="24%" alt="Ktoś zatacza się przed domem naprzeciwko"> <img src="docs/pies.png" width="24%" alt="Zombie nad martwym psem"> <img src="docs/puste-miasto.png" width="24%" alt="Pusty plac przed ratuszem przed zmrokiem"> <img src="docs/zabite-drzwi.png" width="24%" alt="Drzwi zabite deskami"> <img src="docs/dom-przy-placu.png" width="24%" alt="Kominek w domu przy placu"> <img src="docs/pokoj-gospodarza.png" width="24%" alt="Pokój gospodarza"> <img src="docs/port.png" width="24%" alt="Molo i chata rybacka"> <img src="docs/altanka.png" width="24%" alt="Altanka przy kościele"> <img src="docs/wyspa.png" width="24%" alt="Krzyż na wyspie"> <img src="docs/saveroom.png" width="24%" alt="Save room przy kościele"> <img src="docs/sklep.png" width="24%" alt="Za ladą sklepu"> <img src="docs/kosciol.png" width="24%" alt="Walka w kościele"> <img src="docs/dwururka.png" width="24%" alt="Strzał z dwururki"> <img src="docs/mapa.png" width="24%" alt="Znaki na mapie"> <img src="docs/rura.png" width="24%" alt="Cios rurą znad głowy"> <img src="docs/wieprz.png" width="24%" alt="Wieprz w altance"> <img src="docs/scierwo.png" width="24%" alt="Ścierwo nurkuje"> <img src="docs/rzeznik.png" width="24%" alt="Rzeźnik wychodzi z zaplecza sklepu"> <img src="docs/mysliwska.png" width="24%" alt="Strzelba myśliwska"> <img src="docs/siekiera.png" width="24%" alt="Cios siekierą"> <img src="docs/pajak.png" width="24%" alt="Pająk na ścianie pluje kwasem"> <img src="docs/stodola.png" width="24%" alt="Pająk w większej stodole"> <img src="docs/zatrucie.png" width="24%" alt="Zatruty bohater w ekwipunku"> <img src="docs/plecak.png" width="24%" alt="Plecak na plecach bohatera"> <img src="docs/slady.png" width="24%" alt="Krwawe ślady butów">

## Jak zagrać (Windows 11)

### Najprościej: gotowy plik, bez Godota

1. Weź plik `REKT-etap-5-v3.13.2-windows.zip` z wątku projektu (nie ma go w repozytorium), rozpakuj i uruchom `REKT.exe`. Obok leży `CZYTAJ.txt` dla testerów: sterowanie i pytania o wrażenia.
2. Windows może pokazać niebieskie okno „System Windows ochronił ten komputer”, bo plik nie jest podpisany cyfrowo. Kliknij **Więcej informacji**, a potem **Uruchom mimo to**.

### Z kodu źródłowego, w Godocie

Godot jest darmowy i nie ma instalatora.

1. Pobierz **Godot Engine 4.8** (wersja Standard, nie .NET) z <https://godotengine.org/download/windows/>.
2. Rozpakuj ZIP i uruchom plik `Godot_v4.8-stable_win64.exe`.
3. Pobierz to repozytorium: zielony przycisk **Code**, potem **Download ZIP**. Rozpakuj je.
4. W oknie Godota kliknij **Import**, wskaż plik `project.godot` i potwierdź.
5. Naciśnij **F5**. Pierwsze otwarcie trwa chwilę dłużej, bo Godot importuje grafikę.

## Sterowanie

| Klawisz | Działanie |
| --- | --- |
| W / S (lub strzałki) | do przodu / do tyłu |
| A / D | obrót |
| Shift | bieg |
| Q | szybki zwrot w tył |
| E, Spacja, Enter | akcja, a podczas celowania strzał albo cios (przytrzymana z rurą albo siekierą w rękach: cios znad głowy) |
| Ctrl lub prawy przycisk myszy | celowanie (do 7 metrów broń sama trzyma się wroga, dalej trzeba celować strzałkami) |
| R | przeładowanie |
| F | następna broń |
| 1, 2, 3, 4, 5, 6, 7 | nóż, rewolwer, dwururka, metalowa rura, strzelba myśliwska, siekiera, koktajl Mołotowa |
| T | latarka |
| M | mapa miasteczka, a w willi jej plan; strzałki zmieniają piętro |
| Tab | ekwipunek |
| Esc | pauza |
| ~ (nad Tabem) lub F1 | konsola developera |

Pad (nazwy jak na DualSense):

| Przycisk | Co robi |
|---|---|
| strzałki albo lewa gałka | ruch i obrót; strzałki zawsze sterują po staremu, także przy sterowaniu nowoczesnym |
| □ (trzymany) | bieg |
| R2 (trzymany) | celowanie |
| ✕ | akcja, a przy celowaniu strzał lub cios |
| ○ | anulowanie, wstecz |
| △ | mapa |
| Options, panel dotykowy | ekwipunek |
| Create | pauza |
| R1, L1, L2 | przeładowanie, zmiana broni, zwrot w tył |
| R3 (wciśnięta prawa gałka) | latarka |

Gdy zombie chwyci, szybko naciskaj klawisze ruchu, żeby się wyrwać. W **Opcjach** można włączyć sterowanie nowoczesne (ruch względem kamery), wyłączyć filtr CRT i zmienić ostrość postaci.

Zombie po kilku strzałach pada, ale nie zawsze umiera. Leżące ciało można dobić nożem, rurą albo siekierą: podejdź, przytrzymaj celowanie i wciśnij akcję. Broń sama zostaje przy tym, kto właśnie padł. Żeby zająć się kimś innym, obróć bohatera strzałką. Siekiera przy okazji odcina ręce i nogi. Kto pada z długim jękiem, ten już nie wstanie. Rewolwer też to potrafi, tylko szkoda nabojów. Kula trafia w losową część ciała. Kilka trafień w tę samą rękę albo nogę zwykle ją odrywa, a zombie bez nogi dalej sunie po ziemi i łapie za kostki.

Ścierwo najłatwiej trafić, gdy zawiśnie i wrzaśnie, bo zaraz potem nurkuje. Strącone na ziemię można dobić. Wieprz przed szarżą ryje racicą i parska: wtedy trzeba odbiec w bok, bo w biegu prawie nie skręca. Kto stanie przed murem i w porę odskoczy, ten ogłuszy go na niecałe dwie sekundy. Dwa celne strzały z dwururki z bliska go zabijają, rewolwer potrzebuje około trzynastu nabojów.

Rzeźnik jest groźniejszy: wytrzymuje około dziewiętnastu nabojów z rewolweru, czterech ze strzelby myśliwskiej albo trzech strzałów z dwururki. Cios znad łba boli najbardziej, ale po każdym trafieniu rzeźnik na chwilę staje. Ze sklepu można przed nim uciec, bo do drzwi jest bliżej niż do niego.

Pająk na ścianie siedzi wyżej, więc bohater sam unosi broń, a siekierą i rurą też go dosięgnie. Najlepiej strzelać, zanim zejdzie: dwa trafienia z rewolweru zwykle go strącają, a leżącego na grzbiecie każdy cios z góry boli dwa razy mocniej. Kwas leci najwyżej na cztery metry i wystarczy zrobić krok w bok. Pająk ginie po pięciu do siedmiu nabojach z rewolweru albo po jednym strzale z dwururki.

Obok Niemego najbezpieczniej przejść marszem, twarzą do niego. Kto pobiegnie albo strzeli, ten ściąga na siebie także te potwory, które leżały i udawały martwe. Obudzony jest szybszy od marszu, a wolniejszy od biegu, sięga dalej niż wieprz i ginie po mniej więcej osiemnastu nabojach z rewolweru albo po trzech strzałach z dwururki.

## Konsola developera

Klawisz `~` (nad Tabem) albo F1 zatrzymuje grę i otwiera konsolę. Tab dopowiada, strzałki przywołują poprzednie polecenia, a średnik oddziela kilka naraz, na przykład `bog; amunicja; daj wszystko; dodaj wieprz 2`. Większość poleceń ma też angielską nazwę. Polskie znaki można pomijać. Konsola działa w trakcie gry, a na ekranie tytułowym tylko częściowo.

| Polecenie | Co robi |
| --- | --- |
| `pomoc` | lista wszystkich poleceń |
| `bog`, `amunicja`, `duch`, `noclip` | nieśmiertelność, naboje bez końca, przeciwnicy nie widzą gracza, przechodzenie przez ściany |
| `daj wszystko`, `daj bron`, `daj naboje 50` | rzeczy do ekwipunku |
| `zdrowie 40` | ustawia zdrowie |
| `dodaj zombie 3`, `dodaj wieprz`, `dodaj rzeznik`, `dodaj scierwo 2`, `dodaj pajak`, `dodaj niemy`, `dodaj doktor` | stawia przeciwników przed bohaterem, a pająka w domu na ścianie |
| `zabij`, `zabij wieprz`, `czysto`, `wrogowie` | zabija w okolicy, usuwa wszystkich, pokazuje listę |
| `idz 9`, `idz kosciol`, `idz clock` | przenosi do miejsca z mapy, pokoju albo przedmiotu |
| `pokoj`, `pokoj willa`, `pokoj brat` | lista pokojów albo przeniesienie do dowolnego z nich |
| `spotkanie rzeznik`, `zombie`, `wieprz`, `scierwo`, `pajak`, `niemy`, `doktor` | zaczyna tam, gdzie gracz pierwszy raz spotyka tego przeciwnika, z pasującym ekwipunkiem |
| `etap start`, `dom5`, `kominek` | zaczyna pierwszy etap od przystani, od wejścia do domu przy placu albo z piętra, tuż przed odkryciem dziury |
| `etap dziura`, `jaskinia`, `butelka`, `ucieczka` | zaczyna drugi etap przy kominku, na początku jaskini, przed pustą butelką albo od razu z wieprzami za plecami |
| `etap noc`, `etap pies` | zaczyna trzeci etap w domu przy placu zaraz po przebudzeniu albo od scenki przed domem |
| `etap port`, `dom`, `sklep`, `burmistrz`, `ratusz`, `tablica`, `wieza`, `sztygar`, `kopalnia`, `piece`, `mechanizm`, `pietro9` | zaczyna noc od tego momentu, już po pierwszej walce, z pasującym ekwipunkiem |
| `etap ksiadz`, `lina`, `hak`, `balkon`, `groby`, `kasetka`, `kosciol`, `podziemia` | zaczyna drogę do medalionu z kościoła: pod domem księdza, w większej stodole z liną, w małej stodole, pod balkonem z gotową liną, na cmentarzu, przy kasetce, pod kościołem z kluczem albo pod płytą |
| `oczy` | przełącza jaskinię pod basenem między widokiem z oczu Marka a zwykłymi kamerami |
| `etap gospodyni`, `doktor`, `szopa`, `korba`, `basen`, `studnia`, `willa` | zaczyna drogę do willi: pod domem gospodyni z dwoma medalionami, pod domem doktora, przy szopie, przy zaworze z korbą, przy pustym basenie, w jaskini pod nim albo pod willą z kluczem |
| `etap parter`, `kuchnia`, `sluzba`, `schody`, `pietro`, `gabinet`, `klapa`, `strych`, `domek`, `gablota`, `mieso`, `corka`, `sypialnia`, `garderoba`, `barykada`, `piwnica`, `dzwonki`, `walka`, `medalion` | zaczyna w willi: w holu, przed drzwiami zabitymi deskami, w pokoju służby, przy schodach, na piętrze, pod gabinetem z kluczem albo pod klapą na strych; potem na strychu, przy domku dla lalek, przy gablocie z kluczykiem albo na piętrze po zagadce; na koniec za mięsem: w pokoju córki, w sypialni, w garderobie, na korytarzu z kluczem do piwnicy albo w holu po zawaleniu barykady, a potem w piwnicy: przy tablicy z dzwonkami, od razu w walce i już po niej |
| `anomalia`, `anomalia cien` | lista anomalii wylosowanych w tej grze albo jedna z nich na życzenie |
| `scenka wieprz`, `scenka rzeznik`, `scenka scierwo`, `scenka pajak`, `scenka niemy` | powtarza pierwsze spotkanie |
| `scenka zaplecze` | rzeźnik wchodzi do sklepu |
| `tempo 0.5`, `info` | zwolnione tempo, podgląd położenia, kamery i liczby klatek |
| `flagi`, `flaga nazwa 1`, `mapa` | stan zagadek i zdarzeń, odkrycie mapy |
| `dzwiek pig_squeal` | odtwarza dźwięk z gry |
| `trucizna`, `daj antidotum`, `daj plecak` | zatruwa bohatera albo go leczy, daje nowe rzeczy |
| `krew 10`, `krew 0` | brudzi ubranie bohatera i czyści je |
| `punkt`, `restart` | zapamiętuje punkt powrotu i wraca do niego |

<details>
<summary>Podpowiedź: co gdzie leży</summary>

Droga do końca dema:

- Rewolwer ma przewoźnik, który leży pod chatą rybacką. W chacie, nad warsztatem, wisi łom. Bez niego nie otworzysz skrzyni z nabojami do dwururki w sklepie ani płyty w kościele.
- W domu przy placu wejdź po schodach i przeczytaj notatki na biurku brata. Mówią o walizce i o klapie pod wieżą. Dopiero wtedy w kominku otworzy się dziura. Po przebudzeniu nie trzeba tam wracać, ale w pokoju brata czekają koperta, bandaż i antidotum.
- Metalowa rura stoi pod zadaszeniem przy domu nr 8, tam, gdzie czeka pierwszy zombie.
- W save roomie na piętrze domu przy kościele, w kącie za kufrem, leży walizka brata, a w niej zapiski i klucz do sklepu.
- Na ladzie sklepu leży dwururka, a w kasie obok wskazówka zegara. Człowiek, który leży za ladą, wcale nie jest martwy. Gdy ze wskazówką ruszysz do wyjścia, z zaplecza wyjdzie rzeźnik.
- Klucz do stodoły wisi w sklepie na haku, między mięsem. Otwiera większą stodołę na polach (numer 13). Na kołku nad polanami wisi tam lina, w pieńku tkwi siekiera, na warsztacie pod poddaszem stoi lekarstwo, a po ścianie chodzi pająk. Lina jest potrzebna, żeby dostać się do księdza.
- Plecak stoi w salonie burmistrza pod schodami, między regałem a kratą.
- Antidotum stoi na parapecie w pokoju brata, na półce z puszkami w save roomie w chrzcielnicy zaraz za drzwiami kościoła i na stoliku nocnym księdza. W stodole i w kościele jest też lekarstwo, które leczy i rany, i truciznę.
- Strzelby myśliwskiej na razie nie da się znaleźć. Wróci razem z willą.
- Droga do klucza do willi: w domu gospodyni (8) list na biurku odsyła do doktora, w walizkach przy drzwiach leży torba (dwa miejsca w kieszeniach), a w fartuchu w łazience klucz do pokoju służby. W gabinecie doktora (4) leży karta pacjentki, a krew prowadzi przez drzwi do ogrodu nad basen.
- Korba do zaworu leży na warsztacie w szopie na wschód od większej stodoły (13). Po spuszczeniu wody kratę na dnie podważa łom, a do studni schodzi się po linie z hakiem. Lina zostaje tam na dobre, chyba że nie było się jeszcze u księdza.
- W jaskini są dwie ślepe odnogi: na północy sześć nabojów do rewolweru, na południu bandaż. Doktor pływa w ostatniej komorze i wstaje, gdy Marek sięgnie mu do kieszeni albo go zrani. Klucz leży przy ciele.
- Kartkę na kolumnie przed willą warto przeczytać, zanim się wejdzie. W holu, obok telefonu, leży zeszyt gospodyni, na stole w bibliotece są naboje do rewolweru, w kredensie w jadalni naboje do dwururki, a na stole apteczka. Kto się nie spieszy, ten nie obudzi Niemego.
- Kolejność dzwonków wynika z zeszytu gospodyni, z wpisu z 2 października. Marek zabiera zeszyt z holu, więc można go czytać w ekwipunku.
- Demo kończy trzeci medalion, w schowku w izbie służby. Dopóki Niemy żyje, nie da się go zabrać.
- Zegar stoi w salonie burmistrza. Trzeba ustawić godzinę, o której wszystko stanęło. Pokazuje ją ratusz: 3:07. W środku jest klucz do ratusza.
- Ratusz: z tablicy zdejmij pięć znaczków, 9, 18, 23, 31 i 34. Czterech górników nie odebrało wypłaty (lista leży w archiwum), a o piątym pisze wdowa w liście na biurku burmistrza. Za tablicą wisi klucz do domu numer 16 i są schody na wieżę. W gabinecie wisi też kluczyk do kraty w domu burmistrza.
- Dom za mostkiem (16): nożyce do łańcuchów wiszą nad warsztatem, a w pudle obok leży oś.
- Dolne drzwi domu przy kościele (14): nożyce przecinają łańcuch. Mięso trzeba włożyć do pieców 4, 8 i 11 i pociągnąć dźwignię. Podpowiada to bajka o hydrze w bocznym chodniku. Zła odpowiedź niczego nie psuje, ale dwa razy coś wypełznie.
- Koło i oś połącz w ekwipunku („Połącz”), a potem włóż do mechanizmu na wieży ratusza.
- Piętro burmistrza, za kratą w jego salonie, nie jest potrzebne do ukończenia dema. Są tam naboje, lekarstwo, antidotum i dziennik.
- Klucz do kościoła miał ksiądz (15). Drzwi na jego piętro są zaryglowane, więc wejdź przez balkon: lina wisi w większej stodole (13, klucz ze sklepu), hak tkwi w beli siana w małej stodole (11), a łączy się je w ekwipunku. Kasetka w sypialni: kłos, ryba, kielich, w kolejności dat na trzech świeżych grobach na cmentarzu. Gwiazda to zmyłka.
- Na ołtarzu w kościele leży klucz do drugiej sypialni księdza, a w niej lekarstwo i sześć nabojów do dwururki.
- W kościele płyta jest za ołtarzem. Podniesiesz ją, gdy w promieniu czterech metrów nikt nie stoi. Zombie można odciągnąć między ławki i obiec.
- Pod kościołem idź w stronę świec. Medalion stoi na kamieniu w ostatnim pomieszczeniu. Drabiną można wrócić na górę.
- Pod wieżę, przez klapę obok niej, da się zejść od początku gry. Do ukończenia dema nie jest to potrzebne, ale tam widać, do czego służą medaliony, a notatnik brata mówi, gdzie ich szukać.

Reszta miasteczka:

1. Rewolwer ma martwy przewoźnik pod południową ścianą chaty rybackiej, tuż obok miejsca startu.
2. Naboje: wózek na placu, kapliczka w parku, hałda soli przy kopalni, świeży grób na cmentarzu, mieszkaniec w altance.
3. Bandaże, po jednym: pokój gospodarza, kredens w kuchni księdza, mała stodoła, stragan na placu, łóżko brata i sterta siana przy większej stodole. Lekarstwo: warsztat w większej stodole, stół w jadalni willi i ławka pod ścianą kościoła. Whisky: przy fotelu w save roomie, na łóżku w chacie rybackiej i na ladzie w sklepie.
4. Po pierwszej walce po miasteczku krąży siedem zombie, a po ważnych wydarzeniach przybywa następnych. Po medalionie z ratusza na ulice wychodzą ścierwa, po drugim medalionie wieprze, po trzecim pająki. Jeden pająk czeka w większej stodole, drugi w sypialni księdza, a trzeci w kościele. Dwa pierwsze mają swoje scenki. Na jednego schodzi średnio sześć nabojów, więc na wszystkich ich nie starczy. Od większości można uciec. Kto szybko wyrwie się z uścisku, ten przewraca napastnika.
5. Łódka na wyspę stoi przy małym pomoście na południe od chaty.
6. Save room jest na piętrze domu przy kościele. Wejdź po schodach od wschodniej strony, między domem a kościołem.
7. Nazwa miejsca trafia na mapę, gdy podejdziesz do jego drzwi. Obejście wszystkich siedemnastu nie jest potrzebne do ukończenia dema.

</details>

## Decyzje, które podjąłem sam

To propozycje. Każdą można zmienić.

| Temat | Co wybrałem | Dlaczego |
| --- | --- | --- |
| Tła | Obrazy renderowane w Blenderze, postacie 3D | Tak działał Resident Evil 2. Pozwala na dużo więcej szczegółów niż pełne 3D z Silent Hill. |
| Obraz | Tła 320x240, postacie 640x480 (jak w pecetowym Resident Evil 2) albo 320x240, menu i ekwipunek 640x480, proporcje 4:3, 15-bitowy kolor z ditheringiem, drgające wierzchołki | Parametry PlayStation 1. |
| Sterowanie | Domyślnie „czołgowe” | Tak jak w obu oryginałach. Przy stałych kamerach nie gubi kierunku po cięciu. |
| Skala | Jeden piksel zdjęcia z lotu ptaka to 16 cm | Ulice mają szerokość do walki i ucieczki, a przejście całości nie nuży. |
| Teren | Miasteczko jest płaskie, wzgórza zaczynają się za płotami | Przy stałych kamerach schody terenu z Minecrafta utrudniałyby chodzenie. |
| Czas akcji | Październik 1987 | Brak telefonów komórkowych, pasuje do klimatu. |
| Bohater | Szuka brata, który pracował w kopalni | Potrzebny był powód, żeby wejść do pustego miasta. |
| Przewoźnik | Ten sam człowiek leży potem martwy pod chatą, od kilku dni | Pierwszy sygnał, że z tym miejscem i z pamięcią Marka coś jest nie tak. Niczego jeszcze nie wyjaśnia. |
| Motyw soli | Ludzie sypali sól pod drzwi, „coś było pod solą” | Rozwija pomysł z kopalnią. |
| Postacie | Około 5000 trójkątów, jedna tekstura 512x512, trzy odmiany zombie | Bliżej Resident Evil 3 niż Alone in the Dark, a nadal w stylu epoki. |
| Śmierć | Do wyboru: ostatnio odkryte miejsce albo zapis z zeszytu | Zeszyt jest na razie jeden, więc sam zapis cofałby bardzo daleko. |
| Zagadka i trasa | Klucz do sklepu, wskazówka, zegar, klucz do kościoła | Każdy krok prowadzi do innego budynku, a podpowiedź widać na miasteczku. |
| Zapis | Cztery miejsca, zapis nie leczy i zużywa jedno pióro | Tak jak taśmy do maszyny w Resident Evil 2. Pióra nie zajmują kieszeni, żeby nie blokowały kluczy. |
| Dwururka | Wzorowana na strzelbie z kurkami ze zdjęcia. Trafia najwyżej trzech naraz, a lecący zombie przewraca tych, których potrąci | Jedna mocna broń, na którą szkoda nabojów, gdy zombie jest sam i daleko. |
| Nóż | Dwa rodzaje ciosu: cięcie na stojącego i pchnięcie w dół na leżącego | Gra sama wybiera właściwy, więc wystarczy jeden przycisk. |
| Rzeźnik | Wychodzi, gdy gracz ma już wskazówkę, a do drzwi jest krótka droga | Pierwsze spotkanie jest wyborem: uciec albo walczyć w ciasnym sklepie. |
| Pająk | Atakuje ze ściany tylko wtedy, gdy widać go w kadrze | Przy stałych kamerach kwas znikąd byłby nieuczciwy. Kto schowa się poza kadr, do tego pająk schodzi. |
| Niemy | „Patrzy” znaczy, że bohater jest zwrócony w jego stronę, a nie że Niemego widać na ekranie | Przy stałych kamerach gracz widzi wtedy, jak coś rusza za plecami bohatera. |
| Odcinanie kończyn | Żywy wieprz, rzeźnik i Niemy tracą najwyżej lewą rękę, resztę można im odrąbać dopiero po śmierci | Bez prawej ręki nie mieliby czym bić, a bez nogi nie wstaliby wcale. Zombie traci wszystko, bo umie się czołgać. |
| Wyrzucanie | Znika cała kupka, a w pytaniu od razu zaznaczone jest NIE | Tego nie da się cofnąć, więc przypadkowe wciśnięcie akcji niczego nie zabiera. |
| Wieprz | Szarżuje prosto, bez chwytania | Ma być groźny i szybki, ale uczciwy: parsknięcie zawsze zapowiada szarżę. |
| Amunicja | Wszystkie naboje w grze, zebrane co do sztuki i wystrzelone bez pudła, starczą najwyżej na 80% życia przeciwników. Pilnuje tego `tests/ammo.tscn` | To zasada autora gry: amunicji ma być zawsze za mało, żeby zabić każdego. Po dodaniu naboi albo przeciwników trzeba uruchomić tę próbę. |
| Trudność nocy | Ciosy przeciwników są o jedną piątą słabsze niż w dawnym demo, a bandaży jest trochę więcej | Naboi ubyło, a zombie przybyło, więc błędy muszą kosztować mniej. |
| Potwory na ulicach | Inne niż zombie wychodzą dopiero z kolejnymi medalionami, wszystko jedno, w jakiej kolejności gracz je zdobędzie | Każdy medalion ma być słychać i widać w całym mieście. |
| Zła odpowiedź przy piecach | Mięso wraca na haki, a z pieca wypełza zombie, najwyżej dwa razy | Zgadywanie kosztuje, ale zagadki nie da się zepsuć ani użyć do nabijania wrogów. |
| Skrzynia | Bez dna, przekłada całą kupkę przedmiotów | Kolejne save roomy pokażą tę samą zawartość. |

Tła, przedmioty, dźwięk i muzyka powstały na potrzeby tej gry ze skryptów w `tools/`. Zasoby z zewnątrz są cztery. Modele postaci wygenerowano w [Meshy](https://www.meshy.ai) na płatnym planie autora gry, a skrypty uprościły je, przemalowały i podłączyły do szkieletu gry. Chód i bieg to nagrania z mocap.cs.cmu.edu, bazy Carnegie Mellon University (The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217). Można ich używać także w grach płatnych. Instrumenty w muzyce save roomu to próbki FluidR3 GM (Frank Wen, licencja MIT), sam utwór jest własny. Czcionki to [Caveat](https://fonts.google.com/specimen/Caveat), [Alegreya SC](https://fonts.google.com/specimen/Alegreya+SC), [Crimson Text](https://fonts.google.com/specimen/Crimson+Text) i [Courier Prime](https://fonts.google.com/specimen/Courier+Prime) na licencji SIL OFL (`assets/fonts/*-OFL.txt`).

## Co jest w środku

| Folder | Zawartość |
| --- | --- |
| `scripts/story.gd` | **Wszystkie teksty** i miejsca do zbadania. Najłatwiejsze miejsce do zmian. |
| `scripts/` | `main.gd` (przebieg gry), `scenes.gd` (wspólna część scenek), `hole.gd` (sceny drugiego etapu), `night.gd` (sceny trzeciego etapu), `parish.gd` (dom księdza), `world.gd` (kamery, tła, światło), `player.gd`, `enemy.gd` (wspólna część przeciwników), `zombie.gd`, `pig.gd`, `butcher.gd`, `meat.gd`, `spider.gd`, `acid.gd` (kwas), `console.gd`, `ui.gd` |
| `shaders/` | Wygląd PS1: postacie, tła z głębią, dithering i CRT |
| `assets/` | Gotowe tła, modele, dźwięki, ikony i mapa |
| `data/world.json`, `data/rooms.json` | Kamery, ich strefy, kolizje i światła miasteczka i wnętrz. Pliki generowane, nie edytuj ręcznie. |
| `tools/` | Skrypty, z których powstały zasoby |
| `tests/` | Bot, który sam obchodzi miasteczko, próba walki i szukanie pułapek w kolizjach |

### Jak działają tła

Każde ujęcie ma obraz i mapę głębi. Gra odczytuje z niej odległość każdego piksela, dlatego postać 3D może schować się za beczką, która jest tylko częścią obrazka. Ujęcia z migoczącą lampą mają drugi wariant obrazu, z lampą zgaszoną.

### Pora dnia

Nowa gra zaczyna się przed zmrokiem. Pilnuje tego flaga `day` w `Game.flags`, a bez niej jest noc. Każde ujęcie miasteczka i domów, do których da się wejść przed zmrokiem, ma drugi obraz z końcówką `_dzien`, a dom przy placu jeszcze dwa: `_dziura` (kominek z dziurą i mięsem) i `_noc` (po przebudzeniu). Ujęcia, które istnieją tylko o jednej porze, mają w `houses.py` pole `pora`. Co w dzień wygląda inaczej, mówią `LOOK_DAY` i `DAY_STATES` w `scripts/story.gd`. Miejsca, które istnieją tylko o jednej porze, mają `when`. Które drzwi są zabite, mówi `NAILED` w `world.py`.

### Jaskinia

Korytarz i komorę buduje `tools/blender/cave.py` wzdłuż jednej linii (`centreline`), a dziurę i mięso w pokoju `infection()` w `houses.py`. W ujęciu od środka dziury (`dom_gardziel`) stoi osobna, dokładniejsza gardziel, `throat()` w `cave.py`: oznaczenie `tylko` pokazuje bryłę w jednym ujęciu, a `poza` ją w nim chowa. Żywe miejsca zapisują się w kanale alfa map `_kolor.png`: 255 to zwykła powierzchnia, 128 to mięso. Po nim `shaders/background.gdshader` poznaje, co ma falować. Serce bije w `World._beat`: ten sam zegar porusza ścianami, przygasza światło pod skórą i gra dźwięk. Sceny drugiego etapu są w `scripts/hole.gd`, a kwestie w `SCENES` w `scripts/story.gd`. Wieprze ze ściany mają `hunts`: nie da się ich zabić ani zgubić, a biegną tylko tak szybko, żeby dopaść tego, kto stanie.

### Zmiana miasteczka

Potrzebny jest Python 3.13:

```
pip install bpy pillow numpy scipy OpenEXR
python tools/blender/render.py --cams ratusz --preview   # szybki podgląd jednego ujęcia
python tools/blender/render.py                               # wszystkie ujęcia, około pół godziny
python tools/blender/render.py --dzien                       # to samo przed zmrokiem: szara mgła i drzwi zabite deskami
python tools/check_cameras.py --zapisz                       # czy gracz jest wszędzie widoczny; zapisuje data/blind.json, trzeba go odświeżyć po każdej zmianie kamer
```

Ulice, budynki i kamery opisuje `tools/blender/world.py`, a klocki, z których powstają (ściany, okna, ławki, płoty), `kit.py`. Drzewa i krzewy: `flora.py`. Położenia podaje się w pikselach mapy. `zones.py` sam dzieli teren między kamery. Postacie i animacje: `characters.py` (nagrania ruchu pobierają się same przy pierwszym uruchomieniu). Modele z Meshy zleca i pobiera `tools/meshy/meshy.py`, a `scan.py` upraszcza je do gry. Pliki źródłowe są za duże na repozytorium, więc przed przebudową trzeba je włożyć do `tools/cache/meshy/` jako `hero.glb`, `zombie.glb` i tak dalej. Wieprza, rzeźnika i ścierwo rzeźbi od zera `monsters.py` przy pomocy `sculpt.py`, a pająka `spider.py`: tam obroty nóg wynikają z tego, gdzie mają stać stopy. Niemego upraszcza i podłącza do szkieletu `mute.py`, z pliku `tools/cache/meshy/niemy.glb` (kopia leży w wątku projektu, `modele/niemy-meshy.glb`). Po których ścianach pająk może chodzić, mówi `walls` przy każdym pokoju w `scripts/story.gd`. Ikony i obracane przedmioty: `items.py`. Mapa na pergaminie: `tools/ui/mapa.py`, plan willi: `tools/ui/plan_willi.py`. Dźwięk: `tools/audio/synth.py` (wymaga `ffmpeg`), a muzyka save roomu: `tools/audio/saferoom.py` (wymaga też `fluidsynth` i próbek FluidR3 GM). Logo: `tools/ui/logo.py`.

Wnętrza buduje `tools/blender/rooms.py`, każde osobno, więc zmiana pokoju trwa kilka minut. `rooms.py --kadry --rooms POKÓJ` nic nie renderuje, tylko sprawdza, czy w każdym miejscu, do którego da się dojść, kamera pokazuje Marka i to, co ma przed sobą (`kadry.py`). Save room jest w tym samym pliku, pozostałe pokoje w `houses.py`, `cellars.py`, `villa.py`, `villa_rooms.py` i `cave.py`. Dziewczynkę, wózek i huśtawkę z willi robi `girl.py`, a cień, twarz i ślad oddechu `tools/ui/anomalie.py`. Tarczę zegara z zagadki rysuje `clock.py`. Scenę otwierania drzwi renderuje `door.py`. Ekran tytułowy to 72 zapętlone klatki sztormu i 33 klatki w świetle piorunów, które renderuje `title.py` (około pół godziny). Niebo, deszcz, mgłę i same pioruny dodaje w grze `shaders/harbour.gdshader`, a kiedy uderzą, pilnuje `scripts/harbour.gd`.

Film na początek renderuje `tools/blender/arrival.py` w tej samej scenie, z której są tła, więc molo i wyspa zgadzają się z grą. Cztery procesy naraz (`--part 0/4 --threads 1` i tak dalej) liczą go około godziny, a `--join` skleja klatki w `assets/video/przybycie.ogv` i rozjaśnia je do popołudniowej szarówki. Dźwięk układa `film()` w `synth.py`, a napisy z czasem są w `CROSSING` w `scripts/story.gd`. Kto zmieni długość ujęcia, musi poprawić wszystkie trzy miejsca.

Płomienie i ślad po ogniu rysuje `tools/ui/ogien.py`. Tła ekwipunku i skrzyni, ramki, papier i smugę krwi rysuje `tools/ui/panels.py`, logo, napis po śmierci i ikonę gry `tools/ui/logo.py`, a czcionki składa `tools/ui/font.py`. Przegródki w `panels.py` muszą się zgadzać z prostokątami w `scripts/ui.gd`.

### Test

```
godot --path . --fixed-fps 30 res://tests/playthrough.tscn -- --shots=zrzuty
godot --path . --fixed-fps 30 res://tests/playthrough.tscn -- --shots=zrzuty --menus
godot --headless --path . --fixed-fps 30 res://tests/playthrough.tscn               # cały wstęp aż do pierwszej walki, bez obrazu trwa pół minuty
godot --headless --path . --fixed-fps 30 res://tests/playthrough.tscn -- --noc      # noc od przebudzenia, wszystkie miejsca
godot --headless --path . --fixed-fps 30 res://tests/playthrough.tscn -- --quick    # noc, tylko główna trasa
godot --headless --path . --fixed-fps 30 res://tests/playthrough.tscn -- --reach    # czy do każdego miejsca da się podejść
godot --headless --path . --fixed-fps 30 res://tests/intro.tscn      # plansze, film z napisami, przybycie i pomijanie wstępu
godot --headless --path . --fixed-fps 30 res://tests/hole.tscn       # drugi etap: skok, butelka, śmierć i powrót, wieprze nie do zabicia, przebudzenie
godot --headless --path . --fixed-fps 30 res://tests/night.tscn      # trzeci etap: scenka z psem, pierwsza walka, śmierć i powrót, zombie w mieście
godot --headless --path . --fixed-fps 30 res://tests/town_hall.tscn  # czwarty etap: droga do medalionu z ratusza, obie zagadki i zegar na wieży
godot --headless --path . --fixed-fps 30 res://tests/ammo.tscn       # czy nabojów jest za mało na wszystkich
godot --headless --path . --fixed-fps 30 res://tests/pad.tscn        # od ekranu tytułowego do strzału samymi przyciskami pada
godot --headless --path . --fixed-fps 30 res://tests/combat.tscn     # 30 walk: trafienia, upadki, powroty, skoki, oderwane kończyny
godot --headless --path . --fixed-fps 30 res://tests/weapons.tscn    # nóż, rura, siekiera, obie strzelby, odrzut, dzielenie obrażeń i zmęczenie
godot --headless --path . --fixed-fps 30 res://tests/church.tscn     # droga do medalionu z kościoła: zapiski, lina z hakiem, balkon, pająk, groby i kasetka
godot --headless --path . --fixed-fps 30 res://tests/monsters.tscn   # wieprz, rzeźnik, ścierwo, pająk i Niemy: wytrzymałość, ataki, uniki, chodzenie po ścianach
godot --headless --path . --fixed-fps 30 res://tests/drink.tscn      # whisky: trzy butelki, zdrowie, chwiejny krok, trzeźwienie i przerwane picie
godot --headless --path . --fixed-fps 30 res://tests/grime.tscn      # krew na ubraniu, zasychanie, zapis plam, bandaż i lekarstwo
godot --headless --path . --fixed-fps 30 res://tests/lying.tscn      # siedem rodzajów ciosów w leżących i wstających: nikt nie przeskakuje na nogi
godot --headless --path . --fixed-fps 30 res://tests/crawl.tscn      # zombie bez nogi doczołguje się do bohatera także zza ławki, lady i fontanny
godot --headless --path . --fixed-fps 30 res://tests/footprints.tscn # krwawe ślady: ile ich jest, jak słabną i kiedy znikają
godot --headless --path . --fixed-fps 30 res://tests/mute.tscn       # Niemy: kiedy stoi, kiedy idzie i co go budzi
godot --headless --path . --fixed-fps 30 res://tests/testers.tscn    # uwagi testerów: dobijanie leżącego, odcinanie kończyn, wyrzucanie rzeczy, umywalka
godot --headless --path . --fixed-fps 60 res://tests/torch.tscn      # latarka: gdzie jest, dokąd świeci, ściany i komplet map do każdego ujęcia
godot --headless --path . --fixed-fps 30 res://tests/poison.tscn     # trucizna, antidotum, trzymanie się za brzuch i plecak
godot --headless --path . --fixed-fps 30 res://tests/molotov.tscn    # łączenie przedmiotów, rzut, płonący przeciwnicy i ogień na ziemi
godot --headless --path . --fixed-fps 30 res://tests/console.tscn    # wpisuje polecenia w konsoli i sprawdza skutki
godot --headless --path . --fixed-fps 30 res://tests/monkey.tscn     # 260 wędrowców szuka miejsc, w których można utknąć
```

Bot sam znajduje drogę do wszystkich 17 miejsc i otwartych wnętrz, skacze do dziury w kominku, ucieka przed wieprzami, ogląda scenkę z psem i wygrywa pierwszą walkę. W nocy omija zombie, których da się minąć, z resztą walczy po drodze, płynie na wyspę, rozwiązuje zagadkę, dochodzi do zakończenia i zapisuje zrzuty ekranu. Walka jest losowa, więc czasem ginie, tak jak gracz. W save roomie używa skrzyni, zapisuje grę i sprawdza, czy wczytanie oddaje ten sam stan. Wariant `--menus` sprawdza opcje, ekwipunek, śmierć, powrót do punktu kontrolnego i wczytanie gry z ekranu tytułowego.
