# Analiza zadań z Ogólnopolskiego Konkursu Matematycznego „Fenek” (Klasa I)

## 1. Metodologia i wykaz źródeł

Z oficjalnego archiwum konkursu (`https://fenek-konkursy.pl/przykladowe-testy/`) pobrano **13 pełnych edycji arkuszy dla klasy I** (lata 2022–2026, łącznie **26 stron A4**, **286 zadań konkursowych**) do katalogu `raw_fenek/`.

Każdy plik PDF został:
1. Przekonwertowany na obrazy PNG w rozdzielczości 160 DPI (`raw_fenek/pages/*.png`) przy użyciu `pymupdf`.
2. Przeanalizowany **zarówno tekstowo, jak i wizualnie** (każda z 26 stron została obejrzana jako obraz), co pozwoliło dokładnie uchwycić mechanikę zadań graficznych: liczenie figur na rysunkach, porównywanie zbiorów kulek/obiektów, szyfry obrazkowe, kodowanie drogi na kratownicy, tarcze zegarowe, układanie kulek na półce, ciągi obrazkowe i liczenie monet.

### Wykaz wykorzystanych arkuszy (URL i edycja)

| # | Edycja | Plik lokalny | Stron | Liczba zadań | Źródło (URL) |
|---|---|---|---|---|---|
| 1 | Jesień 2026 | `raw_fenek/2026_jesien.pdf` | 2 | 24 | https://fenek-konkursy.pl/wp-content/uploads/2026/11/Fenek-1-klasa-jesien-2026.pdf |
| 2 | Wiosna 2026 | `raw_fenek/2026_wiosna.pdf` | 2 | 24 | https://fenek-konkursy.pl/wp-content/uploads/2026/04/WIOSNA-2026-Matematyka-1-Fenek-.pdf |
| 3 | Zima 2026 | `raw_fenek/2026_zima.pdf` | 2 | 24 | https://fenek-konkursy.pl/wp-content/uploads/2026/01/Fenek-1-klasa-zima-2026.pdf |
| 4 | Jesień 2025 | `raw_fenek/2025_jesien.pdf` | 2 | 22 | https://fenek-konkursy.pl/wp-content/uploads/2025/11/Fenek-1-klasa-jesien-2025.pdf |
| 5 | Wiosna 2025 | `raw_fenek/2025_wiosna.pdf` | 2 | 22 | https://fenek-konkursy.pl/wp-content/uploads/2025/05/Fenek_1_WIOSNA2025.pdf |
| 6 | Zima 2025 | `raw_fenek/2025_zima.pdf` | 2 | 21 | https://fenek-konkursy.pl/wp-content/uploads/2025/01/Fenek-klasa-I-zima-2025.pdf |
| 7 | Jesień 2024 | `raw_fenek/2024_jesien.pdf` | 2 | 22 | https://fenek-konkursy.pl/wp-content/uploads/2024/11/Fenek_1_jesien2024.pdf |
| 8 | Wiosna 2024 | `raw_fenek/2024_wiosna.pdf` | 2 | 22 | https://fenek-konkursy.pl/wp-content/uploads/2024/08/MATEMATYKA_Klasa-I-wiosna-2024.pdf |
| 9 | Zima 2024 | `raw_fenek/2024_zima.pdf` | 2 | 20 | https://fenek-konkursy.pl/wp-content/uploads/2024/02/Fenek-klasa-I-zima-2024.pdf |
| 10 | Jesień 2023 | `raw_fenek/2023_jesien.pdf` | 2 | 21 | https://fenek-konkursy.pl/wp-content/uploads/2023/11/Fenek-klasa-I-jesien-2023.pdf |
| 11 | Wiosna 2023 | `raw_fenek/2023_wiosna.pdf` | 2 | 20 | https://fenek-konkursy.pl/wp-content/uploads/2023/05/MATEMATYKA-Klasa-I-1.pdf |
| 12 | Zima 2023 | `raw_fenek/2023_zima.pdf` | 2 | 22 | https://fenek-konkursy.pl/wp-content/uploads/2023/02/Klasa-I-zima-2023.pdf |
| 13 | Zima 2022 | `raw_fenek/2022_zima.pdf` | 2 | 22 | https://fenek-konkursy.pl/wp-content/uploads/2022/12/MATEMATYKA_Klasa1-2.pdf |

---

## 2. Ogólna charakterystyka konkursu Fenek (Klasa I)

