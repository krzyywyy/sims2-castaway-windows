# Przekazanie projektu dostępności Castaway na Windows

Projekt przygotowuje aplikację Windows x64 na podstawie lokalnego wydania PAL gry The Sims 2 Castaway. Logika gry pochodzi z programu PAL tłumaczonego statycznie przez `ps2-native-recomp`. Kod w tym repozytorium obsługuje integrację z Windows, odczyt stanu gry, klawiaturę, dostępność, budowanie i przygotowanie lokalnej instalacji. Po zbudowaniu standardowy start działa z katalogu `Gra Windows` i korzysta z przygotowanego `Data`. Implementacja poszczególnych mechanik rozgrywki pozostaje w kodzie gry ładowanym z lokalnych danych.

## Zawartość źródeł i pliki lokalne

| Ścieżka | Zastosowanie |
| --- | --- |
| `castaway.py`, `Zbuduj.cmd`, `Uruchom gre.cmd` | Przygotowanie zależności, kompilacja, instalacja, uruchomienie i test startu. |
| `native/` | Kod C++ dostępności, interfejsu Windows i integracji z konkretną rewizją PAL. |
| `patches/` | Kolejne zmiany nakładane na określoną rewizję `ps2-native-recomp`. |
| `localization/messages.json` | Tłumaczenia komunikatów projektu. Klucze są polskimi tekstami źródłowymi. |
| `docs/Help.html` | Angielski poradnik dla gracza. Instalator kopiuje go obok programu. |
| `accessibility/` | Historyczne narzędzie .NET do badania zrzutów obrazu PPM. Główna ścieżka dostępności jest w `native/`. |
| `diagnostics/` | Zachowane źródła lokalnych narzędzi badawczych i scenariusze. Pliki w `diagnostics/work/` odzwierciedlają swoje ścieżki względem `.work/`. [Instrukcja diagnostyki](../diagnostics/README.md) |
| `Gra Windows/Data/` | Dane importowane na komputerze osoby budującej projekt. Podkatalog `layer0` zawiera między innymi `SLES_549.03`, `DEFAULT.NGH` i archiwa `DATA`. |
| `Gra Windows/Saves/` | Lokalne zapisy gracza, konfiguracja klawiszy, szybkie stany i logi. Do testów używaj kopii lub osobnych zapisów. |
| `.work/` | Lokalny checkout upstreamu, narzędzia, pliki pośrednie, dane diagnostyczne, testy i artefakty generowane na podstawie gry. |

Paczka źródłowa jest przeznaczona do pracy nad kodem. Obraz płyty, oryginalne archiwa, plik startowy PAL, kod wygenerowany z tego pliku, nagrania programów VU, klient Windows i zapisy gracza mają lokalne ścieżki robocze. Zachowuj odniesienia do upstreamu i pliki wymagane przez jego warunki dystrybucji. Przed przekazaniem repozytorium sprawdź listę wszystkich śledzonych plików, także pliki ukryte i zawartość katalogów diagnostycznych.

## Budowanie z nowej kopii

Na Windows x64 przygotuj Pythona 3.11 lub nowszego, Git i `curl.exe` w `PATH`. Pierwszy build wymaga sieci. CMake i Ninja mogą pochodzić z `PATH`, z komponentów Visual Studio albo z wersji pobieranych przez skrypt. `castaway.py` określa wersje narzędzi i sumy SHA-256 ich archiwów. Standardowy build pobiera llvm-mingw, SDL2, wgpu-native, DirectX Shader Compiler i Prism. .NET 10 SDK jest potrzebny przy odrębnym budowaniu `accessibility/Castaway.Ocr.csproj`.

Do pierwszego budowania użyj własnego obrazu europejskiego wydania **SLES-54903, wersja 1.01**. `read_iso_program()` szuka `BOOT2` wskazującego `SLES_549.03`, sprawdza jego rozmiar i sumę SHA-256. Wartość oczekiwana przez projekt to `590ba37633cc1deee502e6e8269d10a30bf345c2ff7ec0ca5e92840b894151bd` dla pliku startowego. Inną wersję trzeba osobno zweryfikować przed dostosowaniem hooków i układów struktur.

```powershell
python -X utf8 castaway.py build --iso 'D:\Obrazy\Castaway-PAL.iso'
```

