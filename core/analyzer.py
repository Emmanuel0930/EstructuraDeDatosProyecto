"""
Módulo: analyzer.py
Motor de análisis de rentabilidad por fuerza bruta + comparación por zonas.

Fuerza bruta: evalúa TODAS las rutas sin filtrar ni heurísticas.
  - Complejidad: O(N) para evaluación, O(N log N) para ordenamiento
  - Comparación por zona: O(Z × N/Z) = O(N) donde Z = número de zonas
"""

from dataclasses import dataclass, field
from typing import Optional
from core.route import Route
from core.sorting import merge_sort, quick_sort, compare_algorithms, SortStats


@dataclass
class ZoneAnalysis:
    """Resultado del análisis de una zona específica."""
    zone: str
    routes: list  # rutas de esta zona, ordenadas por rentabilidad
    best_route: Optional[Route]
    worst_route: Optional[Route]
    avg_profit: float
    total_revenue: float

    def __repr__(self):
        return (
            f"ZoneAnalysis(zona={self.zone!r}, "
            f"rutas={len(self.routes)}, "
            f"mejor={self.best_route.name if self.best_route else 'N/A'!r}, "
            f"ganancia_promedio=${self.avg_profit:,.0f})"
        )


@dataclass
class AnalysisReport:
    """Reporte completo del análisis de todas las rutas."""
    total_routes: int
    sorted_routes: list          # todas las rutas ordenadas por ganancia
    zone_analyses: dict          # análisis por zona
    algorithm_comparison: dict   # comparativa MergeSort vs QuickSort
    global_best: Optional[Route]
    global_worst: Optional[Route]
    avg_profit_global: float
    profitable_count: int        # rutas con ganancia > 0
    loss_count: int              # rutas con pérdida

    def get_top_n(self, n: int = 5) -> list:
        """Retorna las N rutas más rentables. O(1) sobre lista ya ordenada."""
        return self.sorted_routes[:n]

    def get_bottom_n(self, n: int = 5) -> list:
        """Retorna las N rutas menos rentables. O(1) sobre lista ya ordenada."""
        return self.sorted_routes[-n:]