- **Zakres liczbowy:** dodawanie i odejmowanie głównie w zakresie **0–30** (w sesjach wiosennych i nowszych edycjach do **50**, pojedyncze zadania z zapisem słownym lub dziesiątkami/jednościami do **100**), elementarne mnożenie rozumiane jako wielokrotne dodawanie (np. 4 paczki po 5 kredek, 5 kotów po 4 nogi) i podział na równe części (połowy, podział po 2 lub po 4).
- **Forma zadań:** testy zamknięte (4 odpowiedzi do wyboru). W oryginalnych arkuszach zdarzają się zadania wielokrotnego wyboru – w naszej aplikacji edukacyjnej każde zadanie ma dokładnie **1 poprawną odpowiedź i 3 realistyczne dystraktory** (typowe błędy pierwszoklasisty: błąd o ±1, pomylenie `+` z `–`, zliczenie wszystkich produktów zamiast samych owoców, pominięcie figury złożonej itp.).
- **Rola grafiki:** ponad **45%** autentycznych zadań wymaga odczytu informacji z ilustracji (zbiory obiektów, figury geometryczne, szyfry z symbolami, kratownice ze strzałkami, tarcze zegara, monety, ciągi kolorowych koralików, półki z kulkami).

---

## 3. Taksonomia i wyodrębnione kategorie (9 schematów)

Analiza wszystkich 286 zadań pozwoliła wyodrębnić **9 wyrazistych, powtarzalnych kategorii**:

### 1. Liczenie i porównywanie zbiorów (`liczenie-i-porownywanie`) — **28 zadań źródłowych** *(wymaga SVG)*
- **Schemat:** Porównywanie liczebności dwóch typów obiektów na ilustracji („O ile jest więcej/mniej X od Y?”), porównywanie liczebności dwóch chmurek z kulkami (`<`, `>`, `=`), wskazywanie zbioru o największej liczbie elementów (piłek, kwadratów, płatków), liczenie par (np. skarpetek) oraz dopasowywanie działania do ilustracji.
- **Przykłady źródłowe:**
  - *Zima 2026, zad. 13:* „O ile więcej jest mandarynek niż śliwek?” (ilustracja: 8 mandarynek i 4 śliwki → `o 4`).
  - *Zima 2025, zad. 1:* „O ile jest więcej choinek od gwiazdek?” (ilustracja z rozrzuconymi choinkami i gwiazdkami).
  - *Wiosna 2025, zad. 13:* „Gdzie jest więcej kulek? Zaznacz odpowiedni znak `<`, `>`, `=`” (dwie chmurki z kolorowymi kulkami).
  - *Jesień 2024, zad. 1:* „Ile tu jest par skarpetek?” (ilustracja z porozrzucanymi skarpetkami).
- **Typowe błędy dzieci (dystraktory):** pomyłka w liczeniu o ±1, podanie liczby jednego ze zbiorów zamiast różnicy, pomylenie kierunku znaku `<` / `>`.

### 2. Działania, znaki i sumowanie zbiorów (`dzialania-i-rachunki`) — **62 zadania źródłowe** *(częściowo SVG – chmurki liczb)*
- **Schemat:** Wskazywanie działania o największym/najmniejszym lub wskazanym wyniku; wyłapywanie błędnego lub poprawnego równania; wstawianie brakującego znaku `+` lub `–` (w tym w działaniach dwustopniowych jak `9 ★ 4 ★ 3 = 10` lub równoważności `18 ... 6 = 11 + 1`); uzupełnianie luki (`8 + __ = 15`); sumowanie wszystkich liczb zapisanych w graficznej chmurce/zbiorze; proste pojęcia matematyczne („wynik dodawania to suma”, „liczba o 7 mniejsza od...”).
- **Przykłady źródłowe:**
  - *Jesień 2026, zad. 10:* „Wstaw odpowiedni znak `+` lub `–` w miejsce gwiazdek, aby działanie było poprawne: `9 ★ 4 ★ 3 = 10`” (`+ i –`).
  - *Jesień 2026, zad. 20:* „Dodaj wszystkie liczby w zbiorze i zaznacz poprawny wynik” (chmurka: `8, 2, 4, 5, 1` → `20`).
  - *Jesień 2025, zad. 6:* „Które działanie jest błędne?” (`8+8=18`, `8+2=10`, `17-5=12`, `7+7=16`).
  - *Wiosna 2026, zad. 13:* „Wstaw brakujący znak tak, aby działanie było poprawne: `18 ... 6 = 11 + 1`” (`–`).
- **Typowe błędy dzieci:** przekroczenie progu dziesiątkowego o ±1, pominięcie jednej liczby w chmurce, zamiana `+` z `–`.

