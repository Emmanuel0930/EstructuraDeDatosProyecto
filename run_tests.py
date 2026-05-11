import sys
sys.path.insert(0, '.')
from core.graph import RouteGraph
from core.route import Route, PassengerLoad
from core.sorting import compare_algorithms
from core.analyzer import BruteForceAnalyzer
from core.data_loader import generate_simulated_routes

# Test graph
g = RouteGraph()
g.add_edge('Terminal', 'Ditaires', 5)
g.add_edge('Ditaires', 'Fatima', 4)
g.add_edge('Fatima', 'La Paz', 6)
assert g.get_total_time() == 15.0
print("Graph OK, total time:", g.get_total_time())

# Test Route
r = Route(
    name='ITA-01 Test',
    zone='Itagui',
    passenger_load=PassengerLoad(38, 18, 42),
    fare=3200,
    daily_fuel_cost=130000,
    graph=g,
)
print("Viajes/dia:", r.daily_trips)
print("Ganancia:", r.daily_profit)
assert r.daily_trips == 64  # floor(960/15)

# Test simulation
routes = generate_simulated_routes(n_per_zone=3)
assert len(routes) == 18
print("Rutas simuladas:", len(routes))

# Test sorting
result = compare_algorithms(routes, key=lambda r: r.daily_profit)
ms = result['merge_sort']
qs = result['quick_sort']
print("MergeSort comparaciones:", ms['comparisons'])
print("QuickSort comparaciones:", qs['comparisons'])
assert result['results_match'], "Algoritmos deben producir el mismo resultado"
print("Resultados iguales: OK")

# Test full analysis
analyzer = BruteForceAnalyzer()
analyzer.add_routes(routes)
report = analyzer.run_full_analysis()
print("Mejor ruta:", report.global_best.name)
print("Rentables:", report.profitable_count, "/", report.total_routes)
assert report.total_routes == 18
print()
print("TODOS LOS TESTS PASARON OK")
