import random
import pandas as pd

DOMYSLNE_TOWARY = [
    "Paleta drewniana EUR",
    "Folia stretch czarna",
    "Taśma pakowa wzmacniana",
    "Etykieta logistyczna rolka",
    "Karton klapowy 600x400",
    "Narożnik ochronny tekturowy",
    "Skaner kodów kreskowych",
]


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny początkowy stan magazynu bez zapisu na dysk."""
    rng = random.Random(seed)
    dane = [
        {"nazwa": nazwa, "liczba": rng.randint(1, 25)}
        for nazwa in DOMYSLNE_TOWARY
    ]
    df = pd.DataFrame(dane, columns=["nazwa", "liczba"])
    df["nazwa"] = df["nazwa"].astype(str)
    df["liczba"] = df["liczba"].astype(int)
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwiększa stan istniejącego towaru lub dopisuje nowy towar i zwraca kopię DataFrame."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        raise ValueError("Ilość przyjęcia musi być liczbą całkowitą większą od zera.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"] == nazwa_czyszczona

    if maska.any():
        aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
        nowy_df.loc[maska, "liczba"] = aktualny_stan + n
        return nowy_df

    nowy_wiersz = pd.DataFrame(
        [{"nazwa": nazwa_czyszczona, "liczba": int(n)}],
        columns=["nazwa", "liczba"],
    )
    polaczony = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)
    polaczony["nazwa"] = polaczony["nazwa"].astype(str)
    polaczony["liczba"] = polaczony["liczba"].astype(int)
    return polaczony


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zmniejsza stan towaru i zwraca kopię DataFrame; zgłasza ValueError przy braku lub zbyt małej ilości."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        raise ValueError("Ilość wydania musi być liczbą całkowitą większą od zera.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"] == nazwa_czyszczona

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czyszczona}' nie istnieje w magazynie.")

    aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
    if n > aktualny_stan:
        raise ValueError(
            f"Za mało towaru '{nazwa_czyszczona}'. Dostępne: {aktualny_stan}, żądane wydanie: {n}."
        )

    nowy_df.loc[maska, "liczba"] = aktualny_stan - n
    return nowy_df


def niskie_stany(df: pd.DataFrame, prog: int = 5) -> pd.DataFrame:
    """Zwraca kopię tabeli z towarami, których stan jest mniejszy lub równy podanemu progowi."""
    if not isinstance(prog, int) or isinstance(prog, bool) or prog < 0:
        raise ValueError("Próg niskiego stanu musi być liczbą całkowitą nieujemną.")

    filtrowane = df.loc[df["liczba"] <= prog, ["nazwa", "liczba"]].copy()
    return filtrowane.reset_index(drop=True)