`Zbuduj.cmd` przekazuje dodatkowe parametry temu samemu podpoleceniu. Bez `--iso` skrypt wybiera przygotowany `Gra Windows/Data` z manifestem, a gdy go brakuje, wymaga dokładnie jednego `*.iso` w katalogu projektu. `--jobs` ustawia równoległość kompilacji. Przy problemach z pamięcią zacznij od `--jobs 2`.

Kolejność etapów w `castaway.py::build()`

1. Pobranie checkoutu `ps2-native-recomp` w rewizji `2a1cbfe7c355d5a3d6830810879b399868d760c1`, następnie nałożenie patchy w kolejności nazw. Pracuj nad zmianami w `patches/`. Stan checkoutu w `.work` można odtworzyć z tych plików.
2. Sprawdzenie obrazu lub przygotowanych danych, pobranie zależności i zbudowanie `eerecomp.exe`.
3. Generacja C++ z lokalnego programu PAL do `.work/generated-pal/`. `native/entries.txt` podaje dodatkowe punkty wejścia, `native/probes.txt` punkty obserwacji. Znacznik `.input` uwzględnia skrót programu, generatora i obu list.
4. Opcjonalne przetwarzanie lokalnych nagrań VU przez `vurecomp`. Skrypt pomija ten etap przy pustych `.work/vu-recordings/vu1/` i `.work/vu-recordings/vu0/`. Wpływ odtworzenia całej rozgrywki bez wcześniej wygenerowanych tabel VU wymaga osobnego sprawdzenia. Upstream opisuje zbieranie lokalnych danych we własnym środowisku testowym. [Dokumentacja VU przypiętej rewizji](https://github.com/exoteric33/ps2-native-recomp/blob/2a1cbfe7c355d5a3d6830810879b399868d760c1/docs/vu0-native.md)
5. Generacja `castaway_messages.inc` na podstawie JSON, konfiguracja CMake z `PS2_GENERATED` i `CASTAWAY_ACCESSIBILITY_DIR`, a następnie budowa `ps2run.exe`.
6. Import i weryfikacja plików z obrazu do `Gra Windows/Data`, skopiowanie DLL, plików licencyjnych zależności i instrukcji HTML oraz instalacja programu `The Sims 2 - Bezludna Wyspa.exe`.

Po budowaniu włącz NVDA i uruchom `Uruchom gre.cmd` lub `python -X utf8 castaway.py play`. Instalacja znajduje biblioteki i dane względem programu. Nazwa okna zaczyna się po angielsku, a po odczytaniu ważnego identyfikatora gry przyjmuje język wybrany w grze.

## Wewnętrzne ścieżki wykonania

### Odczyt i sterowanie

- `native/pal_memory.hpp` sprawdza dostęp do pamięci PAL oraz przekształca tekst UTF-16 gry na UTF-8. Adresy i przesunięcia w `native/ui.cpp` i `native/world.cpp` odnoszą się do konkretnej rewizji. Sprawdzaj ważność wskaźników dla rozruchu, ładowania i zmiany lokacji.
- `native/ui.cpp` rozpoznaje ekran z hooków i danych gry. `observe()` zbiera tekst i stan, `read()` obsługuje jawny odczyt F6, `announcement()` publikuje zmianę focusu, a `menu_key()` i powiązane metody obsługują sterowanie zależne od ekranu. Obejmuje menu główne, kreator Sima i załogi, pauzę, plany, wyposażenie, dialogi, mapę, gotowanie i napisy końcowe.
- `native/world.cpp` zbiera cele, odczytuje dostępność akcji, aktualizuje wybór i prowadzenie. `ScanScope::location` służy do przeglądania całej bieżącej lokacji, a `ScanScope::interaction` pomaga znaleźć cel w zasięgu. E otwiera listę czynności wybranego obiektu, a dostępność pozycji pochodzi z aktywnego Sima i gry. Zmiana lokacji, zniknięcie celu i przejście do menu wpływają na aktualność wyboru.
- Istotne wejścia w `world.cpp` to `step()`, `refresh()`, `command()`, `interaction_key()`, `poll_announcement()` i `steer_pad()`. Właściwe odczyty i wywołania funkcji gry przechodzą przez hooki na wątku symulacji. Stan współdzielony ze zdarzeniami SDL jest chroniony między innymi przez `scanner.mutex`. Utrzymuj istniejącą kolejność publikowania zdarzeń i kontroli aktualności celów.
- Logika umieszczania w `native/ui.cpp` i `native/world.cpp` uwzględnia rozmiar i orientację przedmiotu, wynik walidatora gry, przejścia i obszar szałasu. `hut_recipes.hpp` przechowuje identyfikatory oraz względne położenia części potrzebne do rozpoznania zgrupowanych szałasów. Home przeszukuje pola, a wybór obszaru przez Page Up i Page Down zawęża wyszukiwanie do wskazanego wnętrza.

### Mowa, lokalizacja i grafika interfejsu

- `native/accessibility.cpp` otwiera backend `NVDA` przez Prism. `speak()` przekazuje komunikat przez `prism_backend_output()`, tłumi identyczny kolejny tekst i sprawdza pierwszoplanowe okno oraz aktywny pulpit Windows. Powtórzenie pod F7 omija tłumienie duplikatu. Do badania pominiętych komunikatów porównaj fokus menu, tekst przekazany do `speak()` i wynik Prism.
- `native/locale.cpp` wybiera zestaw 13 języków na podstawie identyfikatora gry. Tytuł zachowuje ostatni prawidłowy język podczas przejściowego braku identyfikatora. Aktywne menu używa etykiet gry i przetłumaczonych komunikatów projektu. Dodając klucz do `localization/messages.json`, podaj 12 niepustych tłumaczeń, zachowaj symbole formatu, a polski tekst wpisz jako klucz.
- `native/pc_display.cpp` i `native/pc_keycaps.cpp` obsługują tekst warstwy PC, klawisze przypisane przez użytkownika i podmianę oznaczeń przycisków. Gdy poprawiasz skrót, sprawdź mapowanie klawisza, etykietę w grze, odczyt NVDA, tytuł okna i pomoc.
- `patches/12-localized-window-title.patch` porównuje gotowy tytuł przed wywołaniem `SDL_SetWindowTitle()`. Zachowaj to porównanie przy zmianach tytułu, ponieważ Windows przedstawia tytuł jako nazwę okna dla NVDA.

## Mapa patchy

| Patch | Obszar |
| --- | --- |
| `01-accessibility` | Integracja modułów, Prism, hooki stanu i wpięcie w hosta. |
| `02-stable-window-title`, `12-localized-window-title` | Stabilna nazwa okna i zmiana po wyborze języka. |
| `03-windows-game-folder` | Standardowy start z katalogu klienta z plikami `Data` i `Saves`. |
| `04-keyboard-interface` | Sterowanie klawiaturą i podpowiedzi zależne od kontekstu. |
| `05-direct-audio` | Dźwięk w oryginalnym tempie, przygotowanie grafiki, lokalizacja i interfejs klawiszy PC. |
| `06-interaction-menu` | Menu czynności pokazywane w zasięgu obiektu. |
| `07-responsive-input` | Przetwarzanie wejścia, rytm pętli okna i odzyskiwanie zapasu audio po przerwach. |
| `08-scanner-categories` | Zmiana kategorii skanera od strony obsługi klawiszy. |
| `09-placement-confirmation`, `10-placement-shelters` | Potwierdzanie umieszczania i wybór wnętrza. |
| `11-independent-save-slots` | Osobne zapisy, kontrola aliasów, obsługa wersji stanów i test `ps2savetest`. |

Aktualny kod hosta powstaje po nałożeniu całej serii, więc przy zmianie okna lub sterowania czytaj także późniejsze patche. Utrzymuj patch jako zmianę względem stanu po poprzednich patchach i sprawdzaj zastosowanie całej serii na czystym checkoutcie.

## Diagnostyka i weryfikacja

Przygotowany build sprawdzisz przez `python -X utf8 castaway.py smoke --frames 900`. Test uruchamia klienta w tle i sprawdza w `.work/test/castaway.log`, czy dotarł do limitu klatek. Używa osobnego katalogu roboczego i osobnych plików zapisu. Test startu sprawdza punkt wejścia, instalację i postęp wykonywania. Pokrycie NVDA i rozgrywki dają osobne scenariusze poniżej.

Podczas przygotowania przekazania wszystkie 12 patchy zastosowano od przypiętego commitu upstreamu. Każdy śledzony plik uzyskanej kopii był identyczny z plikiem z lokalnego checkoutu po patchach. Istniejący lokalny build przeszedł `python -X utf8 castaway.py smoke --frames 300`. Lokalny `ps2savetest` zakończył 94 z 94 sprawdzeń powodzeniem. Weryfikacja czystej kompilacji od zera, pełnego przejścia z NVDA i pracy bez poprzednich nagrań VU pozostaje do wykonania na lokalnych danych gry.

```powershell
cmake --build .work/native-build --target ps2savetest
& .\.work\native-build\ps2savetest.exe .\.work\save-test
```

Do testu slotów użyj tego samego CMake co dla bieżącego katalogu budowania. Oczekiwany wynik testu to `save files: 94 of 94 checks passed, 0 failed`. W interfejsie sprawdź dodatkowo utworzenie dwóch rozróżnialnych zapisów i wczytanie obu po ponownym uruchomieniu. Domyślne ścieżki to `Saves/zapis.dat` i `Saves/zapis-2.dat`. Pliki szybkich stanów z F5/F8 mają odrębny katalog `Saves/states`.

| Obszar | Stan w kodzie oraz test odbiorczy |
| --- | --- |
| Uruchomienie i tytuł okna | Zaobserwuj w NVDA nazwę przy focusie. Wybierz inny język, wróć na pulpit i ponownie ustaw focus na grze. Dostępny tytuł składa się z nazwy gry i skrótów. |
| Menu i komunikaty | Odtwórz szybkie przechodzenie strzałkami przez języki, menu główne, pauzę, plany, ekwipunek i komunikaty samouczka. F6 ma odczytać bieżący ekran, a F7 powtórzyć ostatnią wypowiedź. |
| Kreator i postęp | Wprowadź imię i nazwisko, zmień wygląd i wybierz członka załogi. Na wyspie sprawdź potrzeby pod F4, zbiory, cele, mapę i przejście do innej lokacji. |
| Skaner i interakcja | Wczytaj grę, przejdź kategorie przez Ctrl z Page Up lub Page Down, a cele przez same klawisze Page. Sprawdź matę wyjętą z wyposażenia, odległy cel i nowe przejście. Użyj Home, End z W, Delete i E. Przy wyjściu sprawdź osobno czynność sąsiedniego obiektu i podróż. |
| Układanie | Postaw szałas od kilku różnych pozycji, a następnie łóżko i stół w wybranym wnętrzu. Sprawdź Home, zmianę obszaru, obrót, Enter, komunikat o zajętym polu i ochronę przejścia. Po budowie sprawdź pojedynczą pozycję szałasu w Budowlach i dostępne naprawy w Wymagających uwagi. |
| Przepisy i zakończenia | Sprawdź rozróżnienie między katalogiem planów i przepisem dostępnym na konkretnym stanowisku. Przeprowadź lokalną próbę zakończeń przez SOS i katamaran, a osobno próbę zdobycia skarbu. Kroki opisuje `docs/Help.html`. |
| Dźwięk | Użyj kilku minut gry i rzeczywistego wyjścia audio. Zmierz reakcję, przerwy oraz zmianę tempa przy ruchu, zmianie lokacji i otwieraniu menu. Bezpośrednie odtwarzanie ma bufor i adaptuje zapas do urządzenia oraz przerw producenta. |

Wynik testu zapisuj wraz z rewizją, językiem gry, użytym zapisem, trybem uruchomienia i zakresem czynności. Odsłuchanie pozwala ocenić kolejność, kompletność i czas wypowiedzi. Status wywołania Prism pomaga potwierdzić, które komunikaty dotarły do backendu NVDA.

Dla ukierunkowanego logowania ustaw przed uruchomieniem procesu w PowerShell `CASTAWAY_ACCESSIBILITY_LOG=1`, `CASTAWAY_UI_TRACE=1` albo `CASTAWAY_WORLD_TRACE=1`, używając składni `$env:NAZWA = '1'`. Log Prism zawiera `[prism] NVDA status=0` po udanym odwołaniu do backendu. Logi UI i świata są szczegółowe, więc do pomiarów opóźnień uruchom także próbę ze standardowymi ustawieniami. `PS2_HITCH_LOG` przyjmuje próg czasu w milisekundach, a `PS2_AUDIO_DUMP` wskazuje ścieżkę wyjściową do lokalnej diagnostyki audio.
