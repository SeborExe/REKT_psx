class_name Story
## Wszystkie teksty dema i rozmieszczenie miejsc do zbadania.
## Pozycje to (x, z) w metrach. Tekst łatwo tu zmienić bez dotykania reszty kodu.

const INTRO := [
	"Październik 1987.",
	"Od trzech tygodni z Salt Town nie przyszedł żaden list.\nTelefony milczą. Statki z solą przestały kursować.",
	"Mój brat pracował tam w kopalni.\nW ostatnim liście napisał tylko jedno zdanie:",
	"„Dokopaliśmy się do czegoś, co było pod solą.”",
]

const JOURNAL_TITLE := "DZIENNIK KAPITANA PORTU"
const JOURNAL := [
	"3 października\n\nZ kopalni znów wywieźli ludzi na noszach. Doktor mówi, że to zatrucie. Przykryli ich płótnem, ale widziałem, że jeden poruszał ręką.",
	"7 października\n\nBurmistrz kazał zamknąć bramę do miasta. Nikt nie wchodzi, nikt nie wychodzi. Ludzie sypią sól pod drzwiami. Pytam po co. Nie odpowiadają.",
	"9 października\n\nW nocy bił dzwon w kościele. Nikt nie przyznał się, że dzwonił.",
	"11 października\n\nOni nie śpią. Stoją na rynku i patrzą w stronę szybu. Klucz do bramy zostawiam tutaj. Jeśli to czytasz, nie używaj go.",
]

const SPOTS := {
	"port": [
		{"id": "boat", "at": Vector2(1.6, 21.6), "r": 1.5},
		{"id": "journal", "at": Vector2(-5.9, 2.6), "r": 1.4, "spark": true, "height": 0.85},
		{"id": "office", "at": Vector2(-7.0, -1.3), "r": 1.3},
		{"id": "sailor", "at": Vector2(8.45, -3.75), "r": 1.6, "spark": true, "height": 0.35},
		{"id": "warehouse", "at": Vector2(6.0, -4.4), "r": 1.3},
		{"id": "salt", "at": Vector2(11.6, 1.2), "r": 2.5},
		{"id": "port_gate", "at": Vector2(0.0, -4.3), "r": 1.5},
	],
	"town": [
		{"id": "town_gate", "at": Vector2(0.0, -4.6), "r": 1.2},
		{"id": "poster", "at": Vector2(-2.2, -5.75), "r": 1.3},
		{"id": "bakery", "at": Vector2(1.2, -17.0), "r": 1.4},
		{"id": "bandage", "at": Vector2(4.7, -15.6), "r": 1.6, "spark": true, "height": 0.9},
		{"id": "townsman", "at": Vector2(9.75, -15.2), "r": 1.3, "spark": true, "height": 0.35},
		{"id": "fountain", "at": Vector2(10.0, -34.5), "r": 3.7},
		{"id": "town_hall", "at": Vector2(-5.2, -35.8), "r": 1.8},
		{"id": "stall", "at": Vector2(1.2, -39.5), "r": 2.4},
		{"id": "tavern", "at": Vector2(26.0, -40.4), "r": 1.7},
		{"id": "mine_road", "at": Vector2(26.5, -35.6), "r": 2.2},
		{"id": "church", "at": Vector2(10.0, -45.6), "r": 1.9},
	],
}

const LOOK := {
	"boat": ["Moja łódź. Silnik zgasł tuż przed brzegiem.", "Bak jest pusty. Na razie nigdzie stąd nie odpłynę."],
	"office": ["Kapitanat portu. Drzwi są zaryglowane.", "W środku pali się światło, ale na pukanie nikt nie odpowiada."],
	"warehouse": ["Magazyn soli. Wrota zabito deskami od zewnątrz.", "...\nCoś po drugiej stronie powoli szoruje o drewno."],
	"salt": ["Sól z tutejszej kopalni. Biała, czysta.", "Ktoś wybierał ją stąd garściami. Ślady prowadzą pod drzwi domów."],
	"sailor": ["Doker w sztormiaku. Nie żyje najwyżej od kilku dni.", "Na szyi ma ślady zębów. Ludzkich zębów."],
	"sailor_gun": ["W zaciśniętej dłoni trzyma rewolwer.\nWystrzelił tylko raz."],
	"sailor_empty": ["Lepiej go nie ruszać."],
	"journal_first": ["Dziennik w skórzanej oprawie, a pod nim ciężki klucz."],
	"journal_empty": ["Skrzynia po dzienniku. Nic więcej tu nie ma."],
	"gate_locked": ["Brama do miasta. Zamknięta na klucz.", "Na tablicy wyżej: SALT TOWN."],
	"gate_unarmed": ["Klucz pasuje. Ale za bramą coś się porusza.", "Nie wejdę tam z pustymi rękami."],
	"town_gate": ["Zatrzasnęła się za mną. Droga prowadzi już tylko naprzód."],
	"poster": ["ZAGINĄŁ: Tomasz W., 34 lata, górnik.\nOstatnio widziany przy szybie nr 3.", "Ktoś dopisał ołówkiem:\n„Wrócił. Nie otwierajcie mu.”"],
	"bakery": ["Piekarnia. W oknie świeci się lampa.", "Na ladzie leży chleb, cały porośnięty białymi kryształami."],
	"bandage_empty": ["Porzucony wózek. Pod plandeką są już tylko szmaty."],
	"bandage": ["Porzucony wózek. Pod szmatami leży czysty opatrunek."],
	"townsman": ["Mieszczanin. A raczej to, co z niego zostało."],
	"townsman_ammo": ["W kieszeni kamizelki ma pudełko nabojów."],
	"fountain": ["Pomnik górnika. Tabliczka: „Sól nas karmi, sól nas chroni”.", "Słowo „chroni” ktoś zadrapał do gołego kamienia."],
	"town_hall": ["Ratusz. Drzwi zastawiono od środka meblami.", "Zegar na wieży stanął na 3:07."],
	"stall": ["Stragan. Wśród zgniłych jabłek stoją miseczki z solą.", "Wygląda to jak ofiara. Albo zapora."],
	"tavern": ["Gospoda. Zamknięta, na progu gruba warstwa soli.", "Od środka ktoś wydrapał na szybie: NIE ŚPIJ."],
	"mine_road": ["Droga do kopalni. Barykada z desek, zbita w pośpiechu.", "Budowali ją od strony miasta. Coś miało nie zejść z góry."],
	"church": ["Drzwi kościoła są uchylone. Ze środka ciągnie chłodem i solą."],
	"church_zombie": ["Coś człapie za moimi plecami.\nNajpierw muszę się tym zająć."],
}

const CONTROLS_TANK := "W/S  do przodu / do tyłu\nA/D  obrót\nShift  bieg     Q  zwrot w tył\nE lub Spacja  akcja / strzał\nCtrl lub prawy przycisk myszy  celowanie\nR  przeładowanie\nTab  ekwipunek     Esc  pauza"
const CONTROLS_MODERN := "WSAD  ruch względem kamery\nShift  bieg     Q  zwrot w tył\nE lub Spacja  akcja / strzał\nCtrl lub prawy przycisk myszy  celowanie\nR  przeładowanie\nTab  ekwipunek     Esc  pauza"
