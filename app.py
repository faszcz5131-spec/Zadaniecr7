import streamlit as st
from magazyn import generuj_towary, niskie_stany, przyjecie, wydanie

st.set_page_config(page_title="Magazyn – Etap 1", layout="centered")
st.title("System magazynowy (Etap 1 – pamięć sesji)")

if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

with st.form("formularz_ruchu_magazynowego"):
    towar = st.text_input("Towar", placeholder="np. Paleta drewniana EUR")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.selectbox("Operacja", ["Przyjęcie", "Wydanie"])
    zatwierdz = st.form_submit_button("Zatwierdź operację")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Zarejestrowano przyjęcie: {towar.strip()} (+{int(ilosc)}).")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Zarejestrowano wydanie: {towar.strip()} (-{int(ilosc)}).")
    except ValueError as exc:
        st.error(str(exc))

st.subheader("Aktualny stan magazynu")
st.dataframe(st.session_state["towary"], use_container_width=True, hide_index=True)

st.subheader("Alerty – niskie stany magazynowe (stan maksymalnie 5 szt.)")
df_niskie = niskie_stany(st.session_state["towary"], prog=5)
if df_niskie.empty:
    st.info("Brak towarów na niskim stanie.")
else:
    st.dataframe(df_niskie, use_container_width=True, hide_index=True)