### 3. Szyfry obrazkowe i ukryte liczby (`szyfry-obrazkowe`) — **22 zadania źródłowe** *(wymaga SVG)*
- **Schemat:**
  1. **Szyfr tabelkowy:** legenda przypisuje 4–6 ikonom wartości liczbowe, a dziecko oblicza wynik działania zapisanego ikonami (np. `▲ + ★ – ✿ = ?`).
  2. **Ukryta liczba w równaniu:** `19 + ♥ = 31` lub `40 – 🐞 = 16`.
  3. **Graf ze strzałkami:** łańcuch operacji `9 --(+8)--> [...] --(+11)--> ✿`.
- **Przykłady źródłowe:**
  - *Zima 2025, zad. 21:* „Rozszyfruj zadania i zaznacz wyniki” (kwiatek = 14, słońce = 5, chmurka = 7, gwiazdka = 8, cukierek = 19; `cukierek – kwiatek + chmurka = ?`).
  - *Wiosna 2024, zad. 10:* „Jaka liczba ukryła się pod kwiatkiem?” (`9 --(+8)--> [...] --(+11)--> ✿` → `28`).
  - *Zima 2024, zad. 7:* „Jakie liczby ukryły się pod rysunkami?” (`❄️ + 7 = 23` → `16`).
- **Typowe błędy dzieci:** dodanie zamiast odjęcia w równaniu z niewiadomą, pomylenie ikon z tabeli, pominięcie drugiego kroku strzałki.

### 4. Ciągi, rytmy i porządkowanie (`ciagi-i-rytmy`) — **24 zadania źródłowe** *(częściowo SVG – ciągi obrazkowe)*
- **Schemat:**
  1. **Ciągi liczbowe z ukrytą liczbą:** stały krok `+2`, `+3`, `–2`, `–3`, `–5` (np. `4, 6, 8, ..., 12`, `41, 38, 35, 32, ..., 26`, `35, 30, ..., 20, 15`).
  2. **Rytmy obrazkowe / kolorowe koraliki:** powtarzalny wzór 3- lub 4-elementowy (np. zielony-żółty-niebieski-czerwony-zielony-żółty-?).
  3. **Porządkowanie rosnąco/malejąco** oraz **„Która liczba nie pasuje?”** (liczby parzyste vs jedna nieparzysta lub odwrotnie).
- **Przykłady źródłowe:**
  - *Jesień 2026, zad. 19:* „Wybierz liczbę, która pasuje do ciągu: `41, 38, 35, 32, ..., 26, 23`” (`29`).
  - *Zima 2025, zad. 17:* „Kulki zostały poukładane zgodnie z ustaloną zasadą. Jaki kolor kulki będzie następny?” (ciąg: zielona, żółta, niebieska, czerwona, zielona, żółta → `niebieska`).
  - *Wiosna 2026, zad. 7:* „Która liczba nie pasuje do pozostałych? `10, 12, 14, 15`” (`15`).
- **Typowe błędy dzieci:** krok o 1 zamiast o 2/3, pomylenie rosnąco z malejąco, wskazanie koloru poprzedniego zamiast następnego.

### 5. Figury geometryczne, siatki i kodowanie drogi (`figury-i-przestrzen`) — **18 zadań źródłowych** *(wymaga SVG)*
- **Schemat:**
  1. **Liczenie figur geometrycznych na rysunku:** zliczanie wyłącznie kwadratów (wśród prostokątów), trójkątów (w rysunku złożonym z figur lub choince) albo kółek (wśród owali i wielokątów).
  2. **Kodowanie drogi strzałkami na kratownicy** (4×4 lub 5×5): wybór ciągu strzałek (`→`, `←`, `↑`, `↓`) prowadzącego od postaci do celu.
  3. **Orientacja na planszy (tabela 3×3):** wskazywanie obiektu w lewym górnym / prawym dolnym rogu, na środku lub pomiędzy dwoma innymi symbolami.
  4. **Podstawowe własności figur** (liczba boków).
- **Przykłady źródłowe:**
  - *Jesień 2025, zad. 19:* „Wskaż drogę, która zaprowadzi pszczółkę do kwiatka” (kratownica 4×4, pszczółka w lewym dolnym rogu, kwiatek w prawym górnym).
  - *Jesień 2026, zad. 15:* „Policz wszystkie kwadraty na rysunku” (mieszanka kwadratów i prostokątów).
  - *Zima 2024, zad. 13:* „Przyjrzyj się obrazkowi i uzupełnij zdania: W prawym górnym rogu jest... / Pomiędzy kwiatkiem a słońcem jest...”.
