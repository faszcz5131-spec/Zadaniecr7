import random
import pandas as pd

DOMYSLNE_TOWARY = [
    ("Paleta drewniana EUR", 45.00),
    ("Folia stretch czarna", 32.50),
    ("Taśma pakowa wzmacniana", 8.90),
    ("Etykieta logistyczna rolka", 19.00),
    ("Karton klapowy 600x400", 4.20),
    ("Narożnik ochronny tekturowy", 1.50),
    ("Skaner kodów kreskowych", 349.00),
]

WYMAGANE_KOLUMNY = [
    "nazwa",
    "liczba",
    "cena_jednostkowa",
    "wartosc_calkowita",
    "wydane_sztuki",
]


def _zapewnij_kolumny(df: pd.DataFrame) -> pd.DataFrame:
    """Uzupełnia brakujące kolumny (np. po aktualizacji wersji w sesji) i porządkuje dane."""
    wynik = df.copy()
    if "nazwa" not in wynik.columns:
        wynik["nazwa"] = ""
    if "liczba" not in wynik.columns:
        wynik["liczba"] = 0
    if "cena_jednostkowa" not in wynik.columns:
        ceny_domyslne = dict(DOMYSLNE_TOWARY)
        wynik["cena_jednostkowa"] = wynik["nazwa"].map(ceny_domyslne).fillna(10.0)
    if "wydane_sztuki" not in wynik.columns:
        wynik["wydane_sztuki"] = 0

    wynik["nazwa"] = wynik["nazwa"].astype(str)
    wynik["liczba"] = wynik["liczba"].astype(int)
    wynik["cena_jednostkowa"] = wynik["cena_jednostkowa"].astype(float).round(2)
    wynik["wydane_sztuki"] = wynik["wydane_sztuki"].astype(int)
    wynik["wartosc_calkowita"] = (
        wynik["liczba"] * wynik["cena_jednostkowa"]
    ).round(2)

    wynik = wynik[WYMAGANE_KOLUMNY]
    wynik = wynik.sort_values(
        by=["wydane_sztuki", "nazwa"], ascending=[False, True]
    ).reset_index(drop=True)
    return wynik


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny początkowy stan magazynu z cenami, wartością i licznikiem wydań."""
    rng = random.Random(seed)
    dane = []
    for nazwa, cena in DOMYSLNE_TOWARY:
        liczba = rng.randint(1, 25)
        sprzedane = rng.randint(0, 30)
        dane.append(
            {
                "nazwa": nazwa,
                "liczba": liczba,
                "cena_jednostkowa": round(float(cena), 2),
                "wartosc_calkowita": round(liczba * float(cena), 2),
                "wydane_sztuki": sprzedane,
            }
        )

    df = pd.DataFrame(dane, columns=WYMAGANE_KOLUMNY)
    return _zapewnij_kolumny(df)


def przyjecie(
    df: pd.DataFrame, nazwa: str, n: int, cena_jednostkowa: float | None = None
) -> pd.DataFrame:
    """Zwiększa stan istniejącego towaru lub dopisuje nowy towar z ceną jednostkową."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        raise ValueError("Ilość przyjęcia musi być liczbą całkowitą większą od zera.")

    nowy_df = _zapewnij_kolumny(df)
    maska = nowy_df["nazwa"] == nazwa_czyszczona

    if maska.any():
        aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
        nowy_df.loc[maska, "liczba"] = aktualny_stan + n
        if cena_jednostkowa is not None and cena_jednostkowa > 0:
            nowy_df.loc[maska, "cena_jednostkowa"] = round(float(cena_jednostkowa), 2)
        return _zapewnij_kolumny(nowy_df)

    if cena_jednostkowa is None or cena_jednostkowa <= 0:
        raise ValueError(
            "Dla nowego towaru musisz podać cenę jednostkową większą od 0."
        )

    nowy_wiersz = pd.DataFrame(
        [
            {
                "nazwa": nazwa_czyszczona,
                "liczba": int(n),
                "cena_jednostkowa": round(float(cena_jednostkowa), 2),
                "wartosc_calkowita": round(int(n) * float(cena_jednostkowa), 2),
                "wydane_sztuki": 0,
            }
        ],
        columns=WYMAGANE_KOLUMNY,
    )
    polaczony = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)
    return _zapewnij_kolumny(polaczony)


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zmniejsza stan towaru, zwiększa licznik wydanych sztuk i zwraca posortowaną kopię DataFrame."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        raise ValueError("Ilość wydania musi być liczbą całkowitą większą od zera.")

    nowy_df = _zapewnij_kolumny(df)
    maska = nowy_df["nazwa"] == nazwa_czyszczona

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czyszczona}' nie istnieje w magazynie.")

    aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
    if n > aktualny_stan:
        raise ValueError(
            f"Za mało towaru '{nazwa_czyszczona}'. Dostępne: {aktualny_stan}, żądane wydanie: {n}."
        )

    aktualne_wydania = int(nowy_df.loc[maska, "wydane_sztuki"].iloc[0])
    nowy_df.loc[maska, "liczba"] = aktualny_stan - n
    nowy_df.loc[maska, "wydane_sztuki"] = aktualne_wydania + n
    return _zapewnij_kolumny(nowy_df)


def niskie_stany(df: pd.DataFrame, prog: int = 5) -> pd.DataFrame:
    """Zwraca kopię tabeli z towarami, których stan jest mniejszy lub równy podanemu progowi."""
    if not isinstance(prog, int) or isinstance(prog, bool) or prog < 0:
        raise ValueError("Próg niskiego stanu musi być liczbą całkowitą nieujemną.")

    uporzadkowany = _zapewnij_kolumny(df)
    filtrowane = uporzadkowany.loc[uporzadkowany["liczba"] <= prog].copy()
    return filtrowane.reset_index(drop=True)
