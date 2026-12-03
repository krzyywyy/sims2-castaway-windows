# The Sims 2: Bezludna Wyspa na Windows

Projekt dodaje obsługę klawiatury i NVDA przez Prism do rekompilacji The Sims 2: Castaway dla Windows x64. Obejmuje skaner całej lokacji, nawigację do celów, menu czynności, odczyt kreatora i ekranów gry, dostępne plany i budowanie oraz dwa niezależne sloty zapisu.

Repozytorium zawiera kod projektu, poprawki, tłumaczenia komunikatów i dokumentację. Do pierwszego budowania przygotuj własny obraz wydania PS2 PAL `SLES-54903` w wersji 1.01. Skrypt importuje pliki do `Gra Windows/Data` i lokalnie rekompiluje kod z obrazu. Po zbudowaniu program używa przygotowanego katalogu `Data`. [Przypięta rewizja ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp/tree/2a1cbfe7c355d5a3d6830810879b399868d760c1)

[Dokumentacja przekazania dla programisty lub AI](docs/AI_HANDOFF.md) opisuje moduły, zależności, przebieg budowania i zakres weryfikacji. [Angielski poradnik gry](docs/Help.html) opisuje sterowanie i przejście gry.

## Uruchamianie

Włącz NVDA i otwórz `Gra Windows/The Sims 2 - Bezludna Wyspa.exe`. Możesz też wybrać `Uruchom gre.cmd`. Do gry wystarczy przygotowany katalog `Gra Windows` z programem i plikami danych.

Angielski poradnik znajduje się w pliku `Help.html` obok programu gry. [Poradnik HTML](docs/Help.html)

Na ekranie wyboru języka F6 odczytuje aktualną pozycję. Strzałki w górę i w dół zmieniają język, a Enter go zatwierdza. Na ekranie tytułowym Escape otwiera menu główne. Strzałki w górę i w dół przechodzą przez wszystkie jego pozycje.

| Klawisz | Działanie |
| --- | --- |
| F1 | Otwórz menu ustawień lub wznów grę. |
| Shift + F1 | Odczytaj skróty bieżącego ekranu. |
| F3 | Odśwież skaner całej bieżącej lokacji. |
| F4 | Odczytaj nazwę miejsca, godzinę, natężenie deszczu, poziomy odblokowanych potrzeb aktywnego Sima i stan kolejki czynności. |
| F5 i F8 | Zapisz i wczytaj szybki zapis. |
| F6 | Odczytaj bieżący ekran gry. W menu ustawień powtórz komunikat. |
| F7 | Powtórz ostatni komunikat NVDA. |
| Page Up i Page Down | Wybierz poprzednią lub następną pozycję skanera. |
| Ctrl + Page Up i Ctrl + Page Down | Zmień kategorię skanera. |
| Home | Dojdź do wybranego celu. Ręczny ruch przerywa dojście. |
| End | Ustaw kamerę na celu. W prowadzi Sima do celu. Ponowne End zwalnia blokadę. |
| Delete | Przenieś Sima na wolne pole w zasięgu wybranego celu. |
| Ctrl + Delete | Spróbuj przenieść Sima na inne wolne pole przy tym samym celu. |
| E lub F10 | Otwórz menu czynności przy celu w zasięgu. |
| Strzałki | Zmień wybór w menu. |
| Enter lub Spacja | Potwierdź wybór w menu czynności i w pozostałych menu gry. |
| Escape | Otwórz pauzę lub wróć z bieżącego menu. |
| I | Otwórz szybkie wyposażenie. Podczas gotowania usuń składnik. |
| Tab i Shift + Tab | Przełącz zakładki wyposażenia, mapy i zbiorów. |
| Z | Pokaż szczegóły lub czynności dostępne na danym ekranie. |
| F | Przytrzymaj w rozgrywce, aby przyspieszyć czas. W trybie układania naciśnij, aby obrócić trzymany przedmiot. |
| Q i R | Przełącz aktywnego Sima, gdy w grupie jest kilka postaci. |
| W, A, S, D | Poruszaj Simem. W trybie układania przesuń kursor. |
| U, J, K, L | Poruszaj kamerą. |

