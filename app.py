"""
Módulo: app.py
API Web con Flask — Backend del Sistema de Rutas de Buses Alimentadores

Endpoints:
  GET  /api/routes          → listar todas las rutas
  POST /api/routes          → agregar ruta manualmente
  GET  /api/analyze         → análisis completo de rentabilidad
  GET  /api/compare-algorithms → comparativa MergeSort vs QuickSort
  GET  /api/zones           → análisis por zona
  POST /api/upload-excel    → cargar rutas desde Excel
  GET  /api/simulate        → regenerar datos simulados
  GET  /api/route/<name>    → detalle de una ruta específica
  GET  /                    → interfaz web principal
"""

import os
import json
import sys

# Agregar el directorio raíz al path para imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify, render_template, send_file
from werkzeug.utils import secure_filename

from core.route import Route, PassengerLoad
from core.graph import RouteGraph
from core.analyzer import BruteForceAnalyzer
from core.data_loader import generate_simulated_routes, load_routes_from_excel, generate_excel_template
from core.sorting import compare_algorithms

# Carpetas portables (Windows / Linux)
import tempfile

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(tempfile.gettempdir(), 'bus_uploads')

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'templates'),
    static_folder=os.path.join(BASE_DIR, 'static'),
)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max upload
app.config['UPLOAD_FOLDER'] = UPLOAD_DIR
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ─── Estado global (en producción: usar BD) ──────────────
_routes: list[Route] = []
_analyzer = BruteForceAnalyzer()


def _init_with_simulated_data():
    """Inicializar con datos simulados al arrancar."""
    global _routes, _analyzer
    _routes = generate_simulated_routes(n_per_zone=3)
    _analyzer = BruteForceAnalyzer()
    _analyzer.add_routes(_routes)


def _route_to_dict(route: Route) -> dict:
    """Serializa una Route a dict JSON-safe."""
    return route.get_summary()


# ─────────────────────────────────────────────────────────
# ENDPOINTS API
# ─────────────────────────────────────────────────────────

@app.route('/api/routes', methods=['GET'])
def get_routes():
    """Lista todas las rutas registradas. O(N)"""
    return jsonify({
        "total": len(_routes),
        "routes": [_route_to_dict(r) for r in _routes]
    })


