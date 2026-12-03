# Calendario Hércules CF · 1ª RFEF 2026/27

Aplicación en [Streamlit](https://streamlit.io) que muestra el calendario de liga del Hércules CF en la 1ª RFEF, Grupo 2, temporada 2026/27. La interfaz está en `app.py` y la lógica de datos en `backend.py`. Los partidos se leen de `data/partidos.json`.

## Qué muestra

- Cabecera con el escudo, el nombre del equipo, la competición y la temporada.
- Recuento de partidos totales, en casa, fuera y destacados. Un partido es destacado cuando tiene nota.
- Próximo partido: el primero con fecha de hoy o posterior, con rival, condición, fecha y cuenta atrás (hoy, mañana o los días que faltan). Si no queda ninguno, indica que la temporada ha finalizado.
- Filtros del listado: todos, casa o fuera; búsqueda por nombre de rival, sin distinguir mayúsculas; y solo destacados.
- Partidos agrupados por mes, con jornada, rival, día y fecha. En casa se indica el Estadio José Rico Pérez. Si el partido tiene nota, se muestra en la tarjeta.
- Tabla con el calendario completo y descarga en CSV (`calendario_hercules_2026_27.csv`), con las columnas jornada, fecha, rival, condición y nota. La tabla y el CSV incluyen todos los partidos, no solo los del filtro.

## Cómo ejecutarlo en local

Hace falta Python 3.10 o superior: el código usa anotaciones `list[...]` y `str | None` sin `from __future__ import annotations`.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Al arrancar, Streamlit indica la dirección local. Por defecto escucha en el puerto 8501. Las dependencias son `streamlit` y `pandas`.

## Estructura

| Ruta | Para qué |
| --- | --- |
| `app.py` | Interfaz: estilos, filtros, listado, tabla y descarga |
| `backend.py` | Carga del JSON, filtros, próximo partido, días restantes y estadísticas |
| `data/partidos.json` | Calendario. Cada partido tiene `jornada`, `fecha` (`AAAA-MM-DD`), `rival`, `local` y `nota` (texto o `null`) |
| `assets/escudo.png` | Escudo de la cabecera |
| `requirements.txt` | Dependencias de Python |
| `.streamlit/config.toml` | Colores del tema de Streamlit |
| `.devcontainer/` | Entorno opcional que instala las dependencias y arranca `streamlit run app.py` en el puerto 8501 |

Para cambiar fechas, rivales o notas, edita `data/partidos.json` y recarga la app.
