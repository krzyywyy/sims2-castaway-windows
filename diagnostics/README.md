# Narzędzia diagnostyczne

`work/` zawiera zachowane skrypty testowe i scenariusze z prac nad wersją Windows. Zachowuje układ katalogu `.work/`, ponieważ skrypty wyznaczają położenie kodu, kompilacji i danych na podstawie tej ścieżki.

Uruchamiaj je z katalogu projektu. Poniższe polecenia przywracają robocze ścieżki w świeżej kopii repozytorium po opisanym w README zbudowaniu gry.

```powershell
New-Item -ItemType Directory -Force .work | Out-Null
Copy-Item -Path 'diagnostics/work/*' -Destination .work -Recurse
```

- `work/investigation/*_regression.py` obejmuje między innymi menu i plany, tytuł okna, sloty zapisu, skaner, interakcje przy przejściach oraz ustawianie mebli w szałasach.
- `work/investigation/build_background_driver.py` i `background_driver.inc` budują narzędzie do odtwarzania scenariuszy `.plan` w tle. Punktem odniesienia jest lokalna, zgodna kompilacja w `.work/native-build`.
- `work/investigation/pc_keyboard_win32.py`, `pc_wasapi.py` i `pc_performance.py` służą do badań klawiatury, dźwięku i wydajności na Windows.
- `work/investigation/pal.py` wymaga `capstone`. Skrypty analizujące obrazy takie jak `frame.py` i `snapshot_series.py` używają `Pillow`. Te pakiety są opcjonalne dla budowania gry.

Skrypty powstawały dla kolejnych wersji projektu. Przed uruchomieniem sprawdź ich argumenty i zastąp ścieżki do lokalnych wejść. Część scenariuszy wymaga testowego zapisu z konkretną lokacją, językiem lub stanem gry. Testy klawiatury Win32 mogą używać aktywnego okna. Zacznij od testu startu opisanego w głównym README, a scenariusze z zapisami uruchamiaj na kopiach testowych.
