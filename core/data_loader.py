"""
Módulo: data_loader.py
Generador de datos simulados y cargador desde Excel.

Simula rutas reales de Medellín y municipios del Valle de Aburrá:
  Itagüí, Envigado, Sabaneta, La Estrella, Caldas, Bello, Copacabana

Complejidad del generador: O(N × S) donde N = rutas, S = paradas por ruta
"""

import random
from dataclasses import dataclass
from core.route import Route, PassengerLoad
from core.graph import RouteGraph

# Semilla para reproducibilidad académica
random.seed(42)

# ─────────────────────────────────────────────────
# DATOS DE REFERENCIA — Contexto Medellín / AMVA
# ─────────────────────────────────────────────────

ZONES = {
    "Itagüí": {
        "stops": ["Terminal Itagüí", "Ditaires", "Fátima", "La Paz", "Pilsen",
                  "Samaria", "San Pablo", "Yarumito", "La Aldea", "Punto Clave"],
        "hubs": ["Terminal Itagüí", "La Paz", "Pilsen"],
    },
    "Envigado": {
        "stops": ["El Poblado", "Las Vegas", "Primavera", "Pantanillo", "Marinilla",
                  "Loma del Escobero", "El Trianón", "Mesa", "Zúñiga", "El Salado"],
        "hubs": ["El Poblado", "Las Vegas", "Primavera"],
    },
    "Sabaneta": {
        "stops": ["Mayorca", "María Auxiliadora", "El Carmelo", "La Doctora",
                  "San José", "El Pedregal", "Paseo del Río", "Los Ángeles"],
        "hubs": ["Mayorca", "María Auxiliadora"],
    },
    "Bello": {
        "stops": ["Niquía", "Madera", "Acevedo", "Zamora", "París",
                  "La Gabriela", "Fontidueño", "El Carmelo", "Hato Viejo"],
        "hubs": ["Niquía", "Madera", "Acevedo"],
    },
    "La Estrella": {
        "stops": ["La Ferrería", "San José", "El Tambo", "Ancón", "La Tablaza",
                  "Pueblo Viejo", "El Estadio", "Las Brisas"],
        "hubs": ["La Ferrería", "La Tablaza"],
    },
    "Caldas": {
        "stops": ["El Centro", "La Valeria", "Primavera", "Manzanillo",
                  "El Peñol", "La Salada", "San Cristóbal"],
        "hubs": ["El Centro", "La Salada"],
    },
}

# Tarifas del Sistema Metro de Medellín (referencia 2024)
FARE_RANGES = {
    "corta": (2950, 3200),    # rutas < 30 min
    "media": (3200, 3600),    # rutas 30-60 min
    "larga": (3600, 4200),    # rutas > 60 min
}

# Consumo de gasolina referencial por tipo de ruta
FUEL_COST_RANGES = {
    "corta": (80_000, 120_000),
    "media": (120_000, 180_000),
    "larga": (180_000, 250_000),
}

ROUTE_NAMES = [
    "Circular", "Transversal", "Alimentador", "Expreso",
    "Directo", "Urbano", "Regional", "Integrado"
]


def _build_graph_for_stops(stops: list[str]) -> tuple[RouteGraph, float]:
    """
    Construye un grafo con los stops dados y retorna el grafo y su tiempo total.
    Los tiempos entre paradas se simulan como valores realistas (2-15 min).
    Complejidad: O(S) donde S = número de paradas
    """
    graph = RouteGraph()
    total_time = 0.0

    for i in range(len(stops) - 1):
        origin = stops[i]
        dest = stops[i + 1]
        # Tiempo simulado: entre 2 y 12 minutos por tramo
        time_min = round(random.uniform(2.0, 12.0), 1)
        graph.add_edge(origin, dest, time_min)
        total_time += time_min

    return graph, total_time


def generate_simulated_routes(n_per_zone: int = 3) -> list[Route]:
    """
    Genera N rutas simuladas por zona con datos realistas del AMVA.
    
    Complejidad: O(Z × N × S) donde:
      Z = zonas (6), N = rutas por zona, S = paradas por ruta (4-7)
    
    Para el proyecto: Z=6, N=3 → ~18 rutas, S≈5 → O(18×5) = O(90) ≈ O(1)
    """
    routes = []

    for zone_name, zone_data in ZONES.items():
        all_stops = zone_data["stops"]
        hubs = zone_data["hubs"]

        for i in range(n_per_zone):
            # Seleccionar paradas aleatorias (4 a 7 paradas)
            n_stops = random.randint(4, min(7, len(all_stops)))
            hub = random.choice(hubs)

            # El hub siempre es la primera parada (terminal de origen)
            remaining = [s for s in all_stops if s != hub]
            selected = [hub] + random.sample(remaining, n_stops - 1)

            # Construir el grafo
            graph, total_time = _build_graph_for_stops(selected)

            # Determinar tipo de ruta por duración
            if total_time < 30:
                route_type = "corta"
            elif total_time < 60:
                route_type = "media"
            else:
                route_type = "larga"

            # Tarifas y costos según tipo
            fare = random.randint(*FARE_RANGES[route_type])
            fuel_cost = random.randint(*FUEL_COST_RANGES[route_type])

            # Carga de pasajeros: horas pico vs valle
            # Pico mañana: 25-45 pasajeros
            # Valle: 12-25 pasajeros
            # Pico tarde: 30-50 pasajeros
            load = PassengerLoad(
                peak_morning=random.randint(25, 45),
                valley=random.randint(12, 25),
                peak_afternoon=random.randint(30, 50),
            )

            route_suffix = random.choice(ROUTE_NAMES)
            route_name = f"{zone_name[:3].upper()}-{i+1:02d} {route_suffix}"

            route = Route(
                name=route_name,
                zone=zone_name,
                passenger_load=load,
                fare=fare,
                daily_fuel_cost=fuel_cost,
                graph=graph,
            )

            routes.append(route)

    return routes


