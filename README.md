# REKT

Survival horror w stylu Resident Evil 2 (1998) i Silent Hill (1999). Gracz przypływa do Salt Town, małego miasteczka żyjącego z kopalni soli, i odkrywa, że nikogo tu nie ma. Prawie nikogo.

To jest pierwsze grywalne demo: droga z portu przez bramę i zaułek aż na rynek. Spokojne przejście zajmuje kilka minut.

<img src="docs/port.png" width="32%" alt="Molo w Salt Town"> <img src="docs/zaulek.png" width="32%" alt="Zombie w zaułku"> <img src="docs/rynek.png" width="32%" alt="Rynek i ratusz">

## Jak zagrać (Windows 11)

### Najprościej: gotowy plik, bez Godota

1. Weź plik `REKT-demo-windows.zip` z wątku projektu (nie ma go w repozytorium), rozpakuj i uruchom `REKT.exe`.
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
| E, Spacja, Enter | akcja, a podczas celowania strzał |
| Ctrl lub prawy przycisk myszy | celowanie (postać sama obraca się do wroga) |
| R | przeładowanie |
| Tab | ekwipunek |
| Esc | pauza |

Działa też pad. Gdy zombie chwyci, szybko naciskaj klawisze ruchu, żeby się wyrwać. W **Opcjach** można włączyć sterowanie nowoczesne (ruch względem kamery) i wyłączyć filtr CRT.

<details>
<summary>Podpowiedź: jak przejść demo</summary>

1. Na skrzyni obok kapitanatu portu leży dziennik i klucz do bramy.
2. Pod magazynem soli siedzi martwy doker. Ma rewolwer i naboje.
3. Otwórz bramę „SALT TOWN”, idź ulicą i skręć w prawo.
4. W zaułku czeka zombie. Wytrzymuje około sześciu strzałów.
5. Na rynku podejdź do drzwi kościoła.

</details>

## Decyzje, które podjąłem sam

To propozycje. Każdą można zmienić.

| Temat | Co wybrałem | Dlaczego |
| --- | --- | --- |
| Tła | Obrazy renderowane z góry w Blenderze, postacie 3D | Tak działał Resident Evil 2. Pozwala na dużo więcej szczegółów niż pełne 3D z Silent Hill. |
| Obraz | 320x240, proporcje 4:3, 15-bitowy kolor z ditheringiem, drgające wierzchołki | Parametry PlayStation 1. |
| Sterowanie | Domyślnie „czołgowe” | Tak jak w obu oryginałach. Przy stałych kamerach nie gubi kierunku po cięciu. |
| Czas akcji | Październik 1987 | Brak telefonów komórkowych, pasuje do klimatu. |
| Bohater | Bezimienny mężczyzna, szuka brata, który pracował w kopalni | Potrzebny był powód, żeby wejść do pustego miasta. |
| Motyw soli | Ludzie sypali sól pod drzwi, zombie ma na skórze solną skorupę, „coś było pod solą” | Rozwija Twój pomysł z kopalnią. |
| Broń | Rewolwer, 5 + 6 nabojów w porcie, 8 po walce | Walka jest do wygrania, ale amunicji nie wystarczy na marnowanie. |
| Śmierć | Powrót na początek portu albo ulicy | Demo jest krótkie, więc nie ma maszyny do pisania ani zapisów. |
| Zakończenie | Drzwi kościoła i bijący dzwon | Prowadzi do dalszej części: kościół, willa, kopalnia. |

Cała grafika, dźwięk i muzyka powstały na potrzeby tej gry ze skryptów w `tools/`. Jedyny zewnętrzny zasób to czcionka [Jersey 10](https://fonts.google.com/specimen/Jersey+10) na licencji SIL OFL (`assets/fonts/Jersey10-OFL.txt`).

## Co jest w środku

| Folder | Zawartość |
| --- | --- |
| `scripts/story.gd` | **Wszystkie teksty** i miejsca do zbadania. Najłatwiejsze miejsce do zmian. |
| `scripts/` | `main.gd` (przebieg gry), `world.gd` (kamery, tła, światło), `player.gd`, `zombie.gd`, `ui.gd` |
| `shaders/` | Wygląd PS1: postacie, tła z głębią, dithering i CRT |
| `assets/` | Gotowe tła, modele, dźwięki i ikony |
| `data/world.json` | Kamery, ich strefy, kolizje i światła. Plik generowany, nie edytuj ręcznie. |
| `tools/` | Skrypty, z których powstały zasoby |
| `tests/` | Bot, który sam przechodzi demo |

### Jak działają tła

Każde ujęcie ma obraz i mapę głębi. Gra odczytuje z niej odległość każdego piksela, dlatego postać 3D może schować się za beczką, która jest tylko częścią obrazka. Ujęcia z migoczącą lampą mają drugi wariant obrazu, z lampą zgaszoną.

### Zmiana miasteczka

Potrzebny jest Python 3.13:

```
pip install bpy pillow numpy OpenEXR
python tools/blender/render.py --cams rynek_gora --preview   # szybki podgląd jednego ujęcia
python tools/blender/render.py                               # wszystkie ujęcia, kilkanaście minut
python tools/check_cameras.py                                # czy gracz jest wszędzie widoczny
```

Budynki, rekwizyty i kamery opisuje `tools/blender/world.py`. Postacie i animacje: `characters.py`. Brama: `door.py`. Ikony: `items.py`. Dźwięk: `tools/audio/synth.py` (wymaga `ffmpeg`). Logo: `tools/ui/logo.py`.

### Test

```
godot --path . --fixed-fps 30 res://tests/playthrough.tscn -- --shots=zrzuty
godot --path . --fixed-fps 30 res://tests/playthrough.tscn -- --shots=zrzuty --menus
```

Bot przechodzi całe demo, od ekranu tytułowego do napisu końcowego, i zapisuje zrzuty ekranu. Wariant `--menus` sprawdza opcje, ekwipunek, śmierć i powrót do punktu kontrolnego.