- **Typowe błędy dzieci:** zaliczenie prostokątów niebędących kwadratami jako kwadraty, pomylenie lewej i prawej strony, błąd o jedną strzałkę w kodzie drogi.

### 6. Pieniądze, monety i zakupy (`pieniadze-i-zakupy`) — **28 zadań źródłowych** *(częściowo SVG – monety zł)*
- **Schemat:**
  1. **Obliczanie wydatków i reszty:** „Miał 30 zł, kupił X za 6 zł i Y za 4 zł. Ile mu zostało?”
  2. **Rozmiana i dobór prawdziwych polskich monet** (`1 zł`, `2 zł`, `5 zł`): „Jakimi monetami można zapłacić dokładnie 12 zł?” (dystraktory zawierają nieistniejące nominały jak `3 zł` lub `4 zł` albo złą sumę!).
  3. **Liczenie monet na ilustracji (skarbonka):** policzenie widocznych monet `5 zł`, `2 zł`, `1 zł` i obliczenie sumy lub brakującej kwoty do zakupu zabawki.
  4. **Monety jednego nominału:** „W skarbonce są tylko monety 2 zł. Jest tam 12 zł. Ile jest monet?”.
- **Przykłady źródłowe:**
  - *Zima 2026, zad. 18:* „Jakimi monetami można zapłacić 12 zł?” (`5 zł, 5 zł, 2 zł`; dystraktory: `3 zł, 4 zł, 5 zł`, `10 zł, 2 zł` [10 zł to banknot!]).
  - *Jesień 2025, zad. 2:* „Na ilustracji widzisz kilka zestawów monet. Który z tych zestawów daje razem dokładnie 8 zł?”.
  - *Wiosna 2026, zad. 14:* „W skarbonce są tylko monety 2 zł. Jest tam 12 zł. Ile jest monet?” (`6`).
- **Typowe błędy dzieci:** zaakceptowanie nieistniejącej monety `3 zł` / `4 zł` / `10 zł`, podanie kwoty wydanej zamiast reszty, pomylenie monety `2 zł` z `1 zł`.

### 7. Zegar, czas i kalendarz (`czas-i-kalendarz`) — **16 zadań źródłowych** *(częściowo SVG – tarcza zegara)*
- **Schemat:**
  1. **Odczytywanie godziny z zegara wskazówkowego** (pełne godziny i połówki).
  2. **Obliczanie czasu trwania i godziny zakończenia:** „Film zaczął się o 16:00 i trwał 2 godziny”, „Ile godzin minie od 7:00 do 16:00?”.
  3. **Przeliczanie minut i godzin:** „Pół godziny to ile minut?”, „Ile minut to 1 godzina i 30 minut?”.
  4. **Dni tygodnia i tygodnie:** „Ile dni mają 2 tygodnie i 3 dni?”, „Jeśli dziś jest piątek, jaki dzień będzie za 3 dni?”, „Ile dni mija od wtorku do soboty?”.
- **Przykłady źródłowe:**
  - *Jesień 2025, zad. 22:* „Która godzina jest pokazana na zegarze?” (zegar wskazuje `4:00`).
  - *Wiosna 2026, zad. 1:* „Ile dni mają 2 tygodnie i 3 dni?” (`17`).
  - *Zima 2026, zad. 24:* „Jeśli dziś jest czwartek, to jaki dzień tygodnia będzie za 10 dni?” (`niedziela`).
- **Typowe błędy dzieci:** pomylenie wskazówki godzinowej z minutową (np. `12:20` zamiast `4:00`), liczenie tygodnia jako 5 lub 10 dni, przesunięcie dnia tygodnia o 1.

### 8. Zadania z treścią: krokowe, wiek i selekcja kategorii (`zadania-z-trescia`) — **48 zadań źródłowych**
- **Schemat:**
  1. **Zadania wieloetapowe (+ / –):** stan początkowy → odjęcie/dodanie → druga zmiana (kredki, książki na półce, pasażerowie w autobusie, babeczki w sklepiku).
  2. **Zadania-pułapki z koszykiem (selekcja kategorii):** lista owoców, warzyw i innych produktów + pytanie wyłącznie o owoce lub wyłącznie o warzywa.
  3. **Wiek i porównywanie różnicowe:** „O 4 więcej niż…”, „O 3 lata starszy/młodszy”, „Ile lat będzie mieć za 5 lat?”.
  4. **Budowa liczb (dziesiątki i jedności) oraz zapis słowny:** „Liczbę 38 można przedstawić jako: 3 dziesiątki i 8 jedności”.
