"""
Módulo: route.py
Modelo de datos: Ruta de bus alimentador
Encapsula toda la lógica de simulación y cálculo de rentabilidad.

Fórmulas:
  - viajes_diarios = floor(jornada_minutos / tiempo_total_ruta)
  - pasajeros_promedio = promedio ponderado por franjas horarias
  - ingresos = pasajeros_promedio × costo_pasaje × viajes_diarios
  - ganancia = ingresos - gasto_gasolina

Complejidad del cálculo de rentabilidad: O(1) por ruta
Simulación de N rutas: O(N)
"""

from dataclasses import dataclass, field
from math import floor
from core.graph import RouteGraph


# Jornada laboral del bus: 5:00 AM → 9:00 PM = 16 horas = 960 minutos
JORNADA_MINUTOS = 960

# Pesos para el cálculo del promedio ponderado de pasajeros
# Distribución real de una jornada urbana típica:
#   Pico mañana (5am-9am): 4h
#   Valle (9am-5pm): 8h
#   Pico tarde (5pm-9pm): 4h
PESO_PICO_MANANA = 4 / 16   # 0.25
PESO_VALLE = 8 / 16          # 0.50
PESO_PICO_TARDE = 4 / 16    # 0.25


@dataclass
class PassengerLoad:
    """Carga de pasajeros por franja horaria."""
    peak_morning: int    # hora pico mañana (5am–9am)
    valley: int          # horas valle (9am–5pm)
    peak_afternoon: int  # hora pico tarde (5pm–9pm)

    def weighted_average(self) -> float:
        """
        Promedio ponderado según duración de cada franja.
        Complejidad: O(1)
        """
        return (
            self.peak_morning * PESO_PICO_MANANA +
            self.valley * PESO_VALLE +
            self.peak_afternoon * PESO_PICO_TARDE
        )


@dataclass
class Route:
    """
    Representa una ruta de bus alimentador completa.

    Atributos principales:
      - name: identificador único de la ruta
      - zone: zona o sector de la ciudad
      - graph: grafo ponderado de paradas
      - passenger_load: pasajeros por franja horaria
      - fare: costo del pasaje (COP)
      - daily_fuel_cost: gasto diario de gasolina (COP)

    Métricas calculadas (lazy, on demand):
      - total_time: tiempo total de la ruta en minutos
      - daily_trips: viajes posibles en la jornada
      - daily_revenue: ingresos brutos diarios
      - daily_profit: ganancia neta diaria
    """
    name: str
    zone: str
    passenger_load: PassengerLoad
    fare: float            # COP por pasajero
    daily_fuel_cost: float # COP por día
    graph: RouteGraph = field(default_factory=RouteGraph)

    # Cache de resultados calculados
    _total_time: float = field(default=None, init=False, repr=False)
    _daily_trips: int = field(default=None, init=False, repr=False)
    _daily_profit: float = field(default=None, init=False, repr=False)

    def add_stop(self, origin: str, destination: str, time_minutes: float) -> None:
        """Agrega un trayecto al grafo de la ruta. O(1)"""
        self.graph.add_edge(origin, destination, time_minutes)
        # Invalidar caché al modificar el grafo
        self._total_time = None
        self._daily_trips = None
        self._daily_profit = None

    @property
    def total_time(self) -> float:
        """
        Tiempo total de la ruta (suma de pesos del grafo).
        Complejidad: O(V + E) primera vez, O(1) en caché.
        """
        if self._total_time is None:
            self._total_time = self.graph.get_total_time()
        return self._total_time

    @property
    def daily_trips(self) -> int:
        """
        Cantidad de viajes que puede hacer el bus en la jornada.
        Complejidad: O(1) después de calcular total_time.
        
        Fórmula: floor(960 / tiempo_total_ruta)
        """
        if self._daily_trips is None:
            if self.total_time <= 0:
                self._daily_trips = 0
            else:
                self._daily_trips = floor(JORNADA_MINUTOS / self.total_time)
        return self._daily_trips

    @property
    def average_passengers(self) -> float:
        """Promedio ponderado de pasajeros. O(1)"""
        return self.passenger_load.weighted_average()

    @property
    def daily_revenue(self) -> float:
        """
        Ingresos brutos diarios.
        Fórmula: pasajeros_promedio × costo_pasaje × viajes_diarios
        Complejidad: O(1)
        """
        return self.average_passengers * self.fare * self.daily_trips

    @property
    def daily_profit(self) -> float:
        """
        Ganancia neta diaria.
        Fórmula: ingresos - gasto_gasolina
        Complejidad: O(1)
        """
        if self._daily_profit is None:
            self._daily_profit = self.daily_revenue - self.daily_fuel_cost
        return self._daily_profit

    @property
    def profitability_ratio(self) -> float:
        """
        Ratio de rentabilidad: ganancia / gasto_gasolina.
        Permite comparar eficiencia relativa entre rutas.
        Complejidad: O(1)
        """
        if self.daily_fuel_cost == 0:
            return float('inf')
        return self.daily_profit / self.daily_fuel_cost

    def get_summary(self) -> dict:
        """Retorna un resumen serializable de los datos de la ruta."""
        return {
            "name": self.name,
            "zone": self.zone,
            "stops": self.graph.get_stops_count(),
            "path": self.graph.get_path_description(),
            "total_time_min": round(self.total_time, 2),
            "daily_trips": self.daily_trips,
            "avg_passengers": round(self.average_passengers, 2),
            "fare_cop": self.fare,
            "fuel_cost_cop": self.daily_fuel_cost,
            "daily_revenue_cop": round(self.daily_revenue, 2),
            "daily_profit_cop": round(self.daily_profit, 2),
            "profitability_ratio": round(self.profitability_ratio, 4),
        }

    def __repr__(self):
        return (
            f"Route({self.name!r}, zona={self.zone!r}, "
            f"ganancia=${self.daily_profit:,.0f} COP/día)"
        )

    def __lt__(self, other: "Route") -> bool:
        return self.daily_profit < other.daily_profit

    def __eq__(self, other: "Route") -> bool:
        return self.daily_profit == other.daily_profit