class BruteForceAnalyzer:
    """
    Analizador de rentabilidad por fuerza bruta.
    
    Evalúa TODAS las combinaciones y rutas sin ningún atajo heurístico.
    En este contexto, 'fuerza bruta' significa:
      - Calcular la rentabilidad de cada ruta individualmente
      - No descartar ninguna ruta sin evaluarla
      - Ordenar el resultado completo
    
    Complejidad:
      - Evaluación: O(N) — una pasada por todas las rutas
      - Ordenamiento: O(N log N) — MergeSort o QuickSort
      - Análisis por zona: O(N) — agrupación y comparación
      - Total: O(N log N) dominado por el ordenamiento
    """

    def __init__(self):
        self.routes: list[Route] = []

    def add_route(self, route: Route) -> None:
        """Agrega una ruta al sistema. O(1) amortizado."""
        self.routes.append(route)

    def add_routes(self, routes: list[Route]) -> None:
        """Agrega múltiples rutas. O(K) donde K = len(routes)."""
        self.routes.extend(routes)

    def evaluate_all(self) -> list[dict]:
        """
        FUERZA BRUTA: Evalúa TODAS las rutas sin excepción.
        
        Recorre cada ruta y calcula su rentabilidad completa.
        No usa heurísticas ni filtros previos.
        
        Complejidad: O(N) — N = número de rutas
        Cada evaluación individual: O(V + E) por el grafo + O(1) cálculos
        """
        results = []
        for route in self.routes:  # evaluar TODAS — fuerza bruta
            results.append(route.get_summary())
        return results

    def sort_by_profitability(self, algorithm: str = "merge") -> tuple[list, SortStats]:
        """
        Ordena todas las rutas de mayor a menor rentabilidad.
        
        Args:
            algorithm: "merge" para MergeSort, "quick" para QuickSort
        
        Complejidad: O(N log N)
        """
        stats = SortStats(algorithm)

        if algorithm == "merge":
            sorted_routes = merge_sort(
                self.routes,
                key=lambda r: r.daily_profit,
                reverse=True,
                stats=stats
            )
        elif algorithm == "quick":
            sorted_routes = quick_sort(
                self.routes,
                key=lambda r: r.daily_profit,
                reverse=True,
                stats=stats
            )
        else:
            raise ValueError(f"Algoritmo desconocido: {algorithm!r}. Use 'merge' o 'quick'.")

        return sorted_routes, stats

    def analyze_by_zone(self, sorted_routes: list) -> dict[str, ZoneAnalysis]:
        """
        Agrupa y compara rutas dentro de cada zona.
        
        Divide y Vencerás implícito: el problema de "encontrar la mejor
        ruta por zona" se divide en subproblemas por zona, resueltos
        independientemente.
        
        Complejidad: O(N) — una pasada de agrupación
        El ordenamiento interno por zona es O(Z × (N/Z) log(N/Z))
        donde Z = número de zonas → amortizado O(N log N)
        """
        # Agrupar rutas por zona — O(N)
        zone_groups: dict[str, list[Route]] = {}
        for route in sorted_routes:
            zone = route.zone
            if zone not in zone_groups:
                zone_groups[zone] = []
            zone_groups[zone].append(route)

        # Analizar cada zona — O(Z)
        zone_analyses = {}
        for zone, zone_routes in zone_groups.items():
            # Las rutas ya vienen ordenadas globalmente, pero ordenamos por zona
            zone_sorted = merge_sort(zone_routes, key=lambda r: r.daily_profit, reverse=True)

            profits = [r.daily_profit for r in zone_sorted]
            revenues = [r.daily_revenue for r in zone_sorted]

            zone_analyses[zone] = ZoneAnalysis(
                zone=zone,
                routes=zone_sorted,
                best_route=zone_sorted[0] if zone_sorted else None,
                worst_route=zone_sorted[-1] if zone_sorted else None,
                avg_profit=sum(profits) / len(profits) if profits else 0,
                total_revenue=sum(revenues),
            )

        return zone_analyses

    def run_full_analysis(self) -> AnalysisReport:
        """
        Pipeline completo de análisis:
        1. Evaluar TODAS las rutas (fuerza bruta) — O(N)
        2. Comparar MergeSort vs QuickSort — O(N log N)
        3. Analizar por zona — O(N log N)
        4. Generar reporte final — O(1)
        
        Complejidad total: O(N log N)
        """
        if not self.routes:
            raise ValueError("No hay rutas registradas. Agregue rutas antes de analizar.")

        # Paso 1: Evaluar todas (fuerza bruta) — O(N)
        self.evaluate_all()

        # Paso 2: Comparar ambos algoritmos — O(N log N) × 2
        algo_comparison = compare_algorithms(
            self.routes,
            key=lambda r: r.daily_profit
        )

        # Usar resultado de MergeSort como lista principal (más estable)
        sorted_routes = algo_comparison["merge_sort"]["result"]

        # Paso 3: Análisis por zona — O(N log N)
        zone_analyses = self.analyze_by_zone(sorted_routes)

        # Paso 4: Estadísticas globales — O(N)
        profits = [r.daily_profit for r in sorted_routes]
        profitable = sum(1 for p in profits if p > 0)

        return AnalysisReport(
            total_routes=len(self.routes),
            sorted_routes=sorted_routes,
            zone_analyses=zone_analyses,
            algorithm_comparison=algo_comparison,
            global_best=sorted_routes[0] if sorted_routes else None,
            global_worst=sorted_routes[-1] if sorted_routes else None,
            avg_profit_global=sum(profits) / len(profits) if profits else 0,
            profitable_count=profitable,
            loss_count=len(profits) - profitable,
        )
