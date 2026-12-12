import streamlit as st
from magazyn import _zapewnij_kolumny, generuj_towary, niskie_stany, przyjecie, wydanie

st.set_page_config(page_title="Magazyn – Etap 1", layout="wide")
st.title("System magazynowy (Etap 1 – pamięć sesji)")

if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)
else:
    st.session_state["towary"] = _zapewnij_kolumny(st.session_state["towary"])

df_aktualny = st.session_state["towary"]

calkowita_wartosc = float(df_aktualny["wartosc_calkowita"].sum())
calkowita_liczba_sztuk = int(df_aktualny["liczba"].sum())

kol1, kol2 = st.columns(2)
kol1.metric("Łączna liczba sztuk na stanie", f"{calkowita_liczba_sztuk} szt.")
kol2.metric("Całkowita wartość magazynu", f"{calkowita_wartosc:,.2f} zł".replace(",", " "))

with st.form("formularz_ruchu_magazynowego"):
    towar = st.text_input("Towar", placeholder="np. Paleta drewniana EUR")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    cena = st.number_input(
        "Cena jednostkowa [zł] (wymagana dla nowego towaru, 0 = bez zmian dla istniejącego)",
        min_value=0.0,
        step=0.5,
        value=0.0,
        format="%.2f",
    )
    operacja = st.selectbox("Operacja", ["Przyjęcie", "Wydanie"])
    zatwierdz = st.form_submit_button("Zatwierdź operację")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            cena_do_zapisu = float(cena) if cena > 0 else None
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"],
                towar,
                int(ilosc),
                cena_jednostkowa=cena_do_zapisu,
            )
            st.success(f"Zarejestrowano przyjęcie: {towar.strip()} (+{int(ilosc)}).")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Zarejestrowano wydanie: {towar.strip()} (-{int(ilosc)}).")
        st.rerun()
    except ValueError as exc:
        st.error(str(exc))

df_aktualny = st.session_state["towary"]

st.subheader("Stan magazynu (posegregowany od najczęściej kupowanych / wydawanych)")
st.dataframe(
    df_aktualny,
    use_container_width=True,
    hide_index=True,
    column_config={
        "nazwa": "Nazwa towaru",
        "liczba": st.column_config.NumberColumn("Stan [szt.]", format="%d"),
        "cena_jednostkowa": st.column_config.NumberColumn("Cena jedn. [zł]", format="%.2f zł"),
        "wartosc_calkowita": st.column_config.NumberColumn("Wartość całk. [zł]", format="%.2f zł"),
        "wydane_sztuki": st.column_config.NumberColumn("Kupione / wydane [szt.]", format="%d"),
    },
)

st.subheader("Wykres najczęściej kupowanych / wydawanych produktów")
df_wykres = df_aktualny[["nazwa", "wydane_sztuki"]].set_index("nazwa")
st.bar_chart(df_wykres, y="wydane_sztuki", x_label="Towar", y_label="Liczba kupionych / wydanych sztuk")

st.subheader("Alerty – niskie stany magazynowe (stan maksymalnie 5 szt.)")
df_niskie = niskie_stany(df_aktualny, prog=5)
if df_niskie.empty:
    st.info("Brak towarów na niskim stanie.")
else:
    st.dataframe(df_niskie, use_container_width=True, hide_index=True)
