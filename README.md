# fastfetch-dots

Quilava po lewej, a obok sprzęt, system i czas pracy. Animacja korzysta ze znaków terminala i zachowuje jego tło. Działa lokalnie, bez pobierania grafik przy starcie.

![Animowany podgląd Quilavy obok trzech sekcji Fastfetch](preview.gif)

*Podgląd z przykładowymi danymi. Na Twoim komputerze informacje odczytuje Fastfetch.*

## CachyOS i Arch Linux

```sh
sudo pacman -S --needed fastfetch python-pillow git
git clone https://github.com/patryklarper67/fastfetch-dots.git ~/.config/fastfetch-dots
~/.config/fastfetch-dots/fetch.sh
```

Zatrzymaj animację skrótem **Ctrl+C**. Do wyświetlenia pełnego układu najlepiej sprawdza się okno o wymiarach co najmniej 125 × 30 znaków i terminal z obsługą kolorów 24-bitowych. W węższym oknie grafika się zmniejsza, a poniżej 66 kolumn trafia nad tekst, jeśli jest na nią miejsce.

## Tryby

| Polecenie z katalogu projektu | Efekt |
| --- | --- |
| `./fetch.sh` | Animacja z kolorowych kropek w pętli |
| `./fetch.sh --blocks` | Dokładniejsze piksele z dwóch połówek znaku |
| `./fetch.sh --seconds 1.5` | Jedna pętla dołączonej animacji, potem powrót do powłoki |
| `./fetch.sh --once` | Pierwsza klatka i natychmiastowy powrót do powłoki |
| `./fetch.sh --gif ~/sprite.gif` | Inny lokalny GIF, najlepiej mały z przezroczystym tłem |
| `fastfetch -c "$PWD/config.jsonc"` | Same sekcje, bez animacji i bez Pythona |

Opcje można łączyć, np. `./fetch.sh --blocks --seconds 3`. Zmiana wymiarów okna kończy odtwarzanie. Uruchom polecenie ponownie, żeby przeliczyć rozmiar grafiki. W bardzo niskim oknie animacja może zostać pominięta albo zatrzymana na pierwszej klatce. Przy przekierowaniu wyjścia, ustawionej zmiennej `NO_COLOR` lub `TERM=dumb` wyświetla się sam tekst.

## Przy otwarciu terminala

W Bash lub Zsh dodaj do `~/.bashrc` lub `~/.zshrc` poniższą linię. Jeśli powłoka już uruchamia Fastfetch, zastąp nią dotychczasowe wywołanie.

```sh
[[ $- == *i* ]] && ~/.config/fastfetch-dots/fetch.sh --once
```

W Fish dodaj do `~/.config/fish/config.fish` tę linię.

```fish
status is-interactive; and ~/.config/fastfetch-dots/fetch.sh --once
```

Żeby obejrzeć animację przy starcie, zamień `--once` na `--seconds 1.5`. Powłoka poczeka na zakończenie odtwarzania.

## Konfiguracja

Moduły, kolory i etykiety są w [config.jsonc](config.jsonc). Fastfetch pobiera dane raz przy starcie. Pole **OS Age** przybliża wiek instalacji na podstawie daty utworzenia głównego systemu plików. Wynik może odbiegać od daty instalacji, np. po przywróceniu kopii. Fastfetch pomija niedostępne moduły.

[fetch.sh](fetch.sh) uruchamia Fastfetch i przekazuje wynik do [render.py](render.py). Skrypt pozostawia domyślną konfigurację Fastfetch bez zmian. Testowano z Fastfetch 2.73.1 i Pillow 13.

## Grafika

[Quilava na Tenorze](https://tenor.com/view/quilava-pokemon-gif-11144579537673698463) · [plik GIF](quilava.gif) · 52 × 42 px · 50 klatek po 30 ms. Postać Quilavy pochodzi z serii Pokémon. Projekt fanowski.