Klawisze ruchu, potwierdzania i pozostałych poleceń gry można zmienić w **Zmień klawisze** pod F1. NVDA używa aktualnych przypisań w podpowiedziach gry. Zwykłe zapisy trafiają do `Gra Windows/Saves/zapis.dat` i `Gra Windows/Saves/zapis-2.dat`. Szybkie zapisy trafiają do `Gra Windows/Saves/states/`, a dzienniki do `Gra Windows/Saves/logs/`.

Aby utworzyć zwykły zapis, w dolnym rzędzie pauzy wybierz **Zapisz / Wyjdź**, potem **Zapisz**. Strzałkami wybierz **Plik zapisów 1** lub **Plik zapisów 2** i naciśnij Enter. Przy pierwszym użyciu pustego slotu gra może poprosić o przygotowanie pliku. Aby wczytać zapis, wybierz **Kontynuuj grę** w menu głównym i wskaż slot.

## Skaner

W rozgrywce naciśnij Page Down. Skaner od razu obejmuje całą bieżącą lokację. Ctrl z Page Up lub Page Down przełącza między kategoriami, w których są dostępne cele. Odległość jest podana w polach, a godzina wskazuje kierunek względem kamery.

- **Budowle** pokazują szałasy z gotowym dachem jako pojedyncze pozycje oraz samodzielne elementy, takie jak dachy i ściany.
- **Wymagające uwagi** pokazują dostępne prace budowy i naprawy. Skaner odczytuje czynność i prowadzi do części, przy której da się ją wykonać.
- **Meble i stanowiska** obejmują łóżka, maty do spania, ławki robocze, kuźnię i paleniska.
- **Rośliny i jedzenie** obejmują drzewa, krzewy, warzywa, owoce i gotowe posiłki.
- **Surowce** obejmują między innymi drewno z morza, złoża gliny i rudy.
- **Simowie**, **Zwierzęta** i **Przejścia** mają własne kategorie. Do **Obiektów** trafiają pozostałe przedmioty oraz drzwi szałasu z własnymi dostępnymi czynnościami.

Wybierz cel. Home prowadzi do niego, a Delete przenosi Sima na pole w zasięgu. Po dotarciu naciśnij E, aby otworzyć listę czynności. Strzałki zmieniają wybór, Enter lub Spacja zatwierdza, a Escape zamyka menu. NVDA odczytuje nazwę celu, wybraną pozycję i jej numer. F6 odczytuje całą listę.

Możesz też podejść samodzielnie. Gdy skaner nie ma wybranego celu, E korzysta z celu wskazanego przez grę lub z najbliższego celu w zasięgu. Menu pokazuje czynności dostępne dla Sima w danej chwili, na przykład **Śpij** przy łóżku.

W menu czynności rośliny NVDA podaje pozostały zapas, jeśli gra udostępnia licznik. W trakcie zbierania odczytuje liczbę zebranych sztuk i pozostały zapas. Przy wydobywaniu rudy, piasku lub gliny odczytuje liczbę sztuk dodanych do wyposażenia. Odczytuje też ikonę potrzeby, gdy gra sygnalizuje nią przerwanie czynności.

NVDA ogłasza wynik podniesienia hieroglifów i Korony Lamy po zakończeniu czynności. Po komunikacie **Nie podniesiono** użyj Ctrl + Delete. Następnie ponownie wybierz podniesienie w menu czynności.

W kategorii **Przejścia** znajdziesz dostępne wyjścia z bieżącej lokacji. W zasięgu wyjścia otwórz menu klawiszem E i zatwierdź **Przejdź**. Po wczytaniu lokacji NVDA odczytuje jej nazwę.

Po naprawie kuźni skaner na **Plaży z przystanią** pokazuje przejście na **Kryształową Wyspę**. Wybierz je w kategorii **Przejścia** i użyj Home lub Delete. W zasięgu otwórz menu i zatwierdź **Przejdź**.

