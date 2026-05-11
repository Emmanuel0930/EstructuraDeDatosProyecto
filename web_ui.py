"""
Módulo: web_ui.py
Interfaz web funcional — orientada a demostración algorítmica
Estética: industrial/técnica, colores oscuros con acentos en verde-lima
"""

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sistema de Rutas de Buses Alimentadores</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Barlow+Condensed:wght@400;600;700;900&display=swap');

  :root {
    --bg: #0a0d0f;
    --surface: #111518;
    --surface2: #181d21;
    --border: #252c32;
    --accent: #a8e63d;
    --accent2: #5bc4f5;
    --accent3: #f5a623;
    --red: #f05252;
    --text: #d4dce6;
    --muted: #5a6878;
    --mono: 'JetBrains Mono', monospace;
    --sans: 'Barlow Condensed', sans-serif;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    background: var(--bg);
    color: var(--text);
    font-family: var(--mono);
    font-size: 13px;
    min-height: 100vh;
  }

  /* ── HEADER ─────────────────────────────────── */
  header {
    background: var(--surface);
    border-bottom: 2px solid var(--accent);
    padding: 16px 32px;
    display: flex;
    align-items: center;
    gap: 20px;
    position: sticky;
    top: 0;
    z-index: 100;
  }
  .logo {
    font-family: var(--sans);
    font-size: 22px;
    font-weight: 900;
    color: var(--accent);
    letter-spacing: 2px;
    text-transform: uppercase;
  }
  .logo span { color: var(--accent2); }
  .header-badge {
    background: var(--border);
    border: 1px solid var(--muted);
    color: var(--muted);
    padding: 3px 10px;
    font-size: 10px;
    letter-spacing: 1px;
    text-transform: uppercase;
  }
  .header-status {
    margin-left: auto;
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 11px;
    color: var(--muted);
  }
  .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--accent); animation: pulse 2s infinite; }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.4} }

  /* ── LAYOUT ──────────────────────────────────── */
  .container { max-width: 1400px; margin: 0 auto; padding: 24px 32px; }

  .nav-tabs {
    display: flex;
    gap: 2px;
    margin-bottom: 24px;
    border-bottom: 1px solid var(--border);
  }
  .tab {
    font-family: var(--sans);
    font-weight: 700;
    font-size: 13px;
    letter-spacing: 1px;
    text-transform: uppercase;
    padding: 10px 20px;
    background: transparent;
    border: none;
    color: var(--muted);
    cursor: pointer;
    border-bottom: 3px solid transparent;
    transition: all .2s;
  }
  .tab:hover { color: var(--text); }
  .tab.active { color: var(--accent); border-bottom-color: var(--accent); }

  .panel { display: none; }
  .panel.active { display: block; }

  /* ── CARDS ───────────────────────────────────── */
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    padding: 20px;
    margin-bottom: 16px;
  }
  .card-title {
    font-family: var(--sans);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 16px;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--border);
  }

  .grid-4 { display: grid; grid-template-columns: repeat(4,1fr); gap: 12px; margin-bottom: 20px; }
  .grid-2 { display: grid; grid-template-columns: repeat(2,1fr); gap: 16px; }
  .grid-3 { display: grid; grid-template-columns: repeat(3,1fr); gap: 16px; }

  .stat-box {
    background: var(--surface2);
    border: 1px solid var(--border);
    padding: 16px;
    text-align: center;
  }
  .stat-value {
    font-family: var(--sans);
    font-size: 28px;
    font-weight: 900;
    color: var(--accent);
    display: block;
  }
  .stat-label { font-size: 10px; color: var(--muted); letter-spacing: 1px; text-transform: uppercase; margin-top: 4px; }

  /* ── TABLA ───────────────────────────────────── */
  .data-table { width: 100%; border-collapse: collapse; }
  .data-table th {
    font-family: var(--sans);
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: var(--muted);
    padding: 8px 12px;
    text-align: left;
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
  }
  .data-table td {
    padding: 10px 12px;
    border-bottom: 1px solid var(--border);
    font-size: 12px;
    vertical-align: middle;
  }
  .data-table tr:hover td { background: var(--surface2); }
  .data-table tr.rank-1 td:first-child { color: var(--accent); font-weight: 700; }
  .data-table tr.rank-2 td:first-child { color: var(--accent2); }
  .data-table tr.rank-3 td:first-child { color: var(--accent3); }

  .profit-pos { color: var(--accent); }
  .profit-neg { color: var(--red); }

  .rank-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 22px;
    height: 22px;
    font-size: 10px;
    font-weight: 700;
    background: var(--border);
    color: var(--muted);
  }
  .rank-1 .rank-badge { background: var(--accent); color: var(--bg); }
  .rank-2 .rank-badge { background: var(--accent2); color: var(--bg); }
  .rank-3 .rank-badge { background: var(--accent3); color: var(--bg); }

  /* ── BOTONES ──────────────────────────────────── */
  .btn {
    font-family: var(--sans);
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    padding: 10px 20px;
    border: none;
    cursor: pointer;
    transition: all .15s;
  }
  .btn-primary { background: var(--accent); color: var(--bg); }
  .btn-primary:hover { background: #c2ff4a; }
  .btn-secondary { background: var(--border); color: var(--text); }
  .btn-secondary:hover { background: #2e3842; }
  .btn-danger { background: var(--red); color: white; }
  .btn-sm { padding: 6px 14px; font-size: 11px; }

  .btn-row { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 16px; }

  /* ── FORMULARIO ───────────────────────────────── */
  .form-group { margin-bottom: 16px; }
  label { display: block; font-size: 10px; color: var(--muted); letter-spacing: 1px; text-transform: uppercase; margin-bottom: 6px; }
  input, select, textarea {
    width: 100%;
    background: var(--surface2);
    border: 1px solid var(--border);
    color: var(--text);
    font-family: var(--mono);
    font-size: 12px;
    padding: 8px 12px;
    outline: none;
  }
  input:focus, select:focus { border-color: var(--accent); }
  textarea { resize: vertical; min-height: 80px; }

  /* ── ALGORITHM PANEL ──────────────────────────── */
  .algo-card {
    background: var(--surface2);
    border: 1px solid var(--border);
    padding: 20px;
  }
  .algo-title { font-family: var(--sans); font-size: 18px; font-weight: 900; color: var(--accent); margin-bottom: 4px; }
  .algo-subtitle { font-size: 11px; color: var(--muted); margin-bottom: 16px; }
  .complexity-badge {
    display: inline-block;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 700;
    margin: 2px;
  }
  .badge-green { background: rgba(168,230,61,.15); color: var(--accent); border: 1px solid var(--accent); }
  .badge-blue { background: rgba(91,196,245,.15); color: var(--accent2); border: 1px solid var(--accent2); }
  .badge-orange { background: rgba(245,166,35,.15); color: var(--accent3); border: 1px solid var(--accent3); }

  .metric-row { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid var(--border); }
  .metric-row:last-child { border-bottom: none; }
  .metric-key { color: var(--muted); font-size: 11px; }
  .metric-val { color: var(--text); font-weight: 600; }

  /* ── GRAPH VISUAL ─────────────────────────────── */
  .graph-viz {
    background: var(--surface2);
    border: 1px solid var(--border);
    padding: 12px;
    font-size: 11px;
    line-height: 2;
    letter-spacing: 0.5px;
    word-break: break-all;
  }
  .stop-node {
    display: inline-block;
    background: rgba(168,230,61,.1);
    border: 1px solid var(--accent);
    color: var(--accent);
    padding: 1px 8px;
    font-size: 10px;
    margin: 1px;
  }
  .edge-arrow { color: var(--muted); margin: 0 4px; }
  .edge-weight { color: var(--accent3); font-size: 10px; }

  /* ── ZONE CARDS ───────────────────────────────── */
  .zone-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-top: 3px solid var(--accent2);
    padding: 16px;
  }
  .zone-name { font-family: var(--sans); font-size: 18px; font-weight: 900; color: var(--accent2); }
  .zone-best { font-size: 11px; color: var(--accent); margin-top: 8px; }

  /* ── LOADING ──────────────────────────────────── */
  .loading { text-align: center; padding: 40px; color: var(--muted); font-size: 13px; }
  .spinner {
    display: inline-block;
    width: 20px; height: 20px;
    border: 2px solid var(--border);
    border-top-color: var(--accent);
    border-radius: 50%;
    animation: spin .7s linear infinite;
    margin-right: 10px;
    vertical-align: middle;
  }
  @keyframes spin { to { transform: rotate(360deg); } }

  .alert { padding: 12px 16px; margin-bottom: 12px; font-size: 12px; }
  .alert-success { background: rgba(168,230,61,.1); border-left: 3px solid var(--accent); color: var(--accent); }
  .alert-error { background: rgba(240,82,82,.1); border-left: 3px solid var(--red); color: var(--red); }

  /* ── STOPS INPUT ──────────────────────────────── */
  .stops-list { display: flex; flex-direction: column; gap: 8px; }
  .stop-row { display: grid; grid-template-columns: 1fr 1fr 80px 28px; gap: 8px; align-items: center; }
  .stop-row-header { display: grid; grid-template-columns: 1fr 1fr 80px 28px; gap: 8px; }
  .remove-stop { background: var(--red); color: white; border: none; cursor: pointer; font-size: 14px; font-weight: bold; width: 28px; height: 28px; }

  .code-block {
    background: var(--surface2);
    border: 1px solid var(--border);
    padding: 16px;
    font-size: 11px;
    line-height: 1.8;
    overflow-x: auto;
  }
  .kw { color: var(--accent2); }
  .fn { color: var(--accent); }
  .cm { color: var(--muted); }
  .st { color: var(--accent3); }
  .nb { color: #e0a0ff; }

  .progress-bar { background: var(--border); height: 6px; margin-top: 6px; }
  .progress-fill { background: var(--accent); height: 6px; transition: width .5s; }
  .progress-fill.blue { background: var(--accent2); }

  @media (max-width: 900px) {
    .grid-4 { grid-template-columns: repeat(2,1fr); }
    .grid-3 { grid-template-columns: 1fr; }
    .grid-2 { grid-template-columns: 1fr; }
    .container { padding: 16px; }
  }
</style>
</head>
<body>

<header>
  <div class="logo">Bus<span>Ruta</span> AMVA</div>
  <div class="header-badge">Sistema de Análisis</div>
  <div class="header-badge">Divide y Vencerás</div>
  <div class="header-status">
    <div class="dot"></div>
    <span id="status-text">Cargando...</span>
  </div>
</header>

<div class="container">

  <div class="nav-tabs">
    <button class="tab active" onclick="showPanel('dashboard')">Dashboard</button>
    <button class="tab" onclick="showPanel('routes')">Rutas</button>
    <button class="tab" onclick="showPanel('algorithms')">Algoritmos</button>
    <button class="tab" onclick="showPanel('zones')">Zonas</button>
    <button class="tab" onclick="showPanel('register')">Registrar Ruta</button>
    <button class="tab" onclick="showPanel('complexity')">Complejidad Big-O</button>
  </div>

  <!-- ═══════════════════════════════════════════ -->
  <!-- DASHBOARD                                   -->
  <!-- ═══════════════════════════════════════════ -->
  <div id="panel-dashboard" class="panel active">
    <div class="btn-row">
      <button class="btn btn-primary" onclick="runAnalysis()">▶ Ejecutar Análisis</button>
      <button class="btn btn-secondary" onclick="resetSystem()">↺ Resetear Datos</button>
      <button class="btn btn-secondary" onclick="resimulate()">⚡ Re-simular</button>
    </div>
    <div id="dashboard-content">
      <div class="loading"><div class="spinner"></div>Ejecute el análisis para ver resultados...</div>
    </div>
  </div>

  <!-- ═══════════════════════════════════════════ -->
  <!-- RUTAS                                       -->
  <!-- ═══════════════════════════════════════════ -->
  <div id="panel-routes" class="panel">
    <div id="routes-content">
      <div class="loading"><div class="spinner"></div>Cargando rutas...</div>
    </div>
  </div>

  <!-- ═══════════════════════════════════════════ -->
  <!-- ALGORITMOS                                  -->
  <!-- ═══════════════════════════════════════════ -->
  <div id="panel-algorithms" class="panel">
    <div class="btn-row">
      <button class="btn btn-primary" onclick="loadAlgorithmComparison()">▶ Comparar Algoritmos</button>
    </div>
    <div id="algorithms-content">
      <div class="loading">Haga clic en "Comparar Algoritmos" para ejecutar el benchmark.</div>
    </div>
  </div>

  <!-- ═══════════════════════════════════════════ -->
  <!-- ZONAS                                       -->
  <!-- ═══════════════════════════════════════════ -->
  <div id="panel-zones" class="panel">
    <div class="btn-row">
      <button class="btn btn-primary" onclick="loadZones()">▶ Analizar Zonas</button>
    </div>
    <div id="zones-content">
      <div class="loading">Haga clic en "Analizar Zonas".</div>
    </div>
  </div>

  <!-- ═══════════════════════════════════════════ -->
  <!-- REGISTRAR RUTA                              -->
  <!-- ═══════════════════════════════════════════ -->
  <div id="panel-register" class="panel">
    <div class="grid-2">
      <div>
        <div class="card">
          <div class="card-title">Nueva Ruta Manual</div>
          <div id="form-alert"></div>

          <div class="grid-2">
            <div class="form-group">
              <label>Nombre de la Ruta</label>
              <input type="text" id="f-name" placeholder="ITA-01 Circular">
            </div>
            <div class="form-group">
              <label>Zona / Sector</label>
              <select id="f-zone">
                <option>Itagüí</option><option>Envigado</option><option>Sabaneta</option>
                <option>Bello</option><option>La Estrella</option><option>Caldas</option>
              </select>
            </div>
          </div>

          <div class="grid-2">
            <div class="form-group">
              <label>Tarifa (COP/pasajero)</label>
              <input type="number" id="f-fare" value="3200" min="1000">
            </div>
            <div class="form-group">
              <label>Gasto diario gasolina (COP)</label>
              <input type="number" id="f-fuel" value="130000" min="0">
            </div>
          </div>

          <div class="card-title" style="margin-top:8px">Pasajeros por Franja</div>
          <div class="grid-3">
            <div class="form-group">
              <label>🌅 Pico Mañana (5-9am)</label>
              <input type="number" id="f-pm" value="38" min="0">
            </div>
            <div class="form-group">
              <label>☀️ Horas Valle (9am-5pm)</label>
              <input type="number" id="f-valley" value="18" min="0">
            </div>
            <div class="form-group">
              <label>🌆 Pico Tarde (5-9pm)</label>
              <label></label>
              <input type="number" id="f-pa" value="42" min="0">
            </div>
          </div>

          <div class="card-title" style="margin-top:8px">Paradas del Grafo</div>
          <div class="stop-row-header" style="font-size:10px;color:var(--muted);text-transform:uppercase;letter-spacing:1px;margin-bottom:6px;">
            <span>Desde (Nodo Origen)</span>
            <span>Hasta (Nodo Destino)</span>
            <span>Tiempo (min)</span>
            <span></span>
          </div>
          <div class="stops-list" id="stops-list">
            <div class="stop-row">
              <input type="text" placeholder="Terminal" class="stop-from">
              <input type="text" placeholder="Parada A" class="stop-to">
              <input type="number" placeholder="5" class="stop-time" min="1">
              <button class="remove-stop" onclick="removeStop(this)">×</button>
            </div>
            <div class="stop-row">
              <input type="text" placeholder="Parada A" class="stop-from">
              <input type="text" placeholder="Parada B" class="stop-to">
              <input type="number" placeholder="4" class="stop-time" min="1">
              <button class="remove-stop" onclick="removeStop(this)">×</button>
            </div>
          </div>

          <div style="margin-top:10px;display:flex;gap:8px;">
            <button class="btn btn-secondary btn-sm" onclick="addStop()">+ Agregar Parada</button>
            <button class="btn btn-primary" onclick="submitRoute()">✓ Registrar Ruta</button>
          </div>
        </div>
      </div>

      <div>
        <div class="card">
          <div class="card-title">Importar desde Excel</div>
          <p style="font-size:12px;color:var(--muted);margin-bottom:16px;line-height:1.6;">
            Suba un archivo .xlsx con las rutas. Descargue la plantilla para ver el formato requerido.
          </p>
          <div class="form-group">
            <input type="file" id="excel-file" accept=".xlsx,.xls">
          </div>
          <div style="display:flex;gap:8px;">
            <button class="btn btn-primary btn-sm" onclick="uploadExcel()">⬆ Subir Excel</button>
            <a href="/api/download-template" class="btn btn-secondary btn-sm" style="text-decoration:none">⬇ Plantilla</a>
          </div>
          <div id="excel-alert" style="margin-top:12px;"></div>
        </div>

        <div class="card">
          <div class="card-title">Vista previa del Grafo</div>
          <div class="graph-viz" id="graph-preview">
            <span style="color:var(--muted)">Complete las paradas para ver la representación del grafo...</span>
          </div>
          <div style="margin-top:12px;font-size:11px;color:var(--muted)">
            <strong style="color:var(--accent)">Nodos</strong> = Paradas &nbsp;|&nbsp;
            <strong style="color:var(--accent2)">Aristas</strong> = Trayectos &nbsp;|&nbsp;
            <strong style="color:var(--accent3)">Peso</strong> = Tiempo (min)
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- ═══════════════════════════════════════════ -->
  <!-- COMPLEJIDAD BIG-O                           -->
  <!-- ═══════════════════════════════════════════ -->
  <div id="panel-complexity" class="panel">
    <div class="grid-2">
      <div class="card">
        <div class="card-title">Análisis de Complejidad Algorítmica</div>

        <div style="margin-bottom:20px">
          <div style="font-family:var(--sans);font-size:16px;font-weight:700;color:var(--accent);margin-bottom:8px">
            MergeSort — Divide y Vencerás
          </div>
          <div class="code-block">
<span class="cm"># Recurrencia de MergeSort:</span>
<span class="kw">T</span>(N) = <span class="nb">2</span>·<span class="kw">T</span>(N/<span class="nb">2</span>) + <span class="st">O</span>(N)

<span class="cm"># Por Teorema Maestro (caso 2):</span>
<span class="cm"># a=2, b=2, f(n)=N → log_b(a)=1 → f(n)=Θ(N^1)</span>
⟹ <span class="kw">T</span>(N) = <span class="st">O</span>(N <span class="fn">log</span> N)

<span class="cm"># Árbol de recursión para N=8 rutas:</span>
<span class="cm"># Nivel 0: [8 rutas]         → 1 llamada,  costo N</span>
<span class="cm"># Nivel 1: [4] [4]           → 2 llamadas, costo N</span>
<span class="cm"># Nivel 2: [2][2] [2][2]     → 4 llamadas, costo N</span>
<span class="cm"># Nivel 3: [1][1]×8          → 8 casos base</span>
<span class="cm"># Total: log₂(8)=3 niveles × costo N = O(N log N)</span>

<span class="cm"># Espacio: O(N) — sublistas temporales en merge()</span>
<span class="cm"># Estabilidad: SÍ — preserva orden en empates</span>
          </div>
        </div>

        <div style="margin-bottom:20px">
          <div style="font-family:var(--sans);font-size:16px;font-weight:700;color:var(--accent2);margin-bottom:8px">
            QuickSort — Divide y Vencerás
          </div>
          <div class="code-block">
<span class="cm"># Recurrencia promedio (pivote mediana-3):</span>
<span class="kw">T</span>(N) = <span class="nb">2</span>·<span class="kw">T</span>(N/<span class="nb">2</span>) + <span class="st">O</span>(N)  → <span class="st">O</span>(N <span class="fn">log</span> N)

<span class="cm"># Peor caso (pivote siempre extremo):</span>
<span class="kw">T</span>(N) = <span class="kw">T</span>(N-<span class="nb">1</span>) + <span class="st">O</span>(N)  → <span class="st">O</span>(N²)

<span class="cm"># La optimización mediana-3 reduce P(peor caso) a ≈0</span>
<span class="cm"># para datos aleatorios o casi ordenados.</span>

<span class="cm"># Espacio: O(log N) — pila de recursión (in-place)</span>
<span class="cm"># Estabilidad: NO</span>
          </div>
        </div>

        <div>
          <div style="font-family:var(--sans);font-size:16px;font-weight:700;color:var(--accent3);margin-bottom:8px">
            Grafo de Ruta — Representación
          </div>
          <div class="code-block">
<span class="cm"># Estructura: Lista de adyacencia</span>
<span class="cm"># Espacio: O(V + E)</span>
<span class="cm"># V = paradas, E = trayectos entre paradas</span>

<span class="cm"># add_node()  → O(1)</span>
<span class="cm"># add_edge()  → O(1)</span>
<span class="cm"># get_total_time() → O(V + E)  ← suma de pesos</span>

<span class="cm"># Ejemplo para ruta A→B(5)→C(3)→D(6):</span>
adj = {
  <span class="st">"A"</span>: [Edge(<span class="st">"B"</span>, <span class="nb">5</span>)],
  <span class="st">"B"</span>: [Edge(<span class="st">"C"</span>, <span class="nb">3</span>)],
  <span class="st">"C"</span>: [Edge(<span class="st">"D"</span>, <span class="nb">6</span>)],
}
<span class="cm"># tiempo_total = 5+3+6 = 14 min</span>
<span class="cm"># viajes = ⌊960/14⌋ = 68 viajes/día</span>
          </div>
        </div>
      </div>

      <div>
        <div class="card">
          <div class="card-title">Tabla de Complejidades</div>
          <table class="data-table">
            <thead>
              <tr>
                <th>Operación</th>
                <th>Complejidad</th>
                <th>Tipo</th>
              </tr>
            </thead>
            <tbody>
              <tr><td>Agregar nodo al grafo</td><td class="profit-pos">O(1)</td><td style="color:var(--muted)">Constante</td></tr>
              <tr><td>Agregar arista al grafo</td><td class="profit-pos">O(1)</td><td style="color:var(--muted)">Constante</td></tr>
              <tr><td>Calcular tiempo de ruta</td><td style="color:var(--accent3)">O(V+E)</td><td style="color:var(--muted)">Lineal</td></tr>
              <tr><td>Evaluar N rutas (fuerza bruta)</td><td style="color:var(--accent2)">O(N·(V+E))</td><td style="color:var(--muted)">Lineal</td></tr>
              <tr><td>MergeSort N rutas</td><td style="color:var(--accent2)">O(N log N)</td><td style="color:var(--muted)">Superlineal</td></tr>
              <tr><td>QuickSort promedio</td><td style="color:var(--accent2)">O(N log N)</td><td style="color:var(--muted)">Superlineal</td></tr>
              <tr><td>QuickSort peor caso</td><td class="profit-neg">O(N²)</td><td style="color:var(--muted)">Cuadrático</td></tr>
              <tr><td>Agrupar rutas por zona</td><td style="color:var(--accent3)">O(N)</td><td style="color:var(--muted)">Lineal</td></tr>
              <tr><td>Análisis pipeline completo</td><td style="color:var(--accent2)">O(N log N)</td><td style="color:var(--muted)">Dominado por sort</td></tr>
              <tr><td>Espacio grafo (lista adj.)</td><td style="color:var(--accent3)">O(V+E)</td><td style="color:var(--muted)">Espacio</td></tr>
              <tr><td>Espacio MergeSort</td><td style="color:var(--accent3)">O(N)</td><td style="color:var(--muted)">Espacio</td></tr>
              <tr><td>Espacio QuickSort (pila)</td><td class="profit-pos">O(log N)</td><td style="color:var(--muted)">Espacio</td></tr>
            </tbody>
          </table>
        </div>

        <div class="card">
          <div class="card-title">Pipeline — Flujo del Sistema</div>
          <div class="code-block">
<span class="cm"># Pipeline O(N log N) completo:</span>

<span class="nb">1</span>. <span class="fn">Cargar</span> rutas (manual o Excel)   <span class="st">→ O(N·S)</span>
<span class="nb">2</span>. <span class="fn">Construir</span> grafo por ruta        <span class="st">→ O(V+E) por ruta</span>
<span class="nb">3</span>. <span class="fn">Evaluar</span> rentabilidad (fuerza bruta)<span class="st">→ O(N)</span>
<span class="nb">4</span>. <span class="fn">Ordenar</span> con MergeSort            <span class="st">→ O(N log N)</span>
<span class="nb">5</span>. <span class="fn">Ordenar</span> con QuickSort            <span class="st">→ O(N log N) prom</span>
<span class="nb">6</span>. <span class="fn">Agrupar</span> por zona                 <span class="st">→ O(N)</span>
<span class="nb">7</span>. <span class="fn">Comparar</span> mejores por zona        <span class="st">→ O(Z)</span>
<span class="nb">8</span>. <span class="fn">Generar</span> reporte                   <span class="st">→ O(1)</span>

<span class="cm"># Total dominado por pasos 4 y 5:</span>
⟹ <span class="kw">T_total</span>(N) = <span class="st">O(N log N)</span>
          </div>
        </div>
      </div>
    </div>
  </div>

</div><!-- /container -->

<script>
// ─── NAVEGACIÓN ───────────────────────────────────────
function showPanel(name) {
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.getElementById('panel-' + name).classList.add('active');
  event.target.classList.add('active');

  if (name === 'routes') loadRoutes();
  if (name === 'zones') loadZones();
}

// ─── ESTADO ───────────────────────────────────────────
let lastAnalysis = null;

// ─── HELPERS ──────────────────────────────────────────
const fmt = n => new Intl.NumberFormat('es-CO', {style:'currency', currency:'COP', maximumFractionDigits:0}).format(n);
const fmtN = n => new Intl.NumberFormat('es-CO').format(n);

function setStatus(text) {
  document.getElementById('status-text').textContent = text;
}

async function api(url, opts = {}) {
  const res = await fetch(url, { headers: {'Content-Type':'application/json'}, ...opts });
  return res.json();
}

// ─── DASHBOARD ────────────────────────────────────────
async function runAnalysis() {
  document.getElementById('dashboard-content').innerHTML = '<div class="loading"><div class="spinner"></div>Ejecutando análisis O(N log N)...</div>';
  setStatus('Analizando...');

  try {
    const data = await api('/api/analyze');
    lastAnalysis = data;
    renderDashboard(data);
    setStatus(`${data.total_routes} rutas analizadas`);
  } catch(e) {
    document.getElementById('dashboard-content').innerHTML = `<div class="alert alert-error">Error: ${e.message}</div>`;
  }
}

function renderDashboard(data) {
  const profitable = data.profitable_count;
  const loss = data.loss_count;
  const best = data.global_best;
  const worst = data.global_worst;
  const ms = data.algorithm_comparison.merge_sort;
  const qs = data.algorithm_comparison.quick_sort;

  let html = `
    <div class="grid-4">
      <div class="stat-box">
        <span class="stat-value">${data.total_routes}</span>
        <div class="stat-label">Rutas Evaluadas</div>
      </div>
      <div class="stat-box">
        <span class="stat-value" style="color:var(--accent)">${profitable}</span>
        <div class="stat-label">Rutas Rentables</div>
      </div>
      <div class="stat-box">
        <span class="stat-value" style="color:var(--red)">${loss}</span>
        <div class="stat-label">Con Pérdida</div>
      </div>
      <div class="stat-box">
        <span class="stat-value" style="font-size:18px">${fmt(data.avg_profit_global)}</span>
        <div class="stat-label">Ganancia Promedio</div>
      </div>
    </div>

    <div class="grid-2">
      <div class="card" style="border-top:3px solid var(--accent)">
        <div class="card-title">🥇 Ruta Más Rentable</div>
        ${best ? routeHighlight(best, 'accent') : '<span class="muted">N/A</span>'}
      </div>
      <div class="card" style="border-top:3px solid var(--red)">
        <div class="card-title">⚠ Ruta Menos Rentable</div>
        ${worst ? routeHighlight(worst, 'red') : '<span class="muted">N/A</span>'}
      </div>
    </div>

    <div class="card">
      <div class="card-title">Ranking de Rentabilidad — Ordenado por MergeSort O(N log N)</div>
      <div style="overflow-x:auto">
        <table class="data-table">
          <thead><tr>
            <th>#</th><th>Ruta</th><th>Zona</th><th>Tiempo</th><th>Viajes/día</th>
            <th>Pasaj. prom.</th><th>Ingresos</th><th>Gasolina</th><th>Ganancia neta</th><th>Grafo</th>
          </tr></thead>
          <tbody>
  `;

  data.sorted_routes.forEach((r, i) => {
    const rankClass = i === 0 ? 'rank-1' : i === 1 ? 'rank-2' : i === 2 ? 'rank-3' : '';
    const profitClass = r.daily_profit_cop >= 0 ? 'profit-pos' : 'profit-neg';
    html += `<tr class="${rankClass}">
      <td><span class="rank-badge">${i+1}</span></td>
      <td><strong>${r.name}</strong></td>
      <td style="color:var(--accent2)">${r.zone}</td>
      <td>${r.total_time_min} min</td>
      <td>${r.daily_trips}</td>
      <td>${r.avg_passengers}</td>
      <td>${fmt(r.daily_revenue_cop)}</td>
      <td style="color:var(--red)">${fmt(r.fuel_cost_cop)}</td>
      <td class="${profitClass}"><strong>${fmt(r.daily_profit_cop)}</strong></td>
      <td style="font-size:10px;color:var(--muted);max-width:200px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${r.path || '-'}</td>
    </tr>`;
  });

  html += `</tbody></table></div></div>`;

  // Comparativa de algoritmos
  html += `
    <div class="grid-2">
      <div class="algo-card">
        <div class="algo-title">MergeSort</div>
        <div class="algo-subtitle">Divide y Vencerás — Estable — O(N log N) garantizado</div>
        <div class="metric-row"><span class="metric-key">Comparaciones</span><span class="metric-val">${fmtN(ms.comparisons)}</span></div>
        <div class="metric-row"><span class="metric-key">Llamadas recursivas</span><span class="metric-val">${fmtN(ms.recursive_calls)}</span></div>
        <div class="metric-row"><span class="metric-key">Tiempo ejecución</span><span class="metric-val">${ms.time_ms} ms</span></div>
        <div class="metric-row"><span class="metric-key">N × log₂N (teórico)</span><span class="metric-val">${data.algorithm_comparison.theoretical_nlogn}</span></div>
      </div>
      <div class="algo-card">
        <div class="algo-title" style="color:var(--accent2)">QuickSort</div>
        <div class="algo-subtitle">Divide y Vencerás — In-place — Pivote mediana de 3</div>
        <div class="metric-row"><span class="metric-key">Comparaciones</span><span class="metric-val">${fmtN(qs.comparisons)}</span></div>
        <div class="metric-row"><span class="metric-key">Llamadas recursivas</span><span class="metric-val">${fmtN(qs.recursive_calls)}</span></div>
        <div class="metric-row"><span class="metric-key">Tiempo ejecución</span><span class="metric-val">${qs.time_ms} ms</span></div>
        <div class="metric-row"><span class="metric-key">Resultados iguales</span><span class="metric-val" style="color:var(--accent)">${data.algorithm_comparison.results_match ? '✓ SÍ' : '✗ NO'}</span></div>
      </div>
    </div>
  `;

  document.getElementById('dashboard-content').innerHTML = html;
}

function routeHighlight(r, color) {
  return `
    <div style="font-family:var(--sans);font-size:20px;font-weight:900;color:var(--${color})">${r.name}</div>
    <div style="font-size:12px;color:var(--muted);margin-bottom:8px">${r.zone} · ${r.stops} paradas · ${r.total_time_min} min</div>
    <div class="metric-row"><span class="metric-key">Viajes/día</span><span class="metric-val">${r.daily_trips}</span></div>
    <div class="metric-row"><span class="metric-key">Ingresos brutos</span><span class="metric-val">${fmt(r.daily_revenue_cop)}</span></div>
    <div class="metric-row"><span class="metric-key">Ganancia neta</span><span class="metric-val" style="color:var(--${color})">${fmt(r.daily_profit_cop)}</span></div>
  `;
}

// ─── RUTAS ────────────────────────────────────────────
async function loadRoutes() {
  document.getElementById('routes-content').innerHTML = '<div class="loading"><div class="spinner"></div>Cargando...</div>';
  const data = await api('/api/routes');
  let html = `<div class="card"><div class="card-title">${data.total} Rutas Registradas</div>
    <div style="overflow-x:auto"><table class="data-table">
    <thead><tr><th>#</th><th>Nombre</th><th>Zona</th><th>Paradas</th><th>Tiempo Total</th><th>Viajes/día</th><th>Tarifa</th><th>Ganancia</th><th>Grafo</th></tr></thead><tbody>`;
  data.routes.forEach((r,i) => {
    const cls = r.daily_profit_cop >= 0 ? 'profit-pos' : 'profit-neg';
    html += `<tr>
      <td style="color:var(--muted)">${i+1}</td>
      <td><strong>${r.name}</strong></td>
      <td style="color:var(--accent2)">${r.zone}</td>
      <td>${r.stops}</td><td>${r.total_time_min} min</td><td>${r.daily_trips}</td>
      <td>${fmt(r.fare_cop)}</td>
      <td class="${cls}">${fmt(r.daily_profit_cop)}</td>
      <td style="font-size:10px;color:var(--muted);max-width:180px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${r.path || '-'}</td>
    </tr>`;
  });
  html += `</tbody></table></div></div>`;
  document.getElementById('routes-content').innerHTML = html;
}

// ─── ALGORITMOS ───────────────────────────────────────
async function loadAlgorithmComparison() {
  document.getElementById('algorithms-content').innerHTML = '<div class="loading"><div class="spinner"></div>Ejecutando benchmarks...</div>';
  const data = await api('/api/compare-algorithms');
  const ms = data.merge_sort, qs = data.quick_sort;

  const cmpBar = (msV, qsV) => {
    const total = Math.max(msV, qsV, 1);
    const msP = Math.round(msV/total*100), qsP = Math.round(qsV/total*100);
    return `
      <div style="margin-bottom:4px;font-size:10px;color:var(--muted)">MergeSort: ${fmtN(msV)}</div>
      <div class="progress-bar"><div class="progress-fill" style="width:${msP}%"></div></div>
      <div style="margin:4px 0;font-size:10px;color:var(--muted)">QuickSort: ${fmtN(qsV)}</div>
      <div class="progress-bar"><div class="progress-fill blue" style="width:${qsP}%"></div></div>
    `;
  };

  let html = `
    <div class="card">
      <div class="card-title">Benchmark — N = ${data.n} rutas | N·log₂N teórico = ${data.theoretical_nlogn}</div>
      <div class="grid-2">
        <div class="algo-card">
          <div class="algo-title">MergeSort</div>
          <div class="algo-subtitle">${ms.paradigm}</div>
          <div style="margin-bottom:12px">
            <span class="complexity-badge badge-green">${ms.complexity_best} best</span>
            <span class="complexity-badge badge-green">${ms.complexity_worst} worst</span>
            <span class="complexity-badge badge-orange">Espacio ${ms.space}</span>
            <span class="complexity-badge badge-blue">Estable: ${ms.stable ? 'SÍ' : 'NO'}</span>
          </div>
          <div class="metric-row"><span class="metric-key">Comparaciones</span><span class="metric-val">${fmtN(ms.comparisons)}</span></div>
          <div class="metric-row"><span class="metric-key">Llamadas recursivas</span><span class="metric-val">${fmtN(ms.recursive_calls)}</span></div>
          <div class="metric-row"><span class="metric-key">Tiempo real</span><span class="metric-val">${ms.time_ms} ms</span></div>
          <div style="margin-top:12px;font-size:11px;color:var(--muted)">Top 3 rutas:</div>
          ${ms.top3.map((r,i) => `<div style="padding:4px 0;border-bottom:1px solid var(--border)">
            <span style="color:var(--accent)">${i+1}.</span> ${r.name} — <span class="profit-pos">${fmt(r.daily_profit_cop)}</span>
          </div>`).join('')}
        </div>
        <div class="algo-card">
          <div class="algo-title" style="color:var(--accent2)">QuickSort</div>
          <div class="algo-subtitle">${qs.paradigm}</div>
          <div style="margin-bottom:12px">
            <span class="complexity-badge badge-green">${qs.complexity_best} avg</span>
            <span class="complexity-badge badge-orange">${qs.complexity_worst}</span>
            <span class="complexity-badge badge-green">Espacio ${qs.space}</span>
            <span class="complexity-badge badge-orange">Estable: ${qs.stable ? 'SÍ' : 'NO'}</span>
          </div>
          <div class="metric-row"><span class="metric-key">Comparaciones</span><span class="metric-val">${fmtN(qs.comparisons)}</span></div>
          <div class="metric-row"><span class="metric-key">Llamadas recursivas</span><span class="metric-val">${fmtN(qs.recursive_calls)}</span></div>
          <div class="metric-row"><span class="metric-key">Tiempo real</span><span class="metric-val">${qs.time_ms} ms</span></div>
          <div style="margin-top:12px;font-size:11px;color:var(--muted)">Top 3 rutas:</div>
          ${qs.top3.map((r,i) => `<div style="padding:4px 0;border-bottom:1px solid var(--border)">
            <span style="color:var(--accent2)">${i+1}.</span> ${r.name} — <span class="profit-pos">${fmt(r.daily_profit_cop)}</span>
          </div>`).join('')}
        </div>
      </div>
    </div>
    <div class="card">
      <div class="card-title">Comparativa de Métricas</div>
      <div class="grid-3">
        <div>
          <div class="card-title">Comparaciones realizadas</div>
          ${cmpBar(ms.comparisons, qs.comparisons)}
        </div>
        <div>
          <div class="card-title">Llamadas recursivas</div>
          ${cmpBar(ms.recursive_calls, qs.recursive_calls)}
        </div>
        <div>
          <div class="card-title">Tiempo de ejecución</div>
          ${cmpBar(parseFloat(ms.time_ms)*1000, parseFloat(qs.time_ms)*1000)}
          <div style="font-size:10px;color:var(--muted);margin-top:4px">valores en microsegundos</div>
        </div>
      </div>
      <div style="margin-top:12px;padding:12px;background:var(--surface2);border-left:3px solid var(--accent);font-size:12px;line-height:1.8">
        <strong style="color:var(--accent)">¿Qué elegir?</strong><br>
        • <strong>MergeSort</strong>: O(N log N) garantizado siempre. Usa más memoria O(N). Ideal cuando la estabilidad importa.<br>
        • <strong>QuickSort</strong>: O(log N) en espacio (pila), más rápido en práctica. Con mediana-3 el peor caso es casi imposible.<br>
        • Para este sistema: ambos producen el <strong style="color:var(--accent)">mismo ranking</strong> (verificado: ${data.results_match ? '✓' : '✗'}).
      </div>
    </div>
  `;
  document.getElementById('algorithms-content').innerHTML = html;
}

// ─── ZONAS ────────────────────────────────────────────
async function loadZones() {
  document.getElementById('zones-content').innerHTML = '<div class="loading"><div class="spinner"></div>Analizando zonas...</div>';
  const data = await api('/api/zones');

  let html = '<div class="grid-3">';
  for (const [zone, za] of Object.entries(data.zones)) {
    const best = za.best_route;
    const worst = za.worst_route;
    html += `
      <div class="zone-card">
        <div class="zone-name">${zone}</div>
        <div style="font-size:11px;color:var(--muted);margin-bottom:12px">${za.route_count} rutas evaluadas</div>
        <div class="metric-row"><span class="metric-key">Mejor ruta</span><span style="color:var(--accent);font-weight:700">${best ? best.name : 'N/A'}</span></div>
        ${best ? `<div class="metric-row"><span class="metric-key">Ganancia</span><span class="profit-pos">${fmt(best.daily_profit_cop)}</span></div>` : ''}
        <div class="metric-row"><span class="metric-key">Promedio zona</span><span class="metric-val">${fmt(za.avg_profit)}</span></div>
        <div class="metric-row"><span class="metric-key">Ingresos totales</span><span class="metric-val">${fmt(za.total_revenue)}</span></div>
        <div style="margin-top:12px">
          <div style="font-size:10px;color:var(--muted);margin-bottom:6px;letter-spacing:1px;text-transform:uppercase">Ranking interno</div>
          ${za.routes_ranked.map((r,i) => {
            const cls = r.daily_profit_cop >= 0 ? 'profit-pos' : 'profit-neg';
            return `<div style="padding:4px 0;border-bottom:1px solid var(--border);font-size:11px">
              <span style="color:var(--muted)">${i+1}.</span> ${r.name}
              <span class="${cls}" style="float:right">${fmt(r.daily_profit_cop)}</span>
            </div>`;
          }).join('')}
        </div>
      </div>
    `;
  }
  html += '</div>';
  document.getElementById('zones-content').innerHTML = html;
}

// ─── FORMULARIO RUTA MANUAL ───────────────────────────
function addStop() {
  const list = document.getElementById('stops-list');
  const row = document.createElement('div');
  row.className = 'stop-row';
  row.innerHTML = `
    <input type="text" placeholder="Parada origen" class="stop-from">
    <input type="text" placeholder="Parada destino" class="stop-to">
    <input type="number" placeholder="min" class="stop-time" min="1">
    <button class="remove-stop" onclick="removeStop(this)">×</button>
  `;
  list.appendChild(row);
  updateGraphPreview();
}

function removeStop(btn) {
  const rows = document.querySelectorAll('.stop-row');
  if (rows.length <= 1) return;
  btn.parentElement.remove();
  updateGraphPreview();
}

function updateGraphPreview() {
  const froms = [...document.querySelectorAll('.stop-from')].map(i => i.value.trim());
  const tos = [...document.querySelectorAll('.stop-to')].map(i => i.value.trim());
  const times = [...document.querySelectorAll('.stop-time')].map(i => i.value.trim());

  let html = '';
  let totalTime = 0;
  let valid = 0;

  froms.forEach((f, i) => {
    if (f && tos[i] && times[i]) {
      html += `<span class="stop-node">${f}</span><span class="edge-arrow">→</span><span class="edge-weight">(${times[i]} min)</span><span class="edge-arrow">→</span><span class="stop-node">${tos[i]}</span>  `;
      totalTime += parseFloat(times[i]) || 0;
      valid++;
    }
  });

  if (valid === 0) {
    html = '<span style="color:var(--muted)">Complete las paradas para ver el grafo...</span>';
  } else {
    const trips = Math.floor(960 / totalTime);
    html += `<br><br><span style="color:var(--muted)">Tiempo total: </span><span style="color:var(--accent3)">${totalTime.toFixed(1)} min</span>
      &nbsp;|&nbsp;<span style="color:var(--muted)">Viajes estimados: </span><span style="color:var(--accent)">${trips}/día</span>`;
  }

  document.getElementById('graph-preview').innerHTML = html;
}

// Actualizar preview en tiempo real
document.addEventListener('input', e => {
  if (e.target.classList.contains('stop-from') || e.target.classList.contains('stop-to') || e.target.classList.contains('stop-time')) {
    updateGraphPreview();
  }
});

async function submitRoute() {
  const name = document.getElementById('f-name').value.trim();
  const zone = document.getElementById('f-zone').value;
  const fare = parseFloat(document.getElementById('f-fare').value);
  const fuel = parseFloat(document.getElementById('f-fuel').value);
  const pm = parseInt(document.getElementById('f-pm').value);
  const valley = parseInt(document.getElementById('f-valley').value);
  const pa = parseInt(document.getElementById('f-pa').value);

  if (!name) { showFormAlert('Ingrese el nombre de la ruta.', 'error'); return; }

  const froms = [...document.querySelectorAll('.stop-from')].map(i => i.value.trim());
  const tos = [...document.querySelectorAll('.stop-to')].map(i => i.value.trim());
  const times = [...document.querySelectorAll('.stop-time')].map(i => parseFloat(i.value));

  const stops = [];
  for (let i = 0; i < froms.length; i++) {
    if (froms[i] && tos[i] && times[i]) {
      stops.push({ from: froms[i], to: tos[i], time: times[i] });
    }
  }

  if (stops.length === 0) { showFormAlert('Agregue al menos una parada.', 'error'); return; }

  try {
    const res = await api('/api/routes', {
      method: 'POST',
      body: JSON.stringify({ name, zone, fare, daily_fuel_cost: fuel,
        passengers: { peak_morning: pm, valley, peak_afternoon: pa }, stops })
    });

    if (res.error) { showFormAlert(res.error, 'error'); return; }
    showFormAlert(`✓ Ruta "${res.route.name}" registrada. Ganancia estimada: ${new Intl.NumberFormat('es-CO',{style:'currency',currency:'COP',maximumFractionDigits:0}).format(res.route.daily_profit_cop)}/día`, 'success');
  } catch(e) {
    showFormAlert('Error de conexión: ' + e.message, 'error');
  }
}

function showFormAlert(msg, type) {
  document.getElementById('form-alert').innerHTML = `<div class="alert alert-${type}">${msg}</div>`;
  setTimeout(() => document.getElementById('form-alert').innerHTML = '', 5000);
}

async function uploadExcel() {
  const file = document.getElementById('excel-file').files[0];
  if (!file) { document.getElementById('excel-alert').innerHTML = '<div class="alert alert-error">Seleccione un archivo.</div>'; return; }

  const fd = new FormData();
  fd.append('file', file);

  document.getElementById('excel-alert').innerHTML = '<div class="loading"><div class="spinner"></div>Procesando...</div>';

  try {
    const res = await fetch('/api/upload-excel', { method: 'POST', body: fd });
    const data = await res.json();
    if (data.error) {
      document.getElementById('excel-alert').innerHTML = `<div class="alert alert-error">${data.error}</div>`;
    } else {
      document.getElementById('excel-alert').innerHTML = `<div class="alert alert-success">✓ ${data.message} Total: ${data.total_routes} rutas.</div>`;
    }
  } catch(e) {
    document.getElementById('excel-alert').innerHTML = `<div class="alert alert-error">Error: ${e.message}</div>`;
  }
}

async function resetSystem() {
  setStatus('Reseteando...');
  const data = await api('/api/reset', { method: 'POST' });
  setStatus(data.message);
  document.getElementById('dashboard-content').innerHTML = '<div class="loading">Sistema reseteado. Ejecute el análisis.</div>';
}

async function resimulate() {
  setStatus('Re-simulando...');
  const data = await api('/api/simulate', { method: 'POST', body: JSON.stringify({ n_per_zone: 4 }) });
  setStatus(data.message);
  runAnalysis();
}

// ─── INIT ─────────────────────────────────────────────
(async () => {
  const h = await api('/api/health');
  setStatus(`${h.routes_loaded} rutas cargadas`);
  runAnalysis();
})();
</script>
</body>
</html>
"""