@app.route('/api/routes', methods=['POST'])
def add_route():
    """
    Agrega una ruta manualmente vía JSON.
    
    Body esperado:
    {
      "name": "ITA-05 Directo",
      "zone": "Itagüí",
      "fare": 3200,
      "daily_fuel_cost": 130000,
      "passengers": {"peak_morning": 35, "valley": 18, "peak_afternoon": 40},
      "stops": [
        {"from": "Terminal Itagüí", "to": "Ditaires", "time": 5},
        {"from": "Ditaires", "to": "La Paz", "time": 4},
        {"from": "La Paz", "to": "Pilsen", "time": 6}
      ]
    }
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Body JSON requerido"}), 400

    required = ["name", "zone", "fare", "daily_fuel_cost", "passengers", "stops"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Campos faltantes: {missing}"}), 400

    try:
        load = PassengerLoad(
            peak_morning=data["passengers"]["peak_morning"],
            valley=data["passengers"]["valley"],
            peak_afternoon=data["passengers"]["peak_afternoon"],
        )

        graph = RouteGraph()
        for stop in data["stops"]:
            graph.add_edge(stop["from"], stop["to"], stop["time"])

        route = Route(
            name=data["name"],
            zone=data["zone"],
            passenger_load=load,
            fare=data["fare"],
            daily_fuel_cost=data["daily_fuel_cost"],
            graph=graph,
        )

        _routes.append(route)
        _analyzer.add_route(route)

        return jsonify({
            "message": f"Ruta '{route.name}' agregada exitosamente.",
            "route": _route_to_dict(route)
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/api/analyze', methods=['GET'])
def analyze():
    """
    Análisis completo por fuerza bruta + ordenamiento Divide y Vencerás.
    
    Complejidad: O(N log N)
    """
    if not _routes:
        return jsonify({"error": "No hay rutas registradas."}), 404

    analyzer = BruteForceAnalyzer()
    analyzer.add_routes(_routes)
    report = analyzer.run_full_analysis()

    algo = report.algorithm_comparison
    ms = algo["merge_sort"]
    qs = algo["quick_sort"]

    return jsonify({
        "total_routes": report.total_routes,
        "global_best": _route_to_dict(report.global_best) if report.global_best else None,
        "global_worst": _route_to_dict(report.global_worst) if report.global_worst else None,
        "avg_profit_global": round(report.avg_profit_global, 2),
        "profitable_count": report.profitable_count,
        "loss_count": report.loss_count,
        "sorted_routes": [_route_to_dict(r) for r in report.sorted_routes],
        "algorithm_comparison": {
            "n": algo["n"],
            "theoretical_nlogn": algo["theoretical_nlogn"],
            "results_match": algo["results_match"],
            "merge_sort": {
                "comparisons": ms["comparisons"],
                "recursive_calls": ms["recursive_calls"],
                "time_ms": ms["time_ms"],
            },
            "quick_sort": {
                "comparisons": qs["comparisons"],
                "recursive_calls": qs["recursive_calls"],
                "time_ms": qs["time_ms"],
            }
        },
        "zones": {
            zone: {
                "best_route": za.best_route.name if za.best_route else None,
                "avg_profit": round(za.avg_profit, 2),
                "total_revenue": round(za.total_revenue, 2),
                "route_count": len(za.routes),
                "routes": [_route_to_dict(r) for r in za.routes],
            }
            for zone, za in report.zone_analyses.items()
        }
    })


@app.route('/api/compare-algorithms', methods=['GET'])
def compare_algos():
    """
    Compara MergeSort vs QuickSort con estadísticas detalladas.
    Útil para demostración académica.
    """
    if not _routes:
        return jsonify({"error": "No hay rutas."}), 404

    result = compare_algorithms(_routes, key=lambda r: r.daily_profit)

    ms = result["merge_sort"]
    qs = result["quick_sort"]

    return jsonify({
        "n": result["n"],
        "theoretical_nlogn": result["theoretical_nlogn"],
        "results_match": result["results_match"],
        "merge_sort": {
            "algorithm": "MergeSort",
            "paradigm": "Divide y Vencerás (estable)",
            "complexity_best": "O(N log N)",
            "complexity_worst": "O(N log N)",
            "space": "O(N)",
            "stable": True,
            "comparisons": ms["comparisons"],
            "recursive_calls": ms["recursive_calls"],
            "time_ms": ms["time_ms"],
            "top3": [_route_to_dict(r) for r in ms["result"][:3]],
        },
        "quick_sort": {
            "algorithm": "QuickSort (mediana de 3)",
            "paradigm": "Divide y Vencerás (in-place)",
            "complexity_best": "O(N log N)",
            "complexity_worst": "O(N²) — raro con mediana de 3",
            "space": "O(log N)",
            "stable": False,
            "comparisons": qs["comparisons"],
            "recursive_calls": qs["recursive_calls"],
            "time_ms": qs["time_ms"],
            "top3": [_route_to_dict(r) for r in qs["result"][:3]],
        }
    })


@app.route('/api/zones', methods=['GET'])
def zones_analysis():
    """Análisis de rentabilidad agrupado por zona."""
    if not _routes:
        return jsonify({"error": "No hay rutas."}), 404

    analyzer = BruteForceAnalyzer()
    analyzer.add_routes(_routes)
    report = analyzer.run_full_analysis()

    return jsonify({
        "zones": {
            zone: {
                "zone": zone,
                "route_count": len(za.routes),
                "best_route": _route_to_dict(za.best_route) if za.best_route else None,
                "worst_route": _route_to_dict(za.worst_route) if za.worst_route else None,
                "avg_profit": round(za.avg_profit, 2),
                "total_revenue": round(za.total_revenue, 2),
                "routes_ranked": [_route_to_dict(r) for r in za.routes],
            }
            for zone, za in report.zone_analyses.items()
        }
    })


@app.route('/api/route/<path:route_name>', methods=['GET'])
def get_route_detail(route_name):
    """Detalle completo de una ruta específica."""
    route = next((r for r in _routes if r.name == route_name), None)
    if not route:
        return jsonify({"error": f"Ruta '{route_name}' no encontrada."}), 404

    summary = _route_to_dict(route)
    summary["passenger_detail"] = {
        "peak_morning": route.passenger_load.peak_morning,
        "valley": route.passenger_load.valley,
        "peak_afternoon": route.passenger_load.peak_afternoon,
        "weighted_average": round(route.average_passengers, 2),
    }
    return jsonify(summary)


@app.route('/api/simulate', methods=['POST'])
def regenerate_simulation():
    """Regenera los datos simulados con N rutas por zona."""
    global _routes, _analyzer
    data = request.get_json() or {}
    n_per_zone = data.get("n_per_zone", 3)
    n_per_zone = max(1, min(n_per_zone, 10))  # entre 1 y 10

    _routes = generate_simulated_routes(n_per_zone=n_per_zone)
    _analyzer = BruteForceAnalyzer()
    _analyzer.add_routes(_routes)

    return jsonify({
        "message": f"Simulación regenerada: {len(_routes)} rutas ({n_per_zone} por zona).",
        "total_routes": len(_routes),
    })


@app.route('/api/upload-excel', methods=['POST'])
def upload_excel():
    """Carga rutas desde archivo Excel subido por el usuario."""
    global _routes, _analyzer

    if 'file' not in request.files:
        return jsonify({"error": "No se encontró el archivo."}), 400

    file = request.files['file']
    if not file.filename.endswith(('.xlsx', '.xls')):
        return jsonify({"error": "Solo se aceptan archivos .xlsx o .xls"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    try:
        new_routes = load_routes_from_excel(filepath)
        _routes.extend(new_routes)
        _analyzer.add_routes(new_routes)

        return jsonify({
            "message": f"Se cargaron {len(new_routes)} rutas desde Excel.",
            "new_routes": [_route_to_dict(r) for r in new_routes],
            "total_routes": len(_routes),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


@app.route('/api/download-template', methods=['GET'])
def download_template():
    """Descarga la plantilla Excel para carga de rutas."""
    template_path = os.path.join(tempfile.gettempdir(), 'plantilla_rutas.xlsx')
    generate_excel_template(template_path)
    return send_file(
        template_path,
        as_attachment=True,
        download_name='plantilla_rutas_buses.xlsx',
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )


@app.route('/api/reset', methods=['POST'])
def reset():
    """Resetea el sistema y recarga datos simulados."""
    global _routes, _analyzer
    _routes = []
    _analyzer = BruteForceAnalyzer()
    _init_with_simulated_data()
    return jsonify({"message": f"Sistema reseteado. {len(_routes)} rutas simuladas cargadas."})


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "routes_loaded": len(_routes)})


# ─── Interfaz web (templates + static) ───────────────────
@app.route('/')
def index():
    return render_template('index.html')


if __name__ == '__main__':
    _init_with_simulated_data()
    print(f"✅ Sistema iniciado con {len(_routes)} rutas simuladas.")
    print("🚌 Servidor disponible en http://localhost:5000")
    app.run(debug=False, host='0.0.0.0', port=5000)