Z **Północnej plaży wulkanicznej** możesz w ten sam sposób wejść do **Zatoki przyboju**. W **Prastarym teatrze** znajdź **Platformę ceremonialną**, podejdź i wybierz z jej menu **Eksploruj**. Po udanym skoku gra przeniesie Sima do zatoki, a NVDA odczyta wiadomość o fragmencie mapy.

## Odczyt ekranu

NVDA ogłasza wybór w kreatorze postaci i załogi, menu pauzy, kategoriach planów i wyposażeniu. Odczytuje również komunikaty samouczka, przyciski dialogów i nazwę wybranej lokacji na mapie. F6 odczytuje szczegóły bieżącego ekranu. Skaner, menu ustawień i komunikaty dostępności korzystają z tego samego języka co gra. Obsługiwane są wszystkie 13 języków wydania PAL. Mowę i brajl przekazuje do NVDA biblioteka Prism. [Prism](https://github.com/ethindp/prism)

F6 pobiera tekst z bieżącego menu lub komunikatu gry. Podczas sterowania Simem odczytuje stan Sima, jeśli nie ma otwartego menu ani komunikatu. Podpowiedzi używają klawiszy, a komunikaty zapisu dotyczą plików.

Muzyka, efekty i głos odtwarzają się w oryginalnym tempie. Gra przygotowuje programy graficzne podczas startu, a dźwięk utrzymuje osobną kolejkę odtwarzania. Rzeczywisty czas dotarcia dźwięku do słuchawek zależy także od urządzenia i sterownika Windows.

Gdy kreator poprosi o imię lub nazwisko, wpisz je na klawiaturze. Enter zatwierdza pole, Backspace kasuje znak, a Escape wraca. Wpisane litery są odczytywane jako zawartość pola.

W wierszu **Płeć** wybierz wartość lewą lub prawą strzałką i zatwierdź Enterem. NVDA odczyta zatwierdzoną wartość.

W menu **Sylwetka** strzałki w lewo i w prawo zmieniają odcień skóry lub budowę ciała. NVDA podaje opis i numer wariantu.

W menu **Zmień tułów** i **Zmień głowę** strzałki w górę i w dół wybierają cechę, a lewa i prawa zmieniają jej ustawienie. NVDA podaje ustawienie w procentach.

W siatce wyglądu NVDA podaje kategorię i numer wariantu. W kreatorze odczytuje też opisy fryzur, zarostu, stroju i dodatków. Strzałki zmieniają pole, Enter potwierdza wybór, a Escape wraca do kategorii. **Brak tego elementu** oznacza wybór bez danej części stroju lub dodatku.

Gdy gra pokaże wybór członka załogi, NVDA odczyta jego imię, nazwisko i pozycję na liście. Lewa i prawa strzałka zmieniają Sima, a Enter zatwierdza wybór. Gra zapyta o potwierdzenie postaci oraz o zapis przed rozpoczęciem. Po rozpoczęciu nowej gry NVDA opisze scenę na żaglówce i poda nazwę pierwszej lokacji.

W pauzie strzałki w górę i w dół zmieniają rząd ikon. W dzienniku **Cele** strzałki w lewo i w prawo przewijają strony. NVDA czyta tekst celów i oznaczenia wykonania.

W zakładce **Związki** w **Informacjach osobistych** NVDA podaje imię lub nazwę postaci, stopień znajomości i wartość relacji.

W **Zbiorach** Tab i Shift + Tab przełączają między hieroglifami i mapą skarbu. NVDA podaje liczbę odnalezionych fragmentów. Po skompletowaniu zbioru F6 odczytuje też jego opis.

W menu **Opcje gry** F6 odczytuje wszystkie poziomy głośności. Strzałki w górę i w dół wybierają suwak, a lewa i prawa zmieniają jego wartość. NVDA podaje nazwę wybranego ustawienia i poziom w procentach.

W menu głównym wybierz strzałkami **Autorzy gry** i zatwierdź wybór. F6 odczytuje bieżącą część napisów, Page Up i Page Down pozwalają przejrzeć 20 części, a Escape wraca do menu.

Na **Mapie wyspy** Page Up i Page Down wybierają odkryte miejsca dostępne do podróży. NVDA podaje nazwę i czas dotarcia. Tab i Shift + Tab przełączają między odkrytymi wyspami, a Enter zatwierdza podróż.

W pauzie **Plany** otwierają kategorie przepisów. Strzałki zmieniają pozycję, a Enter otwiera kategorię lub wybiera przepis. NVDA podaje wymagane stanowiska i narzędzia, posiadaną i potrzebną ilość materiałów oraz poziomy umiejętności. W trybie układania F6 odczytuje, czy gra zaakceptuje wskazane miejsce, oraz współrzędne pola. Domyślnie W, A, S i D przesuwają kursor. Home szuka wolnego pola, zaczynając w pobliżu podglądu i Sima. Przy ustawianiu wyposażenia użyj Page Up lub Page Down, żeby wybrać wnętrze ukończonego szałasu albo całą lokację. Home szuka wtedy w wybranym obszarze, a Enter zatwierdza miejsce.

Jeśli NVDA zgłosi, że pole jest w przejściu, użyj Home, aby znaleźć inne miejsce. Do stanowiska, które już stoi przy wyjściu, możesz dojść skanerem i użyć jego menu czynności.

W szybkim wyposażeniu otwieranym klawiszem I strzałki zmieniają wybrane pole. Tab i Shift + Tab przełączają kategorie. NVDA podaje nazwę przedmiotu i liczbę sztuk, gdy gra udostępnia tę liczbę. Aby odpocząć, wybierz **Matę do spania** i zatwierdź Enterem. Otwórz menu maty i wybierz **Śpij na ziemi**. F4 pozwala sprawdzić poziom energii podczas snu.

Gdy mata jest gotowa do użycia, wybierz w jej menu **Ćwicz jogę**, aby rozwijać kondycję. Poziomy umiejętności znajdziesz w **Informacjach osobistych** w pauzie.

Pełne **Wyposażenie** jest dostępne w pauzie. Zawiera zakładkę **Materiały** z ilościami surowców i zakładkę **Inne obiekty** z przedmiotami, które można ustawić w świecie gry. Narzędzi można użyć z obu menu wyposażenia.

Po ustawieniu przedmiotu z pełnego wyposażenia pojawi się **Tryb chwytania**. Naciśnij kolejno Escape, aby wrócić przez wyposażenie i pauzę do rozgrywki. Podejdź do ustawionej **Grzechotki**, otwórz jej menu i wybierz **Odtwarzaj muzykę**. F4 odczytuje poziom zabawy podczas gry na instrumencie.

Po wybraniu **Papieru toaletowego** w narzędziach otwórz jego menu i wybierz **Użyj papieru toaletowego**. F4 podaje poziom pęcherza i pozostałych odblokowanych potrzeb.

Na Zachodniej plaży możesz podnieść **Konchę**. Skaner oznaczy ją jako przedmiot trzymany w ręku. W jej menu wybierz **Zadmij**, aby podnieść poziom zabawy.

Podczas łowienia włócznią NVDA ogłasza wyskok ryby. W menu ławicy wybierz **Dźgnij rybę**, aby przygotować uderzenie przy najbliższej okazji. Po rozpaleniu paleniska wybierz w jego menu **Przygotuj posiłek**. Spacja otwiera listę składników lub dodaje wybrany składnik, a Enter w menu **Wybrane składniki** zatwierdza posiłek.

W menu wędki wybierz **Wędkuj**. Gdy żyłka jest zarzucona, E otwiera menu przygotowania lub anulowania zwinięcia. Możesz też nacisnąć Spację po komunikacie o braniu, aby zwinąć żyłkę ręcznie. NVDA ogłosi wynik.

Gdy posiłek jest gotowy, wybierz obiekt **Jedzenie**. Otwórz jego menu i zatwierdź **Jedz** lub **Pij**. Jeśli Sim nadal trzyma naczynie, wybierz **Upuść**. Poziom pożywienia sprawdzisz klawiszem F4.

## Zakończenie przez SOS

Podnieś **Radiostację samolotową** w lokacji **Wyspa rozbitego samolotu** oraz **Nadajnik** w **Dżungli południowej rzeki**. Użyj przy obu przedmiotach czynności **Włóż do wyposażenia**.

Z **Wnętrza świątyni** możesz dotrzeć na **Szczyt wulkanu** za pomocą polecenia **Eksploruj** przy **Ukrytych schodach**. Na szczycie otwórz **Wyposażenie** w pauzie, wybierz **Inne obiekty** i umieść **Radiostację samolotową**. W trybie układania Home znajdzie wolne pole, a Enter potwierdzi ustawienie.

Wróć do rozgrywki i w menu radiostacji wybierz **Napraw nadajnik**. Po naprawie wybierz z tego samego menu **Wyślij SOS**. NVDA odczyta komunikat o ratunku. **Tak** pozwala wrócić na wyspę, a **Nie** otwiera napisy końcowe.

## Zakończenie przez katamaran

Napraw kuźnię i wykonaj **Metalową siekierę**. Na **Widoku na wulkan** zbierz drewno sandałowe. Sprawdzona trasa obejmuje wejście do **Gorącego źródła**, a potem przejście przez **Północną dżunglę wulkaniczną** na **Północną plażę wulkaniczną**.

Na plaży znajdź **Prastarą przystań**, podejdź i wybierz w jej menu **Zbuduj katamaran**. NVDA odczyta wymaganą kondycję oraz ilości miękkiego drewna, twardego drewna, drewna sandałowca, bawełny i liny. Potwierdź budowę Enterem, gdy przepis jest dostępny.

Po budowie podejdź do **Katamaranu** i wybierz z jego menu **Ucieknij z wyspy**. Po wypłynięciu NVDA odczyta komunikat końcowy i wybór powrotu na wyspę.

## Skarb Brodatego

Po zebraniu dziewięciu fragmentów użyj **Ławki roboczej**. W kategorii **Plany obiektów rekreacyjnych** wybierz **Mapę skarbu Brodatego** i wykonaj ją po spełnieniu wymagań. Na **Zachodniej plaży** wybierz **Badaj** przy **Dziwnym głazie**. Gdy pojawi się **Tunel na plaży**, wybierz przy nim **Eksploruj**.

W **Jaskini piratów** wybierz **Skrzynię ze skarbem Brodatego**. Naciśnij Home albo zablokuj kamerę klawiszem End i przytrzymaj W. Trasa prowadzi wokół uskoku. W zasięgu skrzyni otwórz menu i zatwierdź **Otwórz**. Możesz też dotrzeć do skrzyni klawiszem Delete. Gra przyzna miecz i strój pirata.

## Budowanie

Podstawowe wymagania to Windows x64, Python 3.11 lub nowszy, Git, systemowy `curl.exe`, dostęp do sieci do pobrania zależności oraz lokalny obraz płyty PAL. CMake i Ninja mogą pochodzić z `PATH`, Visual Studio albo z pobrania przez skrypt. Pozostałe narzędzia i biblioteki mają wersje oraz sumy kontrolne określone w `castaway.py`. .NET 10 SDK jest potrzebny tylko do opcjonalnego, starszego projektu w `accessibility/`.

```powershell
.\Zbuduj.cmd --iso "D:\Gry\Castaway-PAL.iso"
```

Ścieżka w przykładzie wskazuje lokalny obraz. Kolejne budowania można uruchomić przez `Zbuduj.cmd` bez `--iso`, jeśli `Gra Windows/Data` zawiera już zaimportowane i sprawdzone dane.

To polecenie sprawdza start gotowej gry w tle. Używa osobnego pliku zapisów testowych.

```powershell
python -X utf8 castaway.py smoke
```

Moduły w `native/` odczytują stan i komunikaty gry, a następnie przekazują tekst do NVDA. Zmiany programu Windows oraz obsługi klawiatury są w `patches/`.

Informacje o kodzie zewnętrznym używanym w poprawkach są w [notach o zależnościach](docs/THIRD_PARTY_NOTICES.md).
