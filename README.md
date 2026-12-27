# Fenek – Matematyczny Trener Pokémon (Klasa 1)

Aplikacja edukacyjna na smartfony z systemem **Android** (PWA offline + natywny **Android `.apk`** przez Capacitor), pomagająca pierwszoklasiście trenować do **Ogólnopolskiego Konkursu Matematycznego „Fenek” (klasa I)** poprzez zbieranie 151 klasycznych Pokémonów.

---

## Instalacja na telefonie Android

### Opcja A: Instalacja jednym kliknięciem jako PWA (GitHub Pages)
1. Otwórz w **Google Chrome** na Androidzie:
   **https://makromaress-hue.github.io/fenek-pokemon/**
2. Wybierz menu **`⋮` → „Dodaj do ekranu głównego” → „Zainstaluj”**.
3. Aplikacja pojawi się jako ikonka na ekranie głównym i działa pełnoekranowo w **100% offline** (wszystkie 135 zadań, ilustracje SVG, 151 grafik Pokémonów i 151 odgłosów).

### Opcja B: Bezpośredni plik instalacyjny `.apk` (automatyczny build GitHub Actions)
- Pobierz gotowy plik **`fenek-pokemon.apk`** prosto z zakładki **Releases (`latest-apk`)** w tym repozytorium:
  **https://github.com/makromaress-hue/fenek-pokemon/releases/tag/latest-apk**
- Otwórz pobrany plik na telefonie z Androidem i zainstaluj.

### Opcja C: Budowa `.apk` lokalnie
Wymagane: Node.js 22+, JDK 21 oraz Android SDK (`ANDROID_HOME`).
```bash
npm install
npm run android:apk
# Gotowy plik: android/app/build/outputs/apk/debug/app-debug.apk
```

---

## Funkcje aplikacji

- **135 autorskich zadań z 9 kategorii Fenka (kl. I)** — w tym **74 z ilustracjami inline SVG**, w 100% zwalidowanych przez `scripts/validate_tasks.py`.
- **Pula odgadniętych i nieodgadniętych zadań (`⚙️` na górnym pasku):**
  - Odgadnięte zadanie trafia do puli **odgadniętych**.
  - Błędnie rozwiązane zadanie wraca do puli **nieodgadniętych**.
  - Przełącznik pozwala w każdej chwili wybrać tryb: **Tylko nieodgadnięte (bez powtórek)** albo **Wszystkie pytania (z powtórkami)** oraz wyzerować pulę odgadniętych bez utraty Pokémonów.
- **Kolekcja 151 klasycznych Pokémonów offline** — oficjalne grafiki wysokiej rozdzielczości i autentyczne odgłosy (`.ogg`) zapisane lokalnie.
- **Pełnoekranowa karta nagrody**, **Pokédex z odgłosami**, **lektor `pl-PL`** oraz zapis postępów w `localStorage`.

---

## Struktura projektu

- `raw_fenek/` — 13 oficjalnych archiwalnych arkuszy PDF konkursu Fenek (klasa I, 2022–2026) i wykaz źródeł (`sources.json`).
- `docs/fenek_analysis.md` — pełny raport z analizy 286 zadań źródłowych i taksonomia 9 kategorii.
- `scripts/generate_tasks.py` & `scripts/validate_tasks.py` — generator i niezależny walidator matematyczny/SVG dla `src/data/tasks.json`.
- `scripts/fetch_pokemon_assets.mjs` — skrypt pobierający 151 grafik i odgłosów z PokéAPI do `public/pokemon/`.
- `.github/workflows/deploy-pages.yml` — automatyczne wdrażanie PWA na GitHub Pages.
- `.github/workflows/build-apk.yml` — automatyczne budowanie i publikacja `fenek-pokemon.apk` w GitHub Releases.
