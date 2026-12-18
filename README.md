# Chełmek EXPLORE

[Otwórz grę na GitHub Pages](https://amadii90210-dev.github.io/Miasto-Che-mek-/) · [Repozytorium GitHub](https://github.com/amadii90210-dev/Miasto-Che-mek-)

## Wersja finalna

Wersją docelową jest gra ze zrzutu przekazanego przez właściciela: Chełmek Explore, menu i świat 3D z Neo, Wonder Woman i Iron Manem, pojazdami, mapą Chełmka oraz HUD-em. Właściwy artefakt znajduje się w katalogu `dist/`. Został porównany z archiwum dostarczonym przez właściciela; `index.html` oraz główne hashowane bundle odpowiadały mu bajt po bajcie.

Nie używaj zagnieżdżonego projektu spacerowego z avatarami Maja/Olek/Rysiek jako zamiennika tej wersji. Był to osobny wariant i nie był źródłem aktualnego buildu.

## Status źródeł

Repozytorium i dostarczone archiwum nie zawierały czytelnych oryginalnych źródeł odpowiadających obecnemu buildowi ani source maps. `dist/assets/*.js` to skompilowane moduły Vite/Three.js. Dlatego obecne `dist/` pozostaje zweryfikowanym artefaktem produkcyjnym, a nie wynikiem ponownego builda z odzyskanych źródeł. Nie należy nadpisywać go uproszczoną rekonstrukcją ani traktować dekompilacji bundle’a jako oryginalnego kodu. Szczegóły audytu i proponowana struktura źródeł są w [`SOURCE_REBUILD_PLAN_PL.md`](SOURCE_REBUILD_PLAN_PL.md).

Czytelna poprawka układu ekranu wyboru postaci znajduje się w [`dist/assets/chelmek-layout-fix.css`](dist/assets/chelmek-layout-fix.css) i jest dołączona z `dist/index.html`. Utrzymuje przycisk rozpoczęcia gry w zasięgu na niskich viewportach oraz zapobiega zasłanianiu go przez opcjonalne okno YouTube. Service worker uwzględnia plik w precache, a walidator porównuje jego rewizję z zawartością.

W odpowiedzi na zgłoszenie geometrii dodano kontrolowany hotfix do produkcyjnego `dist/`: korektę miterów chodników, dopasowanie wysokości przejść do terenu, siedem brakujących punktów zebr wyliczonych z przecięć linii OSM z jezdniami oraz łagodniejsze limity upraszczania modeli pojazdów. Odtwarza go [`scripts/apply_final_artifact_hotfixes.py`](scripts/apply_final_artifact_hotfixes.py); skrypt ma asercje dla konkretnego buildu i aktualizuje rewizje Workbox. To nadal zmiana skompilowanego artefaktu, nie odzyskane ani nowe źródła gry. Po odzyskaniu oryginalnego projektu należy przenieść poprawki do źródeł i wykonać normalny build.

## Publikacja

## Mechanika lokalnych gangów

Do artefaktu `dist/` dodano samodzielny moduł rozgrywki `dist/assets/gang-system.js` oraz jego warstwę wizualną. Panel otwiera się przyciskiem **GANGI** w prawym dolnym rogu na telefonie lub klawiszem `G` na klawiaturze. Przy rozpoczęciu rozgrywki gracz może zebrać ekipę, a następnie wybierać cztery rejony Chełmka, wykonywać lokalne zadania, podnosić reputację i gotówkę, zwiększać ekipę oraz przejmować terytoria. Panel zawiera również ustawienia PvP i wojen gangów jako przygotowanie pod synchronizację multiplayer. Postęp i preferencje są zapisywane lokalnie w `localStorage`; przycisk „Resetuj postęp lokalny” zeruje wyłącznie ten zapis na bieżącym urządzeniu.

Mechanika jest celowo inspirowana pętlą wpływów terytorialnych znaną z gier open-world, ale ma własne nazwy, dane i implementację. Misje obejmują patrol wpływów, obronę przed atakiem rywalizującego gangu, eskortę kontaktu i odbicie rejonu. Po zebraniu ekipy odblokowuje się sekcja **Arsenał i garaż** z trzema fikcyjnymi rodzajami broni oraz trzema ulepszeniami pojazdów. Każdy zakup ma koszt w gotówce, wymagany rozmiar ekipy i własny bonus rozgrywki. Przełączniki PvP oraz wojen gangów zapisują wybór gracza, ale faktyczna walka między klientami wymaga jeszcze serwera multiplayer i synchronizacji netcode. Ponieważ repozytorium nie zawiera odzyskanych źródeł aplikacji, moduł został dołączony jako izolowana warstwa nad zweryfikowanym buildem Three.js — bez ingerencji w istniejący silnik świata 3D.

### Synchronizacja multiplayer

Referencyjny serwer znajduje się w [`server/gang-wars-server.mjs`](server/gang-wars-server.mjs), a kontrakt API w [`server/openapi.yaml`](server/openapi.yaml). Uruchomienie nie wymaga zewnętrznych pakietów:

```bash
node server/gang-wars-server.mjs
```

Serwer udostępnia wersjonowane API `/api/v1`, autorytatywny snapshot terytoriów, rozpoczęcie ataku, obronę aktywnej wojny, idempotencję przez `clientActionId`, limitowanie żądań i strumień zdarzeń SSE. Klient [`dist/assets/gang-sync-client.js`](dist/assets/gang-sync-client.js) jest dołączony do gry i można go skonfigurować przed startem aplikacji przez `window.CHELMEK_GANG_SERVER_URL = 'https://adres-serwera'`. Bez tej zmiennej gra pozostaje w trybie lokalnym.

Wersja serwerowa jest świadomie pamięciowa — restart procesu resetuje stan. Przed wdrożeniem produkcyjnym należy dodać trwałą bazę danych, prawdziwe uwierzytelnianie graczy, walidację członkostwa w ekipie oraz połączenie TLS.

### Nowy awatar

Do selektora postaci dodano **Dress Cox** — dorosłego, fikcyjnego kulturystę o przesadnie umięśnionej sylwetce, w ciemnych spodniach dresowych z trzema białymi paskami i białych adidasach, bez koszulki. Karta wykorzystuje dedykowany portret i opisuje go jako postać nastawioną na siłę oraz odporność. Asset znajduje się w `dist/assets/dress-cox-avatar.png`.

Do selektora dodano również **Wariacika** — dorosłego, fikcyjnego, szczupłego i zgarbionego dealera w kapturze, znanego jako Wariacik. Jego wyposażeniem jest teleskopowa pałka: w stanie spoczynku złożona, a po aktywacji umiejętności rozsuwana na krótki, fikcyjny atak obezwładniający. Portret Wariacika znajduje się w `dist/assets/kaptur-avatar.png`.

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
