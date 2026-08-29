import base64
from itertools import groupby
from pathlib import Path

import pandas as pd
import streamlit as st

from backend import (
    COMPETICION,
    EQUIPO,
    ESTADIO,
    TEMPORADA,
    cargar_partidos,
    dias_restantes,
    estadisticas,
    filtrar_partidos,
    proximo_partido,
)

_ESCUDO_PATH = Path(__file__).parent / "assets" / "escudo.png"
st.set_page_config(
    page_title=f"Calendario {EQUIPO}",
    page_icon=str(_ESCUDO_PATH) if _ESCUDO_PATH.exists() else "🛡️",
    layout="centered",
)


def _html(bloque: str) -> str:
    """Colapsa un bloque HTML multilínea a líneas no vacías.

    st.markdown interpreta el HTML como un bloque "raw HTML" de CommonMark,
    que termina en la primera línea en blanco: si queda una, el resto se
    renderiza como texto literal en vez de HTML. Al quitar las líneas vacías
    (incluidas las que solo tienen espacios, típicas de un f-string con un
    valor opcional vacío) evitamos ese corte.
    """
    lineas = [ln.strip() for ln in bloque.strip("\n").splitlines() if ln.strip()]
    return "\n".join(lineas)


ASSETS_DIR = Path(__file__).parent / "assets"


@st.cache_data
def _escudo_b64() -> str:
    return base64.b64encode((ASSETS_DIR / "escudo.png").read_bytes()).decode()