- **Przykłady źródłowe:**
  - *Jesień 2026, zad. 2:* „Kasia miała 12 kredek. Dała Oli 4 kredki. Potem dostała od mamy 3 nowe kredki. Ile kredek ma teraz Kasia?” (`11`).
  - *Zima 2025, zad. 14:* „Natasza kupiła 4 jabłka, 5 śliwek, 7 marchewek i 3 pomarańcze. Ile owoców kupiła Natasza?” (`12` – marchewka to warzywo!).
  - *Jesień 2026, zad. 8:* „Liczbę 38 można przedstawić jako…” (`3 dziesiątki i 8 jedności`).
- **Typowe błędy dzieci:** zsumowanie wszystkich produktów w koszyku (włącznie z warzywami/sokami), dodanie zamiast odjęcia w zadaniu z „młodsza/starsza”, zamiana dziesiątek z jednościami (`30 dziesiątek i 8 jedności`).

### 9. Zagadki logiczne (`zagadki-logiczne`) — **34 zadania źródłowe** *(częściowo SVG – półki/kolejki)*
- **Schemat:**
  1. **Nogi/łapki zwierząt (w obie strony i mieszane):** „Klaudia policzyła nogi pingwinów, było ich 26. Ile widziała pingwinów?”, „Na podwórku są 3 strusie i 2 kotki. Ile mają razem nóg?”, „Kury i króliki: 6 zwierząt i 16 nóg – ile jest królików?”.
  2. **Kolejki i pozycje od początku/końca:** „Ania stoi jako piąta w kolejce. Ile osób stoi przed nią?”, „W rzędzie stoi 7 wagoników...”.
  3. **Układanie kulek/klocków na półce według warunków logicznych** (lewo/prawo/środek/nie obok) — z rysunkiem SVG.
  4. **Odwracanie działań („Mam na myśli pewną liczbę...”)**, **proporcjonalność prosta** („Żabka wykonuje 3 skoki w 2 minuty – ile w 6 minut?”) oraz **podział na równe stosy** („14 klocków na dwa równe stosy”).
- **Przykłady źródłowe:**
  - *Jesień 2026, zad. 14:* „Na podwórku są 3 strusie i 3 kotki. Jeden kotek odszedł. Ile nóg mają razem zwierzęta, które zostały?” (`3×2 + 2×4 = 14`).
  - *Jesień 2026, zad. 22:* „Mam na myśli pewną liczbę. Najpierw dodałam do niej 7, a potem odjęłam 4. Otrzymałam 12. Jaką liczbę mam na myśli?” (`9`).
  - *Wiosna 2023, zad. 12:* „Helenka poukładała kulki na półce według wzoru: różowa leży na środku, po jej lewej stronie jest żółta...” (wybór poprawnego układu kulek).
- **Typowe błędy dzieci:** liczenie 4 nóg dla ptaka (strusia/kury/pingwina), dodanie 7 i odjęcie 4 zamiast odwrócenia operacji, policzenie samej Ani w pytaniu „ile osób przed nią”.

---

## 4. Podsumowanie liczbowe i plan bazy treningowej

| # | Kod kategorii | Nazwa kategorii | Zadania w archiwum (13 edycji) | Nowe zadania do bazy | Ilustracje SVG |
|---|---|---|---|---|---|
| 1 | `liczenie-i-porownywanie` | Liczenie i porównywanie zbiorów | 28 | 15 | 15/15 (100%) |
| 2 | `dzialania-i-rachunki` | Działania, znaki i sumowanie zbiorów | 62 | 15 | 5/15 (chmurki liczb) |
| 3 | `szyfry-obrazkowe` | Szyfry obrazkowe i ukryte liczby | 22 | 15 | 15/15 (100%) |
| 4 | `ciagi-i-rytmy` | Ciągi, rytmy i porządkowanie | 24 | 15 | 7/15 (koraliki/ciągi) |
| 5 | `figury-i-przestrzen` | Figury geometryczne, siatki i droga | 18 | 15 | 15/15 (100%) |
| 6 | `pieniadze-i-zakupy` | Pieniądze, monety i zakupy | 28 | 15 | 6/15 (monety w skarbonce) |
| 7 | `czas-i-kalendarz` | Zegar, czas i kalendarz | 16 | 15 | 6/15 (tarcze zegarów) |
| 8 | `zadania-z-trescia` | Zadania z treścią | 48 | 15 | 0/15 (czyste tekstowe) |
| 9 | `zagadki-logiczne` | Zagadki logiczne | 34 | 15 | 5/15 (półki z kulkami/kolejki) |
| **Suma** | **9 kategorii** | | **280+ (286 numerowanych)** | **135 nowych zadań** | **74 zadania z inline SVG** |
