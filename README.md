# Chełmek EXPLORE

[Otwórz grę na GitHub Pages](https://amadii90210-dev.github.io/Miasto-Che-mek-/) · [Repozytorium GitHub](https://github.com/amadii90210-dev/Miasto-Che-mek-)

## Wersja finalna

Wersją docelową jest gra ze zrzutu przekazanego przez właściciela: Chełmek Explore, menu i świat 3D z Neo, Wonder Woman i Iron Manem, pojazdami, mapą Chełmka oraz HUD-em. Właściwy artefakt znajduje się w katalogu `dist/`. Został porównany z archiwum dostarczonym przez właściciela; `index.html` oraz główne hashowane bundle odpowiadały mu bajt po bajcie.

Nie używaj zagnieżdżonego projektu spacerowego z avatarami Maja/Olek/Rysiek jako zamiennika tej wersji. Był to osobny wariant i nie był źródłem aktualnego buildu.

## Status źródeł

Repozytorium i dostarczone archiwum nie zawierały czytelnych oryginalnych źródeł odpowiadających obecnemu buildowi ani source maps. `dist/assets/*.js` to skompilowane moduły Vite/Three.js. Dlatego obecne `dist/` pozostaje zweryfikowanym artefaktem produkcyjnym, a nie wynikiem ponownego builda z odzyskanych źródeł. Nie należy nadpisywać go uproszczoną rekonstrukcją ani traktować dekompilacji bundle’a jako oryginalnego kodu. Szczegóły audytu i proponowana struktura źródeł są w [`SOURCE_REBUILD_PLAN_PL.md`](SOURCE_REBUILD_PLAN_PL.md).

Czytelna poprawka układu ekranu wyboru postaci znajduje się w [`dist/assets/chelmek-layout-fix.css`](dist/assets/chelmek-layout-fix.css) i jest dołączona z `dist/index.html`. Utrzymuje przycisk rozpoczęcia gry w zasięgu na niskich viewportach oraz zapobiega zasłanianiu go przez opcjonalne okno YouTube. Service worker uwzględnia plik w precache, a walidator porównuje jego rewizję z zawartością.

W odpowiedzi na zgłoszenie geometrii dodano kontrolowany hotfix do produkcyjnego `dist/`: korektę miterów chodników, dopasowanie wysokości przejść do terenu, siedem brakujących punktów zebr wyliczonych z przecięć linii OSM z jezdniami oraz łagodniejsze limity upraszczania modeli pojazdów. Odtwarza go [`scripts/apply_final_artifact_hotfixes.py`](scripts/apply_final_artifact_hotfixes.py); skrypt ma asercje dla konkretnego buildu i aktualizuje rewizje Workbox. To nadal zmiana skompilowanego artefaktu, nie odzyskane ani nowe źródła gry. Po odzyskaniu oryginalnego projektu należy przenieść poprawki do źródeł i wykonać normalny build.

W tym samym skrypcie dodano model 3D komina w lokalizacji Kolonii Fabrycznej Baty, oparty na istniejącym w `dist/assets/` zdjęciu ceglanej elewacji. Model ma zwężany trzon, kamienne opaski, otwór wylotowy i animowany dym. Link do specyfikacji technicznej nie był dostępny podczas przygotowania zmiany, więc proporcje są wizualnym przybliżeniem, a nie zweryfikowanym odwzorowaniem wymiarów komina.

Dodatkowo patcher deterministycznie rozmieścił 72 ławki i skrzynki pocztowe przy posesjach, 29 pojemników na odpady oraz 12 punktów recyklingu. Nowe punkty są wybierane w pobliżu budynków mieszkalnych i z dala od jezdni, wejść oraz istniejących obiektów; pojemniki i ławki mają również sprawdzony dostęp do pozostałych punktów mapy. To rozszerzenie używa istniejącego systemu propsów i modeli GLB, bez nowych zależności ani ciężkiej geometrii.

## Publikacja

GitHub Actions publikuje wyłącznie sprawdzony katalog `dist/`. Przed uploadem workflow weryfikuje pliki referencjonowane przez `dist/index.html`, hotfixy silnika i mapy, rewizje Workbox, `.nojekyll` i lustrzany `404.html`. Jeśli brakuje `dist/index.html`, workflow kończy się błędem zamiast publikować inny wariant gry. Kontrolę można wykonać lokalnie:

```bash
python3 scripts/validate_pages_dist.py
```

Nie ma skryptu `npm run build`, ponieważ oryginalny projekt źródłowy i jego lockfile nie zostały odzyskane.

## Weryfikacja

- Sprawdzono bramkę 18+ i ekran wejściowy w widokach 1365×768 oraz 390×844.
- Otworzono wybór Iron Mana. Wykryto, że na niskich ekranach przycisk startu wypadał poza widoczną część panelu, a podgląd YouTube go przykrywał. Poprawkę CSS sprawdzono w Chromium: CTA stało się widoczne i kliknięcie uruchamiało ekran ładowania zarówno na desktopie, jak i telefonie.
- Ścieżki logowania nie testowano. Szybki start użyty w smoke teście na `github.io` korzystał z emulowanego lokalnie flow; nie utworzono konta ani nie testowano backendu.
- Lokalny preview z tym hotfixem przeszedł ekran wejściowy i wybór Neo, po czym załadował HUD świata oraz wskazał pobliski pojazd BMW M3 F80. W przeglądarce testowej nastąpiła utrata kontekstu WebGL, więc obraz 3D i poprawność geometrii po zmianie nie mogły zostać ocenione wizualnie. Test auth użył wyłącznie tymczasowej odpowiedzi w przeglądarce; nie utworzono konta ani danych backendowych.
- `node --check dist/assets/chelmekEngine-BnsjoO4I.js` oraz `python3 scripts/validate_pages_dist.py` przechodzą. Pełna walidacja świata na urządzeniu z akceleracją GPU nadal jest potrzebna.

## Utrzymanie

Przed zastąpieniem produkcyjnego `dist/` należy odzyskać oryginalny projekt źródłowy albo przygotować i osobno zweryfikować pełną, świadomie oznaczoną rekonstrukcję. Po odtworzeniu źródeł dodaj testy jednostkowe i przeglądarkowe zgodnie z planem, porównaj nowy build z wersją wzorcową i dopiero wtedy zmieniaj źródło publikacji.