# ---------------------------------------------------------------------------
# Estilos
# ---------------------------------------------------------------------------
st.markdown(
    _html(
        """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', -apple-system, sans-serif; }

    :root {
        /* Paleta oficial del Hércules CF (herculesdealicantecf.com): azul marino, azul del escudo y dorado */
        --hcf-navy: #0A3677;
        --hcf-blue: #245698;
        --hcf-blue-light: #EAF1FF;
        --hcf-accent: #C8A030;
        --hcf-accent-dark: #6B4F14;
        --hcf-accent-bg: #FBF1DC;
        --hcf-bg: #F4F6FB;
        --hcf-card: #FFFFFF;
        --hcf-border: #E4E9F2;
        --hcf-text: #17233D;
        --hcf-muted: #64748B;
    }

    .stApp { background: var(--hcf-bg); }
    .block-container { max-width: 760px; padding-top: 2rem; padding-bottom: 3rem; }
    footer, #MainMenu { visibility: hidden; }
    [data-testid="stDecoration"] { background: linear-gradient(90deg, var(--hcf-navy), var(--hcf-blue), var(--hcf-accent)); }

    h1, h2, h3, p, span, label, div { color: var(--hcf-text); }

    /* Hero: fondo sólido con textura sutil dorada y remate dorado arriba, más compacto */
    .hcf-hero {
        position: relative;
        overflow: hidden;
        background:
            radial-gradient(circle at 100% 0%, rgba(200,160,48,0.16), transparent 55%),
            linear-gradient(165deg, #082A5E 0%, var(--hcf-navy) 55%, #082A5E 100%);
        border-top: 3px solid var(--hcf-accent);
        border-radius: 16px;
        padding: 16px 18px 14px;
        margin-bottom: 16px;
        box-shadow: 0 10px 26px rgba(11, 31, 61, 0.24);
    }
    .hcf-hero-top { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
    .hcf-crest {
        width: 68px; height: 68px; border-radius: 50%;
        background: rgba(255,255,255,0.14);
        border: 1.5px solid rgba(255,255,255,0.35);
        display: flex; align-items: center; justify-content: center;
        flex-shrink: 0; padding: 7px; box-sizing: border-box;
    }
    .hcf-crest img { width: 100%; height: 100%; object-fit: contain; }
    .hcf-title { color: #fff; font-size: 1.3rem; font-weight: 800; line-height: 1.15; margin: 0; }
    .hcf-subtitle { color: rgba(255,255,255,0.75); font-size: 0.78rem; font-weight: 500; margin: 2px 0 0; }

    .hcf-stats-row { display: flex; gap: 8px; margin-bottom: 12px; }
    .hcf-stat-chip {
        flex: 1; background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.15);
        border-radius: 10px; padding: 7px 6px; text-align: center;
    }
    .hcf-stat-chip .num { color: #fff; font-size: 1.05rem; font-weight: 800; display: block; }
    .hcf-stat-chip .lbl { color: rgba(255,255,255,0.7); font-size: 0.62rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.3px; }

    .hcf-next {
        background: rgba(255,255,255,0.95);
        border-radius: 12px;
        padding: 11px 14px;
        display: flex; align-items: center; justify-content: space-between; gap: 10px;
    }
    .hcf-next-label { font-size: 0.65rem; font-weight: 700; color: var(--hcf-blue); text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 2px; }
    .hcf-next-match { font-size: 0.96rem; font-weight: 700; color: var(--hcf-text); }
    .hcf-next-date { font-size: 0.76rem; color: var(--hcf-muted); margin-top: 1px; }
    .hcf-countdown {
        background: var(--hcf-accent); color: var(--hcf-navy); font-weight: 700; font-size: 0.75rem;
        padding: 6px 11px; border-radius: 20px; white-space: nowrap; flex-shrink: 0;
    }

    /* Filtros: discretos, sin tarjeta pesada */
    div[data-testid="stVerticalBlock"] {
        background: transparent;
        border: none !important;
        box-shadow: none !important;
    }
    .hcf-section-label {
        font-size: 0.64rem; font-weight: 700; color: var(--hcf-muted);
        text-transform: uppercase; letter-spacing: 0.6px; margin-bottom: 2px;
    }

    div[data-testid="stRadioGroup"] { gap: 5px; }
    label[data-testid="stRadioOption"] {
        background: var(--hcf-card); border: 1px solid var(--hcf-border); border-radius: 20px !important;
        padding: 2px 11px !important; margin: 0 !important; transition: all 0.15s ease; min-height: 0 !important;
    }
    label[data-testid="stRadioOption"] p { font-size: 0.8rem !important; }
    label[data-testid="stRadioOption"][data-selected="true"] {
        background: var(--hcf-blue); border-color: var(--hcf-blue);
    }
    label[data-testid="stRadioOption"][data-selected="true"] p { color: #fff !important; font-weight: 600; }
    label[data-testid="stRadioOption"] > div > div > div:first-child { display: none; }

    .stTextInput input {
        border-radius: 8px !important; border-color: var(--hcf-border) !important;
        padding-top: 0.35rem !important; padding-bottom: 0.35rem !important; font-size: 0.82rem !important;
    }
    [data-testid="stCheckbox"] label p { font-size: 0.82rem !important; }

    .hcf-caption { color: var(--hcf-muted); font-size: 0.78rem; margin: 2px 0 10px; }

    /* Meses */
    .hcf-month {
        font-size: 0.78rem; font-weight: 700; color: var(--hcf-blue);
        text-transform: uppercase; letter-spacing: 0.6px;
        margin: 22px 0 10px; padding-bottom: 6px; border-bottom: 2px solid var(--hcf-blue-light);
    }

    /* Tarjeta de partido: compacta, badges con los colores de marca */
    .hcf-match {
        background: var(--hcf-card);
        border: 1px solid var(--hcf-border);
        border-left: 4px solid var(--hcf-blue);
        border-radius: 10px;
        padding: 9px 12px;
        margin-bottom: 7px;
        display: flex; align-items: center; gap: 10px;
        box-shadow: 0 1px 3px rgba(17, 24, 39, 0.03);
    }
    .hcf-match.home { border-left-color: var(--hcf-accent); }
    .hcf-match-jornada {
        font-size: 0.64rem; font-weight: 700; color: #fff; background: var(--hcf-navy);
        border-radius: 7px; padding: 4px 7px; text-align: center; min-width: 26px; flex-shrink: 0;
    }
    .hcf-match-body { flex: 1; min-width: 0; }
    .hcf-match-rival { font-size: 0.9rem; font-weight: 700; color: var(--hcf-text); }
    .hcf-match-date { font-size: 0.72rem; color: var(--hcf-muted); margin-top: 1px; }
    .hcf-match-venue { font-size: 0.7rem; color: var(--hcf-muted); margin-top: 0; }
    .hcf-match-note {
        font-size: 0.74rem; color: var(--hcf-accent-dark); background: var(--hcf-accent-bg); border-left: 3px solid var(--hcf-accent);
        border-radius: 6px; padding: 4px 8px; margin-top: 5px;
    }
    .hcf-badge {
        font-size: 0.64rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.3px;
        padding: 4px 9px; border-radius: 20px; flex-shrink: 0; box-sizing: border-box;
    }
    .hcf-badge.home { background: var(--hcf-accent); color: var(--hcf-navy); }
    .hcf-badge.away { background: transparent; color: var(--hcf-navy); border: 1.3px solid var(--hcf-navy); }

    .hcf-empty {
        text-align: center; padding: 30px 10px; color: var(--hcf-muted);
        background: var(--hcf-card); border-radius: 14px; border: 1px dashed var(--hcf-border);
    }

    [data-testid="stExpander"] {
        border-radius: 14px !important; border: 1px solid var(--hcf-border) !important;
        background: var(--hcf-card);
    }
    [data-testid="stDownloadButton"] button {
        background: var(--hcf-blue) !important; color: #fff !important; border: none !important;
        border-radius: 10px !important; font-weight: 600 !important;
    }

    .hcf-footer { text-align: center; color: var(--hcf-muted); font-size: 0.75rem; margin-top: 30px; }
    </style>
    """
    ),
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------
partidos = cargar_partidos()
stats = estadisticas(partidos)
siguiente = proximo_partido(partidos)

# ---------------------------------------------------------------------------
# Hero
# ---------------------------------------------------------------------------
if siguiente:
    dias = dias_restantes(siguiente)
    if dias == 0:
        countdown = "¡Es hoy!"
    elif dias == 1:
        countdown = "Mañana"
    elif dias > 1:
        countdown = f"En {dias} días"
    else:
        countdown = "En juego"
    next_html = f"""
    <div class="hcf-next">
        <div>
            <div class="hcf-next-label">Próximo partido · Jornada {siguiente.jornada}</div>
            <div class="hcf-next-match">{siguiente.rival_display}</div>
            <div class="hcf-next-date">{siguiente.condicion} · {siguiente.fecha_con_dia}</div>
        </div>
        <div class="hcf-countdown">{countdown}</div>
    </div>
    """
else:
    next_html = """
    <div class="hcf-next">
        <div class="hcf-next-match">La temporada ha finalizado</div>
    </div>
    """

st.markdown(
    _html(
        f"""
    <div class="hcf-hero">
        <div class="hcf-hero-top">
            <div class="hcf-crest"><img src="data:image/png;base64,{_escudo_b64()}" alt="Escudo Hércules CF"></div>
            <div>
                <p class="hcf-title">{EQUIPO}</p>
                <p class="hcf-subtitle">{COMPETICION} · Temporada {TEMPORADA}</p>
            </div>
        </div>
        <div class="hcf-stats-row">
            <div class="hcf-stat-chip"><span class="num">{stats['total']}</span><span class="lbl">Partidos</span></div>
            <div class="hcf-stat-chip"><span class="num">{stats['casa']}</span><span class="lbl">Casa</span></div>
            <div class="hcf-stat-chip"><span class="num">{stats['fuera']}</span><span class="lbl">Fuera</span></div>
            <div class="hcf-stat-chip"><span class="num">{stats['destacados']}</span><span class="lbl">Destacados</span></div>
        </div>
        {next_html}
    </div>
    """
    ),
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Filtros
# ---------------------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="hcf-section-label">Filtrar calendario</div>', unsafe_allow_html=True)
    f_col1, f_col2, f_col3 = st.columns([1, 1, 1])
    with f_col1:
        condicion = st.radio("Condición", ["Todos", "Casa", "Fuera"], horizontal=True, label_visibility="collapsed")
    with f_col2:
        rival_busqueda = st.text_input("Buscar rival", placeholder="Buscar rival…", label_visibility="collapsed")
    with f_col3:
        solo_destacados = st.checkbox("Solo destacados")

partidos_filtrados = filtrar_partidos(
    partidos, condicion=condicion, rival=rival_busqueda, solo_destacados=solo_destacados
)

st.markdown(
    f'<div class="hcf-caption">Mostrando {len(partidos_filtrados)} de {stats["total"]} partidos</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Listado de partidos, agrupado por mes
# ---------------------------------------------------------------------------
if not partidos_filtrados:
    st.markdown('<div class="hcf-empty">No hay partidos que coincidan con los filtros.</div>', unsafe_allow_html=True)
else:
    for mes, partidos_mes in groupby(partidos_filtrados, key=lambda p: p.mes_anio):
        st.markdown(f'<div class="hcf-month">{mes}</div>', unsafe_allow_html=True)
        for p in partidos_mes:
            home_class = "home" if p.local else "away"
            badge_class = "home" if p.local else "away"
            note_html = f'<div class="hcf-match-note">★ {p.nota}</div>' if p.nota else ""
            venue_html = f'<div class="hcf-match-venue">{ESTADIO}</div>' if p.local else ""
            st.markdown(
                _html(
                    f"""
                <div class="hcf-match {home_class}">
                    <div class="hcf-match-jornada">J{p.jornada}</div>
                    <div class="hcf-match-body">
                        <div class="hcf-match-rival">{p.rival_display}</div>
                        <div class="hcf-match-date">{p.dia_semana}, {p.fecha_larga}</div>
                        {venue_html}
                        {note_html}
                    </div>
                    <div class="hcf-badge {badge_class}">{p.condicion}</div>
                </div>
                """
                ),
                unsafe_allow_html=True,
            )

# ---------------------------------------------------------------------------
# Tabla completa y exportación
# ---------------------------------------------------------------------------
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

st.markdown(
    f'<div class="hcf-footer">{EQUIPO} · {COMPETICION} · Temporada {TEMPORADA}</div>',
    unsafe_allow_html=True,
)