# ─────────────────────────────────────────────────
# IMPORTADOR DESDE EXCEL
# ─────────────────────────────────────────────────

def load_routes_from_excel(filepath: str) -> list[Route]:
    """
    Carga rutas desde un archivo Excel con el siguiente formato:
    
    Columnas requeridas:
      nombre | zona | paradas | tiempos_min | tarifa | gasto_gasolina |
      pasajeros_pico_manana | pasajeros_valle | pasajeros_pico_tarde
    
    'paradas': paradas separadas por '|' → "A|B|C|D"
    'tiempos_min': tiempos separados por '|' → "5|3|7" (N-1 tiempos para N paradas)
    
    Complejidad: O(N × S) donde N = filas, S = paradas por ruta
    """
    try:
        import openpyxl
    except ImportError:
        raise ImportError(
            "openpyxl no está instalado. Ejecute: pip install openpyxl"
        )

    wb = openpyxl.load_workbook(filepath)
    ws = wb.active

    routes = []
    headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]

    # Mapeo flexible de columnas
    col_map = {h.strip().lower(): i for i, h in enumerate(headers) if h}

    required = ["nombre", "zona", "paradas", "tiempos_min", "tarifa",
                "gasto_gasolina", "pasajeros_pico_manana",
                "pasajeros_valle", "pasajeros_pico_tarde"]

    missing = [c for c in required if c not in col_map]
    if missing:
        raise ValueError(f"Columnas faltantes en Excel: {missing}")

    for row in ws.iter_rows(min_row=2, values_only=True):
        if not any(row):
            continue  # saltar filas vacías

        try:
            name = str(row[col_map["nombre"]]).strip()
            zone = str(row[col_map["zona"]]).strip()

            # Parsear paradas y tiempos
            stops_raw = str(row[col_map["paradas"]])
            times_raw = str(row[col_map["tiempos_min"]])

            stops = [s.strip() for s in stops_raw.split("|") if s.strip()]
            times = [float(t.strip()) for t in times_raw.split("|") if t.strip()]

            if len(times) != len(stops) - 1:
                raise ValueError(
                    f"Ruta {name!r}: se esperaban {len(stops)-1} tiempos "
                    f"para {len(stops)} paradas, se recibieron {len(times)}."
                )

            # Construir grafo
            graph = RouteGraph()
            for i, (origin, dest) in enumerate(zip(stops[:-1], stops[1:])):
                graph.add_edge(origin, dest, times[i])

            load = PassengerLoad(
                peak_morning=int(row[col_map["pasajeros_pico_manana"]]),
                valley=int(row[col_map["pasajeros_valle"]]),
                peak_afternoon=int(row[col_map["pasajeros_pico_tarde"]]),
            )

            route = Route(
                name=name,
                zone=zone,
                passenger_load=load,
                fare=float(row[col_map["tarifa"]]),
                daily_fuel_cost=float(row[col_map["gasto_gasolina"]]),
                graph=graph,
            )
            routes.append(route)

        except Exception as e:
            print(f"⚠ Error al cargar fila {row}: {e}")
            continue

    return routes


def generate_excel_template(filepath: str) -> None:
    """
    Genera un archivo Excel de plantilla para el usuario.
    Incluye 3 rutas de ejemplo.
    """
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        raise ImportError("openpyxl no está instalado.")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Rutas"

    headers = [
        "nombre", "zona", "paradas", "tiempos_min", "tarifa",
        "gasto_gasolina", "pasajeros_pico_manana", "pasajeros_valle", "pasajeros_pico_tarde"
    ]

    # Estilo encabezados
    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(color="FFFFFF", bold=True)

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    # Datos de ejemplo
    example_data = [
        ["ITA-01 Circular", "Itagüí", "Terminal Itagüí|Ditaires|Fátima|La Paz",
         "5|4|6", 3200, 120000, 38, 18, 42],
        ["ENV-01 Expreso", "Envigado", "El Poblado|Las Vegas|Primavera|Pantanillo",
         "7|5|8", 3500, 145000, 45, 22, 48],
        ["SAB-01 Alimentador", "Sabaneta", "Mayorca|María Auxiliadora|La Doctora|San José",
         "4|6|5", 3100, 110000, 35, 16, 38],
    ]

    for row_idx, row_data in enumerate(example_data, 2):
        for col_idx, value in enumerate(row_data, 1):
            ws.cell(row=row_idx, column=col_idx, value=value)

    # Ajustar ancho de columnas
    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 40)

    wb.save(filepath)
    print(f"✅ Plantilla Excel generada: {filepath}")
