import pandas as pd
import streamlit as st

from backend import (
    COMPETICION,
    EQUIPO,
    TEMPORADA,
    cargar_partidos,
    estadisticas,
    filtrar_partidos,
    proximo_partido,
)

st.set_page_config(page_title=f"Calendario {EQUIPO}", page_icon="⚽", layout="centered")

partidos = cargar_partidos()
stats = estadisticas(partidos)

st.title(f"Calendario · {EQUIPO}")
st.caption(f"{COMPETICION} · Temporada {TEMPORADA}")

col1, col2, col3 = st.columns(3)
col1.metric("Partidos", stats["total"])
col2.metric("Casa", stats["casa"])
col3.metric("Fuera", stats["fuera"])

siguiente = proximo_partido(partidos)
if siguiente:
    st.info(
        f"**Próximo partido** — Jornada {siguiente.jornada}: "
        f"{siguiente.rival_display} ({siguiente.condicion}) "
        f"el {siguiente.fecha.strftime('%d/%m/%Y')}"
    )
else:
    st.info("La temporada ya ha finalizado.")

st.divider()

st.subheader("Filtros")
f_col1, f_col2, f_col3 = st.columns([1, 1, 1])
with f_col1:
    condicion = st.radio("Condición", ["Todos", "Casa", "Fuera"], horizontal=True)
with f_col2:
    rival_busqueda = st.text_input("Buscar rival", placeholder="p. ej. Zaragoza")
with f_col3:
    solo_destacados = st.checkbox("Solo destacados")

partidos_filtrados = filtrar_partidos(
    partidos, condicion=condicion, rival=rival_busqueda, solo_destacados=solo_destacados
)

st.caption(f"Mostrando {len(partidos_filtrados)} de {stats['total']} partidos")

if not partidos_filtrados:
    st.warning("No hay partidos que coincidan con los filtros.")
else:
    for p in partidos_filtrados:
        badge = "🟢 Casa" if p.local else "🔵 Fuera"
        with st.container(border=True):
            c1, c2 = st.columns([3, 1])
            with c1:
                st.markdown(f"**Jornada {p.jornada} · {p.rival_display}**")
                st.caption(p.fecha.strftime("%d de %B de %Y"))
                if p.nota:
                    st.markdown(f"⭐ _{p.nota}_")
            with c2:
                st.markdown(f"<div style='text-align:right'>{badge}</div>", unsafe_allow_html=True)

st.divider()

with st.expander("Ver tabla completa y exportar"):
    df = pd.DataFrame(
        [
            {
                "Jornada": p.jornada,
                "Fecha": p.fecha.strftime("%d/%m/%Y"),
                "Rival": p.rival,
                "Condición": p.condicion,
                "Nota": p.nota or "",
            }
            for p in partidos
        ]
    )
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button(
        "Descargar calendario en CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="calendario_hercules_2026_27.csv",
        mime="text/csv",
    )
