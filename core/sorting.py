"""
Módulo: sorting.py
Implementación de algoritmos de ordenamiento Divide y Vencerás

─────────────────────────────────────────────────────────────
PARADIGMA: DIVIDE Y VENCERÁS (Divide and Conquer)
─────────────────────────────────────────────────────────────
1. DIVIDIR:   Partir el problema en subproblemas más pequeños
2. CONQUISTAR: Resolver cada subproblema recursivamente
3. COMBINAR:  Fusionar las soluciones parciales

Aplicado a ordenamiento de rutas por ganancia diaria:
  - MergeSort: O(N log N) garantizado, estable
  - QuickSort: O(N log N) promedio, O(N²) peor caso

Ambos usan la misma clave de comparación: route.daily_profit
─────────────────────────────────────────────────────────────
"""

from typing import Callable, Any
import time


# ──────────────────────────────────────────────────────────
# ESTADÍSTICAS DE EJECUCIÓN (para análisis académico)
# ──────────────────────────────────────────────────────────

class SortStats:
    """Recolecta métricas durante la ejecución del algoritmo."""
    def __init__(self, algorithm_name: str):
        self.algorithm = algorithm_name
        self.comparisons = 0
        self.swaps = 0
        self.recursive_calls = 0
        self.execution_time_ms = 0.0

    def __repr__(self):
        return (
            f"SortStats({self.algorithm}): "
            f"comparaciones={self.comparisons}, "
            f"intercambios={self.swaps}, "
            f"llamadas_recursivas={self.recursive_calls}, "
            f"tiempo={self.execution_time_ms:.3f}ms"
        )


# ──────────────────────────────────────────────────────────
# MERGE SORT — Divide y Vencerás estable
# ──────────────────────────────────────────────────────────

def merge_sort(
    routes: list,
    key: Callable = lambda r: r.daily_profit,
    reverse: bool = True,
    stats: SortStats = None
) -> list:
    """
    MergeSort: Divide y Vencerás estable.
    
    DIVIDIR:   Partir lista en mitad izquierda y derecha — O(1)
    CONQUISTAR: Ordenar recursivamente cada mitad — T(N/2)
    COMBINAR:   Fusionar dos sublistas ordenadas — O(N)
    
    Recurrencia: T(N) = 2·T(N/2) + O(N)
    Por Teorema Maestro (caso 2): T(N) = O(N log N)
    
    Complejidad temporal: O(N log N) — todos los casos
    Complejidad espacial: O(N) — sublistas temporales
    Estabilidad: SÍ (mantiene orden relativo de elementos iguales)
    
    Args:
        routes: lista de objetos Route
        key: función de comparación (por defecto: daily_profit)
        reverse: True = mayor a menor (más rentable primero)
        stats: objeto SortStats para análisis académico
    """
    if stats is None:
        stats = SortStats("MergeSort")

    stats.recursive_calls += 1

    # CASO BASE: listas de 0 o 1 elemento ya están ordenadas
    if len(routes) <= 1:
        return routes[:]

    # ── FASE 1: DIVIDIR ──────────────────────────────────
    mid = len(routes) // 2
    left = routes[:mid]   # mitad izquierda
    right = routes[mid:]  # mitad derecha

    # ── FASE 2: CONQUISTAR (recursión) ───────────────────
    left_sorted = merge_sort(left, key, reverse, stats)
    right_sorted = merge_sort(right, key, reverse, stats)

    # ── FASE 3: COMBINAR (merge) ──────────────────────────
    return _merge(left_sorted, right_sorted, key, reverse, stats)


def _merge(left: list, right: list, key: Callable, reverse: bool, stats: SortStats) -> list:
    """
    Fusiona dos sublistas ordenadas en una sola lista ordenada.
    Complejidad: O(N) donde N = len(left) + len(right)
    """
    result = []
    i = j = 0

    while i < len(left) and j < len(right):
        stats.comparisons += 1

        left_val = key(left[i])
        right_val = key(right[j])

        # Seleccionar el elemento ganador según dirección de ordenamiento
        if (not reverse and left_val <= right_val) or (reverse and left_val >= right_val):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    # Agregar elementos restantes (ya ordenados)
    result.extend(left[i:])
    result.extend(right[j:])
    return result


# ──────────────────────────────────────────────────────────
# QUICK SORT — Divide y Vencerás in-place
# ──────────────────────────────────────────────────────────

