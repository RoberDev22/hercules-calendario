"""
Backend de la app del calendario del Hércules CF.
Toda la lógica de datos vive aquí, separada de la interfaz (app.py).
"""

import json
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

DATA_PATH = Path(__file__).parent / "data" / "partidos.json"

EQUIPO = "Hércules CF"
COMPETICION = "1ª RFEF · Grupo 2"
TEMPORADA = "2026/27"
ESTADIO = "Estadio José Rico Pérez"

MESES_ES = {
    1: "enero", 2: "febrero", 3: "marzo", 4: "abril",
    5: "mayo", 6: "junio", 7: "julio", 8: "agosto",
    9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre",
}

DIAS_ES = {
    0: "Lunes", 1: "Martes", 2: "Miércoles", 3: "Jueves",
    4: "Viernes", 5: "Sábado", 6: "Domingo",
}


@dataclass
class Partido:
    jornada: int
    fecha: date
    rival: str
    local: bool
    nota: str | None

    @property
    def condicion(self) -> str:
        return "Casa" if self.local else "Fuera"

    @property
    def rival_display(self) -> str:
        return f"vs {self.rival}" if self.local else f"@ {self.rival}"

    @property
    def destacado(self) -> bool:
        return self.nota is not None

    @property
    def dia_semana(self) -> str:
        return DIAS_ES[self.fecha.weekday()]

    @property
    def fecha_larga(self) -> str:
        return f"{self.fecha.day} de {MESES_ES[self.fecha.month]} de {self.fecha.year}"

    @property
    def fecha_con_dia(self) -> str:
        return f"{self.dia_semana}, {self.fecha_larga}"

    @property
    def fecha_corta(self) -> str:
        return f"{self.fecha.day:02d}/{self.fecha.month:02d}"

    @property
    def mes_anio(self) -> str:
        return f"{MESES_ES[self.fecha.month].capitalize()} {self.fecha.year}"


def cargar_partidos() -> list[Partido]:
    with open(DATA_PATH, encoding="utf-8") as f:
        raw = json.load(f)
    partidos = [
        Partido(
            jornada=p["jornada"],
            fecha=datetime.strptime(p["fecha"], "%Y-%m-%d").date(),
            rival=p["rival"],
            local=p["local"],
            nota=p["nota"],
        )
        for p in raw
    ]
    return sorted(partidos, key=lambda p: p.jornada)


def filtrar_partidos(
    partidos: list[Partido],
    condicion: str = "Todos",
    rival: str | None = None,
    solo_destacados: bool = False,
) -> list[Partido]:
    resultado = partidos
    if condicion == "Casa":
        resultado = [p for p in resultado if p.local]
    elif condicion == "Fuera":
        resultado = [p for p in resultado if not p.local]
    if rival:
        rival_lower = rival.lower().strip()
        resultado = [p for p in resultado if rival_lower in p.rival.lower()]
    if solo_destacados:
        resultado = [p for p in resultado if p.destacado]
    return resultado


def proximo_partido(partidos: list[Partido], hoy: date | None = None) -> Partido | None:
    hoy = hoy or date.today()
    futuros = [p for p in partidos if p.fecha >= hoy]
    return min(futuros, key=lambda p: p.fecha) if futuros else None


def dias_restantes(partido: Partido, hoy: date | None = None) -> int:
    hoy = hoy or date.today()
    return (partido.fecha - hoy).days


def estadisticas(partidos: list[Partido]) -> dict:
    total = len(partidos)
    casa = sum(1 for p in partidos if p.local)
    fuera = total - casa
    destacados = sum(1 for p in partidos if p.destacado)
    return {
        "total": total,
        "casa": casa,
        "fuera": fuera,
        "destacados": destacados,
        "primera_jornada": partidos[0] if partidos else None,
        "ultima_jornada": partidos[-1] if partidos else None,
    }
