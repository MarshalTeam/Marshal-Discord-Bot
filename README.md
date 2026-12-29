# Marshal - instrukcja dla developerów

Marshal to bot Discord napisany w Pythonie (discord.py). Prefix: `m!`.

## 1. Pierwsze uruchomienie

Potrzebujesz Pythona 3.10+, Gita, dostępu do prywatnego repozytorium i własnego bota testowego.

```bash
git clone https://github.com/MarshalTeam/Marshal-Discord-Bot
cd Marshal-Discord-Bot
python3 -m pip install -r requirements.txt
```

Na Windows używaj `py` zamiast `python3`, jeśli ta druga komenda nie działa.
Jeśli pip zgłasza błąd `externally-managed-environment`, utwórz środowisko przez `python3 -m venv .venv` i używaj `.venv/bin/python` zamiast `python3` (Windows: `.venv\Scripts\python.exe`).

W [Discord Developer Portal](https://discord.com/developers/applications) utwórz własną aplikację testową, włącz Message Content Intent w zakładce Bot i zaproś bota na prywatny serwer testowy z zakresami `bot` oraz `applications.commands` i uprawnieniami potrzebnymi do testowanych komend.

W głównym folderze projektu utwórz plik `.env`:

```env
DISCORD_TOKEN=TWÓJ_TOKEN_TESTOWY
```

Utwórz folder `database` i następujące pliki z podaną zawartością początkową (tylko jeśli jeszcze nie istnieją):

| Plik | Zawartość |
| --- | --- |
| `database/economy.json` | `{}` |
| `database/cooldowns.json` | `{}` |
| `database/warns.json` | `{}` |
| `database/reminders.json` | `[]` |

Uruchom bota z głównego folderu:

```bash
python3 bot.py
```

Zatrzymanie: `Ctrl+C`.

## 2. Gdzie pisać kod?

- `bot.py` - uruchamianie bota, rejestracja Cogów, eventy i aktywności.
- `cogs/economy.py` - ekonomia.
- `cogs/moderation.py` - moderacja.
- `cogs/utility.py` - narzędzia.
- `cogs/fun.py` - zabawa.
- `cogs/reminders.py` - przypomnienia.
- `utils/database.py` - odczyt i zapis danych.

Nowe komendy dodawaj do odpowiedniego Coga. Jeśli dodajesz nowy Cog, zarejestruj go w `setup_hook` w `bot.py`.

## 3. Praca nad nową funkcją

Przed rozpoczęciem upewnij się, że nie masz niezapisanych zmian w Git (`git status`). Pobierz aktualny kod i utwórz osobną gałąź:

```bash
git switch main
git pull origin main
git switch -c feature/time
```

Zamiast `feature/time` wpisz nazwę swojej funkcji. Edytuj kod i przetestuj go lokalnie. Następnie:

```bash
git add .
git status
git commit -m "Add time command"
git push -u origin feature/time
```

Na GitHubie utwórz Pull Request z Twojej gałęzi do `main`. Po sprawdzeniu i zaakceptowaniu zmian przez właściciela repozytorium pobierz nową wersję (btw nieprawda, nie musze tego potwierdzac):

```bash
git switch main
git pull origin main
```

## 4. Zasady

- Nie wysyłaj zmian bezpośrednio na `main` ani nie używaj `git push --force`.
- Nie przesyłaj `.env`, tokenów ani lokalnych baz danych na GitHuba.
- Testuj na własnym bocie, nie na produkcyjnym Marshalu.
- Nie zmieniaj cudzych komend bez uzgodnienia. W razie konfliktu Git skontaktuj się z drugim developerem.
- Jeśli dodajesz bibliotekę, uzupełnij `requirements.txt`.
- Przed Pull Request sprawdź, czy komenda działa i czy nie psuje innych funkcji.


# TO CHYBA TYLE, JAK MASZ JAKIES PYTANIA TO POPROSTU SIE MNIE SPYTAJ SPOKO? G? A? B? C? D?...