def quick_sort(
    routes: list,
    key: Callable = lambda r: r.daily_profit,
    reverse: bool = True,
    stats: SortStats = None,
    low: int = None,
    high: int = None
) -> list:
    """
    QuickSort: Divide y Vencerás con pivote mediana de 3.
    
    DIVIDIR:   Seleccionar pivote y particionar el array
    CONQUISTAR: Ordenar recursivamente sublistas izq. y der.
    COMBINAR:   Implícito (ordenamiento in-place)
    
    Recurrencia promedio: T(N) = 2·T(N/2) + O(N) → O(N log N)
    Recurrencia peor caso: T(N) = T(N-1) + O(N) → O(N²)
      (peor caso: array ya ordenado con pivote extremo)
    
    Complejidad temporal: O(N log N) promedio, O(N²) peor caso
    Complejidad espacial: O(log N) — pila de recursión
    Estabilidad: NO
    
    Optimización: pivote = mediana de tres (reduce prob. de peor caso)
    """
    if stats is None:
        stats = SortStats("QuickSort")

    routes = list(routes)  # trabajar sobre copia
    _quick_sort_inplace(routes, key, reverse, stats, 0, len(routes) - 1)
    return routes


def _quick_sort_inplace(
    arr: list, key: Callable, reverse: bool,
    stats: SortStats, low: int, high: int
) -> None:
    """QuickSort in-place recursivo."""
    stats.recursive_calls += 1

    if low < high:
        # ── FASE 1: DIVIDIR (particionar) ─────────────────
        pivot_idx = _partition(arr, key, reverse, stats, low, high)

        # ── FASE 2: CONQUISTAR (recursión en sublistas) ───
        _quick_sort_inplace(arr, key, reverse, stats, low, pivot_idx - 1)
        _quick_sort_inplace(arr, key, reverse, stats, pivot_idx + 1, high)

        # ── FASE 3: COMBINAR (implícito, in-place) ────────


def _median_of_three_pivot(arr: list, key: Callable, low: int, high: int) -> int:
    """
    Selecciona el pivote como la mediana entre primero, medio y último.
    Reduce significativamente la probabilidad del peor caso O(N²).
    Complejidad: O(1)
    """
    mid = (low + high) // 2
    a, b, c = key(arr[low]), key(arr[mid]), key(arr[high])

    if (a <= b <= c) or (c <= b <= a):
        return mid
    elif (b <= a <= c) or (c <= a <= b):
        return low
    else:
        return high


def _partition(
    arr: list, key: Callable, reverse: bool,
    stats: SortStats, low: int, high: int
) -> int:
    """
    Particiona el array alrededor del pivote.
    Todos los elementos 'mejores' que el pivote quedan a su izquierda.
    Complejidad: O(N)
    """
    # Usar mediana de 3 como pivote y moverlo al final
    pivot_idx = _median_of_three_pivot(arr, key, low, high)
    arr[pivot_idx], arr[high] = arr[high], arr[pivot_idx]
    pivot_val = key(arr[high])

    i = low - 1  # índice del último elemento "mejor que pivote"

    for j in range(low, high):
        stats.comparisons += 1

        val_j = key(arr[j])
        # Comparar según dirección (reverse=True → mayor primero)
        should_swap = (val_j >= pivot_val) if reverse else (val_j <= pivot_val)

        if should_swap:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
            stats.swaps += 1

    # Colocar pivote en su posición final
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    stats.swaps += 1
    return i + 1


# ──────────────────────────────────────────────────────────
# COMPARADOR DE ALGORITMOS
# ──────────────────────────────────────────────────────────

def compare_algorithms(routes: list, key: Callable = lambda r: r.daily_profit) -> dict:
    """
    Ejecuta ambos algoritmos y compara sus métricas.
    Útil para demostración académica de complejidad.
    
    Complejidad total: O(N log N) × 2 = O(N log N)
    """
    # MergeSort
    ms_stats = SortStats("MergeSort")
    t0 = time.perf_counter()
    ms_result = merge_sort(routes, key=key, reverse=True, stats=ms_stats)
    ms_stats.execution_time_ms = (time.perf_counter() - t0) * 1000

    # QuickSort
    qs_stats = SortStats("QuickSort")
    t0 = time.perf_counter()
    qs_result = quick_sort(routes, key=key, reverse=True, stats=qs_stats)
    qs_stats.execution_time_ms = (time.perf_counter() - t0) * 1000

    # Verificar que ambos producen el mismo orden
    ms_profits = [key(r) for r in ms_result]
    qs_profits = [key(r) for r in qs_result]
    results_match = ms_profits == qs_profits

    return {
        "merge_sort": {
            "result": ms_result,
            "stats": ms_stats,
            "comparisons": ms_stats.comparisons,
            "recursive_calls": ms_stats.recursive_calls,
            "time_ms": round(ms_stats.execution_time_ms, 4),
        },
        "quick_sort": {
            "result": qs_result,
            "stats": qs_stats,
            "comparisons": qs_stats.comparisons,
            "recursive_calls": qs_stats.recursive_calls,
            "time_ms": round(qs_stats.execution_time_ms, 4),
        },
        "results_match": results_match,
        "n": len(routes),
        "theoretical_nlogn": round(len(routes) * (len(routes).bit_length()), 2) if routes else 0,
    }
